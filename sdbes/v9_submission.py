"""Data-only contributor packet preflight. Never import or run submitted artifacts."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CATALOG = "docs/SDBES/research/catalog.json"
SCHEMA = "SDBES.DiscoveryContribution.1"
MAX_MANIFEST = 64 * 1024
MAX_FILE = 4 * 1024 * 1024
MAX_TOTAL = 16 * 1024 * 1024
MAX_FILES = 32
HEX40 = re.compile(r"[0-9a-f]{40}")
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}")
PATH = re.compile(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,199}")
TEXT_FIELDS = (
    "exact_statement", "candidate_amplifier_and_mathematical_mechanism",
    "target_bottleneck_or_unserved_capability", "transfer_test_and_baseline",
    "checker_recipe_and_environment", "contributor_credit", "rights",
)
FIELDS = set(TEXT_FIELDS) | {
    "schema", "task_id", "attempt_id", "run_id", "catalog_commit",
    "source_revisions", "original_problem_solution_status", "domain_and_assumptions",
    "method_and_artifact_paths", "verification_receipts", "cost_vector",
    "resource_limits", "negative_results_and_limitations",
    "formal_empirical_applied_scope", "exposure", "parent_run_ids",
    "status", "independent_review",
}


class PacketError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise PacketError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 16000


def number(value, positive=False):
    return (type(value) in (int, float) and math.isfinite(value)
            and (value > 0 if positive else value >= 0))


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def reject_constant(value):
    raise PacketError("non-finite JSON value: " + value)


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)


def safe_path(value):
    require(isinstance(value, str) and PATH.fullmatch(value), "invalid artifact path")
    require(all(p and not p.startswith(".") for p in value.split("/")),
            "hidden, empty, or traversal path component")
    require(value != "manifest.json", "manifest cannot list itself")
    return value


def read_bounded(path, limit):
    require(not path.is_symlink() and path.is_file(), "not a regular file: " + str(path.name))
    require(path.stat().st_size <= limit, "file byte limit: " + str(path.name))
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    require(len(raw) <= limit, "file byte limit: " + str(path.name))
    return raw


def task_ids(catalog):
    return {x["id"] for name in ("research_families", "external_physics_targets")
            for x in catalog.get(name, [])}


def load_catalog(pin):
    require(isinstance(pin, str) and HEX40.fullmatch(pin), "supply the trusted 40-character catalogue commit")
    result = subprocess.run(["git", "show", pin + ":" + CATALOG], cwd=ROOT,
                            capture_output=True, timeout=10, check=False)
    require(result.returncode == 0 and len(result.stdout) <= 4 * 1024 * 1024,
            "trusted catalogue unavailable at this commit; no network retrieval performed")
    return decode(result.stdout)


def check_bundle(bundle, catalog, pin):
    """Validate a static, isolated checkout/copy. Not a concurrent-filesystem sandbox."""
    bundle = Path(bundle)
    require(bundle.is_dir() and not bundle.is_symlink(), "bundle must be a real directory")
    require(isinstance(pin, str) and HEX40.fullmatch(pin), "invalid trusted pin")
    raw = read_bounded(bundle / "manifest.json", MAX_MANIFEST)
    m = decode(raw)
    require(isinstance(m, dict) and set(m) == FIELDS, "manifest fields differ from the versioned contract")
    require(m["schema"] == SCHEMA, "unknown schema")
    require(m["catalog_commit"] == pin, "catalogue revision mismatch")
    require(isinstance(m["task_id"], str) and m["task_id"] in task_ids(catalog), "unknown task")
    for name in ("attempt_id", "run_id"):
        require(isinstance(m[name], str) and ID.fullmatch(m[name]), "invalid " + name)
    require(m["status"] == "PROPOSED_FOR_REVIEW" and m["independent_review"] == "PENDING",
            "contributors cannot admit or self-approve results")
    require(m["original_problem_solution_status"] in ("NOT_CLAIMED", "PROPOSED_FOR_REVIEW"),
            "original problem status is not a verified verdict")
    require(m["exposure"] in ("DEVELOPMENT", "UNKNOWN", "PROSPECTIVE_UNVERIFIED"),
            "held-out status requires independent review")
    for name in TEXT_FIELDS:
        require(nonempty(m[name]), "complete " + name)
    for name in ("domain_and_assumptions", "negative_results_and_limitations"):
        val = m[name]
        require(isinstance(val, list) and 0 < len(val) <= 64 and all(nonempty(x) for x in val),
                "complete " + name)
    parents = m["parent_run_ids"]
    require(isinstance(parents, list) and len(parents) <= 32 and
            all(isinstance(x, str) and ID.fullmatch(x) and x != m["run_id"] for x in parents)
            and len(set(parents)) == len(parents), "invalid parent run references")
    sources = m["source_revisions"]
    require(isinstance(sources, list) and 0 < len(sources) <= 32, "source revisions required")
    for s in sources:
        require(isinstance(s, dict) and nonempty(s.get("locator")) and nonempty(s.get("revision")),
                "source locator and revision required")
        if "git_blob" in s:
            require(isinstance(s["git_blob"], str) and HEX40.fullmatch(s["git_blob"]), "invalid source blob")
    scope = m["formal_empirical_applied_scope"]
    require(isinstance(scope, dict) and set(scope) == {"formal", "empirical", "applied"}
            and all(nonempty(v) for v in scope.values()), "separate formal, empirical and applied scope")
    costs = m["cost_vector"]
    require(isinstance(costs, dict) and 0 < len(costs) <= 64
            and all(nonempty(k) and (v is None or number(v)) for k, v in costs.items()),
            "costs must be nonnegative numbers or null (unknown)")
    limits = m["resource_limits"]
    require(isinstance(limits, dict) and set(limits) == {"network", "scope", "wall_seconds", "cpu_seconds", "memory_mib"}
            and limits["network"] == "none" and nonempty(limits["scope"]), "offline bounded execution scope required")
    for name in ("wall_seconds", "cpu_seconds", "memory_mib"):
        require(limits[name] is None or number(limits[name], positive=True), "invalid resource limit " + name)
    declared = m["method_and_artifact_paths"]
    require(isinstance(declared, list) and 0 < len(declared) <= MAX_FILES, "artifact count limit")
    declared = [safe_path(p) for p in declared]
    require(len(set(declared)) == len(declared), "duplicate artifact path")
    receipts = m["verification_receipts"]
    require(isinstance(receipts, list) and receipts and all(isinstance(p, str) and p in declared for p in receipts),
            "receipt must reference a declared artifact")
    seen = set()
    dirs = 0
    for current, children, names in os.walk(bundle, followlinks=False):
        dirs += 1
        require(dirs <= 64, "directory count limit")
        for name in children:
            child = Path(current) / name
            require(not child.is_symlink() and not name.startswith("."), "unsafe directory")
        for name in names:
            f = Path(current) / name
            rel = f.relative_to(bundle).as_posix()
            require(not f.is_symlink() and f.is_file(), "unsafe file")
            require(rel == "manifest.json" or rel in declared, "undeclared artifact: " + rel)
            seen.add(rel)
            require(len(seen) <= MAX_FILES + 1, "file count limit")
    require(seen == set(declared) | {"manifest.json"}, "missing artifact")
    hashes = []
    total = len(raw)
    for rel in sorted(declared):
        data = read_bounded(bundle / rel, MAX_FILE)
        total += len(data)
        require(total <= MAX_TOTAL, "bundle byte limit")
        hashes.append({"path": rel, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    blockers = ["independent review", "source fidelity and rights", "scientific/transfer assessment",
                "trusted execution authorization and native-baseline review"]
    for name in ("wall_seconds", "cpu_seconds", "memory_mib"):
        if limits[name] is None:
            blockers.append("unrecorded " + name + " limit")
    return {"schema": "SDBES.ContributionPreflight.1", "run_id": m["run_id"],
            "task_id": m["task_id"], "catalog_commit": pin, "status": "PACKET_STRUCTURE_VALID",
            "manifest_sha256": hashlib.sha256(raw).hexdigest(), "artifacts": hashes,
            "total_bytes": total, "review_required": True, "execution_authorized": False,
            "scientific_promotions": 0, "review_blockers": blockers}


def prepare(task, attempt, catalog, pin, out):
    require(task in task_ids(catalog), "unknown task")
    require(isinstance(attempt, str) and ID.fullmatch(attempt), "invalid attempt ID")
    m = dict.fromkeys(sorted(FIELDS), "")
    m.update(schema=SCHEMA, task_id=task, attempt_id=attempt, run_id=attempt,
             catalog_commit=pin, source_revisions=[], domain_and_assumptions=[],
             method_and_artifact_paths=[], verification_receipts=[], parent_run_ids=[],
             cost_vector={"wall_seconds": None, "cpu_seconds": None, "peak_memory_mib": None},
             resource_limits={"network": "none", "scope": "", "wall_seconds": None,
                              "cpu_seconds": None, "memory_mib": None},
             negative_results_and_limitations=[],
             formal_empirical_applied_scope={"formal": "", "empirical": "", "applied": ""},
             original_problem_solution_status="NOT_CLAIMED", exposure="DEVELOPMENT",
             status="PROPOSED_FOR_REVIEW", independent_review="PENDING")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    (out / "manifest.json").write_text(json.dumps(m, indent=2) + "\n", encoding="utf-8")
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("prepare")
    a.add_argument("task_id")
    a.add_argument("attempt_id")
    a.add_argument("--catalog-commit", required=True)
    a.add_argument("--out", type=Path)
    b = sub.add_parser("check")
    b.add_argument("bundle", type=Path)
    b.add_argument("--catalog-commit", required=True)
    args = p.parse_args()
    try:
        catalog = load_catalog(args.catalog_commit)
        if args.command == "prepare":
            out = args.out or ROOT / "docs/SDBES/research/contributions" / args.task_id / args.attempt_id
            print(prepare(args.task_id, args.attempt_id, catalog, args.catalog_commit, out))
        else:
            print(json.dumps(check_bundle(args.bundle, catalog, args.catalog_commit), indent=2))
    except (PacketError, ValueError, OSError, subprocess.SubprocessError, OverflowError, RecursionError) as exc:
        print("PREFLIGHT REJECTED: " + str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
