"""Manual read-only Observatory snapshot comparison, not a scientific assessor.

Inputs are already-resolved immutable catalog bytes. The caller must establish
the Git commit/blob binding and retain the source and receipt. This module
does not fetch network data, write cursors, merge papers or promote claims.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sqlite3
from contextlib import closing
from typing import Any

from .corpus_reconcile import ReconcileLimits, inspect_catalog_bytes

SCHEMA = "SDBES.ObservatorySnapshot.1"
DELTA_SCHEMA = "SDBES.ObservatoryDelta.1"
_SHA = re.compile(r"[0-9a-f]{40}")
_HASH = re.compile(r"[0-9a-f]{64}")
_SOURCE = re.compile(r"[a-z0-9][a-z0-9._-]{0,79}")


def _hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _row_hash(row: dict[str, Any]) -> str:
    return _hash(json.dumps(row, sort_keys=True, ensure_ascii=True,
                            allow_nan=False, separators=(",", ":")).encode("utf-8"))


def _inspect(data: bytes, source_id: str, limits: ReconcileLimits | None):
    if source_id == "polisim":
        records = inspect_catalog_bytes(data, limits, records_array=True)
        for item in records:
            row = item["paper"]
            if (row.get("evidenceClass") != "discovery"
                    or not isinstance(row.get("title"), str) or not row["title"].strip()
                    or not isinstance(row.get("status"), str) or not row["status"].strip()):
                raise ValueError("PoliSim discovery record requires a title, status and discovery evidence class")
            if row.get("qualityTier") not in (None, "A", "B", "C", "D", "U"):
                raise ValueError("Invalid PoliSim quality tier")
        return records
    if source_id != "authentic-human":
        return inspect_catalog_bytes(data, limits)
    limits = limits or ReconcileLimits()
    if len(data) > limits.max_catalog_bytes:
        raise ValueError("Observatory TSV exceeds byte limit")
    stream = io.StringIO(data.decode("utf-8-sig"), newline="")
    reader = csv.DictReader(stream, delimiter="\t", strict=True)
    columns = reader.fieldnames or []
    if len(set(columns)) != len(columns) or not {"id", "title", "url", "status"} <= set(columns):
        raise ValueError("Invalid Authentic Human TSV columns")
    rows = []
    for row in reader:
        if None in row or any(v is None or len(v) > limits.max_field_chars for v in row.values()):
            raise ValueError("Incomplete or oversize Authentic Human record")
        if len(rows) >= limits.max_catalog_records:
            raise ValueError("Authentic Human record cap exceeded")
        rows.append(row)
    # Delegate identifier and version handling to the existing corpus parser.
    normalized = json.dumps({"papers": rows}, ensure_ascii=False).encode("utf-8")
    return inspect_catalog_bytes(normalized, limits)


def observe(data: bytes, source_id: str, pinned_commit: str,
            limits: ReconcileLimits | None = None) -> dict[str, Any]:
    """Inventory a complete supplied snapshot or raise without a checkpoint."""
    if not isinstance(source_id, str) or not _SOURCE.fullmatch(source_id):
        raise ValueError("Invalid registered source ID")
    if not isinstance(pinned_commit, str) or not _SHA.fullmatch(pinned_commit):
        raise ValueError("A pinned 40-character commit is required")
    parsed = _inspect(data, source_id, limits)
    counts = Counter(item["paper"]["id"] for item in parsed)
    if any(n != 1 for n in counts.values()):
        raise ValueError("Duplicate source-local record IDs: inspect snapshot before staging")
    records = {}
    groups = defaultdict(list)
    for item in parsed:
        row = item["paper"]
        key = row["id"]
        ids = sorted({f"arxiv:{x['id']}" for x in item["arxiv"]}
                     | {f"doi:{x['doi']}" for x in item["dois"]})
        for identifier in ids:
            groups[identifier].append(key)
        legacy = row.get("claimIds")
        # Preserve the upstream row; neither its scores nor its bindings are assessments.
        records[key] = {
            "row_sha256": _row_hash(row),
            "identity_candidates": ids,
            "identity_issues": list(item["issues"]),
            "arxiv_versions": sorted({(x["id"], x["version"]) for x in item["versions"]}),
            "has_legacy_binding": isinstance(legacy, list) and bool(legacy),
            "upstream_record": row,
        }
        if source_id == "polisim":
            # PoliSim displays U for rows without a tier; retain the original row separately.
            records[key]["upstream_quality_tier"] = row.get("qualityTier") or "U"
    return {
        "schema": SCHEMA,
        "source_id": source_id,
        "pinned_commit": pinned_commit,
        "catalog_sha256": _hash(data),
        "catalog_bytes": len(data),
        "commit_binding": "CALLER_SUPPLIED_NOT_VERIFIED_HERE",
        "records": records,
        "identity_collisions": {k: sorted(v) for k, v in sorted(groups.items()) if len(v) > 1},
    }


def delta(current: dict[str, Any], previous: dict[str, Any] | None = None) -> dict[str, Any]:
    """Return every changed observation; absence is not deletion or refutation.

    Only use receipts produced by observe. The caller is responsible for
    durable staging and acknowledgement; comparison itself never advances a cursor.
    """
    def validate(snapshot: dict[str, Any]) -> None:
        if (snapshot.get("schema") != SCHEMA
                or not _SHA.fullmatch(snapshot.get("pinned_commit", ""))
                or not _HASH.fullmatch(snapshot.get("catalog_sha256", ""))
                or not isinstance(snapshot.get("records"), dict)):
            raise ValueError("Invalid snapshot receipt")
        for key, value in snapshot["records"].items():
            if (not isinstance(value, dict) or not isinstance(value.get("upstream_record"), dict)
                    or value["upstream_record"].get("id") != key
                    or value.get("row_sha256") != _row_hash(value["upstream_record"])):
                raise ValueError("Invalid snapshot row receipt")

    validate(current)
    if previous is not None:
        validate(previous)
        if previous["source_id"] != current["source_id"]:
            raise ValueError("Compare snapshots of the same registered source only")
        if (previous["pinned_commit"] == current["pinned_commit"]
                and previous["catalog_sha256"] != current["catalog_sha256"]):
            raise ValueError("Different bytes for the same pinned commit")
    old = previous["records"] if previous is not None else {}
    new = current["records"]
    added = sorted(set(new) - set(old))
    missing = sorted(set(old) - set(new))
    changed = sorted(k for k in set(new) & set(old)
                     if new[k]["row_sha256"] != old[k]["row_sha256"])
    collisions = {k for group in current["identity_collisions"].values() for k in group}
    candidates = []
    for key in added + changed:
        item = new[key]
        issues = list(item["identity_issues"])
        if key in collisions:
            issues.append("SHARED_IDENTIFIER_WITH_OTHER_SOURCE_ROW")
        candidates.append({
            "source_id": current["source_id"],
            "pinned_commit": current["pinned_commit"],
            "catalog_sha256": current["catalog_sha256"],
            "source_record_id": key,
            "row_sha256": item["row_sha256"],
            "previous_row_sha256": old[key]["row_sha256"] if key in old else None,
            "change": "CHANGED_ROW" if key in old else "NEW_SOURCE_ROW",
            "identity_candidates": item["identity_candidates"],
            "identity_issues": issues,
            "catalog_target": "UNCLASSIFIED",
            "assessment_status": "NOT_ASSESSED",
            "scientific_promotion": False,
            "upstream_record": item["upstream_record"],
        })
        if current["source_id"] == "polisim":
            candidates[-1]["upstream_quality_tier"] = item["upstream_record"].get("qualityTier") or "U"
    return {
        "schema": DELTA_SCHEMA,
        "source_id": current["source_id"],
        "pinned_commit": current["pinned_commit"],
        "catalog_sha256": current["catalog_sha256"],
        "previous_commit": previous["pinned_commit"] if previous else None,
        "previous_catalog_sha256": previous["catalog_sha256"] if previous else None,
        "counts": {"current": len(new), "added": len(added), "changed": len(changed),
                   "unchanged": len(new) - len(added) - len(changed),
                   "missing": len(missing),
                   "without_legacy_binding": sum(not x["has_legacy_binding"] for x in new.values())},
        "missing_source_ids": missing,
        "identity_collisions": current["identity_collisions"],
        "candidates": candidates,
        "cursor_status": "PREVIEW_NOT_ACKNOWLEDGED",
        "scientific_promotions": 0,
    }



STAGE_SCHEMA = "SDBES.ObservatoryLocalStage.1"


def _receipt(preview: dict[str, Any]) -> dict[str, Any]:
    key = {k: preview[k] for k in ("source_id", "pinned_commit", "previous_commit")}
    return {"schema": STAGE_SCHEMA, "batch_id": _row_hash(key), **key,
            "catalog_sha256": preview["catalog_sha256"],
            "previous_catalog_sha256": preview["previous_catalog_sha256"],
            "delta_sha256": _row_hash(preview), "counts": preview["counts"],
            "commit_binding": "CALLER_SUPPLIED_NOT_VERIFIED_HERE",
            "cursor_status": "STAGED_NOT_ACKNOWLEDGED", "scientific_promotions": 0}


def stage_local(path: Path, data: bytes, source_id: str, pinned_commit: str,
                *, previous_data: bytes | None = None, previous_commit: str | None = None,
                limits: ReconcileLimits | None = None, max_batches: int = 100,
                max_source_bytes: int = 64 * 1024 * 1024) -> dict[str, Any]:
    """Stage caller-supplied snapshots atomically in a dedicated local SQLite DB.

    The caps cover batch count and unique logical source bytes, not physical
    database overhead. No network resolution, admission or cursor advance.
    """
    for cap in (max_batches, max_source_bytes):
        if isinstance(cap, bool) or not isinstance(cap, int) or cap <= 0:
            raise ValueError("Staging caps must be positive integers")
    if (previous_data is None) != (previous_commit is None):
        raise ValueError("Previous data and commit must be supplied together")
    current = observe(data, source_id, pinned_commit, limits)
    previous = (observe(previous_data, source_id, previous_commit, limits)
                if previous_data is not None else None)
    receipt = _receipt(delta(current, previous))
    inputs = [(pinned_commit, current["catalog_sha256"], data)]
    if previous is not None:
        inputs.append((previous_commit, previous["catalog_sha256"], previous_data))
    with closing(sqlite3.connect(path, timeout=5)) as db, db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS obs_snapshots "
                   "(sha256 TEXT PRIMARY KEY, content BLOB NOT NULL)")
        db.execute("CREATE TABLE IF NOT EXISTS obs_pins "
                   "(source_id TEXT NOT NULL, commit_sha TEXT NOT NULL, sha256 TEXT NOT NULL "
                   "REFERENCES obs_snapshots(sha256), PRIMARY KEY(source_id, commit_sha))")
        db.execute("CREATE TABLE IF NOT EXISTS obs_batches "
                   "(batch_id TEXT PRIMARY KEY, receipt TEXT NOT NULL)")
        missing = {}
        all_pins_exist = True
        for pin, sha, raw in inputs:
            found = db.execute("SELECT sha256 FROM obs_pins WHERE source_id=? AND commit_sha=?",
                               (source_id, pin)).fetchone()
            if found is None:
                all_pins_exist = False
            elif found != (sha,):
                raise ValueError("Different bytes for an already staged source commit")
            size = db.execute("SELECT length(content) FROM obs_snapshots WHERE sha256=?",
                              (sha,)).fetchone()
            if size is None:
                missing[sha] = raw
            elif size[0] != len(raw) or db.execute(
                    "SELECT content FROM obs_snapshots WHERE sha256=?", (sha,)).fetchone()[0] != raw:
                raise ValueError("Staged snapshot integrity failure")
        saved = db.execute("SELECT receipt FROM obs_batches WHERE batch_id=?",
                           (receipt["batch_id"],)).fetchone()
        if saved is not None:
            if missing or not all_pins_exist or json.loads(saved[0]) != receipt:
                raise ValueError("Staged batch integrity failure")
            return receipt
        count = db.execute("SELECT count(*) FROM obs_batches").fetchone()[0]
        size = db.execute("SELECT coalesce(sum(length(content)),0) FROM obs_snapshots").fetchone()[0]
        if count >= max_batches or size + sum(map(len, missing.values())) > max_source_bytes:
            raise ValueError("STAGING_CAP_EXHAUSTED; no batch acknowledged")
        for sha, raw in missing.items():
            db.execute("INSERT INTO obs_snapshots VALUES (?,?)", (sha, raw))
        for pin, sha, _ in inputs:
            db.execute("INSERT OR IGNORE INTO obs_pins VALUES (?,?,?)", (source_id, pin, sha))
        db.execute("INSERT INTO obs_batches VALUES (?,?)",
                   (receipt["batch_id"], json.dumps(receipt, sort_keys=True)))
    return receipt


def restore_local(path: Path, batch_id: str,
                  limits: ReconcileLimits | None = None) -> dict[str, Any]:
    """Recompute the staged preview from preserved, checked source bytes."""
    if not isinstance(batch_id, str) or not _HASH.fullmatch(batch_id):
        raise ValueError("Invalid staged batch ID")
    path = Path(path).resolve()
    if not path.is_file():
        raise ValueError("Staging database missing")
    limits = limits or ReconcileLimits()
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=5)) as db:
        db.execute("BEGIN")
        row = db.execute("SELECT receipt FROM obs_batches WHERE batch_id=?", (batch_id,)).fetchone()
        if row is None:
            raise ValueError("Unknown staged batch")
        receipt = json.loads(row[0])
        if receipt.get("schema") != STAGE_SCHEMA or receipt.get("batch_id") != batch_id:
            raise ValueError("Invalid staged batch receipt")

        def read_pin(commit: str, expected: str) -> dict[str, Any]:
            pin = db.execute("SELECT p.sha256, length(s.content) FROM obs_pins p "
                             "JOIN obs_snapshots s ON p.sha256=s.sha256 "
                             "WHERE p.source_id=? AND p.commit_sha=?",
                             (receipt["source_id"], commit)).fetchone()
            if pin is None or pin[0] != expected or pin[1] > limits.max_catalog_bytes:
                raise ValueError("Missing, inconsistent or oversize staged pin")
            raw = db.execute("SELECT content FROM obs_snapshots WHERE sha256=?", (expected,)).fetchone()[0]
            if not isinstance(raw, bytes) or _hash(raw) != expected:
                raise ValueError("Staged snapshot integrity failure")
            return observe(raw, receipt["source_id"], commit, limits)

        current = read_pin(receipt["pinned_commit"], receipt["catalog_sha256"])
        previous = (read_pin(receipt["previous_commit"], receipt["previous_catalog_sha256"])
                    if receipt["previous_commit"] is not None else None)
        preview = delta(current, previous)
        if _receipt(preview) != receipt:
            raise ValueError("Staged delta integrity failure")
        return preview


def _read(path: Path, limit: int) -> bytes:
    if not path.is_file():
        raise ValueError("Snapshot must be a regular file")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Snapshot exceeds byte limit")
    return data


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("catalog", type=Path)
    p.add_argument("--source-id", required=True)
    p.add_argument("--commit", required=True)
    p.add_argument("--previous-catalog", type=Path)
    p.add_argument("--previous-commit")
    p.add_argument("--stage-db", type=Path, help="Local staging only; no admission or cursor advance")
    a = p.parse_args()
    if bool(a.previous_catalog) != bool(a.previous_commit):
        p.error("Previous catalog and previous commit must be supplied together")
    limits = ReconcileLimits()
    if a.stage_db:
        receipt = stage_local(a.stage_db, _read(a.catalog, limits.max_catalog_bytes),
                              a.source_id, a.commit, limits=limits,
                              previous_data=(_read(a.previous_catalog, limits.max_catalog_bytes)
                                             if a.previous_catalog else None),
                              previous_commit=a.previous_commit)
        print(json.dumps(receipt, indent=2, ensure_ascii=True, allow_nan=False))
        return
    current = observe(_read(a.catalog, limits.max_catalog_bytes), a.source_id, a.commit, limits)
    previous = (observe(_read(a.previous_catalog, limits.max_catalog_bytes), a.source_id,
                        a.previous_commit, limits) if a.previous_catalog else None)
    print(json.dumps(delta(current, previous), indent=2, ensure_ascii=True, allow_nan=False))


if __name__ == "__main__":
    main()
