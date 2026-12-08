import json
import sqlite3
import tempfile
from pathlib import Path
from contextlib import closing
import unittest

from sdbes.corpus_reconcile import ReconcileLimits
from sdbes.v9_observatory import observe, delta, stage_local, restore_local

A = "a" * 40
B = "b" * 40


def snapshot(rows, commit=A, source="physics"):
    return observe(json.dumps({"papers": rows}).encode(), source, commit)


class ObservatoryTests(unittest.TestCase):
    def test_polisim_preserves_unreviewed_discovery_and_replays_delta(self):
        row = {
            "id": "crossref-d480087c5bc7", "title": "Is the Rising US Debt Sustainable",
            "evidenceClass": "discovery", "status": "pending_review", "doi": "10.1111/pbaf.12386",
            "url": "https://doi.org/10.1111/pbaf.12386",
            "review": {"bibliographic": False, "methodology": False, "mapping": False,
                       "coefficientExtraction": "prohibited"},
            "discovery": {"provider": "crossref", "observedOn": "2026-12-07",
                          "relevanceScreen": {"classification": "methodologically_relevant"}},
        }
        source = json.dumps([row]).encode()
        old = observe(source, "polisim", A, ReconcileLimits(max_catalog_bytes=len(source)))
        candidate, = delta(old)["candidates"]
        self.assertEqual(candidate["identity_candidates"], ["doi:10.1111/pbaf.12386"])
        self.assertEqual(candidate["upstream_record"], row)
        self.assertEqual(candidate["upstream_quality_tier"], "U")
        self.assertEqual(candidate["assessment_status"], "NOT_ASSESSED")
        self.assertFalse(candidate["scientific_promotion"])
        self.assertEqual(delta(old, old)["candidates"], [])

        reviewed = dict(row, status="reviewed", qualityTier="B")
        next_snapshot = observe(json.dumps([reviewed]).encode(), "polisim", B)
        change, = delta(next_snapshot, old)["candidates"]
        self.assertEqual(change["change"], "CHANGED_ROW")
        self.assertEqual(change["source_record_id"], row["id"])
        self.assertEqual(change["upstream_quality_tier"], "B")
        self.assertFalse(change["scientific_promotion"])

    def test_polisim_collisions_and_source_format(self):
        row = {"id": "local-1", "title": "Candidate", "evidenceClass": "discovery",
               "status": "pending_review", "url": "https://arxiv.org/abs/2610.12345v2"}
        other = dict(row, id="local-2")
        data = json.dumps([row, other]).encode()
        result = observe(data, "polisim", A)
        self.assertEqual(result["records"]["local-1"]["arxiv_versions"], [("2610.12345", 2)])
        self.assertEqual(result["identity_collisions"], {"arxiv:2610.12345": ["local-1", "local-2"]})
        null_tier = observe(json.dumps([dict(row, qualityTier=None)]).encode(), "polisim", A)
        self.assertEqual(null_tier["records"]["local-1"]["upstream_quality_tier"], "U")
        for bad_input in ({"papers": [row]}, [row, row], [dict(row, evidenceClass="official_data")],
                          [dict(row, status=None)], [dict(row, qualityTier={})],
                          [dict(row, qualityTier="")], [dict(row, qualityTier="unpublished")]):
            with self.subTest(bad_input=bad_input), self.assertRaises(ValueError):
                observe(json.dumps(bad_input).encode(), "polisim", A)
        with self.assertRaises(ValueError):
            observe(data, "polisim", A, ReconcileLimits(max_catalog_records=1))
        with self.assertRaises(ValueError):
            observe(data, "polisim", A, ReconcileLimits(max_catalog_bytes=len(data) - 1))
        with self.assertRaises(ValueError):
            observe(data, "dbe-physics", A)

    def test_unbound_is_staged_without_assessment(self):
        p = {"id": "x", "title": "Foundation", "claimIds": [], "confidence": 99}
        d = delta(snapshot([p]))
        self.assertEqual(d["counts"]["without_legacy_binding"], 1)
        self.assertEqual(d["candidates"][0]["catalog_target"], "UNCLASSIFIED")
        self.assertEqual(d["candidates"][0]["assessment_status"], "NOT_ASSESSED")
        self.assertEqual(d["scientific_promotions"], 0)
        self.assertEqual(d["cursor_status"], "PREVIEW_NOT_ACKNOWLEDGED")

    def test_delta_and_removal(self):
        old = snapshot([{"id": "a"}, {"id": "b", "title": "old"}, {"id": "c"}])
        new = snapshot([{"id": "b", "title": "new"}, {"id": "c"}, {"id": "d"}], B)
        d = delta(new, old)
        self.assertEqual([d["counts"][k] for k in ("added", "changed", "unchanged", "missing")], [1, 1, 1, 1])
        self.assertEqual(d["missing_source_ids"], ["a"])
        self.assertEqual(old["records"]["a"]["upstream_record"]["id"], "a")
        self.assertEqual(len(d["candidates"]), 2)
        self.assertEqual(delta(new, new)["candidates"], [])

    def test_row_key_order_does_not_create_change(self):
        old = snapshot([{"id": "a", "title": "test"}])
        new = snapshot([{"title": "test", "id": "a"}], B)
        self.assertEqual(delta(new, old)["counts"]["unchanged"], 1)

    def test_same_pin_different_bytes_fails(self):
        with self.assertRaises(ValueError):
            delta(snapshot([{"id": "a"}]), snapshot([{"id": "b"}]))

    def test_cross_source_comparison_fails(self):
        with self.assertRaises(ValueError):
            delta(snapshot([], B, "math"), snapshot([]))

    def test_shared_identity_is_not_merged(self):
        rows = [{"id": "x", "arxiv": "2610.12345", "arxivVersion": "v1"},
                {"id": "y", "arxiv": "2610.12345", "arxivVersion": "v2"}]
        d = delta(snapshot(rows))
        self.assertEqual(d["identity_collisions"], {"arxiv:2610.12345": ["x", "y"]})
        self.assertEqual(len(d["candidates"]), 2)
        self.assertTrue(all("SHARED_IDENTIFIER_WITH_OTHER_SOURCE_ROW" in x["identity_issues"]
                            for x in d["candidates"]))

    def test_invalid_inputs_fail_closed(self):
        with self.assertRaises(ValueError):
            snapshot([{"id": "x"}, {"id": "x"}])
        with self.assertRaises(ValueError):
            snapshot([], "latest")
        with self.assertRaises(ValueError):
            observe(b'{"papers":[{"id":"x"}]}', "physics", A,
                    ReconcileLimits(max_catalog_bytes=5))
        with self.assertRaises(ValueError):
            observe(b'{"papers":null}', "physics", A)

    def test_tampered_row_rejected(self):
        s = snapshot([{"id": "x"}])
        s["records"]["x"]["upstream_record"]["title"] = "changed"
        with self.assertRaises(ValueError):
            delta(s)



class LocalStageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "observatory.sqlite"
        self.a = b'{"papers":[{"id":"a"}]}'
        self.b = b'{"papers":[{"id":"a"},{"id":"b"}]}'

    def counts(self):
        with closing(sqlite3.connect(self.path)) as db:
            return [db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
                    for table in ("obs_snapshots", "obs_pins", "obs_batches")]

    def test_replay_and_restore(self):
        stage_local(self.path, self.a, "physics", A)
        r = stage_local(self.path, self.b, "physics", B, previous_data=self.a, previous_commit=A)
        self.assertEqual(stage_local(self.path, self.b, "physics", B,
                                     previous_data=self.a, previous_commit=A), r)
        self.assertEqual(self.counts(), [2, 2, 2])
        d = restore_local(self.path, r["batch_id"])
        self.assertEqual(d["candidates"][0]["source_record_id"], "b")
        self.assertEqual(d["scientific_promotions"], 0)
        self.assertEqual(r["cursor_status"], "STAGED_NOT_ACKNOWLEDGED")

    def test_identical_bytes_new_commit(self):
        stage_local(self.path, self.a, "physics", A)
        r = stage_local(self.path, self.a, "physics", B, previous_data=self.a, previous_commit=A)
        self.assertEqual(self.counts(), [1, 2, 2])
        self.assertEqual(restore_local(self.path, r["batch_id"])["candidates"], [])

    def test_conflicting_pin_rollback(self):
        stage_local(self.path, self.a, "physics", A)
        with self.assertRaises(ValueError):
            stage_local(self.path, self.b, "physics", A)
        self.assertEqual(self.counts(), [1, 1, 1])

    def test_cap_rollback(self):
        r = stage_local(self.path, self.a, "physics", A, max_batches=1)
        with self.assertRaisesRegex(ValueError, "STAGING_CAP_EXHAUSTED"):
            stage_local(self.path, self.b, "physics", B, max_batches=1)
        with self.assertRaisesRegex(ValueError, "STAGING_CAP_EXHAUSTED"):
            stage_local(self.path, self.b, "physics", B, max_source_bytes=len(self.a))
        self.assertEqual(self.counts(), [1, 1, 1])
        self.assertEqual(stage_local(self.path, self.a, "physics", A, max_batches=1), r)

    def test_restore_corruption(self):
        r = stage_local(self.path, self.a, "physics", A)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("UPDATE obs_snapshots SET content=?", (self.b,))
        with self.assertRaises(ValueError):
            restore_local(self.path, r["batch_id"])
        with self.assertRaises(ValueError):
            stage_local(self.path, self.a, "physics", A)

    def test_sources_share_bytes_not_pins(self):
        stage_local(self.path, self.a, "physics", A)
        r = stage_local(self.path, self.a, "mathematics", A)
        self.assertEqual(self.counts(), [1, 2, 2])
        self.assertEqual(restore_local(self.path, r["batch_id"])["source_id"], "mathematics")

    def test_removal_preserved(self):
        r = stage_local(self.path, self.a, "physics", B, previous_data=self.b, previous_commit=A)
        self.assertEqual(restore_local(self.path, r["batch_id"])["missing_source_ids"], ["b"])
        self.assertEqual(self.counts(), [2, 2, 1])

    def test_invalid_caps_and_incomplete_previous(self):
        for cap in (0, -1, True, 1.5):
            with self.assertRaises(ValueError):
                stage_local(self.path, self.a, "physics", A, max_batches=cap)
        with self.assertRaises(ValueError):
            stage_local(self.path, self.a, "physics", A, previous_commit=B)
        self.assertFalse(self.path.exists())


if __name__ == "__main__":
    unittest.main()
