"""Maintainer-authored tests. Submitted files are data, never imported."""
import json
from pathlib import Path
import shutil

import pytest

from sdbes.v9_submission import PacketError, check_bundle, prepare

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "docs/SDBES/research/catalog.json").read_text())
TRIALS = ROOT / "docs/SDBES/research/trials"
PIN = "543eef25260849ca8b64c1d2b1ccf6e7cde6c0df"


@pytest.mark.parametrize("trial", ["DBE-SHADOW-002", "DBE-SHADOW-003"])
def test_actual_packets(trial):
    receipt = check_bundle(TRIALS / trial, CATALOG, PIN)
    assert receipt["status"] == "PACKET_STRUCTURE_VALID"
    assert receipt["review_required"] and not receipt["execution_authorized"]
    assert receipt["scientific_promotions"] == 0
    assert len(receipt["artifacts"]) == 3
    assert "unrecorded cpu_seconds limit" in receipt["review_blockers"]


@pytest.fixture
def packet(tmp_path):
    path = tmp_path / "attempt"
    shutil.copytree(TRIALS / "DBE-SHADOW-002", path)
    return path


def change(packet, **updates):
    p = packet / "manifest.json"
    m = json.loads(p.read_text())
    m.update(updates)
    p.write_text(json.dumps(m))


@pytest.mark.parametrize("updates", [
    {"status": "ADMITTED"},
    {"independent_review": "APPROVED"},
    {"catalog_commit": "a" * 40},
    {"task_id": "DBE-UNKNOWN"},
    {"method_and_artifact_paths": ["../escape"]},
    {"method_and_artifact_paths": ["runner.mjs", "runner.mjs"]},
    {"verification_receipts": ["missing.json"]},
    {"cost_vector": {"cpu_seconds": -1}},
    {"exposure": "HELD_OUT"},
    {"resource_limits": {"network": "enabled"}},
    {"source_revisions": []},
    {"run_id": "../outside"},
])
def test_invalid_fields(packet, updates):
    change(packet, **updates)
    with pytest.raises(PacketError):
        check_bundle(packet, CATALOG, PIN)


def test_missing_extra_and_symlink(packet):
    (packet / "unlisted.py").write_text("raise RuntimeError('must never execute')")
    with pytest.raises(PacketError):
        check_bundle(packet, CATALOG, PIN)
    (packet / "unlisted.py").unlink()
    (packet / "runner.mjs").unlink()
    with pytest.raises(PacketError):
        check_bundle(packet, CATALOG, PIN)
    (packet / "runner.mjs").symlink_to(packet / "results.json")
    with pytest.raises(PacketError):
        check_bundle(packet, CATALOG, PIN)


def test_byte_receipt_changes_without_execution(packet):
    first = check_bundle(packet, CATALOG, PIN)
    (packet / "runner.mjs").write_text("throw new Error('not executed')")
    second = check_bundle(packet, CATALOG, PIN)
    assert first["artifacts"] != second["artifacts"]
    assert not second["execution_authorized"]


def test_prepare_and_duplicate_key(packet, tmp_path):
    out = prepare("DBE-M002", "new-attempt", CATALOG, PIN, tmp_path / "new")
    assert (out / "manifest.json").is_file()
    with pytest.raises(PacketError):
        check_bundle(out, CATALOG, PIN)
    with pytest.raises(FileExistsError):
        prepare("DBE-M002", "new-attempt", CATALOG, PIN, out)
    p = packet / "manifest.json"
    p.write_text('{"schema":"a","schema":"b"}')
    with pytest.raises(PacketError):
        check_bundle(packet, CATALOG, PIN)
