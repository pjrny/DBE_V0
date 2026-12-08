"""Conservative, offline filename-index reconciliation against a pinned catalog.

Only CSV and catalog metadata are read. An exact identifier match is a metadata
association, never a claim about a PDF's bytes, contents, review state or merit.
Suffixes, incomplete legacy identifiers and normalized titles remain candidates.
Every CSV row and every catalog record is retained as a separate observation.
"""

from __future__ import annotations

from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import io
import json
import math
from pathlib import Path
import re
from typing import Any
import unicodedata
from urllib.parse import unquote, urlsplit


@dataclass(frozen=True)
class ReconcileLimits:
    max_csv_bytes: int = 8 * 1024 * 1024
    max_catalog_bytes: int = 32 * 1024 * 1024
    max_rows: int = 10_000
    max_catalog_records: int = 10_000
    max_field_chars: int = 16_384
    max_aliases_per_record: int = 100
    max_associations: int = 100_000

    def __post_init__(self) -> None:
        for name, value in vars(self).items():
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f"{name} must be a positive integer")


_MODERN = r"(?P<base>(?:0[7-9]|[1-9]\d)(?:0[1-9]|1[0-2])\.\d{4,5})"
_LEGACY = r"(?P<base>[a-z][a-z.-]*/\d{7})"
_VERSION = r"(?:v(?P<version>[1-9]\d{0,5}))?"
_MODERN_TOKEN = re.compile(r"(?<![a-z0-9.])" + _MODERN + _VERSION + r"(?![a-z0-9.])", re.I)
_LEGACY_TOKEN = re.compile(r"(?<![a-z0-9.-])" + _LEGACY + _VERSION + r"(?![a-z0-9.])", re.I)
_PARTIAL_TOKEN = re.compile(r"(?<![a-z0-9./])(?P<base>\d{7})" + _VERSION + r"(?![a-z0-9.])", re.I)
_DOI_TOKEN = re.compile(r"(?<![a-z0-9])10\.\d{4,9}/[a-z0-9._;()/:+-]+", re.I)
_SUFFIX_PATTERNS = (
    ("NATURE_STYLE_SUFFIX", re.compile(r"(?<![a-z0-9])s\d{5}-\d{2,4}-\d{4,6}-[a-z0-9](?![a-z0-9])", re.I)),
    ("APS_NAMED_SUFFIX", re.compile(r"(?<![a-z0-9])(?:PhysRev[A-Za-z]*|RevModPhys|PRXQuantum)\.\d+\.\d+(?![a-z0-9.])", re.I)),
    ("APS_STYLE_SHORT_SUFFIX", re.compile(r"(?<![a-z0-9-])[a-z0-9]{4}-[a-z0-9]{4}(?![a-z0-9-])", re.I)),
    ("AIP_STYLE_SUFFIX", re.compile(r"(?<![a-z0-9.])5\.\d{7}(?![a-z0-9.])", re.I)),
    ("LIPICS_STYLE_SUFFIX", re.compile(r"(?<![a-z0-9])LIPIcs\.[a-z]+\.\d{4}\.\d+(?![a-z0-9.])", re.I)),
)
_COPY = re.compile(r"\s*\((\d+)\)$")
_ROLE = re.compile(r"(?:[_ -])(reference|supplement(?:ary)?|supporting(?:[_ -]information)?|sm)$", re.I)


def _valid_arxiv(base: str) -> bool:
    if "/" in base:
        tail = base.rsplit("/", 1)[1]
        year, month = int(tail[:2]), int(tail[2:4])
        return 1 <= month <= 12 and (91 <= year <= 99 or 0 <= year <= 6 or year == 7 and month <= 3)
    date, serial = base.split(".")
    return (704 <= int(date) <= 1412 and len(serial) == 4
            or int(date) >= 1501 and len(serial) == 5)


def _arxiv_exact(value: str) -> tuple[str, int | None] | None:
    value = re.sub(r"^arxiv:\s*", "", value.strip(), flags=re.I)
    for pattern in (_MODERN_TOKEN, _LEGACY_TOKEN):
        match = pattern.fullmatch(value)
        if match and _valid_arxiv(match["base"]):
            return match["base"].lower(), int(match["version"]) if match["version"] else None
    return None


def _doi_exact(value: str) -> str | None:
    value = unquote(value.strip())
    value = re.sub(r"^(?:doi:\s*|https?://(?:dx\.)?doi\.org/)", "", value, flags=re.I)
    return value.lower() if _DOI_TOKEN.fullmatch(value) else None


def _url_identifiers(value: str) -> tuple[tuple[str, int | None] | None, str | None]:
    try:
        url = urlsplit(value)
        host = (url.hostname or "").lower()
    except ValueError:
        return None, None
    if url.scheme not in ("http", "https"):
        return None, None
    path = unquote(url.path)
    if host in ("arxiv.org", "www.arxiv.org", "export.arxiv.org"):
        match = re.fullmatch(r"/(?:abs|pdf|html)/(.+?)(?:\.pdf)?/?", path, re.I)
        return (_arxiv_exact(match[1]) if match else None), None
    if host in ("doi.org", "dx.doi.org"):
        return None, _doi_exact(path.lstrip("/"))
    return None, None


def _title_key(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).casefold()
    value = "".join(c for c in value if not unicodedata.combining(c))
    return " ".join("".join(c if c.isalnum() else " " for c in value).split())


def _filename_parts(value: str) -> tuple[str, str, str | None]:
    stem = re.sub(r"\.pdf$", "", value, flags=re.I)
    copy = _COPY.search(stem)
    copy_label = copy[1] if copy else None
    if copy:
        stem = stem[:copy.start()]
    role = _ROLE.search(stem)
    role_hint = "REFERENCE_NAMED" if role and role[1].lower() == "reference" else "SUPPLEMENT_NAMED" if role else "UNSPECIFIED"
    if role:
        stem = stem[:role.start()]
    return stem, role_hint, copy_label


def _local_hints(row: dict[str, str]) -> dict[str, Any]:
    hints: dict[str, Any] = {"arxiv": [], "doi": [], "doi_suffix": [], "legacy_arxiv_tail": []}
    stem, role, copy_label = _filename_parts(row["Name"])
    hints.update(artifact_role_hint=role, copy_label_hint=copy_label, normalized_title=_title_key(stem))
    values = [("Name", stem)]
    leaf = re.split(r"[/\\]", row["RelativePath"])[-1]
    relative_stem, relative_role, _ = _filename_parts(leaf)
    if relative_stem != stem:
        values.append(("RelativePath.basename", relative_stem))
    if role == "UNSPECIFIED" and relative_role != role:
        hints["artifact_role_hint"] = relative_role
    for source, value in values:
        value = unquote(value)
        full_arxiv_spans = []
        for pattern in (_MODERN_TOKEN, _LEGACY_TOKEN):
            for match in pattern.finditer(value):
                if _valid_arxiv(match["base"]):
                    hints["arxiv"].append({"id": match["base"].lower(), "version": int(match["version"]) if match["version"] else None,
                                            "source": source, "raw": match[0]})
                    full_arxiv_spans.append(match.span())
        for match in _PARTIAL_TOKEN.finditer(value):
            if any(start <= match.start() < end for start, end in full_arxiv_spans):
                continue
            if _valid_arxiv("unknown/" + match["base"]):
                hints["legacy_arxiv_tail"].append({"tail": match["base"], "version": int(match["version"]) if match["version"] else None,
                                                  "source": source, "raw": match[0], "missing": "archive/category prefix"})
        doi_spans = []
        for match in _DOI_TOKEN.finditer(value):
            hints["doi"].append({"doi": match[0].lower(), "source": source, "raw": match[0]})
            doi_spans.append(match.span())
        for family, pattern in _SUFFIX_PATTERNS:
            for match in pattern.finditer(value):
                if any(start <= match.start() < end for start, end in doi_spans):
                    continue  # A complete DOI already supplies its namespace.
                # A bare number is never promoted to a publisher namespace.
                if family == "APS_STYLE_SHORT_SUFFIX" and not any(c.isalpha() for c in match[0]):
                    continue
                hints["doi_suffix"].append({"suffix": match[0].lower(), "family_hint": family, "source": source, "raw": match[0]})
    return hints


def _read_bounded(path: Path, max_bytes: int) -> bytes:
    if not path.is_file():
        raise ValueError(f"Input is not a regular file: {path.name}")
    if path.stat().st_size > max_bytes:
        raise ValueError(f"Input exceeds byte limit: {path.name}")
    with path.open("rb") as stream:
        data = stream.read(max_bytes + 1)
    if len(data) > max_bytes:
        raise ValueError(f"Input exceeds byte limit: {path.name}")
    return data


def _checked_string(value: Any, label: str, limits: ReconcileLimits, *, empty: bool = True) -> str:
    if not isinstance(value, str) or not empty and not value.strip():
        raise ValueError(f"{label} must be a {'nonempty ' if not empty else ''}string")
    if len(value) > limits.max_field_chars or "\0" in value:
        raise ValueError(f"{label} exceeds field limit or contains a NUL character")
    return value


def _read_rows(data: bytes, limits: ReconcileLimits) -> tuple[list[dict[str, str]], list[str]]:
    try:
        reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
        headers = reader.fieldnames
        if not headers or len(headers) != len(set(headers)) or not {"Name", "Length", "RelativePath"}.issubset(headers):
            raise ValueError("CSV requires unique headers including Name, Length and RelativePath")
        for header in headers:
            _checked_string(header, "CSV header", limits, empty=False)
        rows = []
        for number, row in enumerate(reader, 1):
            if number > limits.max_rows:
                raise ValueError("CSV exceeds row limit")
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"CSV data row {number} has a different number of fields than its headers")
            for key, value in row.items():
                _checked_string(value, f"CSV data row {number} {key}", limits)
            for key in ("Name", "RelativePath"):
                _checked_string(row[key], f"CSV data row {number} {key}", limits, empty=False)
            if not re.fullmatch(r"[0-9]{1,19}", row["Length"]) or int(row["Length"]) > 2**63 - 1:
                raise ValueError(f"CSV data row {number} Length must be a nonnegative 64-bit integer")
            rows.append(row)
        return rows, headers
    except (UnicodeError, csv.Error) as exc:
        raise ValueError(f"Invalid UTF-8 CSV: {exc}") from exc


def _catalog_records(data: bytes, limits: ReconcileLimits, *, records_array: bool = False) -> list[dict[str, Any]]:
    def reject_constant(value: str) -> None:
        raise ValueError(f"Nonfinite JSON constant: {value}")

    def finite_float(value: str) -> float:
        result = float(value)
        if not math.isfinite(result):
            raise ValueError("JSON number exceeds finite float range")
        return result

    try:
        catalog = json.loads(data.decode("utf-8-sig"), parse_constant=reject_constant, parse_float=finite_float)
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise ValueError("Invalid UTF-8 catalog JSON") from exc
    if records_array:
        if not isinstance(catalog, list):
            raise ValueError("Catalog must be a top-level list of records")
        papers = catalog
    else:
        if not isinstance(catalog, dict) or not isinstance(catalog.get("papers"), list):
            raise ValueError("Catalog must be an object with a papers list")
        papers = catalog["papers"]
    if len(papers) > limits.max_catalog_records:
        raise ValueError("Catalog exceeds record limit")
    records = []
    for index, paper in enumerate(papers, 1):
        if not isinstance(paper, dict):
            raise ValueError(f"Catalog record {index} must be an object")
        _checked_string(paper.get("id"), f"Catalog record {index} id", limits, empty=False)
        for key in ("arxiv", "doi", "title", "url", "fulltextUrl"):
            if paper.get(key) is not None:
                _checked_string(paper[key], f"Catalog record {index} {key}", limits)
        aliases = [] if paper.get("aliases") is None else paper["aliases"]
        if not isinstance(aliases, list) or len(aliases) > limits.max_aliases_per_record:
            raise ValueError(f"Catalog record {index} has invalid or excessive aliases")
        for alias in aliases:
            _checked_string(alias, f"Catalog record {index} alias", limits, empty=False)
        arxiv, dois, versions, issues = [], [], [], []
        values = [(key, paper.get(key) or "") for key in ("id", "arxiv", "doi")]
        values += [(f"aliases[{n}]", alias) for n, alias in enumerate(aliases)]
        for source, value in values:
            arxiv_id = _arxiv_exact(value) if source != "doi" else None
            doi = _doi_exact(value) if source != "arxiv" else None
            if source == "arxiv" and value and not arxiv_id:
                issues.append("INVALID_TYPED_ARXIV_FIELD")
            if source == "doi" and value and not doi:
                issues.append("INVALID_TYPED_DOI_FIELD")
            if arxiv_id:
                arxiv.append({"source": source, "raw": value, "id": arxiv_id[0], "version": arxiv_id[1]})
            if doi:
                dois.append({"source": source, "raw": value, "doi": doi})
        for source in ("url", "fulltextUrl"):
            value = paper.get(source) or ""
            arxiv_id, doi = _url_identifiers(value)
            if arxiv_id:
                arxiv.append({"source": source, "raw": value, "id": arxiv_id[0], "version": arxiv_id[1]})
            if doi:
                dois.append({"source": source, "raw": value, "doi": doi})
        for item in arxiv:
            if item["version"] is not None:
                versions.append({"source": item["source"], "raw": item["raw"], "id": item["id"], "version": item["version"]})
        bases = sorted({item["id"] for item in arxiv})
        raw_version = paper.get("arxivVersion")
        if raw_version is not None and (isinstance(raw_version, bool) or not isinstance(raw_version, (str, int))):
            raise ValueError(f"Catalog record {index} arxivVersion must be a string, integer or null")
        valid_version = (isinstance(raw_version, int) and not isinstance(raw_version, bool) and 1 <= raw_version <= 999_999
                         or isinstance(raw_version, str) and re.fullmatch(r"v?[1-9]\d{0,5}", raw_version, re.I))
        if raw_version is not None and raw_version != "":
            if isinstance(raw_version, str):
                _checked_string(raw_version, f"Catalog record {index} arxivVersion", limits)
            if valid_version and len(bases) == 1:
                versions.append({"source": "arxivVersion", "raw": raw_version, "id": bases[0], "version": int(str(raw_version).lower().lstrip("v"))})
            else:
                issues.append("ARXIV_VERSION_INVALID_OR_WITHOUT_UNIQUE_BASE")
        if len(bases) > 1:
            issues.append("MULTIPLE_ARXIV_BASES_IN_RECORD")
        if len({item["doi"] for item in dois}) > 1:
            issues.append("MULTIPLE_DOIS_IN_RECORD")
        if any(len({item["version"] for item in versions if item["id"] == base}) > 1 for base in bases):
            issues.append("CONFLICTING_ARXIV_VERSIONS")
        records.append({"catalog_row": index, "paper": paper, "aliases": aliases, "arxiv": arxiv,
                        "dois": dois, "versions": versions, "issues": issues})
    return records


def inspect_catalog_bytes(data: bytes, limits: ReconcileLimits | None = None, *,
                          records_array: bool = False) -> list[dict[str, Any]]:
    """Shared bounded metadata parser; associations are not verified identity or evidence."""
    limits = limits or ReconcileLimits()
    if not isinstance(data, bytes) or len(data) > limits.max_catalog_bytes:
        raise ValueError("Catalog bytes exceed limit or are not bytes")
    return _catalog_records(data, limits, records_array=records_array)


def _version_result(hints: dict[str, Any], record: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    bases = {entry["id"] for entry in record["arxiv"]}
    local = [entry for entry in hints["arxiv"] if entry["id"] in bases]
    for entry in hints["legacy_arxiv_tail"]:
        for base in sorted(bases):
            if "/" in base and base.rsplit("/", 1)[1] == entry["tail"]:
                local.append({**entry, "id": base, "basis": "PARTIAL_ARCHIVELESS_HINT"})
    relevant_bases = {entry["id"] for entry in local}
    catalog = [entry for entry in record["versions"] if not relevant_bases or entry["id"] in relevant_bases]
    evidence = {"scope": "EXPLICIT_ARXIV_METADATA_ONLY", "local": local, "catalog": catalog}
    if len(relevant_bases) > 1:
        return "CONFLICT", evidence
    local_versions = {entry["version"] for entry in local if entry["version"] is not None}
    catalog_versions = {entry["version"] for entry in catalog}
    if len(local_versions) > 1 or len(catalog_versions) > 1:
        return "CONFLICT", evidence
    if not local_versions or not catalog_versions:
        return "UNKNOWN", evidence
    local_version, catalog_version = next(iter(local_versions)), next(iter(catalog_versions))
    return ("SAME" if local_version == catalog_version else "LOCAL_NEWER" if local_version > catalog_version else "LOCAL_OLDER"), evidence


def _record_summary(record: dict[str, Any], evidence: list[dict[str, Any]], hints: dict[str, Any]) -> dict[str, Any]:
    paper = record["paper"]
    version, version_evidence = _version_result(hints, record)
    return {"catalog_row": record["catalog_row"], **{key: paper.get(key) for key in ("id", "title", "arxiv", "arxivVersion", "doi", "url", "fulltextUrl")},
            "aliases": record["aliases"], "match_evidence": evidence, "catalog_identifier_issues": record["issues"],
            "version_status": version, "version_evidence": version_evidence,
            "fulltext_link_status": "LINK_RECORDED" if paper.get("fulltextUrl") else "NO_LINK_RECORDED"}


def reconcile_paper_index(
    csv_path: str | Path, catalog_path: str | Path, *, limits: ReconcileLimits | None = None,
    catalog_repository: str | None = None, catalog_commit: str | None = None,
    catalog_repo_path: str | None = None, catalog_blob: str | None = None,
    index_label: str | None = None,
) -> dict[str, Any]:
    """Return a deterministic report without reading any path named inside the CSV.

    Pins are caller-supplied provenance; this offline function does not resolve Git
    commits. Input-document hashes identify CSV/catalog bytes, not paper bytes.
    Title candidates use exact normalized complete titles, never fuzzy promotion.
    """
    limits = ReconcileLimits() if limits is None else limits
    if not isinstance(limits, ReconcileLimits):
        raise ValueError("limits must be a ReconcileLimits instance")
    csv_path, catalog_path = Path(csv_path), Path(catalog_path)
    csv_bytes = _read_bounded(csv_path, limits.max_csv_bytes)
    catalog_bytes = _read_bounded(catalog_path, limits.max_catalog_bytes)
    rows, headers = _read_rows(csv_bytes, limits)
    records = _catalog_records(catalog_bytes, limits)
    provenance = {"repository": catalog_repository, "commit": catalog_commit,
                  "path": catalog_repo_path, "blob": catalog_blob, "verification": "CALLER_SUPPLIED_NOT_RESOLVED_BY_RECONCILER"}
    for key, value in provenance.items():
        if value is not None:
            _checked_string(value, f"Provenance {key}", limits)
    if index_label is not None:
        _checked_string(index_label, "index_label", limits)

    indexes: dict[str, Any] = {kind: defaultdict(set) for kind in ("arxiv", "doi", "doi_suffix", "legacy_arxiv_tail", "title")}
    for number, record in enumerate(records):
        for entry in record["arxiv"]:
            indexes["arxiv"][entry["id"]].add(number)
            if "/" in entry["id"]:
                indexes["legacy_arxiv_tail"][entry["id"].rsplit("/", 1)[1]].add(number)
        for entry in record["dois"]:
            indexes["doi"][entry["doi"]].add(number)
            indexes["doi_suffix"][entry["doi"].split("/", 1)[1]].add(number)
        title = _title_key(record["paper"].get("title") or "")
        if title:
            indexes["title"][title].add(number)

    output = []
    association_count = 0
    for number, row in enumerate(rows, 1):
        hints = _local_hints(row)
        evidence_by_record: dict[int, list[dict[str, Any]]] = defaultdict(list)
        lanes = {"exact": set(), "suffix": set(), "partial": set()}
        for kind, key, lane, basis in (("arxiv", "id", "exact", "EXACT_ARXIV_BASE"), ("doi", "doi", "exact", "EXACT_FULL_DOI"),
                                     ("doi_suffix", "suffix", "suffix", "DOI_SUFFIX_ONLY"),
                                     ("legacy_arxiv_tail", "tail", "partial", "LEGACY_TAIL_WITHOUT_ARCHIVE")):
            for hint in hints[kind]:
                for record_number in sorted(indexes[kind].get(hint[key], set())):
                    association_count += 1
                    if association_count > limits.max_associations:
                        raise ValueError("Reconciliation exceeds association limit; no ambiguous evidence was silently truncated")
                    lanes[lane].add(record_number)
                    record = records[record_number]
                    fields = record["arxiv"] if kind in ("arxiv", "legacy_arxiv_tail") else record["dois"]
                    relevant = [entry for entry in fields if (entry.get("id") == hint[key] if kind == "arxiv" else
                                entry.get("doi") == hint[key] if kind == "doi" else
                                entry.get("doi", "").split("/", 1)[-1] == hint[key] if kind == "doi_suffix" else
                                entry.get("id", "").rsplit("/", 1)[-1] == hint[key])]
                    evidence_by_record[record_number].append({"basis": basis, "local": hint, "catalog": relevant})
        matched = lanes["exact"] | lanes["suffix"] | lanes["partial"]
        reasons = []
        local_conflict = len({entry["id"] for entry in hints["arxiv"]}) > 1 or len({entry["doi"] for entry in hints["doi"]}) > 1
        if local_conflict:
            status = "IDENTIFIER_CONFLICT"
            reasons.append("Filename fields contain multiple distinct complete identifiers of the same kind.")
        elif len(matched) > 1:
            status = "AMBIGUOUS"
            reasons.append("Identifier evidence points to multiple catalog records; no alias or record was collapsed.")
        elif lanes["exact"]:
            status = "MATCHED_METADATA"
            reasons.append("A complete filename identifier matches catalog metadata; local PDF identity is unverified.")
        elif lanes["suffix"]:
            status = "DOI_SUFFIX_CANDIDATE"
            reasons.append("A distinctive filename suffix has one catalog match; the filename does not supply the full DOI namespace.")
        elif lanes["partial"]:
            status = "PARTIAL_IDENTIFIER_HINT"
            reasons.append("A legacy arXiv number has one catalog candidate, but the filename omits its archive/category prefix.")
        else:
            status = "UNMATCHED"
            reasons.append("No supported identifier association was found in this pinned catalog.")
        summaries = [_record_summary(records[index], evidence_by_record[index], hints) for index in sorted(matched)]
        if len(matched) == 1 and not local_conflict:
            record = records[next(iter(matched))]
            for hint_kind, hint_key, record_key in (("arxiv", "id", "arxiv"), ("doi", "doi", "dois")):
                complete = {hint[hint_key] for hint in hints[hint_kind]}
                catalog_values = {entry[hint_key] for entry in record[record_key]}
                unresolved = complete - catalog_values
                if unresolved:
                    if catalog_values:
                        status = "IDENTIFIER_CONFLICT"
                        reasons.append(f"A complete local {hint_kind} identifier disagrees with this record's explicit {hint_kind} metadata.")
                    elif status != "IDENTIFIER_CONFLICT":
                        status = "UNRESOLVED_IDENTIFIER"
                        reasons.append(f"A complete local {hint_kind} identifier cannot be checked because the associated record has no typed {hint_kind} identifier.")
        if status == "MATCHED_METADATA" and any(summary["catalog_identifier_issues"] for summary in summaries):
            status = "IDENTIFIER_CONFLICT"
            reasons.append("The matching catalog record has conflicting or unscoped explicit identifier/version metadata.")
        title_candidates = []
        title = hints["normalized_title"]
        if not matched and not local_conflict and len(title) >= 20 and len(title.split()) >= 4:
            title_matches = indexes["title"].get(title, set())
            association_count += len(title_matches)
            if association_count > limits.max_associations:
                raise ValueError("Reconciliation exceeds association limit; no title candidates were silently truncated")
            title_candidates = [_record_summary(records[index], [{"basis": "NORMALIZED_COMPLETE_TITLE_ONLY", "normalized_title": title}], hints)
                                for index in sorted(title_matches)]
            if title_candidates:
                status = "TITLE_CANDIDATES_ONLY"
                reasons = ["Normalized complete titles agree; title text alone never confirms identity."]
        version_status = summaries[0]["version_status"] if len(summaries) == 1 else "UNKNOWN"
        if local_conflict:
            version_status = "CONFLICT"
        if hints["artifact_role_hint"] != "UNSPECIFIED":
            reasons.append("The artifact-role label is only a filename hint; it does not establish that this file is the main paper.")
        output.append({"row_number": number, "original": row, "reported_size_bytes": int(row["Length"]),
                       "identifier_hints": hints, "identity_status": status, "catalog_matches": summaries,
                       "match_basis": sorted({entry["basis"] for summary in summaries + title_candidates for entry in summary["match_evidence"]}),
                       "title_candidates": title_candidates, "version_status": version_status, "reasons": reasons,
                       "byte_identity": "NOT_VERIFIED", "fulltext_status": "NOT_READ", "scientific_status": "NOT_ASSESSED",
                       "evaluation_split": "UNASSIGNED"})
    by_status = dict(sorted(Counter(row["identity_status"] for row in output).items()))
    by_version = dict(sorted(Counter(row["version_status"] for row in output).items()))
    return {"schema": "sdbes.paper-index-reconciliation.v1", "status": "METADATA_RECONCILIATION_ONLY",
            "inputs": {"index": {"name": csv_path.name, "label": index_label, "sha256": hashlib.sha256(csv_bytes).hexdigest(),
                                  "bytes": len(csv_bytes), "headers": headers},
                       "catalog": {"name": catalog_path.name, "sha256": hashlib.sha256(catalog_bytes).hexdigest(),
                                    "bytes": len(catalog_bytes), "provenance": provenance}},
            "limits": vars(limits), "counts": {"input_rows": len(rows), "catalog_records": len(records), "association_edges": association_count,
                "by_identity_status": by_status, "by_version_status": by_version,
                "distinct_catalog_records_exactly_associated": len({match["catalog_row"] for row in output if row["identity_status"] == "MATCHED_METADATA" for match in row["catalog_matches"]})},
            "interpretation": ["Every input row is preserved, including versions, named copies, references and supplements.",
                "MATCHED_METADATA is an exact identifier association, not validated local document identity.",
                "Suffix-only, archive-less and title associations are candidates even when unique in this catalog.",
                "Catalog aliases and duplicate records are not collapsed; ambiguous associations require review.",
                "Complete identifiers are checked jointly; contradictory or uncheckable additional identifiers prevent a clean metadata match.",
                "SAME/LOCAL_NEWER/LOCAL_OLDER compare explicit arXiv version metadata only; absence is UNKNOWN.",
                "CSV Length values are reported metadata. Equal sizes do not establish identical bytes.",
                "Input hashes cover the CSV and catalog, never the PDFs. No paper bytes or links are opened.",
                "A recorded fulltext URL is a link, not evidence of cached bytes, review, correctness or acceptance.",
                "Unmatched means absent from supported matching in this snapshot, not absent from all Observatory history."],
            "records": output, "scientific_promotions": 0, "source_mutations": 0}
