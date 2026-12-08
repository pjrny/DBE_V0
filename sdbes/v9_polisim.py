"""Read the published PoliSim evidence files at one authenticated Git revision."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from .v9_admission import _source, resolve_catalog_files
from .v9_observatory import _hash, delta, observe, stage_local


def _pointer_index(data):
    rows = json.loads(data)
    if not isinstance(rows, list):
        raise ValueError("Expected a PoliSim directory of records")
    indexed = {}
    for row in rows:
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str) and row[k].strip()
                                               for k in ("id", "title", "status")):
            raise ValueError("Invalid PoliSim directory record")
        if row["id"] in indexed:
            raise ValueError("Duplicate source ID in PoliSim directory")
        indexed[row["id"]] = row
    return indexed


def _pointer_delta(current, previous):
    new = _pointer_index(current)
    old = _pointer_index(previous) if previous is not None else {}
    return {
        "count": len(new), "status_counts": dict(Counter(row["status"] for row in new.values())),
        "added_ids": sorted(new.keys() - old.keys()),
        "changed_ids": sorted(i for i in new.keys() & old.keys() if new[i] != old[i]),
        "missing_ids": sorted(old.keys() - new.keys()),
    }


def read(commit, previous_commit=None, stage_db=None):
    source = _source("polisim")
    paper_path = source["catalog_path"]
    companion = source["companion_paths"]
    additional = source["additional_catalog_paths"]
    required = [paper_path, companion["quality_gates"]]
    optional = [p for p in companion.values() if p not in required] + additional
    current = resolve_catalog_files(source, commit, previous_commit, required, optional)
    previous = {}
    if previous_commit == commit:
        previous = current
    elif previous_commit is not None:
        previous = resolve_catalog_files(source, previous_commit, None, [], required + optional)

    gates = json.loads(current[companion["quality_gates"]][0])
    if (not isinstance(gates, dict) or type(gates.get("schemaVersion")) is not int
            or gates["schemaVersion"] != 1 or gates.get("defaultTier") != "U"):
        raise ValueError("PoliSim quality gates changed schema or default tier. Review before using this adapter.")
    data = current[paper_path][0]
    prior = previous.get(paper_path, (None, None))[0]
    snap = observe(data, "polisim", commit)
    old = observe(prior, "polisim", previous_commit) if prior is not None else None
    changes = delta(snap, old)
    changes_by_id = {row["source_record_id"]: row["change"] for row in changes["candidates"]}
    leads = []
    for record_id, entry in sorted(snap["records"].items()):
        row = entry["upstream_record"]
        discovery = row.get("discovery", {})
        if not isinstance(discovery, dict):
            raise ValueError("PoliSim discovery metadata must be an object")
        screen = discovery.get("relevanceScreen", {})
        if not isinstance(screen, dict) or not isinstance(screen.get("classification", ""), str):
            raise ValueError("PoliSim relevance screen must contain text labels")
        leads.append({"id": record_id, "title": row["title"], "url": row.get("url"),
                      "identifiers": entry["identity_candidates"], "status": row["status"],
                      "tier": entry["upstream_quality_tier"], "screen": screen.get("classification"),
                      "change": changes_by_id.get(record_id, "UNCHANGED")})

    paths = {}
    for path in required + optional:
        now = current.get(path)
        then = previous.get(path)
        if not now:
            paths[path] = {"availability": "missing_at_pin", "previous_blob": then[1] if then else None}
            continue
        raw, blob = now
        paths[path] = {"availability": "present", "blob": blob, "sha256": _hash(raw), "bytes": len(raw),
                       "previous_blob": then[1] if then else None}
    directories = {}
    for role in ("official_datasets", "repositories"):
        path = companion[role]
        if path in current:
            directories[role] = _pointer_delta(current[path][0], previous.get(path, (None, None))[0])
    report = {
        "schema": "SDBES.PoliSimManualRead.1", "source_id": source["id"],
        "repository": source["repository"], "commit": commit, "previous_commit": previous_commit,
        "source_files": paths, "paper_counts": changes["counts"], "missing_paper_ids": changes["missing_source_ids"],
        "identity_collisions": snap["identity_collisions"], "papers": leads,
        "upstream_screen_counts": dict(Counter(lead["screen"] or "unreported" for lead in leads)),
        "upstream_tier_counts": dict(Counter(lead["tier"] for lead in leads)),
        "directories": directories, "additional_catalogs_awaiting_adapter_review": [p for p in additional if p in current],
        "scientific_promotions": 0,
    }
    if stage_db is not None:
        staged = stage_local(stage_db, data, "polisim", commit, previous_data=prior,
                             previous_commit=previous_commit if prior is not None else None)
        report["paper_batch_id"] = staged["batch_id"]
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", required=True, help="Full Git commit on PoliSim main")
    parser.add_argument("--previous-commit", help="Compare with this earlier commit on main")
    parser.add_argument("--stage-db", type=Path, help="Also stage the paper inventory in the local Observatory database")
    parser.add_argument("--verify", type=Path, help="Recompute and compare a saved read receipt")
    args = parser.parse_args()
    report = read(args.commit, args.previous_commit, args.stage_db)
    if args.verify:
        if report != json.loads(args.verify.read_bytes()):
            raise SystemExit("PoliSim manual read differs from the saved receipt")
        print("PoliSim manual read reproduced")
    else:
        print(json.dumps(report, indent=2, ensure_ascii=True, allow_nan=False))


if __name__ == "__main__":
    main()
