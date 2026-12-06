"""Real boundary tests for read-only paper intake; all PDFs below are fixtures."""

import hashlib
import io
import json
from pathlib import Path
import stat
import struct
import subprocess
import sys
import zipfile

import pytest

import sdbes.corpus_intake as intake
from sdbes.corpus_intake import IntakeLimits, filename_identity, inventory_papers


PDF = b"%PDF-1.4\nsynthetic inventory test, not a research paper\n%%EOF\n"


def test_directory_deduplicates_without_deleting_or_promoting(tmp_path):
    nested = tmp_path / "nested"
    nested.mkdir()
    for path in (tmp_path / "2611.21086v1.pdf", nested / "copy.PDF"):
        path.write_bytes(PDF)
    (tmp_path / "ignore.txt").write_text("not a paper")
    manifest = inventory_papers(tmp_path)
    assert manifest["status"] == "INVENTORY_COMPLETE_METADATA_UNVERIFIED"
    assert manifest["counts"]["files_inventoried"] == 2
    assert manifest["counts"]["unique_content_blobs"] == 1
    assert manifest["counts"]["exact_duplicate_copies"] == 1
    assert manifest["scientific_promotions"] == 0
    assert manifest["records"][0]["sha256"] == hashlib.sha256(PDF).hexdigest()
    assert manifest["records"][0]["identity"]["arxiv_candidates"] == [{"id": "2611.21086", "version": "v1"}]
    assert all(row["evaluation_split"] == "UNASSIGNED" for row in manifest["records"])
    assert (nested / "copy.PDF").read_bytes() == PDF
    assert str(tmp_path) not in json.dumps(manifest)


def test_distinct_versions_remain_distinct(tmp_path):
    (tmp_path / "2611.21086v1.pdf").write_bytes(PDF)
    (tmp_path / "2611.21086v2.pdf").write_bytes(PDF + b"revised")
    manifest = inventory_papers(tmp_path)
    assert manifest["counts"]["unique_content_blobs"] == 2
    assert manifest["exact_duplicate_groups"] == []


def test_malformed_pdf_and_oversize_are_explicit(tmp_path):
    (tmp_path / "bad.pdf").write_bytes(b"not a PDF")
    (tmp_path / "large.pdf").write_bytes(PDF * 20)
    manifest = inventory_papers(tmp_path, IntakeLimits(max_file_bytes=100))
    assert manifest["status"] == "PARTIAL_INVENTORY"
    assert {issue["code"] for issue in manifest["issues"]} == {"PDF_HEADER_NOT_FOUND", "FILE_TOO_LARGE"}


def test_limits_return_incomplete_without_claiming_false(tmp_path):
    for i in range(3):
        (tmp_path / f"paper-{i}.pdf").write_bytes(PDF + bytes([i]))
    manifest = inventory_papers(tmp_path, IntakeLimits(max_files=1))
    assert manifest["counts"]["files_inventoried"] == 1
    assert manifest["stop_reasons"] == ["FILE_BUDGET_EXHAUSTED"]
    assert manifest["status"] == "PARTIAL_INVENTORY"
    assert manifest["scientific_promotions"] == 0
    assert len(list(tmp_path.glob("*.pdf"))) == 3


def test_byte_budget_prevents_decompression(tmp_path):
    archive = tmp_path / "papers.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as out:
        out.writestr("huge.pdf", PDF + b"0" * 100_000)
    manifest = inventory_papers(archive, IntakeLimits(max_total_bytes=1000))
    assert manifest["status"] == "PARTIAL_INVENTORY"
    assert manifest["counts"]["bytes_read"] == 0
    assert manifest["stop_reasons"] == ["BYTE_BUDGET_EXHAUSTED"]


def test_fingerprint_does_not_probe_beyond_exact_byte_budget():
    class GuardedStream(io.BytesIO):
        def read(self, size=-1):
            assert 0 < size <= len(PDF) - self.tell(), "Read beyond admitted content"
            return super().read(size)

    stream = GuardedStream(PDF + b"new bytes beyond the admitted size")
    budget = intake._Budget(IntakeLimits(max_file_bytes=len(PDF), max_total_bytes=len(PDF)))
    sha, size, header = intake._fingerprint(stream, budget, len(PDF))
    assert (sha, size, header) == (hashlib.sha256(PDF).hexdigest(), len(PDF), True)
    assert budget.bytes_read == stream.tell() == len(PDF)


def test_file_growth_is_reported_without_overreading(tmp_path, monkeypatch):
    source = tmp_path / "paper.pdf"
    source.write_bytes(PDF)
    original = intake._fingerprint

    def grow_then_fingerprint(stream, budget, expected_size):
        with source.open("ab") as output:
            output.write(b"appended after the initial stat")
        return original(stream, budget, expected_size)

    monkeypatch.setattr(intake, "_fingerprint", grow_then_fingerprint)
    manifest = inventory_papers(tmp_path, IntakeLimits(max_file_bytes=len(PDF), max_total_bytes=len(PDF)))
    assert manifest["records"] == []
    assert manifest["counts"]["bytes_read"] == len(PDF)
    assert manifest["issues"][0]["code"] == "SOURCE_CHANGED_DURING_READ"


@pytest.mark.parametrize("limits, reason", [
    (IntakeLimits(max_archive_metadata_bytes=1), "ARCHIVE_METADATA_BUDGET_EXHAUSTED"),
    (IntakeLimits(max_entries=1), "ENTRY_BUDGET_EXHAUSTED"),
])
def test_archive_preflight_rejects_before_zipfile_allocation(tmp_path, monkeypatch, limits, reason):
    source = tmp_path / "papers.zip"
    with zipfile.ZipFile(source, "w") as archive:
        archive.writestr("one.pdf", PDF)
        archive.writestr("two.pdf", PDF)

    def forbidden_zipfile(*args, **kwargs):
        pytest.fail("ZipFile must not allocate metadata before preflight passes")

    monkeypatch.setattr(intake.zipfile, "ZipFile", forbidden_zipfile)
    manifest = inventory_papers(source, limits)
    assert manifest["stop_reasons"] == [reason]
    assert manifest["counts"]["bytes_read"] == 0


def test_archive_actual_count_is_checked_before_allocation(tmp_path, monkeypatch):
    source = tmp_path / "papers.zip"
    with zipfile.ZipFile(source, "w") as archive:
        archive.writestr("one.pdf", PDF)
        archive.writestr("two.pdf", PDF)
    data = bytearray(source.read_bytes())
    # Forge the end record to hide a second central-directory entry.
    struct.pack_into("<HH", data, len(data) - 22 + 8, 1, 1)
    source.write_bytes(data)
    monkeypatch.setattr(intake.zipfile, "ZipFile", lambda *a, **k: pytest.fail("Unverified entry count"))
    manifest = inventory_papers(source, IntakeLimits(max_entries=1))
    assert manifest["stop_reasons"] == ["ENTRY_BUDGET_EXHAUSTED"]
    assert manifest["records"] == []


def test_archive_exact_metadata_and_content_boundaries_succeed(tmp_path):
    source = tmp_path / "papers.zip"
    with zipfile.ZipFile(source, "w") as archive:
        archive.writestr("paper.pdf", PDF)
        archive.comment = b"source archive"
    # One plain directory header, filename, end record, and archive comment.
    metadata_size = 46 + len("paper.pdf") + 22 + len(b"source archive")
    manifest = inventory_papers(source, IntakeLimits(max_archive_metadata_bytes=metadata_size,
                               max_file_bytes=len(PDF), max_total_bytes=source.stat().st_size))
    assert manifest["status"] == "INVENTORY_COMPLETE_METADATA_UNVERIFIED"
    assert manifest["counts"]["bytes_read"] == len(PDF)


@pytest.mark.parametrize("damage", ["truncated_end", "bad_directory", "truncated_variable_fields"])
def test_malformed_zip_is_partial_before_zipfile_allocation(tmp_path, monkeypatch, damage):
    source = tmp_path / "papers.zip"
    with zipfile.ZipFile(source, "w") as archive:
        archive.writestr("paper.pdf", PDF)
    data = bytearray(source.read_bytes())
    directory = data.index(b"PK\x01\x02")
    if damage == "truncated_end":
        data = data[:-8]
    elif damage == "bad_directory":
        data[directory:directory + 4] = b"BAD!"
    else:
        struct.pack_into("<H", data, directory + 28, 65535)
    source.write_bytes(data)
    monkeypatch.setattr(intake.zipfile, "ZipFile", lambda *a, **k: pytest.fail("Malformed preflight accepted"))
    manifest = inventory_papers(source)
    assert manifest["status"] == "PARTIAL_INVENTORY"
    assert manifest["records"] == []
    assert manifest["issues"] == [{"path": ".", "code": "INPUT_READ_ERROR", "error_type": "BadZipFile"}]


@pytest.mark.parametrize("zip64_hint", ["end_sentinel", "locator"])
def test_zip64_directory_is_explicitly_rejected_before_allocation(tmp_path, monkeypatch, zip64_hint):
    source = tmp_path / "papers.zip"
    with zipfile.ZipFile(source, "w") as archive:
        archive.writestr("paper.pdf", PDF)
    data = bytearray(source.read_bytes())
    if zip64_hint == "end_sentinel":
        struct.pack_into("<H", data, len(data) - 22 + 10, 0xFFFF)
    else:
        locator = struct.pack("<4sLQL", b"PK\x06\x07", 0, 0, 1)
        data = data[:-22] + locator + data[-22:]
    source.write_bytes(data)
    monkeypatch.setattr(intake.zipfile, "ZipFile", lambda *a, **k: pytest.fail("ZIP64 preflight accepted"))
    manifest = inventory_papers(source)
    assert manifest["stop_reasons"] == ["ZIP64_DIRECTORY_UNSUPPORTED"]
    assert manifest["records"] == []


def test_archive_paths_links_and_duplicate_names_never_extract(tmp_path):
    archive = tmp_path / "papers.zip"
    with zipfile.ZipFile(archive, "w") as out:
        out.writestr("folder/paper.pdf", PDF)
        out.writestr("../escape.pdf", PDF)
        out.writestr("C:\\outside.pdf", PDF)
        link = zipfile.ZipInfo("link.pdf")
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        out.writestr(link, "folder/paper.pdf")
        with pytest.warns(UserWarning):
            out.writestr("folder/paper.pdf", PDF + b"different")
    manifest = inventory_papers(archive)
    assert manifest["counts"]["files_inventoried"] == 1
    assert {issue["code"] for issue in manifest["issues"]} == {"UNSAFE_ARCHIVE_PATH", "ARCHIVE_LINK_SKIPPED", "DUPLICATE_ARCHIVE_PATH"}
    assert not (tmp_path / "folder").exists()
    assert not (tmp_path.parent / "escape.pdf").exists()


def test_symlinks_are_not_followed(tmp_path):
    root = tmp_path / "root"
    root.mkdir()
    outside = tmp_path / "outside.pdf"
    outside.write_bytes(PDF)
    try:
        (root / "paper.pdf").symlink_to(outside)
    except OSError:
        pytest.skip("Symlinks unavailable")
    manifest = inventory_papers(root)
    assert manifest["records"] == []
    assert manifest["issues"][0]["code"] == "LINK_OR_REPARSE_POINT_SKIPPED"


def test_zero_negative_and_nonfinite_budgets_rejected():
    for kwargs in ({"max_files": 0}, {"max_entries": -1}, {"max_file_bytes": True},
                   {"max_archive_metadata_bytes": 0},
                   {"max_seconds": float("inf")}, {"max_seconds": float("nan")}):
        with pytest.raises(ValueError):
            IntakeLimits(**kwargs)


def test_filename_is_only_an_identity_hint():
    assert filename_identity("summary.pdf")["status"] == "UNRESOLVED"
    assert filename_identity("2613.12345.pdf")["status"] == "UNRESOLVED"
    assert filename_identity("2611.21086v1-and-2610.16375v1.pdf")["status"] == "UNVERIFIED_FILENAME_HINT"
    assert len(filename_identity("2611.21086v1-and-2610.16375v1.pdf")["arxiv_candidates"]) == 2


def test_cli_refuses_overwrite_and_keeps_originals(tmp_path):
    source = tmp_path / "papers"
    source.mkdir()
    (source / "paper.pdf").write_bytes(PDF)
    output = tmp_path / "inventory.json"
    script = Path(__file__).resolve().parents[1] / "scripts" / "inventory_research_papers.py"
    args = [sys.executable, str(script), str(source), "--output", str(output), "--max-archive-metadata-mib", "2"]
    first = subprocess.run(args, capture_output=True, text=True)
    assert first.returncode == 0, first.stderr
    contents = output.read_bytes()
    assert json.loads(contents)["limits"]["max_archive_metadata_bytes"] == 2 * 1024 * 1024
    second = subprocess.run(args, capture_output=True, text=True)
    assert second.returncode == 2
    assert output.read_bytes() == contents
    assert (source / "paper.pdf").read_bytes() == PDF
