import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from sdbes.v9_reconstruction import advance, benchmark
from sdbes.v9_reconstruction_checkers import check


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/SDBES/data/v9_operational_demo/reconstruction.json"


class ReconstructionTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.db = self.directory / "test.sqlite3"

    def test_exact_checker_and_controls(self):
        def projection(axis, point, witness):
            return check("line_projection", {"axis": axis, "point": point},
                         {"domain": "rational_euclidean", "witness": witness})["status"]
        self.assertEqual(projection([1, 1], [1, 0], {"coefficient": [1, 2]}), "VERIFIED")
        self.assertEqual(projection([1, 1], [1, 0], {"coefficient": [1, 1]}), "REJECTED")
        self.assertEqual(projection([0, 0], [1, 0], {"vector": [0, 0]}), "OUT_OF_SCOPE")
        self.assertEqual(projection(None, [1, 0], {"vector": [0, 0]}), "UNRESOLVED")

        def subset(indices):
            return check("minimum_subset", {"weights": [-2, 3, 1], "target": 1},
                         {"domain": "finite_integer", "witness": {"indices": indices}})["status"]
        self.assertEqual(subset([2]), "VERIFIED")
        self.assertEqual(subset([0, 1]), "REJECTED")
        self.assertEqual(subset([2, 2]), "REJECTED")

    def test_full_vs_incremental_with_known_decisions(self):
        report = benchmark(SOURCE, self.directory / "demo")
        result = report["result"]
        self.assertEqual([s["state"] for s in report["slices"]],
                         ["CHECK_BUDGET_EXHAUSTED", "CHECK_BUDGET_EXHAUSTED", "COMPLETE", "COMPLETE"])
        self.assertEqual(result["mode_counts"]["full"]["calls"], 40)
        self.assertEqual(result["mode_counts"]["incremental"]["calls"], 19)
        compare = result["verified_revision_parity"]
        self.assertEqual(compare["baseline"], compare["restore-baseline"])
        self.assertEqual(compare["new-observation"]["families"]["line_projection"]["verified_routes"],
                         ["fit-alternative"])
        self.assertEqual(compare["baseline"]["families"]["minimum_subset"]["verified_routes"],
                         ["search-alternative", "search-first"])
        self.assertEqual(compare["withdrawn-target"]["joint"], "UNRESOLVED")
        self.assertEqual(compare["revised-weights"]["families"]["minimum_subset"]["verified_routes"],
                         ["search-alternative"])
        conn = sqlite3.connect(self.directory / "demo/reconstruction.sqlite3")
        try:
            protected = [json.loads(row[0]) for row in conn.execute("SELECT body FROM attempts")]
        finally:
            conn.close()
        self.assertEqual(len(protected), 80)
        self.assertEqual({r["receipt"]["status"] for r in protected},
                         {"VERIFIED", "REJECTED", "OUT_OF_SCOPE", "UNRESOLVED"})
        last_cost = report["slices"][-1]["resources"]
        self.assertEqual(last_cost["source_and_receipt_payload_bytes_written"], 0)
        self.assertEqual(last_cost["receipt_rows_restored"], 80)

    def test_process_interruption_rolls_back_and_restores_checked_work(self):
        start = advance(SOURCE, self.db, check_budget=2)
        self.assertEqual(start["cumulative_checker_calls"], 2)
        # Kill a separate process after a dirty write and before its SQLite commit.
        code = ("import os, sqlite3, sys; db=sqlite3.connect(sys.argv[1]); "
                "db.execute('BEGIN IMMEDIATE'); db.execute('DELETE FROM attempts'); os._exit(75)")
        self.assertEqual(subprocess.run([sys.executable, "-c", code, str(self.db)]).returncode, 75)
        retry = advance(SOURCE, self.db, check_budget=2)
        self.assertEqual(retry["tip"], start["tip"])
        self.assertEqual(retry["state"], "CHECK_BUDGET_EXHAUSTED")
        complete = advance(SOURCE, self.db, check_budget=59)
        self.assertEqual(complete["state"], "COMPLETE")

    def test_rejects_changed_source_and_tampered_certificate(self):
        advance(SOURCE, self.db, check_budget=2)
        other = self.directory / "source.json"
        other.write_bytes(SOURCE.read_bytes() + b" ")
        with self.assertRaisesRegex(ValueError, "source or checker changed"):
            advance(other, self.db, check_budget=4)
        conn = sqlite3.connect(self.db)
        with conn:
            conn.execute("UPDATE attempts SET body=? WHERE seq=0", (b"{}",))
        conn.close()
        with self.assertRaisesRegex(ValueError, "chain mismatch"):
            advance(SOURCE, self.db, check_budget=4)

    def test_wall_and_check_limits_preserve_unresolved_work(self):
        result = advance(SOURCE, self.db, check_budget=10, wall_budget_s=1e-12)
        self.assertEqual((result["state"], result["finished"]), ("WALL_BUDGET_EXHAUSTED", 0))
        result = advance(SOURCE, self.db, check_budget=0)
        self.assertEqual((result["state"], result["finished"]), ("CHECK_BUDGET_EXHAUSTED", 0))

    def test_storage_reservation_precedes_check_and_preserves_prior_rows(self):
        grant = SOURCE.stat().st_size + 1025
        capped = advance(SOURCE, self.db, check_budget=1024, storage_budget=grant)
        self.assertEqual((capped["state"], capped["finished"]), ("STORAGE_BUDGET_EXHAUSTED", 1))
        again = advance(SOURCE, self.db, check_budget=1024, storage_budget=grant)
        self.assertEqual(again["tip"], capped["tip"])
        self.assertEqual(again["cumulative_checker_calls"], 1)
        self.assertEqual(advance(SOURCE, self.db, check_budget=1024)["state"], "COMPLETE")


if __name__ == "__main__":
    unittest.main()
