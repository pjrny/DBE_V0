#!/usr/bin/env python3
"""Inventory a local folder or ZIP into a new JSON manifest; no source changes."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sdbes.corpus_intake import IntakeLimits, inventory_papers  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Research-paper folder or ZIP (read only)")
    parser.add_argument("--output", type=Path, required=True, help="New JSON path; existing files are never overwritten")
    parser.add_argument("--max-files", type=int, default=10_000)
    parser.add_argument("--max-entries", type=int, default=25_000)
    parser.add_argument("--max-file-mib", type=int, default=128)
    parser.add_argument("--max-total-mib", type=int, default=4096)
    parser.add_argument("--max-archive-metadata-mib", type=int, default=16,
                        help="ZIP directory and end-record metadata limit before ZipFile allocation")
    parser.add_argument("--max-seconds", type=float, default=120)
    args = parser.parse_args(argv)
    if args.output.suffix.lower() != ".json":
        parser.error("--output must have a .json extension")
    if args.output.exists():
        parser.error("Output already exists; select a new filename")
    if not args.output.parent.is_dir():
        parser.error("Output parent directory must already exist")
    try:
        limits = IntakeLimits(max_entries=args.max_entries, max_files=args.max_files,
                              max_file_bytes=args.max_file_mib * 1024 * 1024,
                              max_total_bytes=args.max_total_mib * 1024 * 1024,
                              max_archive_metadata_bytes=args.max_archive_metadata_mib * 1024 * 1024,
                              max_seconds=args.max_seconds)
        manifest = inventory_papers(args.source, limits)
        # Exclusive creation prevents replacing a concurrently created file.
        with args.output.open("x", encoding="utf-8", newline="\n") as output:
            json.dump(manifest, output, ensure_ascii=False, indent=2, allow_nan=False)
            output.write("\n")
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Intake failed: {exc}\n")
    print(json.dumps({"status": manifest["status"], "counts": manifest["counts"],
                      "stop_reasons": manifest["stop_reasons"], "output": str(args.output)}, indent=2))
    return 1 if manifest["status"] == "PARTIAL_INVENTORY" else 0


if __name__ == "__main__":
    raise SystemExit(main())
