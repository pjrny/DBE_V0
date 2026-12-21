"""Manual, read-only replay of the December 20 three-observatory intake check.

Run with python -m scripts.verify_discovery_intake from the repository root.
Use a fresh temporary stage. Never open the operational or admission stores.
"""

import argparse
from collections import Counter, defaultdict
from contextlib import closing
import csv
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from sdbes import v9_admission as admission
from sdbes import v9_incoming, v9_observatory as obs, v9_polisim, v9_w23


DATA = Path(__file__).resolve().parents[1] / "docs" / "SDBES" / "data"
CHECKS = DATA / "v9_incoming_checks"
PINS = {
    "dbe-physics": "718267909e14d192cf3c78cd5fa74a277990ec9f",
    "authentic-human": "b2b6ce44b06432c29003bc429882ec9520fa75e0",
    "polisim": "bc09bfc68199004f45ce014ca344a698f6300fa6",
}


def _read(path):
    return json.loads(path.read_bytes())


def _require(condition, description):
    if not condition:
        raise ValueError(description)


def _artifact(pin, raw):
    return {"commit": pin, "blob": admission._git_blob(raw),
            "sha256": obs._hash(raw), "bytes": len(raw)}


def _inventory(db):
    with closing(admission._read_connection(db)) as con:
        tables = {row[0] for row in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        _require(tables == {"obs_snapshots", "obs_pins", "obs_batches"}, "Unexpected staging tables")
        return {name: con.execute(f"SELECT count(*) FROM {name}").fetchone()[0]
                for name in sorted(tables)}


def replay(db, source_id, baseline, pin, report):
    """Bind the reader result to both staged revisions and replay it offline."""
    source = admission._source(source_id)
    old = baseline["commit"]
    _require(report["source_id"] == source_id and report["repository"] == source["repository"]
             and report["scientific_promotions"] == 0, "Wrong source or scope")
    with closing(admission._read_connection(db)) as con:
        previous = admission._snapshot(con, source_id, old)
        current = admission._snapshot(con, source_id, pin)
    now = _artifact(pin, current)
    _require(_artifact(old, previous) == baseline, "Previous catalog differs from recorded baseline")
    if source_id == "polisim":
        files = report["source_files"]
        paper = files[source["catalog_path"]]
        gates = files[source["companion_paths"]["quality_gates"]]
        _require(report["schema"] == "SDBES.PoliSimManualRead.1"
                 and report["commit"] == pin and report["previous_commit"] == old
                 and gates["availability"] == "present" and gates["previous_blob"]
                 and paper["previous_blob"] == baseline["blob"]
                 and all(paper[k] == now[k] for k in ("blob", "sha256", "bytes")),
                 "PoliSim catalog or policy provenance missing")
        batch = report["paper_batch_id"]
    else:
        _require(report["schema"] == v9_incoming.SCHEMA
                 and report["current"] == now and report["previous"] == baseline
                 and report["admissions"] == 0 and report["cursor_status"] == "STAGED_NOT_ACKNOWLEDGED",
                 "Incoming receipt disagrees with stage")
        batch = report["stage"]["batch_id"]
    restored = obs.restore_local(db, batch)
    _require((restored["source_id"], restored["pinned_commit"], restored["previous_commit"])
             == (source_id, pin, old), "Unexpected staged comparison")
    _require(restored["cursor_status"] == "PREVIEW_NOT_ACKNOWLEDGED"
             and restored["scientific_promotions"] == 0
             and all(row["assessment_status"] == "NOT_ASSESSED"
                     and row["catalog_target"] == "UNCLASSIFIED"
                     and row["scientific_promotion"] is False for row in restored["candidates"]),
             "Scientific state in preview")
    # Repeat from the saved bytes, with no second network read and no queue.
    stage = obs.stage_local(db, current, source_id, pin, previous_data=previous, previous_commit=old)
    _require(stage["batch_id"] == batch and stage["delta_sha256"] == obs._row_hash(restored),
             "Offline replay differs from stage")
    if source_id == "polisim":
        _require(report["paper_counts"] == restored["counts"]
                 and report["missing_paper_ids"] == restored["missing_source_ids"],
                 "PoliSim paper delta differs from stage")
    else:
        _require(stage == report["stage"] and restored == report["delta"], "Incoming delta mismatch")
    view = obs.observe(current, source_id, pin)
    rows = view["records"]
    changes = restored["candidates"]
    out = {
        "repository": source["repository"], "branch": source["branch"], "path": source["catalog_path"],
        "reader": report["schema"], "previous": baseline, "current": now, "stage": stage,
        "missing_source_ids": restored["missing_source_ids"],
        "identity_collisions": view["identity_collisions"],
        "rows_without_parsed_doi_or_arxiv": sum(not r["identity_candidates"] for r in rows.values()),
        "rows_with_arxiv_version": sum(bool(r["arxiv_versions"]) for r in rows.values()),
        "rows_with_identity_issues": sum(bool(r["identity_issues"]) for r in rows.values()),
        "changed_or_added_ids": [r["source_record_id"] for r in changes],
    }
    if source_id == "polisim":
        out["companion_read"] = {k: report[k] for k in
                                 ("source_files", "upstream_tier_counts", "upstream_screen_counts",
                                  "directories", "additional_catalogs_awaiting_adapter_review")}
    if source_id == "dbe-physics":
        out["native_actions_on_changed_or_added"] = dict(Counter(
            r["upstream_record"].get("bindAction") or "unreported" for r in changes))
    return out, view


def shared_identifiers(views):
    """Flag common identifiers across feeds, retaining distinct observations and versions."""
    groups = defaultdict(list)
    for view in views:
        for key, row in sorted(view["records"].items()):
            for identifier in row["identity_candidates"]:
                groups[identifier].append({
                    "source": view["source_id"], "record": key, "row_sha256": row["row_sha256"],
                    "asserted_arxiv_versions": [v for base, v in row["arxiv_versions"]
                                                if identifier == "arxiv:" + base],
                })
    return {key: rows for key, rows in groups.items() if len({r["source"] for r in rows}) > 1}


def check_primary(raw, source_id, pin, record_id, version):
    """Read the selected version directly. No paper is admitted or graded here."""
    row, work = admission._select(raw, source_id, pin, record_id, version)
    url = "https://arxiv.org/html/" + work.removeprefix("arxiv:")
    article = admission._fetch(url, admission.PRIMARY_LIMIT)
    admission._check_primary(work, article)
    return {"source_id": source_id, "source_commit": pin, "source_record_id": record_id,
            "source_row_sha256": row["row_sha256"], "work_version": work,
            "upstream_asserted_versions": [v for _, v in row["arxiv_versions"]],
            "primary_url": url, "primary_sha256": obs._hash(article), "primary_bytes": len(article)}, article


def primary_checks(db, sources):
    saved = _read(DATA / "V9_W23_CHECKED_DECISION.json")
    earlier = saved["admission"]
    previous = sources["authentic-human"]["previous"]
    _require(previous["commit"] == earlier["source_commit"]
             and previous["blob"] == earlier["source_blob"]
             and previous["sha256"] == earlier["source_snapshot_sha256"], "W23 source changed")
    with closing(admission._read_connection(db)) as con:
        raw = admission._snapshot(con, "authentic-human", previous["commit"])
        physics = admission._snapshot(con, "dbe-physics", PINS["dbe-physics"])
    w23, article = check_primary(raw, "authentic-human", previous["commit"], "W23", 2)
    _require(all(earlier[k] == v for k, v in w23.items()), "W23 identity or bytes changed")
    _require(v9_w23.assess(earlier, article) == saved["assessment"], "W23 decision changed")
    w23["reproduced_checker"] = saved["assessment"]["checker"]
    w23["listing_sha256"] = saved["assessment"]["listing_sha256"]
    # Exercise an explicit upstream v3 assertion, unlike the reviewer-selected W23 v2.
    _require("2512.08027" in sources["dbe-physics"]["changed_or_added_ids"], "Missing revision probe")
    helios, _ = check_primary(physics, "dbe-physics", PINS["dbe-physics"], "2512.08027", 3)
    _require(helios["upstream_asserted_versions"] == [3], "Expected upstream v3")
    helios["scope"] = "VERSION_WATERMARK_AND_BYTES_ONLY"
    return [w23, helios]


def card_join(old_cards, cards, rows, additions):
    """Compare source-local actions by ID. A match never transfers a grade."""
    old = {r["id"]: r for r in old_cards}
    new = {r["id"]: r for r in cards}
    _require(len(old) == len(old_cards) and len(new) == len(cards), "Duplicate review ID")
    added = [new[k] for k in sorted(new.keys() - old.keys())]
    _require(Counter(c["paperId"] for c in added) == Counter(additions),
             "New cards and new catalog rows are not one-to-one")
    _require(all(rows[c["paperId"]]["upstream_record"]["bindAction"] == c["action"] for c in added),
             "Catalog and review action disagree")
    return {"cards": len(cards), "added": len(added),
            "removed": sorted(old.keys() - new.keys()),
            "revised": sorted(k for k in old.keys() & new.keys() if old[k] != new[k]),
            "unmatched_paper_ids": sorted({c["paperId"] for c in cards} - rows.keys()),
            "changed_catalog_actions_match": True}


def physics_followup(view, summary):
    source = admission._source("dbe-physics")
    paths = ["research/reviews.json", "research/claims.json", "research/versions.json"]
    old, pin = summary["previous"]["commit"], summary["current"]["commit"]
    prior = admission.resolve_catalog_files(source, old, None, paths)
    current = admission.resolve_catalog_files(source, pin, old, paths)
    prev, now = (json.loads(files[paths[0]][0]) for files in (prior, current))
    rows = view["records"]
    _require(summary["stage"]["counts"]["changed"] == 0, "Revisit revised rows separately")
    join = card_join(prev["cards"], now["cards"], rows, summary["changed_or_added_ids"])
    folder = DATA / "v9_local_paper_intake/2026-12-06"
    with (folder / "version-updates.csv").open(encoding="utf-8-sig", newline="") as fp:
        updates = list(csv.DictReader(fp))
    with (folder / "pdf-sha256-manifest.csv").open(encoding="utf-8-sig", newline="") as fp:
        manifest = {r["FileName"]: r for r in csv.DictReader(fp)}
    _require(len(updates) == len({r["catalog_ids"] for r in updates}) == 6, "Revision queue changed")
    checks = []
    for item in updates:
        work = item["catalog_ids"]
        filename = work + "v2.pdf"
        _require(re.fullmatch(r"[0-9]{4}\.[0-9]{5}", work) and item["filename"] == filename
                 and rows[work]["arxiv_versions"] == [(work, 1)], "Expected a single v1 catalog version")
        card, = [c for c in now["cards"] if c["paperId"] == work]
        _require(card["id"] == item["review_card_ids"] and card["action"] == item["review_workflow_actions"],
                 "Review card changed since revision inventory")
        url = "https://arxiv.org/pdf/" + work + "v2"
        pdf = admission._fetch(url, admission.PRIMARY_LIMIT)
        expected = manifest[filename]
        _require(pdf.startswith(b"%PDF-") and len(pdf) == int(expected["SizeBytes"])
                 and obs._hash(pdf) == expected["SHA256"], "PDF differs from manifest for " + work)
        checks.append({"paper_id": work, "catalog_version": 1, "review_card": card["id"],
                       "native_action": card["action"], "v2_primary_url": url,
                       "sha256": expected["SHA256"], "bytes": len(pdf)})
    return {"previous_as_of": prev["asOf"], "as_of": now["asOf"], "review_join": join,
            "git_blobs": {p: {"previous": prior[p][1], "current": current[p][1]} for p in paths},
            "v2_matches_archived_manifest": checks,
            "kong_doi_matches": sorted(k for k, r in rows.items()
                                       if "doi:10.1088/2058-6272/ae445a" in r["identity_candidates"])}


def run():
    sources, views = {}, []
    with TemporaryDirectory() as tmp:
        db = Path(tmp) / "stage.sqlite"
        for key, pin in PINS.items():
            if key == "polisim":
                first = _read(DATA / "V9_POLISIM_FIRST_READ.json")
                path = admission._source(key)["catalog_path"]
                paper = first["source_files"][path]
                baseline = {"commit": first["commit"], **{k: paper[k] for k in ("blob", "sha256", "bytes")}}
                report = v9_polisim.read(pin, baseline["commit"], stage_db=db)
            else:
                baseline = _read(CHECKS / f"2026-12-09-{key}.json")["current"]
                report = v9_incoming.receive(db, key, pin, baseline["commit"])
            before = _inventory(db)
            sources[key], view = replay(db, key, baseline, pin, report)
            _require(_inventory(db) == before, "Offline replay duplicated staged data")
            views.append(view)
        primaries = primary_checks(db, sources)
        physics, = [v for v in views if v["source_id"] == "dbe-physics"]
        followup = physics_followup(physics, sources["dbe-physics"])
        counts = _inventory(db)
        _require(counts["obs_batches"] == len(PINS), "Expected one staged batch per source")
        return {"scope": "MANUAL_PINNED_CATALOG_COMPARISON", "sources": sources,
                "shared_identifier_candidates": shared_identifiers(views),
                "primary_checks": primaries, "physics_followup": followup, "temporary_stage_rows": counts,
                "admissions": 0, "scientific_promotions": 0, "cursor_acknowledged": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", type=Path, help="Compare a fresh run to a saved receipt")
    args = parser.parse_args()
    result = run()
    if args.verify:
        _require(obs._row_hash(result) == obs._row_hash(_read(args.verify)), "Intake check changed")
        print("Pinned catalogs, offline replay and primary checks reproduced")
    else:
        print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
