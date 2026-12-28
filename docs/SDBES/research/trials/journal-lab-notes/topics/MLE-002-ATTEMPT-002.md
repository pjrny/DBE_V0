# MLE-002-ATTEMPT-002 — Observation connectivity and rank-dependent reconstructability

Foundational Amplifier Lab Notes · mathematical discovery · research review.

This is a chronological journal of the reconstruction question, not a scientific or editorial promotion. Canonical technical evidence: [attempt receipt](../../math-learning/MLE-002-ATTEMPT-002.json) and [complete replay package](../../math-learning/MLE-002-ATTEMPT-002/README.md). Related historical question: [MLE-002-ATTEMPT-001](MLE-002-ATTEMPT-001.md), dated 2026-12-18 (observable preservation versus full recovery).

## 2026-12-26 — Original session and independent replay

Original mathematical session reported a connected/disconnected observation-mask counterexample and a completion-count rule under the session-local ID `MLE-006-20261226-RANK1-MASK-v1`. Original source package bytes and exact edge choices were unavailable. This is an independent deterministic recreation with equivalent witnesses, not recovery of the original files. The canonical catalogue associates this experiment with MLE-002 (reconstruction), not the pre-existing MLE-006 axiom-relaxation question; no axiom was relaxed.

**Hypothesis:** Covering every row and column might suffice for reconstruction.

**Exact result:** For a consistent observation mask of an m×n rank-one sign matrix, the number of distinct rank-one sign completions is 2^(c−1), where c includes all connected components of the bipartite graph, including isolated vertices. One sign per component, modulo the global sign, proves the count.

**Counterexample:** Two masks with five observations, both covering all three rows and columns: one connected and uniquely reconstructible, one disconnected and admitting two distinct completions. Row/column coverage alone fails.

**Replay:** 11,776 masks tested across four size/edge cases, exact integer enumeration and component predictor agree everywhere. 4,096 of 5,776 covering seven-edge 4×4 masks unique; 1,680 nonunique. [Exact output](../../math-learning/MLE-002-ATTEMPT-002/results.json) · [Checker](../../math-learning/MLE-002-ATTEMPT-002/rank1_mask_test.py) · [Checksums](../../math-learning/MLE-002-ATTEMPT-002/SHA256SUMS). Repeat execution and checksums passed.

**Follow-up:** A(t)=[[1,1,1+t],[1,1,1],[1,1,1]], t nonzero real, gives infinitely many distinct rank-two completions on the connected five-edge mask. Rank-one criterion does not generalize to exact real rank two; no claim about generic rank-two or rank-two sign matrices.

**Next:** Specify algebraic constraints for generic versus nongeneric rank-two recoverability and design a scoped exact comparison, with prior work checked before any novelty claim.

## Validation and substrate consideration

Formal: elementary proof and exact counterexamples under stated assumptions; no proof-assistant check. Experimental: deterministic synthetic replay, no held-out or performance comparison. Applied: no DBE transfer validation. [Mechanism registry](../../MECHANISM_REGISTRY.json) candidate `rank1-sign-observation-connectivity`. No scientific promotion; no public editorial approval; no Flywheel admission or new daily shadow-trial count.

## Review and feedback history

| Date | State | Evidence |
| --- | --- | --- |
| 2026-12-26 | REPRODUCED | Independent checker, exact results and checksum verification; original source not recovered. |
| 2026-12-26 | AWAITING_REVIEW | Review question: verify assumptions and identify relevant rank-two completion literature and transfer test. No reviewer acknowledgment or decision claimed. |

Append future revisions, counterexamples, review findings and exact source pins here without discarding earlier history.

## Weekly review — DBE-EVIDENCE-2026-W52 (2026-12-28)

[Weekly report](../2026-12-28-weekly/README.md) · [feedback](../2026-12-28-weekly/feedback.json). Correlation `DBE-EVIDENCE-2026-W52:MLE-002-ATTEMPT-002`. Review question: Check graph proof assumptions and rank-two literature. Source results unchanged; no independent validation or promotion. Feedback prepared, see weekly transport receipts.
