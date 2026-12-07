"""Verify the development replay's source pins and coverage, without grading its science."""

import argparse
import csv
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "docs" / "SDBES" / "data"
REPORT = DATA / "V9_FOUNDATION_REPLAY_2026-12-07.json"
GIT_URL = "https://github.com/pjrny/DBE_V0/blob/"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_coverage(records, expected, label):
    if len(records) != len(set(records)) or set(records) != set(expected):
        raise ValueError(f"{label} must match the frozen inventory without duplicates")


def check_inventory():
    report = read_json(REPORT)
    plan = read_json(DATA / report["plan"])
    leads = read_json(DATA / "V9_FOUNDATION_LEADS.json")
    sources = report["sources"]
    case_ids = [r["id"] for r in report["cases"]]
    method_ids = [r["id"] for r in report["methods"]]
    check_coverage(case_ids, [r["id"] for r in plan["cases"]], "cases")
    check_coverage(method_ids, [r["id"] for r in leads["method_records"]], "methods")
    second_reader = read_json(DATA / report["review"]["second_reader"])
    if second_reader["first_review"] != REPORT.name:
        raise ValueError("second reading refers to another replay")
    check_coverage([r["id"] for r in second_reader["cases"]], case_ids, "second reader case coverage")
    check_coverage([r["id"] for r in second_reader["methods"]], method_ids, "second reader method coverage")
    check_coverage([r["control"] for r in report["controls"]], plan["adverse_controls"], "controls")
    if report["exposure"] != "DEVELOPMENT" or report["review"]["scientific_promotions"] != 0:
        raise ValueError("development exposure or promotion boundary changed")
    used = set()
    for record in report["cases"] + report["methods"]:
        if not all(record.get(field) for field in ("sources", "locator", "claim", "limits")):
            raise ValueError(f"incomplete assessment: {record['id']}")
        used.update(record["sources"])
    if used != set(sources):
        raise ValueError("missing or unreferenced source pin")
    for source in sources.values():
        if not re.fullmatch(r"[0-9a-f]{64}", source["sha256"]) or source["bytes"] <= 0:
            raise ValueError("malformed byte pin")
    for control in report["controls"]:
        if not control["cases"] or set(control["cases"]) - set(case_ids + method_ids):
            raise ValueError(f"unknown adverse-case reference: {control['control']}")
    duplicate_control = next(c for c in report["controls"] if c["control"] == "duplicate underlying work")
    with (DATA / duplicate_control["locator"]).open(encoding="utf-8-sig", newline="") as fp:
        paths = {r["FileName"] for r in csv.DictReader(fp) if r["SHA256"] == sources["I01"]["sha256"]}
    if len(paths) != 2:
        raise ValueError("Seo duplicate-source control no longer matches the local audit")
    with tempfile.TemporaryDirectory() as empty:
        try:
            source_bytes("I03", sources["I03"], Path(empty), False)
        except FileNotFoundError:
            pass
        else:
            raise ValueError("inaccessible-full-text control admitted a missing source")
    return report


def verify_bytes(source, data):
    if len(data) != source["bytes"] or hashlib.sha256(data).hexdigest() != source["sha256"]:
        raise ValueError("received bytes differ from the pinned artifact")


def source_bytes(key, source, cache, fetch, owner_pdf=None):
    if source.get("owner_supplied"):
        if owner_pdf is None:
            raise FileNotFoundError("private manuscript requires --owner-pdf")
        return owner_pdf.read_bytes()
    url = source["url"]
    if url.startswith(GIT_URL):
        commit, path = url.removeprefix(GIT_URL).split("/", 1)
        if not re.fullmatch(r"[0-9a-f]{40}", commit):
            raise ValueError("git source must be commit-pinned")
        result = subprocess.run(
            ["git", "show", f"{commit}:{path}"], cwd=ROOT, capture_output=True, check=False
        )
        if result.returncode == 0:
            return result.stdout
        if not fetch:
            raise ValueError(f"missing git object {commit}; fetch this ref or use --fetch")
        url = f"https://raw.githubusercontent.com/pjrny/DBE_V0/{commit}/{path}"
    else:
        cached = cache / f"{key}.pdf" if cache else None
        if cached is not None and cached.is_file():
            return cached.read_bytes()
        if not fetch:
            raise FileNotFoundError(f"missing pinned document {key}.pdf; supply --cache or --fetch")
    request = Request(url, headers={"User-Agent": "SDBES-foundation-replay/1"})
    with urlopen(request, timeout=45) as response:
        return response.read(source["bytes"] + 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="read external artifacts named by source ID with a .pdf suffix")
    parser.add_argument("--fetch", action="store_true", help="retrieve any absent source over HTTPS")
    parser.add_argument("--owner-pdf", type=Path, help="read the private DBE-2.0 manuscript from this path")
    args = parser.parse_args()
    report = check_inventory()
    verified = 0
    failures = {}
    if args.cache is not None or args.fetch or args.owner_pdf is not None:
        for key, source in report["sources"].items():
            try:
                verify_bytes(source, source_bytes(key, source, args.cache, args.fetch, args.owner_pdf))
                verified += 1
            except (ValueError, OSError) as error:
                failures[key] = str(error)
    print(json.dumps({
        "exposure": report["exposure"], "cases": len(report["cases"]), "methods": len(report["methods"]),
        "controls": len(report["controls"]), "source_pins": len(report["sources"]),
        "byte_checks": verified, "failed_sources": failures,
    }, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
