"""Exact-checker boundary cases for the first V9 mathematical campaign."""

import json
import unittest

from sdbes.v9_polynomial_checker import check_factorization, check_identity


class PolynomialCheckerTests(unittest.TestCase):
    def test_identity_normalizes_inputs_and_returns_a_serializable_receipt(self):
        receipt = check_identity(
            [-2, 1, 1, 0], [[-1, 1, 0], [2, 1]]
        )
        self.assertTrue(receipt["accepted"])
        self.assertEqual(receipt["reason"], "VERIFIED")
        self.assertEqual(receipt["domain"], "Z[x]")
        self.assertEqual(receipt["normalized_inputs"]["target"], [-2, 1, 1])
        self.assertEqual(receipt["normalized_inputs"]["factors"], [[-1, 1], [2, 1]])
        self.assertEqual(receipt["product"], [-2, 1, 1])
        self.assertEqual(json.loads(json.dumps(receipt)), receipt)

    def test_factorization_checks_two_and_three_nonconstant_factors(self):
        quadratic = check_factorization([2, 3, 1], [[1, 1], [2, 1]])
        self.assertTrue(quadratic["accepted"])
        cubic = check_factorization(
            [0, 0, 0, 1], [[0, 1], [0, 1], [0, 1]]
        )
        self.assertTrue(cubic["accepted"])

    def test_a_wrong_product_and_wrong_degree_do_not_pass(self):
        wrong_product = check_identity([2, 4, 1], [[1, 1], [2, 1]])
        self.assertFalse(wrong_product["accepted"])
        self.assertEqual(wrong_product["reason"], "PRODUCT_MISMATCH")
        self.assertEqual(wrong_product["product"], [2, 3, 1])
        wrong_degree = check_factorization(
            [1, 0, 1], [[1, 1], [1, 1], [1, 1]]
        )
        self.assertFalse(wrong_degree["accepted"])
        self.assertEqual(wrong_degree["reason"], "DEGREE_MISMATCH")

    def test_factorization_rejects_zero_constant_and_oversized_factors(self):
        for factors in (
            [[0], [1, 1]],
            [[2], [1, 1]],
            [[1, 1]],
        ):
            with self.subTest(factors=factors):
                self.assertFalse(
                    check_factorization([0, 0, 1], factors)["accepted"]
                )
        too_high = check_factorization(
            [1, 0, 0, 0, 1], [[1, 0, 0, 1], [1, 1]]
        )
        self.assertEqual(too_high["reason"], "FACTOR_DEGREE_LIMIT")

    def test_malformed_and_unbounded_inputs_fail_closed(self):
        cases = (
            (check_identity([1, True], [[1, 1]]), "NONINTEGER_COEFFICIENT"),
            (check_identity([1, 1], [[True, 1]]), "NONINTEGER_COEFFICIENT"),
            (check_identity([1.0, 1], [[1, 1]]), "NONINTEGER_COEFFICIENT"),
            (check_identity([], [[1]]), "INVALID_POLYNOMIAL"),
            (check_identity([1], []), "INVALID_FACTORS"),
            (
                check_identity([1, 0, 0, 0], [[1]], max_degree=2),
                "INPUT_DEGREE_LIMIT",
            ),
            (
                check_identity([2, 0, 1], [[2, 1], [1, 1]], max_abs_coefficient=1),
                "INPUT_COEFFICIENT_LIMIT",
            ),
            (
                check_identity([1], [[1]], max_degree=True),
                "INVALID_LIMITS",
            ),
            (
                check_factorization(
                    [1, 2, 1], [[1, 1], [1, 1]], max_factor_degree=True
                ),
                "INVALID_LIMITS",
            ),
        )
        for receipt, reason in cases:
            with self.subTest(reason=reason, receipt=receipt):
                self.assertFalse(receipt["accepted"])
                self.assertEqual(receipt["reason"], reason)
                json.dumps(receipt)

    def test_identity_allows_constants_but_checks_product_bounds(self):
        self.assertTrue(check_identity([2, 2], [[2], [1, 1]])["accepted"])
        oversized_product = check_identity(
            [0, 0, 0], [[1000, 1], [1000, 1]], max_abs_coefficient=1000
        )
        self.assertFalse(oversized_product["accepted"])
        self.assertEqual(
            oversized_product["reason"], "PRODUCT_COEFFICIENT_LIMIT"
        )


if __name__ == "__main__":
    unittest.main()
