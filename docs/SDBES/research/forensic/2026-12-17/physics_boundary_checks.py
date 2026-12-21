"""Transparent toy/definition checks. These are NOT paper replications."""
import json
import platform
from fractions import Fraction
from itertools import product
from pathlib import Path
import scipy
from scipy.stats import beta


def cp(k, n, alpha=.05):
    """Numerically evaluate the exact-coverage binomial interval definition."""
    return [
        float(beta.ppf(alpha / 2, k, n - k + 1)) if k else 0.0,
        float(beta.ppf(1 - alpha / 2, k + 1, n - k)) if k < n else 1.0,
    ]


def xor_bits(left, right):
    assert len(left) == len(right)
    assert all(bit in (0, 1) for bit in (*left, *right))
    return tuple(a ^ b for a, b in zip(left, right))


def gf2_dot(left, right):
    assert len(left) == len(right)
    return sum(a * b for a, b in zip(left, right)) % 2


def gf2_rref(rows, width):
    """Exact binary row reduction, with no floating-point operations."""
    matrix = [list(row) for row in rows]
    assert all(len(row) == width for row in matrix)
    assert all(bit in (0, 1) for row in matrix for bit in row)
    pivot_columns, pivot_row = [], 0
    for column in range(width):
        chosen = next((r for r in range(pivot_row, len(matrix)) if matrix[r][column]), None)
        if chosen is None:
            continue
        matrix[pivot_row], matrix[chosen] = matrix[chosen], matrix[pivot_row]
        for r in range(len(matrix)):
            if r != pivot_row and matrix[r][column]:
                matrix[r] = list(xor_bits(matrix[r], matrix[pivot_row]))
        pivot_columns.append(column)
        pivot_row += 1
        if pivot_row == len(matrix):
            break
    return tuple(tuple(row) for row in matrix[:pivot_row]), tuple(pivot_columns)


def gf2_span_membership(vector, rows):
    basis, pivots = gf2_rref(rows, len(vector))
    residual = tuple(vector)
    for row, pivot in zip(basis, pivots):
        if residual[pivot]:
            residual = xor_bits(residual, row)
    return not any(residual), residual


def direct_span_witness(vector, rows):
    """Independent exhaustive row-combination check, only for this tiny example."""
    for coefficients in product((0, 1), repeat=len(rows)):
        reconstructed = (0,) * len(vector)
        for coefficient, row in zip(coefficients, rows):
            if coefficient:
                reconstructed = xor_bits(reconstructed, row)
        if reconstructed == tuple(vector):
            return coefficients
    return None


H_X, H_Z = ((1, 1, 1, 1),), ((1, 1, 1, 1),)
n = len(H_X[0])
zero, stabilizer, logical = (0,) * n, (1, 1, 1, 1), (1, 1, 0, 0)
commutativity = [[gf2_dot(x_row, z_row) for z_row in H_Z] for x_row in H_X]
assert all(value == 0 for row in commutativity for value in row)


def x_syndrome(correction):
    """For an X correction, syndrome is H_Z times correction over GF(2)."""
    return tuple(gf2_dot(z_row, correction) for z_row in H_Z)


def correction_record(correction, reference):
    difference = xor_bits(correction, reference)
    in_span, quotient_residual = gf2_span_membership(difference, H_X)
    coefficients = direct_span_witness(difference, H_X)
    assert in_span == (coefficients is not None)
    same_syndrome = x_syndrome(correction) == x_syndrome(reference)
    return {
        "correction": correction,
        "error_sector": "X",
        "syndrome": x_syndrome(correction),
        "difference_from_reference": difference,
        "hamming_from_reference": sum(difference),
        "same_syndrome_as_reference": same_syndrome,
        "difference_in_X_stabilizer_row_span": in_span,
        "stabilizer_combination_coefficients": coefficients,
        "GF2_reduced_difference": quotient_residual,
        "logical_class_difference": not in_span if same_syndrome else None,
    }


# Exhaustively cross-check row reduction against explicit combinations on all 16 vectors.
all_vectors = tuple(product((0, 1), repeat=n))
for vector in all_vectors:
    for generators in (H_X, H_Z):
        in_span, _ = gf2_span_membership(vector, generators)
        assert in_span == (direct_span_witness(vector, generators) is not None)


def logical_distance(checks, stabilizers):
    weights = [
        sum(vector) for vector in all_vectors
        if all(gf2_dot(check, vector) == 0 for check in checks)
        and not gf2_span_membership(vector, stabilizers)[0]
    ]
    assert weights
    return min(weights)


rank_x = len(gf2_rref(H_X, n)[0])
rank_z = len(gf2_rref(H_Z, n)[0])
k = n - rank_x - rank_z
distance_x, distance_z = logical_distance(H_Z, H_X), logical_distance(H_X, H_Z)
stabilizer_record, logical_record = correction_record(stabilizer, zero), correction_record(logical, zero)
assert (n, k, min(distance_x, distance_z)) == (4, 2, 2)
assert stabilizer_record["same_syndrome_as_reference"] and logical_record["same_syndrome_as_reference"]
assert stabilizer_record["difference_in_X_stabilizer_row_span"]
assert not logical_record["difference_in_X_stabilizer_row_span"]
assert stabilizer_record["logical_class_difference"] is False
assert logical_record["logical_class_difference"] is True
assert stabilizer_record["hamming_from_reference"] > logical_record["hamming_from_reference"]

alpha_deposited_fraction = Fraction(1, 5)
self_heating = []
for q in (10, 100, 1000):
    fraction = alpha_deposited_fraction * q / (1 + alpha_deposited_fraction * q)
    assert fraction == Fraction(q, q + 5)
    self_heating.append({
        "Q_scientific": q,
        "alpha_self_heating_fraction": float(fraction),
        "exact_fraction": str(fraction),
    })

arrival_period_us, repeat_period_us, service_us, deadline_us = 1, 200, 10, 10
arrivals, finish, completions = list(range(10)), 0, []
for arrival in arrivals:
    finish = max(finish, arrival) + service_us
    completions.append(finish)
response_times = [finish - arrival for finish, arrival in zip(completions, arrivals)]
slow_fraction = Fraction(len(arrivals) * arrival_period_us, repeat_period_us)
mean_slow_demand = slow_fraction * service_us
assert mean_slow_demand < arrival_period_us
assert any(response > deadline_us for response in response_times)

out = {
    "scope": "Definition checks and exact small constructed example; no original paper experiment rerun",
    "runtime_versions": {"python": platform.python_version(), "scipy": scipy.__version__},
    "dt_self_heating_assumptions": {
        "Q_definition": "Q = P_fusion / P_aux; P_aux is deposited external auxiliary plasma heating, with powers in the same units.",
        "denominator": "Deposited alpha heating plus deposited external auxiliary plasma heating.",
        "deposited_alpha_power": "P_alpha = (1/5) P_fusion: a 20% D-T alpha-energy approximation with full deposition of that modeled alpha energy.",
        "exact_fraction_used": str(alpha_deposited_fraction),
        "formula_under_assumptions": "P_alpha / (P_alpha + P_aux) = Q / (Q + 5)",
        "qualification": "Incomplete alpha deposition, a more precise reaction-energy partition, or additional heating terms changes the formula. This is not electrical plant gain or a proof that any Q is physically achievable.",
    },
    "dt_self_heating": self_heating,
    "hypothetical_2_failures_15_billion_independent_trials": {
        "estimate": 2 / 15_000_000_000,
        "clopper_pearson_95_two_sided": cp(2, 15_000_000_000),
        "assumption": "15 billion independent Bernoulli trials; do not equate to per-round/per-logical-qubit rate without denominator conversion",
        "numerical_method": "SciPy beta quantiles evaluate the exact-coverage Clopper-Pearson definition; this is not an interval-arithmetic certificate.",
    },
    "css_4_2_2_counterexample": {
        "H_X": H_X, "H_Z": H_Z, "commutativity_mod2": commutativity,
        "rank_H_X": rank_x, "rank_H_Z": rank_z,
        "computed_code_parameters": {"n": n, "k": k, "d_X": distance_x, "d_Z": distance_z},
        "reference": zero,
        "feasible_stabilizer_equivalent": stabilizer_record,
        "feasible_nontrivial_logical": logical_record,
        "verification": "Exact GF(2) row reduction; all 16 binary vectors cross-checked against exhaustive stabilizer combinations; both witnesses and code parameters asserted.",
        "qualification": "Only compares syndrome-consistent X-correction candidates. BP versus OSD reconstruction distance remains a distinct useful feature.",
    },
    "throughput_is_not_deadline_proof": {
        "period_us": arrival_period_us, "slow_service_us": service_us,
        "slow_fraction": float(slow_fraction), "lanes": 1,
        "average_slow_demand_us_per_period": float(mean_slow_demand),
        "burst_of_slow_jobs": len(arrivals), "burst_repetition_period_us": repeat_period_us,
        "slow_job_arrival_times_us": arrivals, "slow_job_completion_times_us": completions,
        "response_times_us": response_times, "relative_deadline_us": deadline_us,
        "deadline_misses": sum(response > deadline_us for response in response_times),
        "last_completion_after_burst_start_us": completions[-1] - arrivals[0],
        "qualification": "Ten consecutive slow jobs every 200 one-microsecond periods have mean load below capacity, yet later jobs miss a 10-microsecond relative deadline. This example is not a proof of an unbounded or unstable queue.",
    },
    "postselection_correct_boundary": {
        "formula": "expected time per accepted independent attempt = mean attempt time / success probability; include state preparation, transport, readout, reset and selection costs",
        "qualification": "Not valid unchanged with correlated attempts or heterogeneous state-dependent costs",
    },
}
Path(__file__).with_name("physics_boundary_checks.json").write_text(json.dumps(out, indent=2))
print(json.dumps(out, indent=2))
