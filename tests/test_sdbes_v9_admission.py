import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from sdbes import v9_admission as admission
from sdbes.v9_observatory import restore_local, stage_local


A = "a" * 40
B = "b" * 40
PAPER = "2611.18504"


def feed(suffix="", title="Example"):
    return (f"id\ttitle\tstatus\turl\nW23\t{title}\twatch-pending\thttps://arxiv.org/abs/{PAPER}{suffix}\n"
            "W24\tOther\twatch-pending\thttps://arxiv.org/abs/2611.12345\n").encode()


def primary(work=PAPER + "v2"):
    return f'<div id="watermark-tr">\narXiv:{work} [quant-ph]</div>'.encode()


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "source.sqlite"
        self.inputs = {("authentic-human", A): feed(), ("authentic-human", B): feed(title="Revised")}
        self.reader = self.enter_patch("resolve_catalog", side_effect=self.resolve)
        self.article = self.enter_patch("_fetch", return_value=primary())

    def enter_patch(self, name, **kwargs):
        mock = patch.object(admission, name, **kwargs)
        self.addCleanup(mock.stop)
        return mock.start()

    def resolve(self, source, commit, previous):
        raw = self.inputs[source["id"], commit]
        if previous == B and commit == A:
            raise ValueError("rewind")
        return raw, admission._git_blob(raw)

    def read(self, sql):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute(sql).fetchall()

    def admit(self, pin=A, version=2):
        return admission.admit_arxiv(self.path, "authentic-human", pin, "W23", version)

    def test_complete_inventory_one_detail_and_stable_retry(self):
        r = self.admit()
        inventory = restore_local(self.path, r["stage_batch_id"])
        self.assertEqual(inventory["counts"]["added"], 2)
        self.assertEqual(r["upstream_status"], "watch-pending")
        self.assertEqual(r["upstream_asserted_versions"], [])
        self.assertEqual(r["work_version"], "arxiv:2611.18504v2")
        self.assertEqual(admission.restore_admission(self.path, r["admission_id"]), (r, primary()))
        self.assertEqual(self.admit(), r)
        self.assertEqual(self.article.call_count, 1)
        self.assertEqual(self.read("SELECT count(*) FROM admit_observation"), [(1,)])

    def test_same_work_version_new_source_or_changed_row_keeps_every_observation(self):
        first = self.admit()
        second = self.admit(B)
        self.inputs["dbe-physics", A] = json.dumps({"papers": [{"id": "p", "arxiv": PAPER,
                                                               "arxivVersion": "v2"}]}).encode()
        third = admission.admit_arxiv(self.path, "dbe-physics", A, "p", 2)
        self.assertEqual(len({r["admission_id"] for r in (first, second, third)}), 3)
        self.assertEqual(third["upstream_asserted_versions"], [2])
        self.assertEqual(self.read("SELECT count(*) FROM admit_work"), [(1,)])
        self.assertEqual(self.article.call_count, 1)
        self.assertEqual(self.admit(), first)
        self.assertEqual(self.read("SELECT pin FROM admit_cursor WHERE source='authentic-human'"), [(B,)])

    def test_staged_download_failure_is_resumable_without_losing_pending_rows(self):
        self.article.side_effect = TimeoutError("interrupted")
        with self.assertRaises(TimeoutError):
            self.admit()
        self.assertEqual(self.read("SELECT count(*) FROM obs_batches"), [(1,)])
        self.assertEqual(self.read("SELECT count(*) FROM admit_cursor"), [(0,)])
        self.article.side_effect = None
        recovered = self.admit()
        self.assertEqual(self.read("SELECT batch FROM admit_cursor"), [(recovered["stage_batch_id"],)])
        self.assertEqual(self.read("SELECT count(*) FROM obs_batches"), [(1,)])

    def test_deferred_item_from_acknowledged_snapshot_after_upstream_removal(self):
        first = self.admit()
        self.inputs["authentic-human", B] = b"\n".join(feed(title="revised").splitlines()[:2]) + b"\n"
        advanced = self.admit(B)
        self.assertEqual(restore_local(self.path, advanced["stage_batch_id"])["missing_source_ids"], ["W24"])
        self.reader.side_effect = AssertionError("A deferred selection must restore its prior inventory")
        self.article.return_value = primary("2611.12345v1")
        historical = admission.admit_arxiv(self.path, "authentic-human", A, "W24", 1)
        self.assertEqual(historical["stage_batch_id"], first["stage_batch_id"])
        self.assertEqual(historical["source_blob"], first["source_blob"])
        self.assertEqual(self.read("SELECT pin FROM admit_cursor"), [(B,)])
        # Two versions of the observatory, one canonical item for W23, one for W24.
        self.assertEqual(self.read("SELECT count(*) FROM admit_work"), [(2,)])
        self.assertEqual(self.read("SELECT count(*) FROM admit_observation"), [(3,)])
        self.assertEqual(admission.restore_admission(self.path, historical["admission_id"])[0], historical)

    def test_unauthenticated_historical_stage_is_not_admission_authority(self):
        stage_local(self.path, feed(), "authentic-human", A)
        self.admit(B)
        with self.assertRaisesRegex(ValueError, "rewind"):
            admission.admit_arxiv(self.path, "authentic-human", A, "W24", 1)
        self.assertEqual(self.read("SELECT pin FROM admit_cursor"), [(B,)])
        self.assertEqual(self.read("SELECT count(*) FROM admit_work"), [(1,)])

    def test_interrupted_commit_rolls_back_work_observation_and_cursor_together(self):
        self.article.side_effect = TimeoutError("stop after staging")
        with self.assertRaises(TimeoutError):
            self.admit()
        self.article.side_effect = None
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("CREATE TRIGGER fail_cursor BEFORE INSERT ON admit_cursor "
                       "BEGIN SELECT RAISE(ABORT,'interrupted'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.admit()
        for table in ("admit_cursor", "admit_work", "admit_observation"):
            self.assertEqual(self.read(f"SELECT count(*) FROM {table}"), [(0,)])
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("DROP TRIGGER fail_cursor")
        self.admit()
        self.assertEqual(self.read("SELECT count(*) FROM admit_work"), [(1,)])

    def test_conflicting_asserted_version_and_wrong_download_fail_closed(self):
        self.inputs["authentic-human", A] = feed("v1")
        with self.assertRaisesRegex(ValueError, "conflicts"):
            self.admit()
        self.assertFalse(self.article.called)
        self.inputs["authentic-human", A] = feed()
        self.article.return_value = primary(PAPER + "v3")
        with self.assertRaisesRegex(ValueError, "requested version"):
            self.admit()
        self.assertEqual(self.read("SELECT count(*) FROM admit_cursor"), [(0,)])

    def test_corruption_and_store_cap_are_visible(self):
        with patch.object(admission, "PRIMARY_STORE_LIMIT", 1):
            with self.assertRaisesRegex(ValueError, "budget"):
                self.admit()
        r = self.admit()
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("UPDATE admit_work SET content=content || 'extra'")
        with self.assertRaises((TypeError, ValueError)):
            admission.restore_admission(self.path, r["admission_id"])

    def test_malformed_tsv_never_acknowledges_partial_coverage(self):
        self.inputs["authentic-human", A] = feed() + b"W25\ttruncated"
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            self.admit()
        self.assertEqual(self.read("SELECT count(*) FROM admit_cursor"), [(0,)])


if __name__ == "__main__":
    unittest.main()
