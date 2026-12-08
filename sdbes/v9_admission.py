"""Manually admit an explicitly selected, versioned arXiv work from a registered feed."""
from __future__ import annotations

import argparse
from contextlib import closing
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import tempfile
from urllib.parse import quote
from urllib.request import Request, urlopen

from .v9_observatory import _hash, _row_hash, _SHA, observe, restore_local, stage_local


REGISTRY = Path(__file__).resolve().parents[1] / "docs/SDBES/data/OBSERVATORY_SOURCES.json"
CATALOG_LIMIT = 32 * 1024 * 1024
PRIMARY_LIMIT = 8 * 1024 * 1024
PRIMARY_STORE_LIMIT = 64 * 1024 * 1024


def _source(source_id):
    for source in json.loads(REGISTRY.read_text(encoding="utf-8"))["sources"]:
        if source["id"] == source_id and source["enabled_for_manual_preview"]:
            return source
    raise ValueError("Unknown or disabled manual source")


def _fetch(url, limit):
    request = Request(url, headers={"User-Agent": "SDBES-manual-source-reader/1"})
    with urlopen(request, timeout=30) as response:
        if response.geturl() != url:
            raise ValueError("Unexpected redirect while resolving immutable source")
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Remote artifact exceeds byte budget")
    return data


def _git_blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def resolve_catalog_files(source, pin, previous_pin, required, optional=()):
    """Get exact blobs from one official branch snapshot within a shared byte budget."""
    if not isinstance(pin, str) or not _SHA.fullmatch(pin):
        raise ValueError("A full immutable Git commit is required")
    if previous_pin is not None and (not isinstance(previous_pin, str) or not _SHA.fullmatch(previous_pin)):
        raise ValueError("A full previous Git commit is required")
    if isinstance(required, str) or isinstance(optional, str):
        raise ValueError("Expected collections of catalog paths")
    required = tuple(required)
    paths = (*required, *optional)
    for path in paths:
        if (not isinstance(path, str) or "\\" in path or re.match(r"^[A-Za-z]:", path)
                or any(part in ("", ".", "..") for part in path.split("/"))
                or any(ord(c) < 32 or ord(c) == 127 for c in path)):
            raise ValueError("Expected safe repository-relative catalog paths")
    if not paths or len(set(paths)) != len(paths):
        raise ValueError("A nonempty collection of distinct catalog paths is required")
    repo = source["repository"]
    with tempfile.TemporaryDirectory() as tmp:
        def git(*args):
            return subprocess.run(["git", "-C", tmp, *args], capture_output=True, check=True,
                                  timeout=60).stdout.decode("utf-8").strip()

        git("init", "--bare", "--quiet")
        git("remote", "add", "origin", f"https://github.com/{repo}.git")
        git("fetch", "--quiet", "--no-tags", "--filter=tree:0", "origin",
            f"refs/heads/{source['branch']}")
        # Validate membership in the official branch and monotone cursor history.
        if git("cat-file", "-t", pin) != "commit":
            raise ValueError("Catalog pin is not a Git commit object")
        git("merge-base", "--is-ancestor", pin, "FETCH_HEAD")
        if previous_pin is not None and previous_pin != pin:
            if git("cat-file", "-t", previous_pin) != "commit":
                raise ValueError("Previous catalog pin is not a Git commit object")
            git("merge-base", "--is-ancestor", previous_pin, pin)
        entries = git("--literal-pathspecs", "ls-tree", "-z", pin, "--", *paths)
        blobs = {}
        for entry in entries.split("\0"):
            if not entry:
                continue
            meta, _, path = entry.partition("\t")
            match = re.fullmatch(r"100(?:644|755) blob ([0-9a-f]{40})", meta)
            if not match or path not in paths or path in blobs:
                raise ValueError(f"Pinned catalog entry is not a regular requested blob: {path}")
            blobs[path] = match[1]
        missing = sorted(set(required) - blobs.keys())
        if missing:
            raise ValueError(f"Required catalog paths missing at the pinned commit: {missing}")

    files = {}
    remaining = CATALOG_LIMIT
    for path, blob in blobs.items():
        data = _fetch(f"https://raw.githubusercontent.com/{repo}/{pin}/{quote(path)}", remaining)
        if len(data) > remaining:
            raise ValueError("Catalog files exceed the shared byte budget")
        if _git_blob(data) != blob:
            raise ValueError(f"Catalog bytes differ from the Git blob at the resolved commit: {path}")
        files[path] = (data, blob)
        remaining -= len(data)
    return files


def resolve_catalog(source, pin, previous_pin):
    path = source["catalog_path"]
    return resolve_catalog_files(source, pin, previous_pin, [path])[path]


def _tables(db):
    db.execute("CREATE TABLE IF NOT EXISTS admit_cursor "
               "(source TEXT PRIMARY KEY, pin TEXT NOT NULL, batch TEXT NOT NULL REFERENCES obs_batches(batch_id))")
    db.execute("CREATE TABLE IF NOT EXISTS admit_work "
               "(work_version TEXT PRIMARY KEY, sha256 TEXT NOT NULL, content BLOB NOT NULL)")
    db.execute("CREATE TABLE IF NOT EXISTS admit_observation "
               "(id TEXT PRIMARY KEY, work_version TEXT NOT NULL REFERENCES admit_work(work_version), "
               "batch TEXT NOT NULL REFERENCES obs_batches(batch_id), receipt TEXT NOT NULL)")


def _cursor(db, source_id):
    return db.execute("SELECT pin,batch FROM admit_cursor WHERE source=?", (source_id,)).fetchone()


def _admitted_pin(db, source_id, pin):
    # A staging-only caller can supply arbitrary pins. Trust a batch only if
    # an authenticated admission previously committed an observation from it.
    batches = db.execute("SELECT id,receipt FROM admit_observation GROUP BY batch")
    for admission_id, payload in batches:
        receipt = json.loads(payload)
        if receipt["source_id"] == source_id and receipt["source_commit"] == pin:
            return admission_id
    return None


def _read_connection(path):
    if not Path(path).is_file():
        raise ValueError("Admission database missing")
    return sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True)


def _snapshot(db, source, pin):
    row = db.execute("SELECT s.sha256,s.content FROM obs_pins p JOIN obs_snapshots s USING(sha256) "
                     "WHERE p.source_id=? AND p.commit_sha=?", (source, pin)).fetchone()
    if row is None or _hash(row[1]) != row[0]:
        raise ValueError("Missing or corrupt staged snapshot")
    return row[1]


def _select(data, source_id, pin, record_id, version):
    if type(version) is not int or not 1 <= version <= 999999:
        raise ValueError("A positive primary version is required")
    view = observe(data, source_id, pin)
    record = view["records"].get(record_id)
    if record is None:
        raise ValueError("Unknown source record")
    ids = [v for v in record["identity_candidates"] if v.startswith("arxiv:")]
    if len(ids) != 1 or record["identity_issues"] or ids[0] in view["identity_collisions"]:
        raise ValueError("Ambiguous or missing primary identity requires manual resolution")
    versions = {v for _, v in record["arxiv_versions"]}
    if versions and versions != {version}:
        raise ValueError("Selected primary version conflicts with the upstream assertion")
    return record, ids[0] + f"v{version}"


def _check_primary(work, content):
    # The HTML article explicitly identifies the archive version in its watermark.
    label = re.escape(work.replace("arxiv:", "arXiv:").encode())
    if not re.search(rb'<div\s+id="watermark-tr"\s*>\s*' + label + rb'\s', content):
        raise ValueError("Primary article does not identify the requested version")


def _identity(source_id, commit, record_id, work):
    return {"source_id": source_id, "source_commit": commit, "source_record_id": record_id, "work_version": work}


def _receipt(source, pin, blob, snapshot, record, version, work, article, batch):
    identity = _identity(source["id"], pin, record["upstream_record"]["id"], work)
    return {"schema": "SDBES.ManualArxivAdmission.1", **identity, "admission_id": _row_hash(identity),
            "repository": source["repository"], "catalog_path": source["catalog_path"],
            "source_blob": blob, "source_snapshot_sha256": _hash(snapshot), "source_row_sha256": record["row_sha256"],
            "upstream_url": record["upstream_record"].get("url"), "upstream_status": record["upstream_record"].get("status"),
            "upstream_asserted_versions": [v for _, v in record["arxiv_versions"]],
            "primary_version": version, "primary_url": "https://arxiv.org/html/" + work.removeprefix("arxiv:"),
            "primary_sha256": _hash(article), "primary_bytes": len(article), "stage_batch_id": batch,
            "assessment_status": "NOT_ASSESSED", "scientific_promotion": False,
            "coverage": "COMPLETE_CATALOG_STAGED_SELECTED_WORK_ADMITTED"}


def admit_arxiv(db: Path, source_id: str, commit: str, record_id: str, version: int) -> dict:
    """Store the complete inventory delta and one selected work. Retrying preserves work/version identity."""
    source = _source(source_id)
    with closing(sqlite3.connect(db)) as store, store:
        _tables(store)
        old = _cursor(store, source_id)
        previous = _snapshot(store, source_id, old[0]) if old else None
        prior_admission = _admitted_pin(store, source_id, commit)
    if prior_admission:
        # Deferred rows can be reviewed from this verified inventory even if
        # they have disappeared upstream. The live inventory cursor stays put.
        anchor, _ = restore_admission(db, prior_admission)
        batch, blob = anchor["stage_batch_id"], anchor["source_blob"]
        with closing(_read_connection(db)) as store:
            data = _snapshot(store, source_id, commit)
        if _git_blob(data) != blob:
            raise ValueError("Archived snapshot differs from its authenticated blob")
    else:
        data, blob = resolve_catalog(source, commit, old[0] if old else None)
    record, work = _select(data, source_id, commit, record_id, version)
    if not prior_admission:
        batch = stage_local(db, data, source_id, commit, previous_data=previous,
                            previous_commit=old[0] if old else None)["batch_id"]
    # A crash before admission can leave an exact, retryable stage. The cursor stays at old.
    preview = restore_local(db, batch)
    if preview["pinned_commit"] != commit or preview["source_id"] != source_id:
        raise ValueError("Staged delta belongs to a different source pin")
    with closing(_read_connection(db)) as store:
        cached = store.execute("SELECT sha256,content FROM admit_work WHERE work_version=?", (work,)).fetchone()
    if cached is None:
        article = _fetch("https://arxiv.org/html/" + work.removeprefix("arxiv:"), PRIMARY_LIMIT)
    else:
        if _hash(cached[1]) != cached[0]:
            raise ValueError("Corrupt cached primary artifact")
        article = cached[1]
    _check_primary(work, article)
    receipt = _receipt(source, commit, blob, data, record, version, work, article, batch)
    with closing(sqlite3.connect(db, timeout=5)) as store, store:
        store.execute("PRAGMA foreign_keys=ON")
        store.execute("BEGIN IMMEDIATE")
        current = _cursor(store, source_id)
        if not prior_admission and current != old and current != (commit, batch):
            raise ValueError("Concurrent cursor change; retry from the durable cursor")
        saved = store.execute("SELECT sha256,content FROM admit_work WHERE work_version=?", (work,)).fetchone()
        if saved is None:
            size = store.execute("SELECT coalesce(sum(length(content)),0) FROM admit_work").fetchone()[0]
            if size + len(article) > PRIMARY_STORE_LIMIT:
                raise ValueError("Primary artifact store budget exhausted")
            store.execute("INSERT INTO admit_work VALUES (?,?,?)", (work, receipt["primary_sha256"], article))
        elif saved != (receipt["primary_sha256"], article):
            raise ValueError("Different bytes for a previously admitted work version")
        payload = json.dumps(receipt, sort_keys=True)
        saved = store.execute("SELECT receipt FROM admit_observation WHERE id=?", (receipt["admission_id"],)).fetchone()
        if saved is not None and saved[0] != payload:
            raise ValueError("Inconsistent observation receipt")
        store.execute("INSERT OR IGNORE INTO admit_observation VALUES (?,?,?,?)",
                      (receipt["admission_id"], work, batch, payload))
        if not prior_admission:
            store.execute("INSERT INTO admit_cursor VALUES (?,?,?) ON CONFLICT(source) DO UPDATE "
                          "SET pin=excluded.pin,batch=excluded.batch", (source_id, commit, batch))
    return receipt


def restore_admission(db: Path, admission_id: str) -> tuple[dict, bytes]:
    """Offline recheck of the staged delta, exact source row, and versioned primary artifact."""
    with closing(_read_connection(db)) as store:
        store.execute("BEGIN")
        row = store.execute("SELECT o.receipt,o.work_version,o.batch,w.sha256,w.content FROM admit_observation o "
                            "JOIN admit_work w USING(work_version) WHERE o.id=?", (admission_id,)).fetchone()
        if row is None:
            raise ValueError("Unknown admission")
        saved = json.loads(row[0])
        source = _source(saved["source_id"])
        pin = saved["source_commit"]
        data = _snapshot(store, source["id"], pin)
    preview = restore_local(db, row[2])
    record, work = _select(data, source["id"], pin, saved["source_record_id"], saved["primary_version"])
    article = row[4]
    _check_primary(work, article)
    expected = _receipt(source, pin, _git_blob(data), data, record, saved["primary_version"], work, article, row[2])
    if (saved != expected or admission_id != expected["admission_id"] or row[1] != work or row[3] != _hash(article)
            or preview["pinned_commit"] != pin or preview["source_id"] != source["id"]
            or preview["catalog_sha256"] != expected["source_snapshot_sha256"]):
        raise ValueError("Admission integrity failure")
    return saved, article


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    commands = parser.add_subparsers(dest="action", required=True)
    admit = commands.add_parser("admit")
    for field in ("source", "commit", "record"):
        admit.add_argument("--" + field, required=True)
    admit.add_argument("--version", type=int, required=True)
    commands.add_parser("restore").add_argument("admission_id")
    args = parser.parse_args()
    if args.action == "admit":
        receipt = admit_arxiv(args.db, args.source, args.commit, args.record, args.version)
    else:
        receipt, _ = restore_admission(args.db, args.admission_id)
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
