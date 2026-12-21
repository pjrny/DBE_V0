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



class IncomingTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db = Path(self.tmp.name) / "incoming.sqlite"

    def test_pinned_delta_replay_and_no_admission(self):
        from unittest.mock import patch
        from sdbes.v9_admission import _git_blob
        from sdbes.v9_incoming import receive
        prior = b'{"papers":[{"id":"missing"},{"id":"x","arxiv":"2610.12345v1"}]}'
        current = b'{"papers":[{"id":"x","arxiv":"2610.12345v2"},{"id":"new","claimIds":[],"confidence":99}]}'
        raws = {A: prior, B: current}

        def resolve(source, pin, ancestor):
            self.assertEqual(source["id"], "dbe-physics")
            self.assertEqual(ancestor, A if pin == B else None)
            return raws[pin], _git_blob(raws[pin])

        with patch("sdbes.v9_incoming.resolve_catalog", side_effect=resolve):
            report = receive(self.db, "dbe-physics", B, A)
            self.assertEqual(receive(self.db, "dbe-physics", B, A), report)
        self.assertEqual(report["schema"], "SDBES.ObservatoryIncoming.1")
        self.assertEqual(report["current"]["blob"], _git_blob(current))
        self.assertEqual(report["previous"]["blob"], _git_blob(prior))
        self.assertEqual(report["delta"]["missing_source_ids"], ["missing"])
        self.assertEqual(report["delta"]["counts"]["changed"], 1)
        self.assertEqual(report["delta"]["counts"]["added"], 1)
        self.assertTrue(all(c["assessment_status"] == "NOT_ASSESSED"
                            and not c["scientific_promotion"] for c in report["delta"]["candidates"]))
        self.assertEqual(report["cursor_status"], "STAGED_NOT_ACKNOWLEDGED")
        self.assertEqual(report["stage"]["commit_binding"], "CALLER_SUPPLIED_NOT_VERIFIED_HERE")
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM obs_batches").fetchone()[0], 1)
            self.assertEqual(db.execute("SELECT count(*) FROM obs_snapshots").fetchone()[0], 2)
            self.assertEqual(db.execute("SELECT count(*) FROM sqlite_master WHERE name LIKE 'admit_%'").fetchone()[0], 0)

    def test_same_pin_replay_is_no_change(self):
        from unittest.mock import patch
        from sdbes.v9_admission import _git_blob
        from sdbes.v9_incoming import receive
        raw = b"id\ttitle\turl\tstatus\nW23\tMethod\thttps://arxiv.org/abs/2611.18504v2\tpending\n"
        with patch("sdbes.v9_incoming.resolve_catalog", return_value=(raw, _git_blob(raw))) as resolve:
            report = receive(self.db, "authentic-human", A, A)
        resolve.assert_called_once()
        self.assertEqual(report["delta"]["candidates"], [])
        self.assertEqual(report["delta"]["counts"]["unchanged"], 1)
        self.assertEqual(report["scientific_promotions"], 0)

    def test_cross_feed_identity_not_independent_credit(self):
        from unittest.mock import patch
        from sdbes.v9_admission import _git_blob
        from sdbes.v9_incoming import receive
        raws = {
            "dbe-physics": b'{"papers":[{"id":"p","url":"https://arxiv.org/abs/2611.18504v2"}]}',
            "authentic-human": b"id\ttitle\turl\tstatus\nW23\tMethod\thttps://arxiv.org/abs/2611.18504v2\tpending\n",
        }
        def resolve(source, pin, ancestor):
            raw = raws[source["id"]]
            return raw, _git_blob(raw)
        with patch("sdbes.v9_incoming.resolve_catalog", side_effect=resolve):
            a = receive(self.db, "dbe-physics", A)
            b = receive(self.db, "authentic-human", A)
        self.assertNotEqual(a["stage"]["batch_id"], b["stage"]["batch_id"])
        self.assertEqual(a["delta"]["candidates"][0]["identity_candidates"],
                         b["delta"]["candidates"][0]["identity_candidates"])
        self.assertEqual(a["admissions"] + b["admissions"], 0)

    def test_missing_prior_blob_mismatch_and_unsupported_fail_before_stage(self):
        from unittest.mock import patch
        from sdbes.v9_admission import _git_blob
        from sdbes.v9_incoming import receive
        raw = b'{"papers":[{"id":"x"}]}'
        with patch("sdbes.v9_incoming.resolve_catalog",
                   side_effect=[(raw, _git_blob(raw)), ValueError("missing prior")]):
            with self.assertRaisesRegex(ValueError, "missing prior"):
                receive(self.db, "dbe-physics", B, A)
        with patch("sdbes.v9_incoming.resolve_catalog", return_value=(raw, "0" * 40)):
            with self.assertRaisesRegex(ValueError, "blob mismatch"):
                receive(self.db, "dbe-physics", A)
        with patch("sdbes.v9_incoming.resolve_catalog") as resolve:
            for source in ("unknown", "polisim"):
                with self.assertRaises(ValueError):
                    receive(self.db, source, A)
            resolve.assert_not_called()
        self.assertFalse(self.db.exists())

    def test_budget_exhaustion_preserves_staged_batch(self):
        from unittest.mock import patch
        from sdbes.v9_admission import _git_blob
        from sdbes.v9_incoming import receive
        raw = b'{"papers":[{"id":"x"}]}'
        with patch("sdbes.v9_incoming.resolve_catalog", return_value=(raw, _git_blob(raw))):
            first = receive(self.db, "dbe-physics", A, max_batches=1)
            with self.assertRaisesRegex(ValueError, "STAGING_CAP_EXHAUSTED"):
                receive(self.db, "dbe-physics", B, A, max_batches=1)
            self.assertEqual(receive(self.db, "dbe-physics", A, max_batches=1), first)


class IntakeReplayTests(unittest.TestCase):
    def setUp(self):
        from unittest.mock import patch
        from scripts import verify_discovery_intake as audit
        self.audit = audit
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "stage.sqlite"
        self.old = b'{"papers":[{"id":"retired"}]}'
        self.new = b'{"papers":[{"id":"p","arxiv":"2610.12345v2","bindAction":"HOLD"}]}'
        self.baseline = audit._artifact(A, self.old)

        def resolve(source, pin, previous):
            raw = {A: self.old, B: self.new}[pin]
            return raw, audit.admission._git_blob(raw)

        with patch.object(audit.v9_incoming, "resolve_catalog", side_effect=resolve):
            self.report = audit.v9_incoming.receive(self.db, "dbe-physics", B, A)

    def replay(self):
        return self.audit.replay(self.db, "dbe-physics", self.baseline, B, self.report)

    def test_replay_retains_omissions_and_native_dispositions_without_writing_work(self):
        first, _ = self.replay()
        second, _ = self.replay()
        self.assertEqual(first, second)
        self.assertEqual(first["missing_source_ids"], ["retired"])
        self.assertEqual(first["changed_or_added_ids"], ["p"])
        self.assertEqual(first["native_actions_on_changed_or_added"], {"HOLD": 1})
        self.assertEqual(self.audit._inventory(self.db),
                         {"obs_batches": 1, "obs_pins": 2, "obs_snapshots": 2})

    def test_tampered_baseline_and_outer_receipt_are_rejected(self):
        self.baseline["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "baseline"):
            self.replay()
        self.baseline = self.audit._artifact(A, self.old)
        self.report["delta"]["candidates"][0]["assessment_status"] = "ACCEPTED"
        with self.assertRaisesRegex(ValueError, "delta mismatch"):
            self.replay()

    def test_same_identifier_different_revisions_preserves_both_source_rows(self):
        _, physics = self.replay()
        tsv = b"id\ttitle\turl\tstatus\nW\tTest\thttps://arxiv.org/abs/2610.12345v1\tpending\n"
        other = observe(tsv, "authentic-human", A)
        same = self.audit.shared_identifiers([physics, other])["arxiv:2610.12345"]
        self.assertEqual([(r["source"], r["record"], r["asserted_arxiv_versions"]) for r in same],
                         [("dbe-physics", "p", [2]), ("authentic-human", "W", [1])])
        self.assertEqual(self.audit.shared_identifiers([physics]), {})

    def test_wrong_primary_version_is_rejected_before_or_after_download(self):
        from unittest.mock import patch
        article = b'<div id="watermark-tr"> arXiv:2610.12345v1 [math] </div>'
        with patch.object(self.audit.admission, "_fetch", return_value=article) as fetch:
            with self.assertRaisesRegex(ValueError, "conflicts"):
                self.audit.check_primary(self.new, "dbe-physics", B, "p", 1)
            fetch.assert_not_called()
            with self.assertRaisesRegex(ValueError, "does not identify"):
                self.audit.check_primary(self.new, "dbe-physics", B, "p", 2)
            fetch.assert_called_once()

    def test_polisim_requires_both_paper_and_policy_provenance(self):
        from unittest.mock import patch
        module = self.audit.v9_polisim
        source = self.audit.admission._source("polisim")
        gates = source["companion_paths"]["quality_gates"]
        files = {source["catalog_path"]: b"[]", gates: b'{"schemaVersion":1,"defaultTier":"U"}'}
        resolved = {p: (raw, self.audit.admission._git_blob(raw)) for p, raw in files.items()}
        with patch.object(module, "resolve_catalog_files", return_value=resolved):
            report = module.read(B, A, stage_db=self.db)
        baseline = self.audit._artifact(A, b"[]")
        self.audit.replay(self.db, "polisim", baseline, B, report)
        report["source_files"][gates]["previous_blob"] = None
        with self.assertRaisesRegex(ValueError, "policy provenance"):
            self.audit.replay(self.db, "polisim", baseline, B, report)

    def test_review_card_join_does_not_hide_unmatched_prior_cards(self):
        _, view = self.replay()
        prior = {"id": "old", "paperId": "retired", "action": "INCLUDE"}
        current = {"id": "new", "paperId": "p", "action": "HOLD"}
        joined = self.audit.card_join([prior], [prior, current], view["records"], ["p"])
        self.assertEqual(joined["unmatched_paper_ids"], ["retired"])
        self.assertEqual(joined["added"], 1)
        with self.assertRaisesRegex(ValueError, "disagree"):
            self.audit.card_join([], [dict(current, action="REJECT")], view["records"], ["p"])
        with self.assertRaisesRegex(ValueError, "one-to-one"):
            self.audit.card_join([], [current, dict(current, id="other")], view["records"], ["p"])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            self.audit.card_join([], [current, current], view["records"], ["p"])


if __name__ == "__main__":
    unittest.main()
