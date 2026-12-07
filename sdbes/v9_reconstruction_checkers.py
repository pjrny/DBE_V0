"""Exact, finite certificate checks for the two R4 development families."""

from fractions import Fraction
from itertools import combinations


def _vector(values, limit):
    return (isinstance(values, list) and 1 <= len(values) <= limit
            and all(type(value) is int and abs(value) <= 10000 for value in values))


def _projection(inputs, witness):
    axis, point = inputs
    if not _vector(axis, 8) or not _vector(point, 8) or len(axis) != len(point) or not any(axis):
        return "OUT_OF_SCOPE", "requires a nonzero integer axis and a point of matching dimension"
    if "coefficient" in witness:
        ratio = witness["coefficient"]
        if not _vector(ratio, 2) or len(ratio) != 2 or ratio[1] == 0:
            return "REJECTED", "invalid rational coefficient"
        fitted = [Fraction(*ratio) * entry for entry in axis]
    else:
        fitted = witness.get("vector")
        if not _vector(fitted, 8) or len(fitted) != len(axis):
            return "REJECTED", "invalid projected vector"
    pivot = next(i for i, entry in enumerate(axis) if entry)
    if any(value * axis[pivot] != fitted[pivot] * entry for entry, value in zip(axis, fitted)):
        return "REJECTED", "candidate outside axis span"
    residual = sum(entry * (value - fit) for entry, value, fit in zip(axis, point, fitted))
    if residual:
        return "REJECTED", "residual not orthogonal to axis"
    return "VERIFIED", "in span with orthogonal residual"


def _minimum_subset(inputs, witness):
    weights, target = inputs
    if not _vector(weights, 12) or type(target) is not int or abs(target) > 120000:
        return "OUT_OF_SCOPE", "requires at most 12 bounded integer weights and an integer target"
    indices = witness.get("indices")
    if not isinstance(indices, list) or len(indices) > len(weights) or any(
            type(i) is not int or not 0 <= i < len(weights) for i in indices):
        return "REJECTED", "invalid subset witness"
    if len(set(indices)) != len(indices) or sum(weights[i] for i in indices) != target:
        return "REJECTED", "witness is not a subset summing to target"
    for size in range(len(indices)):
        if any(sum(candidate) == target for candidate in combinations(weights, size)):
            return "REJECTED", "a smaller subset attains the target"
    return "VERIFIED", "target attained and all smaller cardinalities excluded"


# Order of required source premises is part of the checker contract.
CHECKERS = {
    "line_projection": ("rational_euclidean", ("axis", "point"), _projection),
    "minimum_subset": ("finite_integer", ("weights", "target"), _minimum_subset),
}


def check(family, inputs, route):
    domain, keys, verify = CHECKERS[family]
    if route["domain"] != domain:
        return {"status": "OUT_OF_SCOPE", "reason": "witness asserts another domain"}
    if any(inputs.get(key) is None for key in keys):
        return {"status": "UNRESOLVED", "reason": "missing required premise"}
    status, reason = verify([inputs[key] for key in keys], route["witness"])
    return {"status": status, "reason": reason}
