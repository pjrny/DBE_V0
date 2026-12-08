# DBE-SHADOW-001 — Amplifier discovery research report

**Run:** December 7, 2026 (America/Chicago). **Archive:** December 8, 2026. **Status:** SHADOW_TRIAL — standalone development fixtures, reproduced on archival replay, not independently validated production research.

## Purpose and boundary

Investigate existing mathematical work for reusable mechanisms that could unblock DBE research, rather than attempt to solve all external open problems. The one-time run inspected the 10 internal research families and five external physics probes at the [pinned commit](https://github.com/pjrny/DBE_V0/commit/8ba1f0a3b0db05a82698568e754c59cac1715837). It selected two candidate amplifiers and one outlier lead. The exact original task, timestamps and run ID are in [automation_receipt.json](automation_receipt.json); the [manifest](manifest.json) records the recovered source trail, rationale, coverage, scope, assumptions, transfer tests, references and exclusions. No upstream agent ran, no scientific promotion or production-state mutation occurred.

## A — Certified pruning (M002, P001)

The Chirikov-map challenge and Figueras–Haro–Luque's [a posteriori KAM methodology](https://arxiv.org/abs/1601.00084) motivated attention to certificate scope. The KAM result does not establish a DBE pruning theorem; the connection is an analogy that motivated a deliberately elementary development fixture. For a fixed maximization objective, if a verified upper bound U covers every feasible descendant and U < L for a verified feasible incumbent L, no descendant can improve or tie the incumbent. This preserves all optimal solutions. The fixture computes exact integer suffix bounds on four binary linear objectives and audits the DFS against exhaustive enumeration.

| Case | Exhaustive leaves | Visited leaves | Prune decisions | Audited descendants |
| --- | ---: | ---: | ---: | ---: |
| Positive weights | 256 | 1 | 8 | 255 |
| Mixed weights | 256 | 14 | 15 | 242 |
| All zero | 256 | 256 | 0 | 0 |
| Multiple optima | 256 | 28 | 18 | 228 |
| Total | 1024 | 299 | 41 | 725 |

Zero observed false prunes; every optimum retained. The 70.8% decrease is in complete candidate evaluations only, not end-to-end runtime or discovery cost. There were 676 bound checks, 672 child updates, 32 suffix setup steps and exhaustive verification. For the tested separable objectives, a direct sign-based native solution is stronger than DFS: the optimum and compact description of ties can be computed in linear time, while explicitly listing all tied assignments incurs output cost. The all-zero case illustrates no reduction. A prefix score alone is not a descendant upper bound: with feasible scores 00=0, 10=5, 01=10, pruning prefix 0 against incumbent 5 removes optimum 01. The misleading comment in the original script is preserved unchanged; the actual fixture and JSON are correct. No physical model, KAM proof or DBE branch executor was run.

**Proposed next test:** 16 small constrained dependency fixtures, exhaustive oracle and an appropriate strong native solver, 60 CPU seconds, including ties, objective changes, verification cost and recoverability. Any missed optimum or invalid descendant bound fails the scoped check. Map through GATES/AIRBD, V3/V9.2/V9.6. No new scientific claim.

## B — Exact equivalence compression (M001, M008, P004)

The [Golay preparation problem](https://lefttosolve.com/physics/p/golay-logical-zero-five-cnot-layers) and the source-reported [Infinity Machine research](https://arxiv.org/abs/2610.35579v1) motivated compact representations and reusable verification. The original report noted a 44-entangling-gate, depth-six result and a remaining depth-five question; these were not reproduced. The local fixture enumerated CNOT-only circuits of length zero to three on three fixed ordered wires. Exact F2-linearity means that the images of the basis vectors specify the complete linear transformation; XOR reconstruction was checked against every input.

| Metric | Result |
| --- | ---: |
| Circuit representations | 259 |
| Distinct transformations | 82 |
| Redundant representations | 177 |
| Exhaustive input comparisons | 2072 |
| False merges/splits | 0 / 0 |
| Basis-only gate applications | 2178 |
| Full-table gate applications | 5808 |

68.3% of representations were redundant in this domain. Basis-only application count was 62.5% lower, not a measured runtime gain. Identity and Z have identical classical basis-label permutations but different relative phase on the plus state. This counterexample is recorded as a mathematical example, not an independently executed quantum simulation. Do not transfer this representation to arbitrary quantum circuits or unrelated DBE mathematical objects without an exact scoped mapping and independent checker. Keep original derivations and costs even when sharing computation.

**Proposed next test:** two declared operator families, independent checker, phase/context-change cases, comparison to binary matrix composition or appropriate native representations including witness and caching overhead, 60 CPU seconds. Map through EQUIV/REUSE/BENCHMARK, V9.0/V9.1/V9.4. Any unequal consumer output under one key fails the equivalence contract.

## C — Adversarial verification (M010)

The original report noted source-reported evaluator loopholes and a computationally expensive self-improvement rejected in Infinity Machine. Treat this as motivation, not independent replication. For a checker C and intended property P, search for C(x) and not P(x). A single counterexample refutes scoped soundness. **Proposed, not executed:** 12 malformed/misleading offline candidates, independent property oracle, comparison with and without adversarial audit, 60 CPU seconds. Map to BENCHMARK and V9.6. Preserve failures; no live submissions.

## Coverage and evidence

The internal catalogue screening covered M001–M010: M001/M002 tested; M008 investigated through equivalence; M010 exploratory; M003–M007 and M009 deferred. All five physics targets were screened in the pinned catalogue. Live coverage was reported for Chirikov and Golay only; SK, Lieb–Oxford and Heisenberg pages were inaccessible in the original trial. The LTS library index, Chirikov and Golay contracts, KAM abstract and selected Infinity Machine sections are the five external artifacts reported as inspected. The original raw browsing trace and source bytes were not saved; do not infer full paper review, exact historical queries or independent source validation. See manifest for the reconstructed source-by-source rationale and exact repository document references. No original open problem was solved.

- Clarity: exact fixture domains and counterexamples, scoped next checks and alternatives.
- Confidence: exhaustive finite comparison and reproducible deterministic outputs; same author wrote both candidate and oracle. No machine-checked proof, independent author, physical validation or held-out benchmark.
- Creativity: candidate transfers from dynamical-system certification and quantum representation methods, plus an outlier on checker integrity. These are leads, not new scientific knowledge.

## Reproduce

From this archive directory on Linux with Python 3.13.5 (standard library only):

```sh
python dbe_shadow_trial.py > replay.local.json
python - <<'PY'
import json
with open('dbe_shadow_trial_results.json') as f: a=json.load(f)
with open('replay.local.json') as f: b=json.load(f)
volatile={'python','wall_seconds','process_cpu_seconds','peak_rss_kib_linux'}
assert a.keys()==b.keys()
assert all(a[k]==b[k] for k in a if k not in volatile)
print('Deterministic fields match')
PY
```

Original run: fixture wall 0.005524226 s, CPU 0.005512893 s, peak RSS 95,740 KiB. Archival replay: fixture wall 0.003876462 s, CPU 0.003863212 s, peak RSS 95,756 KiB. Runtime covers both approaches and audit; no matched speed comparison. Automation run interval 118.453 s is not CPU time and does not quantify model or retrieval cost. [Original script](dbe_shadow_trial.py), [original output](dbe_shadow_trial_results.json), [archival replay](dbe_shadow_trial_replay.json). Git blob SHA and SHA-256 checks are in manifest. All deterministic fields match. No held-out cases.

## Integration status

The trial used the earlier branch with green existing framework CI (47979939916), not the new manual foundation integration. Original R1–R5 status: handoff unavailable on queried ref, partial external reconciliation, fresh replay pending on that ref, standalone R4 development checks, no operational store. During archive work, a separate foundation handoff was found on [PR #32 at 24b4ff20](https://github.com/pjrny/DBE_V0/blob/24b4ff20bda19360053bae9d22ca508d297c0f70/docs/SDBES/FOUNDATION_INTAKE_HANDOFF.md). That document reports manual recovery, replay and reconstruction. It is neither authorization for production nor a retroactive integrated run. Review scope and method overlap at the eventual integration base.

The next useful decision is whether a candidate changes a real engineering or research decision at lower verified total cost than the strongest relevant baseline. Do not count fixture pass, original-problem resolution or repeated literature discovery as an automatic amplifier win.
