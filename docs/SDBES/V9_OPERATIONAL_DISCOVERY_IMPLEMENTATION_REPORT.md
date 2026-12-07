# V9 operational discovery: first executable campaign

**Development run:** December 6, 2026. This is a synthetic pilot for V9.0–V9.2, not an empirical evaluation or a scientific finding.

## What runs

[`sdbes/v9_campaign.py`](../../sdbes/v9_campaign.py) executes a finite, two-phase factorization campaign over Z[x]. The input declares source identities, targets, intermediate lemmas and candidate transformations. [`sdbes/v9_polynomial_checker.py`](../../sdbes/v9_polynomial_checker.py) independently recomputes exact coefficient products. The runner checks declared source identities before search, normalizes trailing zero coefficients, treats factor order as equivalent, and accepts a candidate only when its directed premises derive its factors and the checker verifies the final product.

Each run writes a substrate receipt, a separate scientific applicability receipt, a hash-chained event ledger and a materialized checkpoint. A complete event left ahead of its checkpoint after interruption is replayed and repairs the checkpoint. A changed source or corrupted ledger/checkpoint stops the run. Work, checker calls and events have finite caps. The adaptive policy can suspend a route and reopen it when a newly revealed target shares its premise. No verified result is discarded.

The corrupt control fixture adds the false Z[x] identity (x + 1)^2 = x^2 + 1. It is rejected as `SUBSTRATE_REJECTED` before any campaign event. This gate checks the **declared identities and structure**; it cannot establish that an external source is complete or that a mathematical result applies to a physical system. The scientific applicability receipt is `NOT_APPLICABLE` and scientific status remains `NOT_ASSESSED`.

## Reproduce the pilot

Run from the repository root with Python 3.12 or newer. Choose an output directory that does not yet exist.

```powershell
python -m sdbes.v9_campaign compare docs/SDBES/data/v9_operational_demo/factorization_clean.json .work/v9-factorization-demo --work-budget 18 --check-budget 16 --event-budget 64
python -m unittest tests.test_sdbes_v9_polynomial_checker tests.test_sdbes_v9_campaign -v
```

For manual pause and resume, use `start <fixture> <output>`, then `step <output>`, `reveal <output>`, and `status <output>`. `cancel <output>` records cancellation while an event slot remains. The runner's CLI prints the current receipt or a failure reason.

## Observed result

The run used the same 4,628-byte source pack, five candidate routes, independent checker, budgets, and phase-one reveal after three phase-zero action slots for every policy. Each reveal was ledger event 5. All policies verified both targets: two A outcomes, zero B/C/X. All rejected the invalid x^4 candidate. The adaptive policy reopened and executed the low-ranked shared-lemma route; the lemma was checked once and reused for x^6.

| Policy | Synthetic work units | Runtime checker calls | Candidate screenings | Failed work units | Recovered routes | Events | Retained bytes | Local wall seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Exhaustive | 15 | 7 | 9 | 1 | 0 | 7 | 13,896 | 0.13 |
| Frozen heuristic | 6 | 5 | 7 | 1 | 0 | 7 | 13,477 | 0.11 |
| Adaptive | 9 | 6 | 10 | 1 | 1 | 8 | 15,239 | 0.14 |

Each policy also made four substrate checks, reported separately from the finite runtime checker budget. The full local output is in `comparison.json` and per-policy ledgers. The observed efficiency result is **negative for adaptive recovery on this fixture**: it achieved the same verified targets as the frozen heuristic with three more work units, one more runtime checker call and more retained bytes. The recovered route demonstrates correct retention and reuse behavior, not a performance gain. One run of one manually constructed mathematical family cannot establish a general comparison; the wall times are diagnostic only.

For known targets, outcome A means a verified result is retained, B means a valid observed result was lost, C means all declared finite routes were rejected, and X means unresolved or unreleased. B is structurally unavailable in this preserving runner. Tests exercise C and X under modified or capped runs. The event ledger retains rejected candidates and suspension/recovery history. `retained_bytes` is current storage, not cumulative bytes written or read. Checkpoint rewrite I/O, CPU time, peak memory and candidate generation costs are not fully metered yet. The work units are declared synthetic costs.

## Next development gates

1. **V9.0 real evidence adapter:** Import reviewed, versioned records from the separate paper-intake track, including source hashes, claim scopes and exposure status. Keep external completeness and physical applicability checks domain specific. [Draft PR #25](https://github.com/pjrny/DBE_V0/pull/25) is an intake handoff, not a benchmark corpus.
2. **V9.1 campaign vocabulary:** Replace the fixed factorization pack with a small typed operator registry and an auditable interface for domain-specific checkers. Test directed premise invalidation and equivalence across more than one mathematical family.
3. **V9.2 resource and retention test:** Meter cumulative persistence, CPU and memory, then compare recovery decisions under matched budgets and a protected exploration quota. Retain negative outcomes. The current adaptive policy has no demonstrated cost advantage.
4. **Navigator integration:** Display immutable run receipts beside the planning workbench before changing the broader Universe and evidence views. Keep any scenario controls separate from scientific evidence state.

V9.3 bottleneck analysis and V9.4–V9.6 learning, representation experiments and larger benchmarking should follow these gates. The existing V1–V8 assessments and Observatory catalog are unchanged.

## R4 reconstruction and resource replay, December 7, 2026

The separate R4 development replay preserves the polynomial pilot above. It tests two additional exact certificate families. The projection checker accepts a vector on a given line when its residual is orthogonal to the line. The subset checker verifies a supplied set of indices reaches an integer target and exhaustively excludes every smaller cardinality. The eight candidate routes include alternative witnesses, a failed minimum, a wrong-domain projection and a better projection under a revised observation. A target requires both input premises. Either valid witness suffices for a family. The joint decision requires both families.

Run from the repository root using a fresh output directory. The benchmark creates a SQLite checkpoint and a JSON report.

```sh
python -m sdbes.v9_reconstruction benchmark docs/SDBES/data/v9_operational_demo/reconstruction.json .work/r4-replay
python -m unittest tests.test_sdbes_v9_reconstruction -v
```

Five successive source revisions produced 40 route assessments per mode. Incremental replay made 19 checker calls and reused 21 content-matched receipts. Full recomputation made 40 checker calls. Every status and reason matched. Withdrawing the subset target made the joint result unresolved. Changing one weight retained the valid alternative, and restoring the original inputs restored the original set of verified routes. All 80 route receipts, including rejections and scope mismatches, survived the final cold restore. These known-answer development cases exercise dependency handling. They provide no held-out estimate of discovery performance. [Fixture](data/v9_operational_demo/reconstruction.json) · [Recorded receipt](data/v9_operational_demo/reconstruction_receipt.json)

The runner stages an exact source copy and pins both checker and runner bytes. A single SQLite transaction commits each bounded slice and its integrity-chain tip. Check and wall-time limits leave unfinished routes resumable. A logical-storage limit reserves room for a certificate before the check. The tests also forcibly terminate a separate process after an uncommitted mutation and verify recovery of the prior receipts. Each committed slice reports restored rows, remaining queue length, elapsed and CPU time, payload bytes and retained SQLite bytes. The campaign report includes Python allocation peak, process I/O transfers and lifetime resident-memory peak on Windows/Linux. These figures cover the automated replay and restore. Fixture design labor and the cost of any transaction lost in an actual crash require separate accounting.
