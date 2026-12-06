#!/usr/bin/env python3
"""Reconcile a filename CSV with a pinned catalog, preserving uncertainty and rows."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sdbes.corpus_reconcile import ReconcileLimits, reconcile_paper_index  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index", type=Path, help="UTF-8 CSV with Name, Length and RelativePath columns")
    parser.add_argument("catalog", type=Path, help="Pinned JSON object containing a papers list")
    parser.add_argument("--output", type=Path, required=True, help="New JSON output path; never overwritten")
    parser.add_argument("--csv-output", type=Path, help="Optional new tabular summary path")
    parser.add_argument("--catalog-repository")
    parser.add_argument("--catalog-commit")
    parser.add_argument("--catalog-path", help="Catalog path inside its source repository")
    parser.add_argument("--catalog-blob")
    parser.add_argument("--index-label")
    parser.add_argument("--max-rows", type=int, default=10_000)
    parser.add_argument("--max-catalog-records", type=int, default=10_000)
    parser.add_argument("--max-associations", type=int, default=100_000, help="Maximum identifier/title-to-record evidence edges; excess fails explicitly")
    parser.add_argument("--max-csv-mib", type=int, default=8)
    parser.add_argument("--max-catalog-mib", type=int, default=32)
    args = parser.parse_args(argv)
    outputs = [args.output] + ([args.csv_output] if args.csv_output else [])
    if len({path.resolve() for path in outputs}) != len(outputs):
        parser.error("JSON and CSV outputs must have different paths")
    for path in outputs:
        if path.exists() or path.is_symlink():
            parser.error(f"Output already exists; select a new filename: {path.name}")
        if not path.parent.is_dir():
            parser.error(f"Output parent directory must already exist: {path.parent}")
    if args.output.suffix.lower() != ".json":
        parser.error("--output must have a .json extension")
    if args.csv_output and args.csv_output.suffix.lower() != ".csv":
        parser.error("--csv-output must have a .csv extension")
    try:
        report = reconcile_paper_index(args.index, args.catalog,
            limits=ReconcileLimits(max_rows=args.max_rows, max_catalog_records=args.max_catalog_records,
                                   max_associations=args.max_associations,
                                   max_csv_bytes=args.max_csv_mib * 1024 * 1024,
                                   max_catalog_bytes=args.max_catalog_mib * 1024 * 1024),
            catalog_repository=args.catalog_repository, catalog_commit=args.catalog_commit,
            catalog_repo_path=args.catalog_path, catalog_blob=args.catalog_blob, index_label=args.index_label)
        with args.output.open("x", encoding="utf-8", newline="\n") as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
        if args.csv_output:
            with args.csv_output.open("x", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=["row_number", "Name", "Length", "RelativePath", "identity_status",
                    "catalog_ids", "title_candidate_ids", "version_status", "artifact_role_hint", "byte_identity", "reasons"])
                writer.writeheader()
                for row in report["records"]:
                    writer.writerow({"row_number": row["row_number"], **{key: row["original"][key] for key in ("Name", "Length", "RelativePath")},
                        "identity_status": row["identity_status"], "catalog_ids": json.dumps([match["id"] for match in row["catalog_matches"]], ensure_ascii=False),
                        "title_candidate_ids": json.dumps([match["id"] for match in row["title_candidates"]], ensure_ascii=False),
                        "version_status": row["version_status"], "artifact_role_hint": row["identifier_hints"]["artifact_role_hint"],
                        "byte_identity": row["byte_identity"], "reasons": " ".join(row["reasons"])})
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Reconciliation failed: {exc}\n")
    print(json.dumps({"status": report["status"], "counts": report["counts"], "output": str(args.output)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
