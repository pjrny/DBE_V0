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


def test_open_trial_pending_artifacts():
    runs = {r["id"]: r for r in load()["runs"]}
    assert len(runs) >= 8
    trial = runs["open-problem-trial-001"]
    # Change this regression explicitly when the original trial is reconciled.
    assert trial["status"] == "AWAITING_ARTIFACTS"
    assert trial["handoff"]["required_filenames"] == [
        "dbe_shadow_trial.py", "dbe_shadow_trial_results.json"]
