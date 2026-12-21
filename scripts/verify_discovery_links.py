"""Audit the pinned December 20 cross-branch references without executing any trial."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
STABLE = "bc671606e0a17813ece994c2a8fc39f0c9ad1abd"
RESEARCH = "dc5c1570e68031c3cc6dd1f458ec110cda6243b1"
REPORTING = "74d8b58bda4190b124e719c2b813830103c044f0"
FORENSIC = "48bc1ef2dc28b53b2a398043b7604dc888fb50e6"
TRIALS = "docs/SDBES/research/trials/"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=60)


def blob(pin, path):
    return git("rev-parse", "--verify", pin + ":" + path).decode().strip()


def raw(pin, path):
    return git("show", pin + ":" + path)


def require(value, message):
    if not value:
        raise ValueError(message)


def research_index():
    """Group immutable Git links without copying files or preferring a last writer."""
    root = "docs/SDBES/research/"
    sections = [
        ("Stable foundation and contributor pilot", STABLE, ""),
        ("Daily Amplifier and mathematical experiments", RESEARCH, "trials/"),
        ("Research intelligence review", REPORTING, "intelligence/"),
        ("Forensic dossier review", FORENSIC, "forensic/"),
    ]
    url = "https://github.com/pjrny/DBE_V0"
    seen, variants, identical = {}, set(), 0
    lines = ["# Discovery research directory", "", "December 20, 2026 · Fixed Git revisions", "",
             "[Ownership, intake checks and integration sequence](DISCOVERY_INTEGRATION_RECEIVING_HANDOFF.md)",
             "", "Each link opens its original file. Identical paths with the same bytes appear once. "
             "A second version of a path is labeled separately. The [stable run index]"
             f"({url}/blob/{STABLE}/docs/SDBES/data/V9_DISCOVERY_RUNS.json) retains assessment references.",
             "", "**Keep 002 and 003 separate.** Stable contributor fixtures and daily amplifier trials "
             "share two labels. The daily reconstructions have different inputs and identifiers. "
             "Use the [manifest comparison](data/v9_incoming_checks/2026-12-20-discovery-links.json) "
             "before joining records. A listed file confers no scientific credit."]
    for title, pin, folder in sections:
        groups = {}
        for entry in git("ls-tree", "-r", "-z", pin, "--", root + folder).decode().split("\0"):
            if not entry:
                continue
            meta, path = entry.split("\t", 1)
            mode, kind, digest = meta.split()
            require(kind == "blob" and mode in ("100644", "100755"), "Unexpected file mode")
            if seen.get(path) == digest:
                identical += 1
                continue
            label = path.split("/")[-1]
            if path in seen:
                variants.add(path)
                label += " (daily version)"
            seen.setdefault(path, digest)
            directory = path.removeprefix(root).rpartition("/")[0] or "research"
            groups.setdefault(directory, []).append(f"[{label}]({url}/blob/{pin}/{path})")
        lines += ["", "## " + title, "", f"[Open this revision]({url}/tree/{pin}/{root}{folder})",
                  "", "| Folder | Files |", "| --- | --- |"]
        for directory, links in groups.items():
            lines.append(f"| `{directory}` | {' · '.join(links)} |")
    require(variants == {TRIALS + "README.md", TRIALS + "AMPLIFIER_TRIAL_HANDOFF.md"},
            "Review changed path overlaps")
    lines += ["", f"{len(seen)} distinct paths. {len(variants)} paths have two versions. "
              f"{identical} identical files were linked once.", "",
              "Regenerate with `python scripts/verify_discovery_links.py --index` from a full checkout "
              "containing the four pinned commits. This directory is a snapshot. "
              "Check the latest branch heads before planning a merge."]
    return "\n".join(lines) + "\n"


def archive(path, expected_blob, expected_digest=None, size=None):
    data = raw(RESEARCH, TRIALS + path)
    digest = sha256(data).hexdigest()
    require(blob(RESEARCH, TRIALS + path) == expected_blob, f"Blob mismatch for {path}")
    if expected_digest is not None:
        require(digest == expected_digest, f"Digest mismatch for {path}")
    if size is not None:
        require(len(data) == size, f"Size mismatch for {path}")
    return {"path": path, "git_blob": expected_blob, "sha256": digest, "bytes": len(data)}


def source_links():
    # Reporting aliases are scoped to the three manual readers only. The DBE
    # editorial feed and the amplifier are downstream reports in this check.
    source_path = "docs/SDBES/data/OBSERVATORY_SOURCES.json"
    report_path = "docs/SDBES/research/intelligence/source-registry.json"
    configs = json.loads(raw(STABLE, source_path))["sources"]
    reports = json.loads(raw(REPORTING, report_path))["sources"]
    names = {"dbe-physics": "q1000", "authentic-human": "authentic_human", "polisim": "pes"}
    require(len(configs) == len(names) and {s["id"] for s in configs} == set(names),
            "Manual source coverage changed")
    matches = {}
    for cfg in configs:
        key = cfg["id"]
        report, = [r for r in reports if r["id"] == names[key]]
        require((cfg["repository"], cfg["branch"]) == (report["repo"], report["branch"])
                and cfg["catalog_path"] in report["paths"]
                and cfg["automatic_read_enabled"] is False, "Source drift for " + key)
        if key == "polisim":
            require(cfg["companion_paths"]["quality_gates"] in report["paths"], "Missing PES gates")
        matches[key] = report["id"]
    return {"manual_registry": blob(STABLE, source_path), "report_registry": blob(REPORTING, report_path),
            "aliases": matches, "other_reporting_ids": sorted(r["id"] for r in reports
                                                               if r["id"] not in names.values())}


def run():
    index = json.loads(raw(STABLE, "docs/SDBES/data/V9_DISCOVERY_RUNS.json"))
    stable_runs = {r["source_trial_id"]: r for r in index["runs"] if "source_trial_id" in r}
    history_path = "HISTORICAL_REPLAY_2026-12-17.json"
    history = json.loads(raw(RESEARCH, TRIALS + history_path))
    prior = json.loads(raw(RESEARCH, TRIALS + "DBE-SHADOW-004/manifest.json"))["continuity"]["previous"]
    common = "DBE-SHADOW-001"
    tree = blob(STABLE, TRIALS + common)
    require(tree == blob(RESEARCH, TRIALS + common), "Trial 001 trees differ")
    base = json.loads(raw(STABLE, TRIALS + common + "/manifest.json"))
    require(base["trial_id"] == common and common in stable_runs, "Missing common baseline")
    for item in base["artifacts"]:
        archive(common + "/" + item["file"], item["git_blob"], item["sha256"])

    holds = []
    for missing in history["missing"]:
        key = missing["trial_id"]
        expected, = [x for x in prior if x["trial_id"] == key]
        require(expected["manifest_sha256"] == missing["original_manifest_sha256"]
                and expected["archive_sha256"] == missing["original_zip_sha256"],
                "Inconsistent historical references for " + key)
        manifest = raw(STABLE, TRIALS + key + "/manifest.json")
        receipt = json.loads(manifest)
        digest = sha256(manifest).hexdigest()
        require(receipt["schema"] == "SDBES.DiscoveryContribution.1"
                and receipt["run_id"] == key, "Stable contributor identity changed")
        require(digest != expected["manifest_sha256"], "Reassess collision against exact original")
        evidence = []
        for suffix in ("A", "B"):
            path = f"historical-replay-2026-12-17/{key[-3:]}{suffix}.json"
            record = json.loads(raw(RESEARCH, TRIALS + path))
            require(record["kind"] == "reconstructed_new_fixture_not_original_reproduction"
                    and record["mode"] == key[-3:] + suffix, "Reconstruction lineage changed")
            evidence.append({"path": path, "git_blob": blob(RESEARCH, TRIALS + path)})
        holds.append({"shared_label": key, "stable_run": stable_runs[key]["id"],
                      "stable_manifest_sha256": digest, "expected_daily_manifest_sha256": expected["manifest_sha256"],
                      "expected_daily_archive_sha256": expected["archive_sha256"],
                      "separate_reconstruction": missing["reconstruction_id"], "reconstruction_files": evidence,
                      "join_by_label_allowed": False, "daily_original_recovered": False})
    require({r["shared_label"] for r in holds} == {"DBE-SHADOW-002", "DBE-SHADOW-003"}
            and len(holds) == 2, "Missing trial collision")

    verified = {}
    for row in history["trials"]:
        key = row["trial_id"]
        manifest = raw(RESEARCH, TRIALS + key + "/manifest.json")
        require(json.loads(manifest)["trial_id"] == key and
                sha256(manifest).hexdigest() == row["original_manifest_sha256"], "Manifest mismatch for " + key)
        replay = json.loads(raw(RESEARCH, TRIALS + row["fresh_receipt_path"]))
        require(replay["trial"] == key and replay["replay_id"] == row["replay_id"]
                and replay["original_zip_sha256"] == row["original_zip_sha256"], "Replay identity mismatch")
        verified[key] = [
            archive(row["original_path"], row["original_git_blob_sha"], row["original_zip_sha256"]),
            archive(row["fresh_replay_path"], row["fresh_replay_git_blob_sha"]),
        ]
    require(set(verified) == {f"DBE-SHADOW-{i:03}" for i in range(4, 11)}
            and len(history["trials"]) == 7, "Unexpected historical coverage")
    for number in range(11, 14):
        key = f"DBE-SHADOW-{number:03}"
        summary = json.loads(raw(RESEARCH, TRIALS + key + "/manifest-summary.json"))
        require(summary["trial_id"] == key, "Archive identity mismatch")
        item = summary["archive"]
        verified[key] = [archive(key + "/" + item["path"], item["git_blob_sha"], item["sha256"], item["bytes"])]
    attempts = {}
    for idea, trial in ((2, 11), (5, 12), (4, 13)):
        attempt = f"MLE-{idea:03}-ATTEMPT-001"
        path = TRIALS + "math-learning/" + attempt + ".json"
        data = json.loads(raw(RESEARCH, path))
        trial_id = f"DBE-SHADOW-{trial:03}"
        require(attempt in (data.get("attempt_id"), data.get("attempt"), data.get("id"))
                and data["trial_id"] == trial_id, "Unlinked MLE receipt")
        attempts[attempt] = {"trial_id": trial_id, "git_blob": blob(RESEARCH, path)}
    return {"scope": "PINNED_LINKS_AND_ARCHIVE_BYTES_ONLY", "stable": STABLE, "research": RESEARCH,
            "forensic": FORENSIC, "directory_sha256": sha256(research_index().encode()).hexdigest(),
            "reporting": REPORTING, "source_links": source_links(),
            "stable_index_size": len(index["runs"]), "common_001_tree": tree, "hold_separate": holds,
            "research_archives": verified, "linked_attempts": attempts, "trial_executions": 0}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    options = cli.add_mutually_exclusive_group()
    options.add_argument("--verify", type=Path)
    options.add_argument("--index", action="store_true", help="Print the Markdown directory")
    args = cli.parse_args()
    if args.index:
        print(research_index(), end="")
        raise SystemExit(0)
    result = run()
    if args.verify:
        directory = ROOT / "docs/SDBES/DISCOVERY_RESEARCH_INDEX.md"
        require(sha256(directory.read_bytes()).hexdigest() == result["directory_sha256"],
                "Research directory differs from pinned sources")
        expected = json.loads(args.verify.read_bytes())
        require(json.dumps(result, sort_keys=True) == json.dumps(expected, sort_keys=True),
                "Discovery cross-reference changed")
        print("Discovery source and archive links reproduced")
    else:
        print(json.dumps(result, sort_keys=True, indent=2))
