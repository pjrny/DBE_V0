"""Boundary tests use synthetic catalog metadata, never PDF truth labels."""

import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

from sdbes.corpus_reconcile import ReconcileLimits, reconcile_paper_index


def inputs(tmp_path, names, papers):
    index = tmp_path / "index.csv"
    with index.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["Name", "Length", "RelativePath"])
        writer.writeheader()
        for name in names:
            writer.writerow(name if isinstance(name, dict) else {"Name": name, "Length": "1200", "RelativePath": name})
    catalog = tmp_path / "catalog.json"
    catalog.write_text(json.dumps({"papers": papers}), encoding="utf-8")
    return index, catalog


def test_versions_copies_and_same_sizes_remain_separate(tmp_path):
    paths = inputs(tmp_path, ["2611.21086v1.pdf", "2611.21086v2.pdf", "2611.21086v2 (1).pdf", "2611.21086v3.pdf", "2611.21086.pdf"],
                   [{"id": "tempo", "arxiv": "2611.21086", "arxivVersion": "v2", "fulltextUrl": "https://arxiv.org/pdf/2611.21086v2"}])
    report = reconcile_paper_index(*paths)
    rows = report["records"]
    assert len(rows) == 5
    assert [r["row_number"] for r in rows] == [1, 2, 3, 4, 5]
    assert [r["version_status"] for r in rows] == ["LOCAL_OLDER", "SAME", "SAME", "LOCAL_NEWER", "UNKNOWN"]
    assert all(r["identity_status"] == "MATCHED_METADATA" for r in rows)
    assert rows[2]["identifier_hints"]["copy_label_hint"] == "1"
    assert all(r["byte_identity"] == "NOT_VERIFIED" and r["fulltext_status"] == "NOT_READ" for r in rows)
    assert all(r["catalog_matches"][0]["fulltext_link_status"] == "LINK_RECORDED" for r in rows)
    assert report["counts"]["distinct_catalog_records_exactly_associated"] == 1
    assert report["source_mutations"] == report["scientific_promotions"] == 0


@pytest.mark.parametrize("field,value", [
    ("id", "2611.21086"), ("arxiv", "2611.21086v2"),
    ("aliases", ["old-label", "2611.21086"]),
    ("url", "https://arxiv.org/abs/2611.21086v2"),
    ("fulltextUrl", "https://arxiv.org/pdf/2611.21086v2.pdf"),
])
def test_named_ids_resolve_through_typed_identifier_fields(tmp_path, field, value):
    paper = {"id": "named-id", field: value}
    paths = inputs(tmp_path, ["2611.21086v1.pdf"], [paper])
    row = reconcile_paper_index(*paths)["records"][0]
    assert row["identity_status"] == "MATCHED_METADATA"
    assert row["catalog_matches"][0]["id"] == paper["id"]
    assert row["catalog_matches"][0]["aliases"] == paper.get("aliases", [])
    assert row["match_basis"] == ["EXACT_ARXIV_BASE"]


def test_arbitrary_text_and_untrusted_url_hosts_are_not_identifier_fields(tmp_path):
    paths = inputs(tmp_path, ["2611.21086v1.pdf"], [{"id": "named-id", "title": "See 2611.21086 for details",
        "url": "https://arxiv.org.example.com/abs/2611.21086", "fulltextUrl": "https://example.com/pdf/2611.21086"}])
    row = reconcile_paper_index(*paths)["records"][0]
    assert row["identity_status"] == "UNMATCHED"
    assert row["catalog_matches"] == []


@pytest.mark.parametrize("paper,name", [
    ({"id": "one", "doi": "2611.21086"}, "2611.21086v1.pdf"),
    ({"id": "one", "arxiv": "10.1103/3bpt-f9pd"}, "3bpt-f9pd.pdf"),
])
def test_catalog_typed_fields_cannot_change_identifier_namespace(tmp_path, paper, name):
    paths = inputs(tmp_path, [name], [paper])
    row = reconcile_paper_index(*paths)["records"][0]
    assert row["identity_status"] == "UNMATCHED"
    assert row["catalog_matches"] == []


@pytest.mark.parametrize("doi,status", [
    ("10.1038/s41586-023-05954-4", "IDENTIFIER_CONFLICT"),
    (None, "UNRESOLVED_IDENTIFIER"),
    ("10.1038/s41586-021-04301-9", "MATCHED_METADATA"),
])
def test_complete_cross_kind_identifiers_must_agree(tmp_path, doi, status):
    paths = inputs(tmp_path, ["2610.13880v2 10.1038%2Fs41586-021-04301-9.pdf"],
                   [{"id": "one", "arxiv": "2610.13880", "doi": doi}])
    row = reconcile_paper_index(*paths)["records"][0]
    assert row["identity_status"] == status
    assert len(row["identifier_hints"]["doi"]) == 1


def test_unknown_and_conflicting_explicit_versions_are_not_defaulted(tmp_path):
    paths = inputs(tmp_path, ["2611.21086v1.pdf", "2611.21087v1.pdf", "2611.21087.pdf"], [
        {"id": "2611.21086"},
        {"id": "2611.21087", "arxivVersion": "v1", "fulltextUrl": "https://arxiv.org/pdf/2611.21087v2"},
    ])
    rows = reconcile_paper_index(*paths)["records"]
    assert rows[0]["version_status"] == "UNKNOWN"
    for row in rows[1:]:
        assert row["identity_status"] == "IDENTIFIER_CONFLICT"
        assert row["version_status"] == "CONFLICT"
        assert {v["version"] for v in row["catalog_matches"][0]["version_evidence"]["catalog"]} == {1, 2}


def test_conflicting_name_and_relative_filename_preserve_all_evidence(tmp_path):
    paths = inputs(tmp_path, [{"Name": "2611.21086v1.pdf", "Length": "1200", "RelativePath": "sub/2611.21087v2.pdf"}],
                   [{"id": "2611.21086"}, {"id": "2611.21087"}])
    row = reconcile_paper_index(*paths)["records"][0]
    assert row["identity_status"] == "IDENTIFIER_CONFLICT"
    assert row["version_status"] == "CONFLICT"
    assert [m["id"] for m in row["catalog_matches"]] == ["2611.21086", "2611.21087"]


def test_duplicate_catalog_records_and_aliases_are_not_collapsed(tmp_path):
    paths = inputs(tmp_path, ["2611.21086v1.pdf"], [
        {"id": "original", "arxiv": "2611.21086", "aliases": ["older-label"]},
        {"id": "copy", "aliases": ["2611.21086", "original"]},
        {"id": "original", "arxiv": "2611.21086"},
    ])
    row = reconcile_paper_index(*paths)["records"][0]
    assert row["identity_status"] == "AMBIGUOUS"
    assert [r["catalog_row"] for r in row["catalog_matches"]] == [1, 2, 3]
    assert [r["id"] for r in row["catalog_matches"]] == ["original", "copy", "original"]


def test_suffix_candidates_require_unique_catalog_association(tmp_path):
    paths = inputs(tmp_path, ["s41586-026-11299-5_reference.pdf", "3bpt-f9pd.pdf", "PhysRevX.4.011051.pdf", "062503_1_5.0204671.pdf"], [
        {"id": "nature", "doi": "10.1038/s41586-026-11299-5"},
        {"id": "aps", "doi": "10.1103/3bpt-f9pd"},
        {"id": "aps-long", "doi": "10.1103/PhysRevX.4.011051"},
        {"id": "aip", "doi": "10.1063/5.0204671"},
    ])
    rows = reconcile_paper_index(*paths)["records"]
    assert all(row["identity_status"] == "DOI_SUFFIX_CANDIDATE" for row in rows)
    assert all(row["match_basis"] == ["DOI_SUFFIX_ONLY"] for row in rows)
    assert rows[0]["identifier_hints"]["artifact_role_hint"] == "REFERENCE_NAMED"
    assert all(row["identifier_hints"]["doi"] == [] for row in rows)


def test_full_doi_keeps_namespace_while_shared_suffix_is_ambiguous(tmp_path):
    paths = inputs(tmp_path, ["3bpt-f9pd.pdf", "10.1103%2F3bpt-f9pd.pdf"], [
        {"id": "aps", "doi": "10.1103/3bpt-f9pd"}, {"id": "elsewhere", "doi": "10.9999/3bpt-f9pd"},
    ])
    rows = reconcile_paper_index(*paths)["records"]
    assert rows[0]["identity_status"] == "AMBIGUOUS"
    assert len(rows[0]["catalog_matches"]) == 2
    assert rows[1]["identity_status"] == "MATCHED_METADATA"
    assert rows[1]["catalog_matches"][0]["id"] == "aps"
    assert rows[1]["match_basis"] == ["EXACT_FULL_DOI"]


def test_legacy_tail_is_partial_even_when_unique(tmp_path):
    paths = inputs(tmp_path, ["9707021v1.pdf", "quant-ph%2F9707021v1.pdf"],
                   [{"id": "anyons", "arxiv": "quant-ph/9707021", "arxivVersion": "v2"}])
    rows = reconcile_paper_index(*paths)["records"]
    assert rows[0]["identity_status"] == "PARTIAL_IDENTIFIER_HINT"
    assert rows[0]["match_basis"] == ["LEGACY_TAIL_WITHOUT_ARCHIVE"]
    assert rows[0]["version_status"] == "LOCAL_OLDER"
    assert rows[0]["catalog_matches"][0]["version_evidence"]["local"][0]["basis"] == "PARTIAL_ARCHIVELESS_HINT"
    assert rows[1]["identity_status"] == "MATCHED_METADATA"


def test_legacy_tail_collisions_remain_ambiguous(tmp_path):
    paths = inputs(tmp_path, ["9707021v1.pdf"], [{"id": "one", "arxiv": "quant-ph/9707021"}, {"id": "two", "arxiv": "hep-th/9707021"}])
    row = reconcile_paper_index(*paths)["records"][0]
    assert row["identity_status"] == "AMBIGUOUS"
    assert len(row["catalog_matches"]) == 2


def test_numeric_and_opaque_names_do_not_acquire_namespaces(tmp_path):
    names = ["3434304.pdf", "3729326.pdf", "024402_1_online.pdf", "paper_028c9915903f5cb38abfae6cebb01a1b.pdf"]
    paths = inputs(tmp_path, names, [{"id": "acm", "doi": "10.1145/3434304"}, {"id": "pubmed", "doi": "10.9999/3729326"}])
    rows = reconcile_paper_index(*paths)["records"]
    assert all(r["identity_status"] == "UNMATCHED" for r in rows)
    assert all(not r["identifier_hints"]["arxiv"] and not r["identifier_hints"]["doi"] for r in rows)


def test_exact_normalized_titles_are_separate_candidates(tmp_path):
    paths = inputs(tmp_path, ["Traversable-wormhole-dynamics-on-a-quantum-processor.pdf", "Traversable-wormhole-dynamics.pdf"],
                   [{"id": "wormhole", "title": "Traversable wormhole dynamics on a quantum processor", "doi": "10.1038/example"}])
    rows = reconcile_paper_index(*paths)["records"]
    assert rows[0]["identity_status"] == "TITLE_CANDIDATES_ONLY"
    assert rows[0]["catalog_matches"] == []
    assert rows[0]["title_candidates"][0]["id"] == "wormhole"
    assert rows[1]["identity_status"] == "UNMATCHED"


def test_report_is_deterministic_and_reads_only_input_metadata(tmp_path):
    paths = inputs(tmp_path, [{"Name": "2611.21086v1.pdf", "Length": "1200", "RelativePath": "not-present/2611.21086v1.pdf"}],
                   [{"id": "2611.21086"}])
    before = [path.read_bytes() for path in paths]
    one = reconcile_paper_index(*paths, catalog_commit="a" * 40, catalog_repo_path="research/catalog.json")
    two = reconcile_paper_index(*paths, catalog_commit="a" * 40, catalog_repo_path="research/catalog.json")
    assert one == two
    assert [path.read_bytes() for path in paths] == before
    assert one["inputs"]["index"]["sha256"] == hashlib.sha256(before[0]).hexdigest()
    assert one["inputs"]["catalog"]["provenance"]["verification"] == "CALLER_SUPPLIED_NOT_RESOLVED_BY_RECONCILER"
    assert str(tmp_path) not in json.dumps(one)
    assert one["records"][0]["evaluation_split"] == "UNASSIGNED"


@pytest.mark.parametrize("limit", [
    {"max_csv_bytes": 3}, {"max_catalog_bytes": 3}, {"max_rows": 1}, {"max_catalog_records": 1}, {"max_field_chars": 10},
])
def test_bounded_inputs_fail_without_partial_promotion(tmp_path, limit):
    paths = inputs(tmp_path, ["2611.21086v1.pdf", "2611.21087v1.pdf"], [{"id": "2611.21086"}, {"id": "2611.21087"}])
    with pytest.raises(ValueError):
        reconcile_paper_index(*paths, limits=ReconcileLimits(**limit))


@pytest.mark.parametrize("text", [
    "Name,Length,RelativePath\npaper.pdf,-1,paper.pdf\n",
    "Name,Length,RelativePath\npaper.pdf,1200\n",
    "Name,Length,RelativePath\npaper.pdf,1200,paper.pdf,extra\n",
    "Name,Length,Name\npaper.pdf,1200,paper.pdf\n",
])
def test_malformed_csv_is_rejected(tmp_path, text):
    paths = inputs(tmp_path, [], [])
    paths[0].write_text(text)
    with pytest.raises(ValueError):
        reconcile_paper_index(*paths)


def test_invalid_limits_and_catalog_field_types_are_rejected(tmp_path):
    with pytest.raises(ValueError):
        ReconcileLimits(max_rows=True)
    paths = inputs(tmp_path, [], [{"id": "one", "arxivVersion": False}])
    with pytest.raises(ValueError):
        reconcile_paper_index(*paths)
    with pytest.raises(ValueError):
        reconcile_paper_index(*paths, limits=False)


@pytest.mark.parametrize("constant", ["NaN", "Infinity", "-Infinity", "1e9999"])
def test_nonfinite_json_is_rejected_even_in_unused_metadata(tmp_path, constant):
    paths = inputs(tmp_path, [], [])
    paths[1].write_text('{"papers": [], "unused": ' + constant + '}')
    with pytest.raises(ValueError, match="Invalid UTF-8 catalog JSON"):
        reconcile_paper_index(*paths)


def test_association_expansion_budget_fails_without_truncating_ambiguity(tmp_path):
    paths = inputs(tmp_path, ["2611.21086v1.pdf"] * 3,
                   [{"id": "one", "arxiv": "2611.21086"}, {"id": "two", "arxiv": "2611.21086"}])
    with pytest.raises(ValueError, match="association limit"):
        reconcile_paper_index(*paths, limits=ReconcileLimits(max_associations=4))


def test_cli_outputs_and_no_overwrite(tmp_path):
    paths = inputs(tmp_path, ["2611.21086v1.pdf"], [{"id": "2611.21086", "arxivVersion": "v1"}])
    script = Path(__file__).resolve().parents[1] / "scripts" / "reconcile_paper_index.py"
    output, table = tmp_path / "report.json", tmp_path / "report.csv"
    command = [sys.executable, str(script), *map(str, paths), "--output", str(output), "--csv-output", str(table)]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr
    assert json.loads(output.read_text())["records"][0]["version_status"] == "SAME"
    with table.open(newline="") as stream:
        row = next(csv.DictReader(stream))
    assert json.loads(row["catalog_ids"]) == ["2611.21086"]
    before = output.read_bytes(), table.read_bytes()
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    assert result.returncode == 2 and "already exists" in result.stderr
    assert (output.read_bytes(), table.read_bytes()) == before
    other_output = tmp_path / "other.json"
    command[command.index(str(output))] = str(other_output)
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    assert result.returncode == 2 and not other_output.exists()
