"""Receive one pinned, complete upstream catalog into existing local staging.

No admission, cursor acknowledgement, scientific assessment, or scheduled execution.
PoliSim retains its companion-aware manual reader; do not bypass its quality gates.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .v9_admission import _source, _git_blob, resolve_catalog
from .v9_observatory import _hash, stage_local, restore_local

SCHEMA = "SDBES.ObservatoryIncoming.1"
ADAPTERS = {"dbe-physics": "dbe_catalog_papers",
            "authentic-human": "authentic_human_tsv"}


def receive(db: Path, source_id: str, commit: str, previous_commit: str | None = None,
            *, max_batches: int = 100, max_source_bytes: int = 64 * 1024 * 1024) -> dict:
    """Resolve exact upstream revisions before staging; return a replayable receipt.

    The caller supplies the comparison pin, not an automatically advanced cursor.
    Coverage describes the registered catalog file only, never the upstream corpus.
    A failed resolution or invalid input is an error, not an empty/complete batch.
    """
    source = _source(source_id)
    if source_id not in ADAPTERS or source["adapter"] != ADAPTERS[source_id]:
        raise ValueError("Unsupported incoming adapter; use the companion-aware PoliSim reader for PoliSim")

    def checked(pin, ancestor):
        data, blob = resolve_catalog(source, pin, ancestor)
        if _git_blob(data) != blob:
            raise ValueError("Incoming catalog blob mismatch")
        return data, blob

    current, current_blob = checked(commit, previous_commit)
    previous, previous_blob = None, None
    if previous_commit == commit:
        previous, previous_blob = current, current_blob
    elif previous_commit is not None:
        previous, previous_blob = checked(previous_commit, None)

    staged = stage_local(db, current, source_id, commit,
                         previous_data=previous, previous_commit=previous_commit,
                         max_batches=max_batches, max_source_bytes=max_source_bytes)
    restored = restore_local(db, staged["batch_id"])
    # The stage receipt's own caller-supplied binding label remains unchanged.
    # Only this outer receipt describes the remote resolver's stronger check.
    def artifact(pin, raw, blob):
        return {"commit": pin, "blob": blob, "sha256": _hash(raw), "bytes": len(raw)}

    return {
        "schema": SCHEMA,
        "source_id": source_id,
        "repository": source["repository"],
        "branch": source["branch"],
        "catalog_path": source["catalog_path"],
        "binding": "REMOTE_RESOLVER_CHECKED_GIT_BLOB_AT_PIN",
        "coverage": "COMPLETE_REGISTERED_CATALOG_FILE_ONLY",
        "comparison": "INITIAL_SNAPSHOT" if previous is None else "PINNED_DELTA",
        "current": artifact(commit, current, current_blob),
        "previous": artifact(previous_commit, previous, previous_blob) if previous is not None else None,
        "stage": staged,
        "delta": restored,
        "cursor_status": staged["cursor_status"],
        "scientific_promotions": 0,
        "admissions": 0,
        "resource_measurements": None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--source-id", choices=sorted(ADAPTERS), required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--previous-commit")
    parser.add_argument("--max-batches", type=int, default=100)
    parser.add_argument("--max-source-bytes", type=int, default=64 * 1024 * 1024)
    args = parser.parse_args()
    result = receive(args.db, args.source_id, args.commit, args.previous_commit,
                     max_batches=args.max_batches, max_source_bytes=args.max_source_bytes)
    print(json.dumps(result, indent=2, ensure_ascii=True, allow_nan=False))


if __name__ == "__main__":
    main()
