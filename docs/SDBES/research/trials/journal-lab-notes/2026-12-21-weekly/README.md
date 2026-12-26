# Weekly DBE experiment evidence log — December 14–20, 2026

**Record:** `DBE-EVIDENCE-2026-W51` · compiled December 21, 2026 · America/Chicago · **research review**.

This log consolidates **seven existing shadow-trial records, four linked MLE attempts, and one historical replay summary**. It ran no new experiments. Six selected trials are daily records; Trial 014 is supplemental. MLE attempts reuse their parent trial material, and historical replays are provenance checks rather than new discoveries or independent replications. The separately tracked daily review window remains **5/7**.

[Short digest](DIGEST.md) · [structured evidence and source hashes](evidence.json) · [feedback status](feedback.json) · [series and topic hub](../README.md) · [weekly workflow](../WEEKLY_EVIDENCE_WORKFLOW.md).

## Source scope and evidence meaning

All selected source reports were read at immutable revision [`d5b84df76f23763698cd308a5dd90cefc2c3998f`](https://github.com/pjrny/DBE_V0/commit/d5b84df76f23763698cd308a5dd90cefc2c3998f) on `sdbes/v9-foundations-observatory-roadmap`. The source cutoff is the December 20 evening supplemental record. The selection covers original reports dated December 14–20 and the December 17 replay receipt; it does not claim complete coverage of private Flywheel ledgers, other observatories or inaccessible conversations.

**Reported finite-check validation** means that a pinned source records a successful fixture/checker comparison. This compilation verified the source text and provenance, but did not download/reverify every archive, rerun experiments, formally prove the claims, or obtain independent reviewer validation. No new result is labeled a validated mathematical foundation. General performance, real-graph transfer and production readiness remain unverified. Negative controls and falsified claims are retained below.

## Completed records, benchmark outcomes and negative results

| Item and topic journal | Recorded benchmark outcome | Negative or limiting result |
| --- | --- | --- |
| [DBE-SHADOW-008](../topics/DBE-SHADOW-008.md) | 8,160/12,240 queries certified; 4,080 exact ties retained as unresolved; zero wrong certified decisions reported. | A cancellation stress case returned zero where the exact first component was near one. Dense native solve won on the smallest workload. |
| [DBE-SHADOW-009](../topics/DBE-SHADOW-009.md) | 24/24 queries and 520 optimal portfolio incidences agreed; cache rebuilt 12 rather than 24 times. | A deliberately stale structural cache was wrong on 5/24 revisions. Timing ordering reversed between original run and replay. |
| [DBE-SHADOW-010](../topics/DBE-SHADOW-010.md) | 12/12 optimum/tie queries agreed; 70 optimal portfolio incidences retained. | Paired-16 width varied 128-fold with order and serialized representation size 41.2-fold; explicit enumeration was smaller on the coupled family. |
| [DBE-SHADOW-011](../topics/DBE-SHADOW-011.md) | 96/96 bounds; 24/24 native optimum comparisons; 18 strict exclusions; zero lost optimal prefixes. | 44 loose upper bounds and 23 suboptimal lower bounds; one recorded upper value 19 versus optimum 10. |
| [DBE-SHADOW-012](../topics/DBE-SHADOW-012.md) | 45 queries in two orders: 90/90 comparisons agreed; 132 strict exclusions and zero false exclusions reported. | Non-strict negative control lost 274 winner incidences in 62/90 comparisons despite correct numerical optimum. |
| [DBE-SHADOW-013](../topics/DBE-SHADOW-013.md) | 180/180 bound and coverage checks; 12/12 native matches; 10,440 feasible coverage incidences. | Restricted-as-upper failed 105/180; relaxed-as-feasible failed 157/180. |
| [DBE-SHADOW-014](../topics/DBE-SHADOW-014.md) | 12/12 portfolios; 18 winners; 845 partition records; 72/72 deliberate semantic mutations rejected. | Digest-only comparison accepted 48/72 invalid semantic records. This tests receipt semantics, not cryptographic strength. |
| [MLE-002-ATTEMPT-001](../topics/MLE-002-ATTEMPT-001.md) | The declared marginal probabilities were preserved on all four designed states. | Full reconstruction and phase-sensitive coherence preservation failed. |
| [MLE-005-ATTEMPT-001](../topics/MLE-005-ATTEMPT-001.md) | 165 contextual records recovered exactly from the recorded bitmask encoding. | Truth-only projection produced 81 groups, 38 collision groups and 194 distinct-route collision pairs; route-only projection also lost context. |
| [MLE-004-ATTEMPT-001](../topics/MLE-004-ATTEMPT-001.md) | 96/96 retained coefficients matched; 3/3 unit inverse checks and 3/3 nonunit rejections. | Higher-degree terms are discarded; global division fails. |
| [MLE-003-ATTEMPT-001](../topics/MLE-003-ATTEMPT-001.md) | 8/8 gate truth-table checks and 48/48 tensor/direct product comparisons. | Associativity failed in 168/512 basis triples and 48/48 sampled triples, consistent with the established algebra. |
| [HISTORICAL-REPLAY-2026-12-17](../topics/HISTORICAL-REPLAY-2026-12-17.md) | 106 original manifest-listed artifact hashes, 14 remote ZIP blob identities and 11 matched semantic comparisons reported. | Original 002/003 packages remain missing; four replacement fixtures are reconstructions. Trial 008 review was not regenerated. |

Each linked item journal contains its method, baseline, exact source pin/hash, limitations, existing mechanism and unresolved-decision IDs, substrate consideration and review question. Machine-readable detail is in `evidence.json`.

## Methods worth considering for the mathematical substrate

These are **review candidates**, with all existing scientific statuses unchanged. Mathematics remains a cross-pillar substrate.

| Candidate / existing IDs | Why retain it | Gate still open |
| --- | --- | --- |
| Context and lineage preservation — `projected-enumeration`, `scoped-pruning`; MLE-005 | Recorded loss of routes/context shows why consumer requirements must be explicit. | Actual proof/dependency graph, independent held-out context and formal/semantic review. |
| Scoped bounds and verification contracts — `bounded-diagrams`, `witness-revalidation` | Finite checks separate a bound, feasible witness, full set of alternatives and complete coverage. | Native proof logging, real graph, total costs and independent review; no global performance inference. |
| Guarded established low-rank reuse — `low-rank-update` | Trial 008 records both correct decisions and a cancellation failure requiring fresh checks/fallback. | Native sparse-update comparison, conditioning regime, matched end-to-end costs and domain validation. |
| Established Taylor-jet representation — linked MLE-004 | Exact retained coefficients and restricted inverse domain are documented. | Independent dataset and concrete derivative consumer; warm native AD comparison; no new-algebra claim. |

MLE-002 and MLE-003 supply useful negative boundaries and explanatory distinctions. They do not justify full reconstruction, new division algebras or computational advantage. Earlier residual/adjoint material remains in the existing registry and can be reconsidered under its own equal-coverage gates; it is not new work this week.

## Replay, missing evidence and costs

The December 17 archival task reports seven original trial packages (004–010), separate replay packages, 106 manifest-listed hashes, 14 ZIP blob identities and 11 matched semantic comparisons. Original packages for **002 and 003 are still missing**; the four replacements are reconstructions. This weekly compiler has not freshly reverified the archive bytes.

The recorded successful replay batch used 41.31 CPU seconds, excluding initial wrapper failures. Other original execution times are available in pinned manifests and reports. They are not a complete total for source retrieval, model work, publication or human review. Aggregate time/tokens/cost for this compilation are **unknown**; no efficiency-gain claim is made.

## Feedback, journal writeback and review ownership

Every item has a stable correlation ID and a living topic journal. Initial state is **AWAITING_REVIEW**; no acknowledgment, returned review or promotion decision is inferred from this file's existence. Use the existing source-review and editorial coordination threads to return an item ID, exact source revision, correction/evidence links, reviewer/actor and disposition. The producer appends the return to the topic journal and weekly feedback record, then cross-links the relevant research-evolution or MLE entry when a substantive correction is supported. Keep disagreements visible.

Journal/Navigator owns reader integration; Intelligence owns editorial approval; Amplifier owns original trial receipts; SD-BES owns scientific validation/promotion. The existing editorial review index is a downstream pointer projection, not a runtime scientific ledger. The older Issue 01 retains its frozen 31-record scope; Trial 014 and MLE-003 are later additions, and this compilation is another derived journal entry.

### Item-specific questions

- **DBE-SHADOW-008** (`DBE-EVIDENCE-2026-W51:DBE-SHADOW-008`): Does the recorded scope justify retaining this established method as a reusable-method candidate while the native update comparison and conditioning checks remain open?
- **DBE-SHADOW-009** (`DBE-EVIDENCE-2026-W51:DBE-SHADOW-009`): Are the structural invalidation conditions and adverse outcomes stated completely, without turning fewer rebuilds into a speedup claim?
- **DBE-SHADOW-010** (`DBE-EVIDENCE-2026-W51:DBE-SHADOW-010`): Does the comparison retain the family/order dependence and distinguish serialized bytes from measured memory?
- **DBE-SHADOW-011** (`DBE-EVIDENCE-2026-W51:DBE-SHADOW-011`): Are upper values, feasible witnesses and preserved alternatives clearly distinguished in the record?
- **DBE-SHADOW-012** (`DBE-EVIDENCE-2026-W51:DBE-SHADOW-012`): Does the journal preserve the distinction between the right numerical optimum and all usable winning routes?
- **DBE-SHADOW-013** (`DBE-EVIDENCE-2026-W51:DBE-SHADOW-013`): Are the two invalid interpretations and the synthetic-only holdout qualification visible enough?
- **DBE-SHADOW-014** (`DBE-EVIDENCE-2026-W51:DBE-SHADOW-014`): Does the evidence support only the stated finite completeness checks, with native proof logging still open?
- **MLE-002-ATTEMPT-001** (`DBE-EVIDENCE-2026-W51:MLE-002-ATTEMPT-001`): Are the positive observable-only result and the failed full-inverse claim separated without implying general compression?
- **MLE-005-ATTEMPT-001** (`DBE-EVIDENCE-2026-W51:MLE-005-ATTEMPT-001`): Does the journal retain identity, context and alternatives separately from a pass/fail or numeric status?
- **MLE-004-ATTEMPT-001** (`DBE-EVIDENCE-2026-W51:MLE-004-ATTEMPT-001`): Can established Taylor-jet references be reused while keeping the DBE derivative application and performance claims unverified?
- **MLE-003-ATTEMPT-001** (`DBE-EVIDENCE-2026-W51:MLE-003-ATTEMPT-001`): Is this classified as a scoped explanatory result rather than a novel algebra or performance mechanism?
- **HISTORICAL-REPLAY-2026-12-17** (`DBE-EVIDENCE-2026-W51:HISTORICAL-REPLAY-2026-12-17`): Are recovered originals, fresh replays, missing originals and reconstructions distinguished without double-counting evidence?

## Existing resource areas

- [Trial archive and manifests](../../README.md)
- [Research evolution and retained insights](../../RESEARCH_EVOLUTION.md)
- [Mechanism registry](../../MECHANISM_REGISTRY.json)
- [Unresolved decisions and counterexamples](../../UNRESOLVED_DECISIONS.json)
- [Cross-domain transfer hypotheses](../../CROSS_DOMAIN_TRANSFERS.json)
- [Research metrics and original denominators](../../RESEARCH_METRICS.json)
- [Mathematical learning catalogue](../../math-learning/README.md)

Source files, source classifications and scientific gates remain authoritative. Returned feedback is appended, never substituted for original trial evidence.

## Handoff receipt — December 21

The [editorial review request](https://github.com/pjrny/DBE_V0/pull/61#issuecomment-7923161402) was posted and read back. The original journal commit is `d9c051621e704b423b74ed44a0b7d0a6136cd38b`; the review-index update is `5792a2beeac5d0362e541f3694466ebcff28f793`. Each item's feedback record now includes the request receipt. **Recipient ACK and returned review remain pending.**

Weekly compilation and feedback reconciliation are enabled for Monday mornings around 09:00 America/Chicago, beginning December 28. A separate instant feedback listener could not be created because webhook connector validation failed; no instant return/writeback is claimed. Current delivery and feedback states are in [feedback.json](feedback.json). Original evidence remains pinned and unchanged.
