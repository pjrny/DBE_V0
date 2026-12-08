"""Read-only, bounded inventory of a research-paper directory or ZIP.

This is a provenance intake step, not a PDF parser or scientific assessment.
It never extracts an archive, deletes a duplicate, or uploads a source file.
Use trusted, stable local sources: this is not an atomic filesystem snapshot or
a security boundary against concurrent changes to ancestor directories.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import math
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import time
from typing import BinaryIO, Iterator
import zipfile


@dataclass(frozen=True)
class IntakeLimits:
    max_entries: int = 25_000
    max_files: int = 10_000
    max_file_bytes: int = 128 * 1024 * 1024
    max_total_bytes: int = 4 * 1024 * 1024 * 1024
    max_archive_metadata_bytes: int = 16 * 1024 * 1024
    max_seconds: float = 120.0

    def __post_init__(self) -> None:
        for name in ("max_entries", "max_files", "max_file_bytes", "max_total_bytes", "max_archive_metadata_bytes"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f"{name} must be a positive integer")
        if isinstance(self.max_seconds, bool) or not math.isfinite(self.max_seconds) or self.max_seconds <= 0:
            raise ValueError("max_seconds must be finite and positive")


class _StopIntake(Exception):
    pass


class _Budget:
    def __init__(self, limits: IntakeLimits) -> None:
        self.limits = limits
        self.started = time.monotonic()
        self.entries = 0
        self.files = 0
        self.bytes_read = 0

    def deadline(self) -> None:
        if time.monotonic() - self.started >= self.limits.max_seconds:
            raise _StopIntake("WALL_BUDGET_EXHAUSTED")

    def entry(self) -> None:
        self.deadline()
        if self.entries >= self.limits.max_entries:
            raise _StopIntake("ENTRY_BUDGET_EXHAUSTED")
        self.entries += 1

    def file(self, size: int) -> None:
        self.deadline()
        if self.files >= self.limits.max_files:
            raise _StopIntake("FILE_BUDGET_EXHAUSTED")
        if self.bytes_read + size > self.limits.max_total_bytes:
            raise _StopIntake("BYTE_BUDGET_EXHAUSTED")
        self.files += 1


_ARXIV = re.compile(r"(?<!\d)((?:0[7-9]|[1-9]\d)(?:0[1-9]|1[0-2])\.\d{4,5})(v[1-9]\d*)?(?!\d)", re.I)


def filename_identity(name: str) -> dict:
    """Return an unverified filename hint; a match does not establish identity."""
    matches = list(_ARXIV.finditer(name))
    identities = sorted({(m.group(1), (m.group(2) or "").lower()) for m in matches})
    return {
        "status": "UNVERIFIED_FILENAME_HINT" if identities else "UNRESOLVED",
        "arxiv_candidates": [{"id": identifier, "version": version or None} for identifier, version in identities],
        "doi": None,
        "title": None,
        "authors": None,
    }


def _fingerprint(stream: BinaryIO, budget: _Budget, expected_size: int) -> tuple[str, int, bool]:
    # Only consume the admitted content length. The caller checks the open
    # file's stats or ZIP member size/CRC; no over-budget EOF probe is needed.
    if expected_size > budget.limits.max_file_bytes:
        raise _StopIntake("FILE_BYTE_LIMIT_EXCEEDED_DURING_READ")
    if budget.bytes_read + expected_size > budget.limits.max_total_bytes:
        raise _StopIntake("BYTE_BUDGET_EXHAUSTED")
    digest = hashlib.sha256()
    size = 0
    prefix = b""
    while size < expected_size:
        budget.deadline()
        chunk = stream.read(min(1024 * 1024, expected_size - size))
        if not chunk:
            break
        budget.bytes_read += len(chunk)
        size += len(chunk)
        if len(prefix) < 1024:
            prefix += chunk[:1024 - len(prefix)]
        digest.update(chunk)
    return digest.hexdigest(), size, b"%PDF-" in prefix


def _record(path: str, sha: str, size: int, pdf_header: bool) -> dict:
    return {
        "record_id": "sha256:" + sha,
        "relative_path": path,
        "sha256": sha,
        "size_bytes": size,
        "pdf_header_detected": pdf_header,
        "identity": filename_identity(PurePosixPath(path).name),
        "source_status": "INVENTORIED_UNVERIFIED",
        "fulltext_status": "NOT_PARSED",
        "scientific_status": "NOT_ASSESSED",
        "evaluation_split": "UNASSIGNED",
    }


def _is_link(info: os.stat_result) -> bool:
    # Hydrating OneDrive files does not necessarily clear the reparse attribute.
    # Use a copied ordinary local folder or ZIP if this conservative check fires.
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    )


def _directory_entries(root: Path, budget: _Budget, issues: list[dict]) -> Iterator[tuple[Path, str, os.stat_result]]:
    # scandir keeps memory bounded by nesting depth rather than folder width.
    # Returned records are sorted before serialization. A partial run's subset
    # depends on filesystem enumeration order and is explicitly not a sample.
    stack = [os.scandir(root)]
    try:
        while stack:
            budget.deadline()
            try:
                entry = next(stack[-1])
            except StopIteration:
                stack.pop().close()
                continue
            budget.entry()
            path = Path(entry.path)
            relative = path.relative_to(root).as_posix()
            try:
                # Windows DirEntry.stat omits the device and file ID used below
                # to confirm that the opened PDF is the file we inspected.
                info = path.lstat() if os.name == "nt" else entry.stat(follow_symlinks=False)
                if _is_link(info):
                    issues.append({"path": relative, "code": "LINK_OR_REPARSE_POINT_SKIPPED"})
                elif stat.S_ISDIR(info.st_mode):
                    stack.append(os.scandir(path))
                elif path.suffix.lower() == ".pdf":
                    if stat.S_ISREG(info.st_mode):
                        yield path, relative, info
                    else:
                        issues.append({"path": relative, "code": "NON_REGULAR_FILE_SKIPPED"})
            except OSError as exc:
                issues.append({"path": relative, "code": "READ_ERROR", "error_type": type(exc).__name__})
    finally:
        for iterator in stack:
            iterator.close()


def _scan_directory(root: Path, budget: _Budget, records: list[dict], issues: list[dict]) -> None:
    for path, relative, initial in _directory_entries(root, budget, issues):
        if initial.st_size > budget.limits.max_file_bytes:
            issues.append({"path": relative, "code": "FILE_TOO_LARGE"})
            continue
        budget.file(initial.st_size)
        try:
            # O_NOFOLLOW closes the most common symlink race on POSIX.
            flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
            fd = os.open(path, flags)
            with os.fdopen(fd, "rb") as stream:
                before = os.fstat(stream.fileno())
                if not stat.S_ISREG(before.st_mode) or (before.st_dev, before.st_ino, before.st_size) != (initial.st_dev, initial.st_ino, initial.st_size):
                    issues.append({"path": relative, "code": "SOURCE_CHANGED_DURING_SCAN"})
                    continue
                sha, size, header = _fingerprint(stream, budget, before.st_size)
                after = os.fstat(stream.fileno())
            if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (after.st_size, after.st_mtime_ns, after.st_ctime_ns) or size != after.st_size:
                issues.append({"path": relative, "code": "SOURCE_CHANGED_DURING_READ"})
                continue
            records.append(_record(relative, sha, size, header))
            if not header:
                issues.append({"path": relative, "code": "PDF_HEADER_NOT_FOUND"})
        except OSError as exc:
            issues.append({"path": relative, "code": "READ_ERROR", "error_type": type(exc).__name__})


def _zip_path(name: str) -> str | None:
    normalized = name.replace("\\", "/")
    path = PurePosixPath(normalized)
    if path.is_absolute() or ".." in path.parts or any(":" in part for part in path.parts) or "\x00" in normalized:
        return None
    return path.as_posix()


# Public ZIP layout: PKWARE APPNOTE 6.3.10, sections 4.3.12, 4.3.15–16.
# https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT
_ZIP_END = struct.Struct("<4s4H2LH")
_ZIP_CENTRAL = struct.Struct("<4s6H3L5H2L")


def _preflight_zip(stream: BinaryIO, budget: _Budget) -> None:
    """Bound directory allocation before ZipFile parses any member metadata.

    Accept ordinary single-volume ZIPs with a plain central directory. ZIP64
    directory records, split archives, and nonstandard directory layouts are
    explicitly unsupported. The end-record search uses at most 65,577 bytes.
    """
    budget.deadline()
    archive_size = os.fstat(stream.fileno()).st_size
    if archive_size > budget.limits.max_total_bytes:
        raise _StopIntake("ARCHIVE_BYTE_BUDGET_EXHAUSTED")
    tail_size = min(archive_size, _ZIP_END.size + 65_535 + 20)
    stream.seek(archive_size - tail_size)
    tail = stream.read(tail_size)
    end_index = tail.rfind(b"PK\x05\x06")
    if end_index < 0 or len(tail) - end_index < _ZIP_END.size:
        raise zipfile.BadZipFile("Missing or truncated ZIP end record")
    _, disk, directory_disk, disk_entries, entries, directory_size, directory_offset, comment_size = _ZIP_END.unpack_from(tail, end_index)
    if end_index + _ZIP_END.size + comment_size != len(tail):
        raise zipfile.BadZipFile("Invalid ZIP comment length or trailing data")
    if (disk_entries == 0xFFFF or entries == 0xFFFF or directory_size == 0xFFFFFFFF
            or directory_offset == 0xFFFFFFFF
            or (end_index >= 20 and tail[end_index - 20:end_index - 16] == b"PK\x06\x07")):
        raise _StopIntake("ZIP64_DIRECTORY_UNSUPPORTED")
    if disk or directory_disk or disk_entries != entries:
        raise _StopIntake("MULTI_DISK_ARCHIVE_UNSUPPORTED")
    if directory_size + _ZIP_END.size + comment_size > budget.limits.max_archive_metadata_bytes:
        raise _StopIntake("ARCHIVE_METADATA_BUDGET_EXHAUSTED")
    if entries > budget.limits.max_entries:
        raise _StopIntake("ENTRY_BUDGET_EXHAUSTED")
    directory_end = archive_size - tail_size + end_index
    if directory_offset + directory_size != directory_end:
        raise zipfile.BadZipFile("Invalid or unsupported ZIP directory layout")

    # Do not trust the declared count alone: verify each bounded fixed header
    # before Python constructs ZipInfo objects. Variable fields are skipped.
    stream.seek(directory_offset)
    actual_entries = 0
    while stream.tell() < directory_end:
        budget.deadline()
        if actual_entries >= budget.limits.max_entries:
            raise _StopIntake("ENTRY_BUDGET_EXHAUSTED")
        header = stream.read(min(_ZIP_CENTRAL.size, directory_end - stream.tell()))
        if len(header) != _ZIP_CENTRAL.size or header[:4] != b"PK\x01\x02":
            raise zipfile.BadZipFile("Invalid or truncated ZIP directory header")
        fields = _ZIP_CENTRAL.unpack(header)
        if fields[8] == 0xFFFFFFFF or fields[9] == 0xFFFFFFFF or fields[16] == 0xFFFFFFFF or fields[13] == 0xFFFF:
            raise _StopIntake("ZIP64_DIRECTORY_UNSUPPORTED")
        if fields[13]:
            raise _StopIntake("MULTI_DISK_ARCHIVE_UNSUPPORTED")
        next_header = stream.tell() + sum(fields[10:13])
        if next_header > directory_end:
            raise zipfile.BadZipFile("Truncated ZIP directory variable fields")
        stream.seek(next_header)
        actual_entries += 1
    if actual_entries != entries:
        raise zipfile.BadZipFile("ZIP directory entry count mismatch")
    budget.deadline()
    stream.seek(0)


def _scan_zip(source: Path, budget: _Budget, records: list[dict], issues: list[dict]) -> None:
    with source.open("rb") as stream:
        _preflight_zip(stream, budget)
        with zipfile.ZipFile(stream) as archive:
            _scan_zip_members(archive, budget, records, issues)


def _scan_zip_members(archive: zipfile.ZipFile, budget: _Budget, records: list[dict], issues: list[dict]) -> None:
    if len(archive.infolist()) > budget.limits.max_entries:
        raise _StopIntake("ENTRY_BUDGET_EXHAUSTED")
    seen: set[str] = set()
    for info in archive.infolist():
        budget.entry()
        relative = _zip_path(info.filename)
        if relative is None:
            issues.append({"path": info.filename, "code": "UNSAFE_ARCHIVE_PATH"})
            continue
        if info.is_dir():
            continue
        if relative in seen:
            issues.append({"path": relative, "code": "DUPLICATE_ARCHIVE_PATH"})
            continue
        seen.add(relative)
        mode = info.external_attr >> 16
        if stat.S_ISLNK(mode):
            issues.append({"path": relative, "code": "ARCHIVE_LINK_SKIPPED"})
            continue
        if PurePosixPath(relative).suffix.lower() != ".pdf":
            continue
        if info.file_size > budget.limits.max_file_bytes:
            issues.append({"path": relative, "code": "FILE_TOO_LARGE"})
            continue
        if info.flag_bits & 0x1:
            issues.append({"path": relative, "code": "ENCRYPTED_ARCHIVE_MEMBER"})
            continue
        budget.file(info.file_size)
        try:
            with archive.open(info) as stream:
                sha, size, header = _fingerprint(stream, budget, info.file_size)
            if size != info.file_size:
                issues.append({"path": relative, "code": "ARCHIVE_SIZE_MISMATCH"})
                continue
            records.append(_record(relative, sha, size, header))
            if not header:
                issues.append({"path": relative, "code": "PDF_HEADER_NOT_FOUND"})
        except (OSError, RuntimeError, NotImplementedError, zipfile.BadZipFile) as exc:
            issues.append({"path": relative, "code": "READ_ERROR", "error_type": type(exc).__name__})


def inventory_papers(source: str | Path, limits: IntakeLimits | None = None) -> dict:
    """Return inventory and exact-byte duplicate groups without changing sources.

    Byte identity is storage deduplication only; paper-family identity, metadata,
    scientific eligibility and leakage still require review. A wall deadline is
    cooperative and cannot interrupt a blocked OS/filesystem read.
    Sources must be trusted and stable; directory traversal is not an atomic
    snapshot or a security boundary against concurrently replaced ancestors.
    """
    source = Path(source).expanduser()
    if not source.exists():
        raise FileNotFoundError("Research directory or ZIP does not exist")
    if _is_link(source.lstat()):
        raise ValueError("The intake root must not be a link/reparse point; use a copied ordinary local folder or ZIP")
    is_directory = source.is_dir()
    if not is_directory and (not source.is_file() or source.suffix.lower() != ".zip"):
        raise ValueError("Input must be a directory or a ZIP archive")
    budget = _Budget(limits or IntakeLimits())
    records: list[dict] = []
    issues: list[dict] = []
    stops: list[str] = []
    try:
        if is_directory:
            _scan_directory(source, budget, records, issues)
        else:
            _scan_zip(source, budget, records, issues)
    except _StopIntake as exc:
        stops.append(str(exc))
    except (OSError, RuntimeError, NotImplementedError, UnicodeError, zipfile.BadZipFile) as exc:
        issues.append({"path": ".", "code": "INPUT_READ_ERROR", "error_type": type(exc).__name__})
    records.sort(key=lambda row: row["relative_path"])
    by_hash: dict[str, list[str]] = {}
    for row in records:
        by_hash.setdefault(row["sha256"], []).append(row["relative_path"])
    duplicates = [{"sha256": sha, "paths": paths} for sha, paths in sorted(by_hash.items()) if len(paths) > 1]
    return {
        "schema": "SDBES.V9.LocalPaperInventory.1",
        "status": "PARTIAL_INVENTORY" if stops or issues else "INVENTORY_COMPLETE_METADATA_UNVERIFIED",
        "source_kind": "directory" if is_directory else "zip",
        "source_name": source.name,
        "scientific_promotions": 0,
        "limits": asdict(budget.limits),
        "counts": {"entries_inspected": budget.entries, "pdf_files_attempted": budget.files,
                   "files_inventoried": len(records), "unique_content_blobs": len(by_hash),
                   "exact_duplicate_copies": len(records) - len(by_hash), "bytes_read": budget.bytes_read},
        "records": records,
        "exact_duplicate_groups": duplicates,
        "issues": sorted(issues, key=lambda row: (row["path"], row["code"])),
        "stop_reasons": stops,
        "next_gates": ["Verify PDF contents and canonical metadata", "Resolve DOI/arXiv versions jointly",
                       "Cluster related paper and task families", "Audit prior development exposure",
                       "Assign evaluation splits before benchmark use"],
        "notes": ["No source was modified, extracted, deleted or uploaded.",
                  "Exact byte duplicates are not proof of scientific equivalence.",
                  "Filename identity hints are unverified; PDF headers do not validate full text.",
                  "Partial inventories are not representative samples.",
                  "Wall deadlines are cooperative; blocked filesystem reads need external cancellation.",
                  "Content byte budgets count PDF payloads; ZIP container size is separately capped by max_total_bytes.",
                  "ZIP directory metadata and actual entry count are checked before ZipFile allocation; ZIP64 directories are unsupported.",
                  "Sources must be trusted and stable; intake is not an atomic snapshot or a security boundary against concurrent directory changes.",
                  "OneDrive reparse points may remain after hydration; use a copied ordinary local folder or ZIP."],
    }
