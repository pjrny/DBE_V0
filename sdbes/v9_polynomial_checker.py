"""Independent, bounded verification of polynomial identities over Z[x].

This module contains no search or campaign logic. A receipt confirms only that
the supplied integer coefficient arrays multiply exactly within the declared
limits; it does not validate where those arrays came from.
"""

from __future__ import annotations

from typing import Any

CHECKER_VERSION = "SDBES.V9.PolynomialChecker.1"
DOMAIN = "Z[x]"
_MAX_SUPPORTED_DEGREE = 64
_MAX_SUPPORTED_ABS_COEFFICIENT = 10**12


def _receipt(
    mode: str,
    accepted: bool,
    reason: str,
    *,
    limits: dict[str, int] | None,
    target: list[int] | None = None,
    factors: list[list[int]] | None = None,
    product: list[int] | None = None,
) -> dict[str, Any]:
    return {
        "checker_version": CHECKER_VERSION,
        "domain": DOMAIN,
        "mode": mode,
        "accepted": accepted,
        "reason": reason,
        "limits": limits,
        "normalized_inputs": {"target": target, "factors": factors},
        "product": product,
    }


def _valid_limits(max_degree: object, max_abs_coefficient: object) -> bool:
    return (
        type(max_degree) is int
        and 0 <= max_degree <= _MAX_SUPPORTED_DEGREE
        and type(max_abs_coefficient) is int
        and 1 <= max_abs_coefficient <= _MAX_SUPPORTED_ABS_COEFFICIENT
    )


def _normalize(
    coefficients: object, max_degree: int, max_abs_coefficient: int
) -> tuple[list[int] | None, str | None]:
    if not isinstance(coefficients, (list, tuple)) or not coefficients:
        return None, "INVALID_POLYNOMIAL"
    if len(coefficients) > max_degree + 1:
        return None, "INPUT_DEGREE_LIMIT"
    if any(type(value) is not int for value in coefficients):
        return None, "NONINTEGER_COEFFICIENT"
    if any(abs(value) > max_abs_coefficient for value in coefficients):
        return None, "INPUT_COEFFICIENT_LIMIT"
    result = list(coefficients)
    while len(result) > 1 and result[-1] == 0:
        result.pop()
    return result, None


def _multiply(
    factors: list[list[int]], max_degree: int, max_abs_coefficient: int
) -> tuple[list[int] | None, str | None]:
    product = [1]
    for factor in factors:
        if len(product) + len(factor) - 2 > max_degree:
            return None, "PRODUCT_DEGREE_LIMIT"
        next_product = [0] * (len(product) + len(factor) - 1)
        for i, left in enumerate(product):
            for j, right in enumerate(factor):
                next_product[i + j] += left * right
        if any(abs(value) > max_abs_coefficient for value in next_product):
            return None, "PRODUCT_COEFFICIENT_LIMIT"
        product = next_product
        while len(product) > 1 and product[-1] == 0:
            product.pop()
    return product, None


def _check(
    target_coeffs: object,
    factor_coeffs: object,
    *,
    mode: str,
    max_degree: object,
    max_abs_coefficient: object,
    max_factor_degree: object = None,
) -> dict[str, Any]:
    if not _valid_limits(max_degree, max_abs_coefficient):
        return _receipt(mode, False, "INVALID_LIMITS", limits=None)
    limits = {
        "max_degree": max_degree,
        "max_abs_coefficient": max_abs_coefficient,
    }
    if mode == "factorization":
        if (
            type(max_factor_degree) is not int
            or max_factor_degree < 1
            or max_factor_degree > max_degree
        ):
            return _receipt(mode, False, "INVALID_LIMITS", limits=None)
        limits["max_factor_degree"] = max_factor_degree

    target, reason = _normalize(target_coeffs, max_degree, max_abs_coefficient)
    if reason is not None:
        return _receipt(mode, False, reason, limits=limits)
    if (
        not isinstance(factor_coeffs, (list, tuple))
        or not factor_coeffs
        or len(factor_coeffs) > max_degree + 1
    ):
        return _receipt(
            mode, False, "INVALID_FACTORS", limits=limits, target=target
        )

    factors: list[list[int]] = []
    for raw in factor_coeffs:
        factor, reason = _normalize(raw, max_degree, max_abs_coefficient)
        if reason is not None:
            return _receipt(
                mode, False, reason, limits=limits, target=target
            )
        assert factor is not None
        factors.append(factor)

    if mode == "factorization":
        if len(target) < 3 or len(factors) < 2:
            return _receipt(
                mode,
                False,
                "NONTRIVIAL_FACTORIZATION_REQUIRED",
                limits=limits,
                target=target,
                factors=factors,
            )
        if any(len(factor) < 2 for factor in factors):
            return _receipt(
                mode,
                False,
                "ZERO_OR_CONSTANT_FACTOR",
                limits=limits,
                target=target,
                factors=factors,
            )
        if any(len(factor) - 1 > max_factor_degree for factor in factors):
            return _receipt(
                mode,
                False,
                "FACTOR_DEGREE_LIMIT",
                limits=limits,
                target=target,
                factors=factors,
            )
        if sum(len(factor) - 1 for factor in factors) != len(target) - 1:
            return _receipt(
                mode,
                False,
                "DEGREE_MISMATCH",
                limits=limits,
                target=target,
                factors=factors,
            )

    product, reason = _multiply(factors, max_degree, max_abs_coefficient)
    if reason is not None:
        return _receipt(
            mode, False, reason, limits=limits, target=target, factors=factors
        )
    assert product is not None
    return _receipt(
        mode,
        product == target,
        "VERIFIED" if product == target else "PRODUCT_MISMATCH",
        limits=limits,
        target=target,
        factors=factors,
        product=product,
    )


def check_identity(
    left_coeffs: object,
    factor_coeffs: object,
    *,
    max_degree: int = 12,
    max_abs_coefficient: int = 1_000_000,
) -> dict[str, Any]:
    """Check an exact coefficient identity, permitting constant factors."""
    return _check(
        left_coeffs,
        factor_coeffs,
        mode="identity",
        max_degree=max_degree,
        max_abs_coefficient=max_abs_coefficient,
    )


def check_factorization(
    target_coeffs: object,
    factor_coeffs: object,
    *,
    max_factor_degree: int = 2,
    max_degree: int = 12,
    max_abs_coefficient: int = 1_000_000,
) -> dict[str, Any]:
    """Require at least two nonconstant bounded-degree factors."""
    return _check(
        target_coeffs,
        factor_coeffs,
        mode="factorization",
        max_factor_degree=max_factor_degree,
        max_degree=max_degree,
        max_abs_coefficient=max_abs_coefficient,
    )
