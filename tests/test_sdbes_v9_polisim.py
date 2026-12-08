import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from sdbes.v9_admission import _git_blob
from sdbes.v9_observatory import restore_local
from sdbes.v9_polisim import read


A, B = "a" * 40, "b" * 40
BASE = "game/observatory/data/"
PAPERS = BASE + "discovered_online.json"
GATES = BASE + "quality_gates.json"
DATASETS = BASE + "official_datasets.json"
REPOS = BASE + "repositories.json"
EXTRA = BASE + "discovery_scholar.json"
RULE = {"schemaVersion": 1, "defaultTier": "U", "tiers": {"U": {"label": "Unreviewed discovery"}}}
PAPER = {"id": "crossref-1", "title": "Fiscal balances", "doi": "10.1111/pbaf.12386",
         "url": "https://doi.org/10.1111/pbaf.12386", "evidenceClass": "discovery",
         "status": "pending_review", "review": {"coefficientExtraction": "prohibited"},
         "discovery": {"provider": "crossref", "relevanceScreen": {"classification": "methodologically_relevant"}}}
DATASET = {"id": "dataset-fred", "title": "Federal Reserve Economic Data", "status": "metadata_only"}
REPO = {"id": "example-archive", "title": "Statistical archive", "status": "metadata_only"}


def source_files(documents):
    result = {}
    for path, value in documents.items():
        raw = json.dumps(value).encode()
        result[path] = (raw, _git_blob(raw))
    return result


class PoliSimReadTests(unittest.TestCase):
    def setUp(self):
        self.pins = {A: source_files({PAPERS: [PAPER], GATES: RULE, DATASETS: [DATASET], REPOS: [REPO]})}

        def resolve(source, pin, previous_pin, required, optional):
            self.assertEqual(source["id"], "polisim")
            supplied = self.pins[pin]
            for path in required:
                if path not in supplied:
                    raise ValueError(f"Missing required path: {path}")
            return {path: supplied[path] for path in required + optional if path in supplied}

        replacement = patch("sdbes.v9_polisim.resolve_catalog_files", side_effect=resolve)
        self.resolver = replacement.start()
        self.addCleanup(replacement.stop)

    def test_paper_and_directory_delta_are_distinct(self):
        new_paper = dict(PAPER, id="crossref-2", doi="10.1000/example", url="https://doi.org/10.1000/example",
                         discovery={}, status="pending_review")
        gone = dict(PAPER, id="gone")
        self.pins[A].update(source_files({PAPERS: [PAPER, gone]}))
        self.pins[B] = source_files({
            PAPERS: [dict(PAPER, title="Revised fiscal balances"), new_paper], GATES: RULE,
            DATASETS: [dict(DATASET, title="Federal Reserve Economic Data (FRED)"),
                       {"id": "ilo", "title": "ILO statistics", "status": "metadata_only"}],
            REPOS: [],
        })
        report = read(B, A)
        self.assertEqual([call.args[1:3] for call in self.resolver.call_args_list], [(B, A), (A, None)])
        self.assertEqual(set(self.resolver.call_args_list[0].args[3]), {PAPERS, GATES})
        self.assertEqual(self.resolver.call_args_list[1].args[3], [])
        self.assertEqual(report["paper_counts"], {
            "current": 2, "added": 1, "changed": 1, "unchanged": 0, "missing": 1, "without_legacy_binding": 2})
        self.assertEqual(report["missing_paper_ids"], ["gone"])
        first, second = report["papers"]
        self.assertEqual((first["id"], first["change"], first["tier"]), ("crossref-1", "CHANGED_ROW", "U"))
        self.assertEqual(second["identifiers"], ["doi:10.1000/example"])
        self.assertEqual((second["change"], second["screen"]), ("NEW_SOURCE_ROW", None))
        self.assertEqual(report["upstream_screen_counts"], {"methodologically_relevant": 1, "unreported": 1})
        self.assertEqual(report["upstream_tier_counts"], {"U": 2})
        self.assertEqual(report["directories"]["official_datasets"], {
            "count": 2, "status_counts": {"metadata_only": 2}, "added_ids": ["ilo"],
            "changed_ids": ["dataset-fred"], "missing_ids": []})
        self.assertEqual(report["directories"]["repositories"]["missing_ids"], [REPO["id"]])
        self.assertEqual(report["scientific_promotions"], 0)

    def test_policy_only_change_has_its_own_pins(self):
        self.pins[B] = {**self.pins[A], **source_files({GATES: dict(RULE, promotionPrinciple="Refined policy")})}
        report = read(B, A)
        current = report["source_files"][GATES]
        self.assertEqual(current["blob"], self.pins[B][GATES][1])
        self.assertEqual(current["previous_blob"], self.pins[A][GATES][1])
        self.assertNotEqual(current["previous_blob"], current["blob"])
        self.assertEqual(report["paper_counts"]["unchanged"], 1)
        self.assertEqual(report["directories"]["official_datasets"]["changed_ids"], [])

    def test_directory_availability_and_new_catalog_are_explicit(self):
        self.pins[A] = source_files({REPOS: [REPO]})
        self.pins[B] = source_files({PAPERS: [PAPER], GATES: RULE, DATASETS: [DATASET],
                                     EXTRA: [{"id": "new-search-record"}]})
        report = read(B, A)
        self.assertEqual(report["source_files"][REPOS], {
            "availability": "missing_at_pin", "previous_blob": self.pins[A][REPOS][1]})
        self.assertNotIn("repositories", report["directories"])
        self.assertIsNone(report["source_files"][PAPERS]["previous_blob"])
        self.assertEqual(report["paper_counts"]["added"], 1)
        self.assertEqual(report["directories"]["official_datasets"]["added_ids"], [DATASET["id"]])
        self.assertEqual(report["additional_catalogs_awaiting_adapter_review"], [EXTRA])
        self.assertEqual(report["paper_counts"]["current"], 1)

    def test_replay_stages_papers_once_and_restores_original_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "papers.sqlite"
            first = read(A, stage_db=db)
            self.assertEqual(read(A, stage_db=db), first)
            with closing(sqlite3.connect(db)) as con:
                self.assertEqual(con.execute("SELECT COUNT(*) FROM obs_batches").fetchone(), (1,))
            restored = restore_local(db, first["paper_batch_id"])
            self.assertEqual(restored["candidates"][0]["upstream_record"], PAPER)
            self.assertEqual(restored["scientific_promotions"], 0)
            self.resolver.reset_mock()
            unchanged = read(A, A)
            self.resolver.assert_called_once()
            self.assertEqual(unchanged["paper_counts"]["unchanged"], 1)
            self.assertEqual(unchanged["paper_counts"]["changed"], 0)
            self.assertEqual(unchanged["directories"]["repositories"]["added_ids"], [])
            self.assertNotIn("paper_batch_id", unchanged)

    def test_changed_schema_or_invalid_directory_stops_before_staging(self):
        malformed = [(GATES, []), (GATES, dict(RULE, schemaVersion=True)),
                     (GATES, dict(RULE, defaultTier="Z")),
                     (PAPERS, [dict(PAPER, discovery="crossref")]),
                     (PAPERS, [dict(PAPER, discovery={"relevanceScreen": []})]),
                     (PAPERS, [dict(PAPER, discovery={"relevanceScreen": {"classification": {}}})]),
                     (DATASETS, {}), (DATASETS, [DATASET, DATASET]), (DATASETS, [dict(DATASET, title="")])]
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "papers.sqlite"
            for path, bad in malformed:
                with self.subTest(path=path, bad=bad):
                    self.pins[B] = {**self.pins[A], **source_files({path: bad})}
                    with self.assertRaises(ValueError):
                        read(B, A, db)
                    self.assertFalse(db.exists())
            for missing in [PAPERS, GATES]:
                with self.subTest(missing=missing):
                    self.pins[B] = {path: value for path, value in self.pins[A].items() if path != missing}
                    with self.assertRaisesRegex(ValueError, "Missing required path"):
                        read(B, A, db)
                    self.assertFalse(db.exists())


if __name__ == "__main__":
    unittest.main()
