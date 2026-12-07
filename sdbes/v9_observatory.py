"""Manual read-only Observatory snapshot comparison, not a scientific assessor.

Inputs are already-resolved immutable catalog bytes. The caller must establish
the Git commit/blob binding and retain the source and receipt. This module
does not fetch network data, write cursors, merge papers or promote claims.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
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


def observe(data: bytes, source_id: str, pinned_commit: str,
            limits: ReconcileLimits | None = None) -> dict[str, Any]:
    """Inventory a complete supplied snapshot or raise without a checkpoint."""
    if not isinstance(source_id, str) or not _SOURCE.fullmatch(source_id):
        raise ValueError("Invalid registered source ID")
    if not isinstance(pinned_commit, str) or not _SHA.fullmatch(pinned_commit):
        raise ValueError("A pinned 40-character commit is required")
    parsed = inspect_catalog_bytes(data, limits)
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
    a = p.parse_args()
    if bool(a.previous_catalog) != bool(a.previous_commit):
        p.error("Previous catalog and previous commit must be supplied together")
    limits = ReconcileLimits()
    current = observe(_read(a.catalog, limits.max_catalog_bytes), a.source_id, a.commit, limits)
    previous = (observe(_read(a.previous_catalog, limits.max_catalog_bytes), a.source_id,
                        a.previous_commit, limits) if a.previous_catalog else None)
    print(json.dumps(delta(current, previous), indent=2, ensure_ascii=True, allow_nan=False))


if __name__ == "__main__":
    main()
