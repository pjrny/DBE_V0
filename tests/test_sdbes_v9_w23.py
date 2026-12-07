"""Adverse controls for the narrow W23 decision and its versioned source."""
from hashlib import sha256
import json
from pathlib import Path
import unittest

from sdbes.v9_w23 import assess, check_ideal_state, CX_LAYERS, WORK


class WitnessTests(unittest.TestCase):
    def test_checked_state_matches_committed_receipt(self):
        receipt = Path(__file__).resolve().parents[1] / "docs/SDBES/data/V9_W23_CHECKED_DECISION.json"
        assessment = json.loads(receipt.read_text(encoding="utf-8"))["assessment"]
        self.assertEqual(check_ideal_state(), assessment["computational_receipt"])
        self.assertEqual(assessment["hardware_evidence"], "NONE_FROM_THIS_CHECK")
        self.assertFalse(assessment["scientific_promotion"])

    def test_wrong_circuit_with_same_gate_count_fails(self):
        first = list(CX_LAYERS[0])
        control, target = first[0]
        first[0] = (target, control)
        with self.assertRaisesRegex(ValueError, "disagrees with the logical-zero"):
            check_ideal_state([first, *CX_LAYERS[1:]])

    def test_checked_decision_requires_expected_work_and_exact_listing(self):
        data = b'<div id="A4.SS4.SSS1.p2.1"><a href="data:text/plain;base64,eA==">x</a></div>'
        receipt = {"work_version": WORK, "primary_sha256": sha256(data).hexdigest()}
        with self.assertRaisesRegex(ValueError, "listing missing or changed"):
            assess(receipt, data)
        with self.assertRaisesRegex(ValueError, "primary artifact"):
            assess({**receipt, "work_version": "arxiv:2611.18504v1"}, data)
        with self.assertRaisesRegex(ValueError, "primary artifact"):
            assess(receipt, data + b" ")
