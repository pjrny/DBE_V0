"""Check the run index's references and boundaries, not scientific truth."""
import json
import re
import subprocess
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "docs/SDBES/data/V9_DISCOVERY_RUNS.json"
HEX40 = re.compile(r"[0-9a-f]{40}")
STATUSES = {"ARCHIVED_REPORT", "RECORDED_DEVELOPMENT_RECEIPT", "AWAITING_ARTIFACTS"}


def load():
    return json.loads(INDEX.read_text(encoding="utf-8"))


def blob_at(artifact):
    # Shallow CI may omit the ancestor; the unchanged tracked artifact
    # must in that case still have its exact pinned blob in HEAD.
    for ref in (artifact["commit"], "HEAD"):
        result = subprocess.run(
            ["git", "rev-parse", "--verify", ref + ":" + artifact["path"]],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
        if result.returncode == 0:
            return result.stdout.strip()
    raise AssertionError("Missing pinned artifact: " + artifact["path"])


def test_index_references_and_boundaries():
    data = load()
    assert data["schema"] == "SDBES.DiscoveryRunIndex.1"
    assert HEX40.fullmatch(data["foundation_development_pin"])
    assert data["scientific_promotions"] == 0
    runs = data["runs"]
    assert runs and len({r["id"] for r in runs}) == len(runs)
    for run in runs:
        assert re.fullmatch(r"[a-z0-9-]+", run["id"])
        assert run["status"] in STATUSES
        for key in ("title", "kind", "exposure", "finding", "limitation", "lesson", "next_test"):
            assert isinstance(run[key], str) and run[key].strip()
        assert run["methods"] and run["phases"]
        if run["status"] == "AWAITING_ARTIFACTS":
            assert not run["artifacts"]
            assert run["exposure"] == "UNRECONCILED"
            directory = PurePosixPath(run["handoff"]["directory"])
            assert not directory.is_absolute() and ".." not in directory.parts
            assert (ROOT / directory / "README.md").is_file()
            continue
        assert run["artifacts"]
        for artifact in run["artifacts"]:
            assert HEX40.fullmatch(artifact["commit"])
            assert HEX40.fullmatch(artifact["git_blob"])
            path = PurePosixPath(artifact["path"])
            assert not path.is_absolute() and ".." not in path.parts
            assert blob_at(artifact) == artifact["git_blob"]


def test_open_trial_archive_is_linked_once():
    runs = {r["id"]: r for r in load()["runs"]}
    assert len(runs) >= 8
    trial = runs["open-problem-trial-001"]
    assert trial["source_trial_id"] == "DBE-SHADOW-001"
    assert trial["status"] == "RECORDED_DEVELOPMENT_RECEIPT"
    assert trial["exposure"] == "DEVELOPMENT"
    assert sum(r.get("source_trial_id") == "DBE-SHADOW-001" for r in runs.values()) == 1
    assert {Path(a["path"]).name for a in trial["artifacts"]} >= {
        "manifest.json", "dbe_shadow_trial.py", "dbe_shadow_trial_results.json",
        "dbe_shadow_trial_replay.json", "automation_receipt.json"}


def test_shadow_original_replay_and_finite_counts():
    # Inspect data only; never execute submitted archive code in privileged CI.
    folder = ROOT / "docs/SDBES/research/trials/DBE-SHADOW-001"
    original = json.loads((folder / "dbe_shadow_trial_results.json").read_text(encoding="utf-8"))
    replay = json.loads((folder / "dbe_shadow_trial_replay.json").read_text(encoding="utf-8"))
    volatile = {"python", "wall_seconds", "process_cpu_seconds", "peak_rss_kib_linux"}
    assert original.keys() == replay.keys()
    assert all(original[k] == replay[k] for k in original if k not in volatile)
    cases = original["pruning"]
    assert len(cases) == 4
    assert sum(c["oracle_leaves"] for c in cases) == 1024
    assert sum(c["leaf_evaluations"] for c in cases) == 299
    assert sum(c["prune_receipts"] for c in cases) == 41
    assert sum(c["audited_descendants"] for c in cases) == 725
    assert sum(c["bound_checks"] for c in cases) == 676
    for c in cases:
        assert c["optimum"] == sum(max(w, 0) for w in c["weights"])
        assert c["optimal_ties"] == 2 ** c["weights"].count(0)
        assert c["false_prunes"] == 0 and c["retained_all_optima"]
        assert c["leaf_evaluations"] + c["audited_descendants"] == c["oracle_leaves"]
    eq = original["equivalence"]
    # Independent matrix composition on binary row masks.
    matrices = {(1, 2, 4)}
    layer = [(1, 2, 4)]
    total = 1
    for _ in range(3):
        next_layer = []
        for matrix in layer:
            for control in range(3):
                for target in range(3):
                    if control != target:
                        new = list(matrix)
                        new[target] ^= new[control]
                        next_layer.append(tuple(new))
        matrices.update(next_layer)
        total += len(next_layer)
        layer = next_layer
    assert total == eq["circuits"] == 259
    assert len(matrices) == eq["distinct_transformations"] == 82
    assert total - len(matrices) == eq["redundant_representations"] == 177
    assert eq["false_merges"] == eq["false_splits"] == 0


def test_shadow_followup_runs_indexed():
    runs = {r["source_trial_id"]: r for r in load()["runs"] if "source_trial_id" in r}
    for trial in ("DBE-SHADOW-002", "DBE-SHADOW-003"):
        r = runs[trial]
        assert r["status"] == "RECORDED_DEVELOPMENT_RECEIPT"
        assert r["exposure"] == "DEVELOPMENT"
        assert len(r["artifacts"]) == 3
