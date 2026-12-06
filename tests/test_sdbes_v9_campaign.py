"""Integration checks for the bounded V9 polynomial campaign fixture."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from sdbes.v9_campaign import (
    CampaignError,
    campaign_status,
    compare_policies,
    reveal_next_phase,
    start_campaign,
    step_campaign,
)


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "docs" / "SDBES" / "data" / "v9_operational_demo"
CLEAN = FIXTURES / "factorization_clean.json"
CORRUPT = FIXTURES / "factorization_corrupt.json"


def _events(directory: Path) -> list[dict]:
    return [
        json.loads(line)
        for line in (directory / "events.jsonl").read_text(encoding="utf-8").splitlines()
    ]


class CampaignIntegrationTests(unittest.TestCase):
    def test_corrupt_substrate_is_rejected_before_campaign_events(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "corrupt"
            result = start_campaign(CORRUPT, directory)

            self.assertEqual(result["status"], "SUBSTRATE_REJECTED")
            substrate = json.loads(
                (directory / "substrate_receipt.json").read_text(encoding="utf-8")
            )
            self.assertEqual(substrate["status"], "FAIL")
            self.assertEqual(substrate["checked_assertions"], 3)
            self.assertEqual(
                [issue["id"] for issue in substrate["issues"]],
                ["false_z_polynomial_rule"],
            )
            self.assertFalse((directory / "events.jsonl").exists())
            self.assertFalse((directory / "checkpoint.json").exists())
            applicability = json.loads(
                (directory / "scientific_applicability_receipt.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(applicability["status"], "NOT_APPLICABLE")
            self.assertEqual(applicability["physical_claim_effect"], "NONE")

    def test_two_phase_resume_rejects_false_candidate_and_recovers_shared_route(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "adaptive"
            start_campaign(CLEAN, directory, policy="adaptive", work_budget=12)

            for _ in range(6):
                status = campaign_status(directory)
                if status["candidate_status"]["x4_shared_lemma"] == "SUSPENDED":
                    break
                step_campaign(directory)
            else:
                self.fail("phase 0 did not reach the target-reveal boundary")

            before = campaign_status(directory)
            self.assertEqual(
                before["candidate_status"]["x4_invalid_product"], "REJECTED"
            )
            self.assertEqual(before["candidate_status"]["x4_direct"], "VERIFIED")
            self.assertEqual(
                before["candidate_status"]["x4_shared_lemma"], "SUSPENDED"
            )
            self.assertEqual(
                before["verified_targets"],
                {"factor_x4_minus_1": "x4_direct"},
            )

            resumed = reveal_next_phase(directory)
            self.assertEqual(resumed["phase"], 1)
            self.assertEqual(
                resumed["candidate_status"]["x4_shared_lemma"], "RECOVERED"
            )
            self.assertEqual(resumed["costs"]["restored_routes"], 1)

            for _ in range(6):
                status = campaign_status(directory)
                if status["work_status"] == "COMPLETE":
                    break
                step_campaign(directory)
            else:
                self.fail("phase 1 did not complete within the finite fixture")

            completed = campaign_status(directory)
            self.assertEqual(completed["candidate_status"]["x4_shared_lemma"], "VERIFIED")
            self.assertEqual(completed["candidate_status"]["x6_shared_lemmas"], "VERIFIED")
            self.assertEqual(
                completed["verified_targets"],
                {
                    "factor_x4_minus_1": "x4_direct",
                    "factor_x6_minus_1": "x6_shared_lemmas",
                },
            )
            self.assertEqual(
                completed["verified_lemmas"],
                ["quartic_cyclotomic_split", "shared_difference_of_squares"],
            )
            self.assertEqual(completed["source_bytes"], CLEAN.stat().st_size)
            self.assertEqual(completed["costs"]["substrate_checks"], 4)
            self.assertEqual(
                completed["total_checker_calls"],
                completed["costs"]["substrate_checks"] + completed["costs"]["checks"],
            )
            self.assertEqual(completed["scientific_status"], "NOT_ASSESSED")
            self.assertEqual(completed["retention_status"], "PRESERVED")
            self.assertEqual(
                completed["verification_scope"],
                "Exact identities over Z[x] only; no physical claim assessed.",
            )
            self.assertLessEqual(
                completed["costs"]["work_units"], completed["budgets"]["work_units"]
            )
            self.assertLessEqual(
                completed["costs"]["checks"], completed["budgets"]["checks"]
            )

            events = _events(directory)
            checked = [event for event in events if event["type"] == "candidate_checked"]
            expected_targets = {
                "factor_x4_minus_1": [-1, 0, 0, 0, 1],
                "factor_x6_minus_1": [-1, 0, 0, 0, 0, 0, 1],
            }
            fixture = json.loads(CLEAN.read_text(encoding="utf-8"))
            self.assertEqual(
                {item["id"]: item["coefficients"] for item in fixture["targets"]},
                expected_targets,
            )
            for event in checked:
                if not event["data"]["accepted"]:
                    continue
                candidate_id = event["data"]["candidate_id"]
                proof = next(
                    item["receipt"]
                    for item in event["data"]["receipts"]
                    if item.get("candidate_id") == candidate_id
                )
                target = expected_targets[event["data"]["target_id"]]
                self.assertEqual(proof["normalized_inputs"]["target"], target)
                self.assertEqual(proof["product"], target)
            self.assertTrue(
                any(
                    event["data"]["candidate_id"] == "x4_invalid_product"
                    and event["data"]["accepted"] is False
                    for event in checked
                )
            )
            self.assertTrue(
                any(
                    event["data"]["candidate_id"] == "x4_shared_lemma"
                    and event["data"]["accepted"] is True
                    for event in checked
                )
            )
            self.assertEqual(
                sum(
                    receipt.get("premise_id") == "shared_difference_of_squares"
                    for event in checked
                    for receipt in event["data"]["receipts"]
                ),
                1,
                "the shared lemma should be independently checked once, then reused",
            )
            reveal = next(event for event in events if event["type"] == "phase_revealed")
            self.assertEqual(
                reveal["data"]["recovered_candidate_ids"], ["x4_shared_lemma"]
            )
            applicability = json.loads(
                (directory / "scientific_applicability_receipt.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(applicability["status"], "NOT_APPLICABLE")

    def test_low_budget_is_incomplete_and_preserves_obligations(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "budgeted"
            start_campaign(
                CLEAN, directory, policy="adaptive",
                work_budget=1, check_budget=1, event_budget=16,
            )
            for _ in range(6):
                status = campaign_status(directory)
                if status["work_status"] == "INCOMPLETE":
                    break
                step_campaign(directory)
            else:
                self.fail("low-budget campaign did not report incompleteness")

            final = campaign_status(directory)
            self.assertEqual(final["verified_targets"], {})
            self.assertEqual(final["missing_released_targets"], ["factor_x4_minus_1"])
            self.assertEqual(final["scientific_status"], "NOT_ASSESSED")
            self.assertEqual(final["retention_status"], "PRESERVED")
            self.assertLessEqual(final["costs"]["work_units"], 1)
            self.assertLessEqual(final["costs"]["checks"], 1)
            self.assertTrue(
                any(
                    event["type"] == "suspended"
                    and event["data"]["reason"] == "BUDGET_EXHAUSTED"
                    for event in _events(directory)
                )
            )

    def test_corrupt_checkpoint_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "checkpoint"
            start_campaign(CLEAN, directory)
            checkpoint = directory / "checkpoint.json"
            payload = json.loads(checkpoint.read_text(encoding="utf-8"))
            payload["state"]["phase"] = 1
            checkpoint.write_text(json.dumps(payload) + "\n", encoding="utf-8")
            events_before = (directory / "events.jsonl").read_bytes()

            with self.assertRaisesRegex(CampaignError, "CHECKPOINT_CORRUPT"):
                campaign_status(directory)
            self.assertEqual((directory / "events.jsonl").read_bytes(), events_before)

    def test_changed_source_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            copied_source = temporary_path / "source.json"
            copied_source.write_bytes(CLEAN.read_bytes())
            directory = temporary_path / "source_changed"
            start_campaign(copied_source, directory)
            copied_source.write_bytes(copied_source.read_bytes() + b"\n")
            events_before = (directory / "events.jsonl").read_bytes()

            with self.assertRaisesRegex(CampaignError, "SOURCE_CHANGED"):
                campaign_status(directory)
            self.assertEqual((directory / "events.jsonl").read_bytes(), events_before)

    def test_comparison_uses_same_source_and_limits_for_all_policies(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "comparison"
            compared = compare_policies(
                CLEAN, directory, work_budget=12, check_budget=16, event_budget=64,
            )

            self.assertEqual(compared["schema"], "sdbes.v9.development-comparison.v1")
            self.assertEqual(set(compared["policies"]), {"exhaustive", "heuristic", "adaptive"})
            hashes = set()
            for policy, result in compared["policies"].items():
                self.assertEqual(result["policy"], policy)
                self.assertEqual(
                    result["budgets"], {"work_units": 12, "checks": 16, "events": 64}
                )
                self.assertLessEqual(result["costs"]["work_units"], 12)
                self.assertLessEqual(result["costs"]["checks"], 16)
                self.assertEqual(result["scientific_status"], "NOT_ASSESSED")
                self.assertEqual(
                    result["target_outcomes"],
                    {"factor_x4_minus_1": "A", "factor_x6_minus_1": "A"},
                )
                self.assertEqual(
                    result["outcome_counts"], {"A": 2, "B": 0, "C": 0, "X": 0}
                )
                self.assertTrue((directory / policy / "events.jsonl").is_file())
                self.assertTrue(
                    (directory / policy / "scientific_applicability_receipt.json").is_file()
                )
                self.assertEqual(result["source_bytes"], CLEAN.stat().st_size)
                self.assertEqual(
                    result["total_checker_calls"],
                    result["costs"]["substrate_checks"] + result["costs"]["checks"],
                )
                hashes.add(result["source_sha256"])
                self.assertEqual(result["phase_one_release_after_actions"], 3)
                self.assertEqual(
                    [event["sequence"] for event in _events(directory / policy)
                     if event["type"] == "phase_revealed"],
                    [5],
                )
            self.assertEqual(len(hashes), 1)
            self.assertEqual(
                json.loads((directory / "comparison.json").read_text(encoding="utf-8"))[
                    "schema"
                ],
                compared["schema"],
            )

    def test_valid_ledger_tail_continues_from_one_event_lagging_checkpoint(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "tail"
            start_campaign(CLEAN, directory)
            checkpoint = directory / "checkpoint.json"
            old_checkpoint = checkpoint.read_bytes()
            after_first_step = step_campaign(directory)
            self.assertEqual(after_first_step["event_count"], 2)
            durable_ledger = (directory / "events.jsonl").read_bytes()

            checkpoint.write_bytes(old_checkpoint)
            recovered = campaign_status(directory)
            self.assertEqual(recovered["event_count"], 2)
            self.assertEqual(
                recovered["candidate_status"], after_first_step["candidate_status"]
            )
            self.assertEqual((directory / "events.jsonl").read_bytes(), durable_ledger)

            continued = step_campaign(directory)
            self.assertEqual(continued["event_count"], 3)
            self.assertEqual(continued["candidate_status"]["x4_direct"], "VERIFIED")
            repaired = json.loads(checkpoint.read_text(encoding="utf-8"))
            self.assertEqual(repaired["sequence"], 3)
            self.assertEqual(repaired["event_hash"], _events(directory)[-1]["hash"])

    def test_stale_checkpoint_temp_file_does_not_block_next_event(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "stale_temp"
            start_campaign(CLEAN, directory)
            (directory / "checkpoint.json.tmp").write_text(
                "abandoned temporary file", encoding="utf-8"
            )

            advanced = step_campaign(directory)
            self.assertEqual(advanced["event_count"], 2)
            self.assertEqual(campaign_status(directory)["event_count"], 2)

    def test_stale_lock_file_does_not_block_next_event(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "stale_lock"
            start_campaign(CLEAN, directory)
            (directory / ".campaign.lock").write_text("abandoned owner", encoding="utf-8")
            self.assertEqual(step_campaign(directory)["event_count"], 2)

    def test_polynomial_canonicalization_accepts_trailing_zero_equivalence(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            fixture = json.loads(CLEAN.read_text(encoding="utf-8"))
            fixture["source"]["assertions"][0]["left"].append(0)
            fixture["source"]["assertions"][0]["factors"][0].append(0)
            fixture["lemmas"][0]["left"].append(0)
            equivalent = temporary_path / "equivalent.json"
            equivalent.write_text(json.dumps(fixture) + "\n", encoding="utf-8")

            compared = compare_policies(
                equivalent, temporary_path / "comparison",
                work_budget=18, check_budget=16, event_budget=64,
            )
            for result in compared["policies"].values():
                self.assertEqual(result["target_outcomes"], {
                    "factor_x4_minus_1": "A", "factor_x6_minus_1": "A",
                })

    def test_one_and_two_event_caps_return_incomplete_comparisons(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            for event_cap in (1, 2):
                with self.subTest(event_cap=event_cap):
                    directory = Path(temporary) / f"event_cap_{event_cap}"
                    compared = compare_policies(
                        CLEAN, directory, work_budget=12,
                        check_budget=16, event_budget=event_cap,
                    )
                    for result in compared["policies"].values():
                        self.assertEqual(result["work_status"], "INCOMPLETE")
                        self.assertLessEqual(result["event_count"], event_cap)
                        self.assertEqual(
                            set(result["target_outcomes"]),
                            {"factor_x4_minus_1", "factor_x6_minus_1"},
                        )
                        self.assertEqual(sum(result["outcome_counts"].values()), 2)
                        self.assertEqual(
                            result["target_outcomes"]["factor_x6_minus_1"], "X"
                        )
                        for target_id in result["missing_released_targets"]:
                            self.assertEqual(result["target_outcomes"][target_id], "X")

    def test_exhausted_finite_routes_are_c_without_losing_verified_a(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            fixture = json.loads(CLEAN.read_text(encoding="utf-8"))
            for candidate in fixture["candidates"]:
                if candidate["targetId"] != "factor_x6_minus_1":
                    continue
                candidate["finalFactors"][-1] = [1, 1, 1]
                if not candidate["premiseIds"]:
                    candidate["outerFactors"][-1] = [1, 1, 1]
            changed_fixture = temporary_path / "all_x6_routes_invalid.json"
            changed_fixture.write_text(
                json.dumps(fixture, sort_keys=True) + "\n", encoding="utf-8"
            )

            compared = compare_policies(
                changed_fixture, temporary_path / "comparison",
                work_budget=32, check_budget=32, event_budget=64,
            )
            for result in compared["policies"].values():
                self.assertEqual(
                    result["target_outcomes"],
                    {"factor_x4_minus_1": "A", "factor_x6_minus_1": "C"},
                )
                self.assertEqual(
                    result["outcome_counts"], {"A": 1, "B": 0, "C": 1, "X": 0}
                )
                self.assertEqual(
                    set(result["verified_targets"]), {"factor_x4_minus_1"}
                )


if __name__ == "__main__":
    unittest.main()
