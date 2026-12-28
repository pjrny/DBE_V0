# SDBES canonical development and release index

Scope approved December 6, 2026, with O's federated Observatory correction. The historical V1–V8 release contracts stay frozen. This file is the current navigation index and delivery sequence; referenced specifications retain their original scope and history.

## One integration line

- Stable framework: SDBES at 6f721bdef3cd2e24d9db4c2049352ed62c98282d.
- V9 research foundation and discovery workbench are ancestors of the integration line.
- Draft PR #25 (local PDF intake) and #26 (finite campaign) are independent development contributions. Their exact history and intake artifacts are preserved in the integrated #27 line. Review the combined diff; do not delete branches, squash away provenance or close their PRs before integration acceptance.
- The physics Observatory branch feature/research-grade-physics remains independent; no change to its prompt, scoring, schedule, or catalogue.
- main and dimensions-beyond-energy remain distinct research/simulation tracks. They are not SDBES release numbers.

## Phase index

| Phase | Canonical reference | Integration responsibility |
| --- | --- | --- |
| V1 | [Typed ledger](V1_TYPED_EVIDENCE_DEPENDENCY_LEDGER.md) | Source/method identity and provenance |
| V2 | [Claim evaluation](V2_CLAIM_EVALUATION_RULES.md) | Scoped evidence and assessment |
| V3 | [Structural semantics](V3_DEPENDENCY_MATHEMATICS_STRUCTURAL_SEMANTICS.md) | Joint premises, alternative routes, reassessment |
| V4 R2 | [Model composition](V4_R2_CAUSAL_DYNAMICS_MODEL_COMPOSITION.md) | Research tests, transfers, authorization |
| V5/V6 | [Workbench and staging](V5_V6_R2_EVIDENCE_WORKBENCH.md) | Review and concept staging |
| V7 | [Corpus stress test](V7_OBSERVATORY_SCALE_STRESS_TEST.md) | Integrity checks and exposure |
| V8 | [Complete visual release](V8_COMPLETE_RELEASE.md) | Receipt-backed visualization |
| V9 | [Master specification](V9_01_MASTER_SPECIFICATION.md), [approved scope](V9_13_FOUNDATIONS_AND_OBSERVATORY_RELEASE_ROADMAP.md) | Bounded discovery engine |
| V1.0 | Supported milestone, not yet released | Reproducible, maintainable operation within a declared scope |

## Execution tree and cross-check gates

Steps with independent input work can proceed together. Scientific promotion and daily activation cannot skip dependencies.

| Step | Depends on | Deliverable / quick cross-check questions | State |
| --- | --- | --- | --- |
| R1 integration | Approved scope | Can both intake and pilot histories be reproduced? Are C/X labels scoped to their original benchmark contract? | Combined draft tree and versioned outcome contract; full CI pending |
| R2a foundation leads | R1 schema compatibility | Does each shared operation have one meaning and explicit assumptions? Can a method enter with zero legacy claim bindings? | Candidate catalogue staged; primary sources and exact assumptions not yet reconciled |
| R2b upstream read | R1 schema compatibility | Does the parser detect changes, preserve source lineage and withhold scientific promotion? Does retry duplicate any review work? | Manual offline delta implementation; durable queue/remote resolver pending |
| R3a contract regression | R1/R2 | Do existing V1–V8 conclusions still pass? Do changes retain scope and receipts? | CI configured; current results require verification |
| R3b existing-document replay | R2 + reviewed source manifests | Can independent reviewers trace each fresh assessment to a source? Is agreement actually independent evidence? | Draft replay manifest; fresh assessment not run |
| R4 reconstruction/resources | R3 + scoped checker adapters | Do incremental and full reevaluation agree? Are alternatives, budget exhaustion and protected records preserved? | Existing finite pilot only; additional families and metering pending |
| R5 manual/daily shadow read | R3/R4 + durable queue/admission + agreed limits | Can interruption recover without lost candidates or duplicate promotion? Is weekly review manageable? | Disabled pending gates |
| R6/V9.3 | R5 results | Would this gap brief change a downstream decision? Are alternative AND/OR routes and exploratory opportunities retained? | Later |
| V9.4–V9.6 | Verified trajectories + frozen evaluation families | Is a learned method worth its end-to-end cost; can redundant components retire safely? | Later |

At each join, check upstream inputs, downstream consumers, adverse evidence, and stop/reopen rules. A failing spot check reopens only dependent work; it does not authorize changes to scientific truth. Clarity, confidence coverage and creative exploration remain separate observations. The 60/20/20 preview allocation is a policy, not a measured quality score.

## Implementation and evidence references

- [Whole-system architecture](V9_06_NEXT_PHASE_AND_SYSTEM_ARCHITECTURE.md)
- [Operational execution plan](V9_OPERATIONAL_DISCOVERY_EXECUTION_PLAN.md) and [pilot result](V9_OPERATIONAL_DISCOVERY_IMPLEMENTATION_REPORT.md)
- [Corpus reconciliation](V9_12_LOCAL_CORPUS_RECONCILIATION.md), [byte audit](V9_13_LOCAL_PDF_BYTE_AUDIT.md), [revision reviews](V9_14_ARXIV_REVISION_REVIEW.md), [direct conversion review](V9_15_DIRECT_CONVERSION_SOURCE_REVIEW.md), [intake checklist](V9_16_EXECUTION_CHECKLIST.md)
- [Research register](V9_03_MATHEMATICAL_RESEARCH_REGISTER.md), [evaluation corpus](V9_04_EVALUATION_CORPUS.md), [benchmark protocol](V9_05_EXPERIMENTAL_BENCHMARK_PROTOCOL.md), [bounded retention](V9_ADAPTIVE_INFORMATION_RETENTION.md)
- [Foundation source leads](data/V9_FOUNDATION_LEADS.json), [upstream source registry](data/OBSERVATORY_SOURCES.json), [existing-document replay manifest](data/V9_EXISTING_DOCUMENT_REPLAY_PLAN.json)

The source-leads file is a staging inventory, not a second evidence ledger. The two historically named V9_13 documents have distinct roles; the canonical index uses their descriptive names instead of treating the number as a release.

## Manual Observatory preview

Use a locally obtained, immutable catalogue file from the registered source and its resolved commit. This preview does not perform or verify network retrieval. Preserve the exact source bytes and commit/blob binding separately.

```bash
python -m sdbes.v9_observatory current.json --source-id dbe-physics --commit <resolved-40-character-commit> --previous-catalog previous.json --previous-commit <previous-40-character-commit>
python -m unittest tests.test_sdbes_v9_observatory -v
```

Review all metadata deltas; stage them durably before cursor acknowledgement. A no-change run is valid; missing IDs are discrepancy signals. Independent upstreams may add more feeds without changing the SDBES scientific ledger. The central weekly DBE Discovery Scan is unchanged; no daily scheduler is activated here.

## Verification boundary

The previously reproduced 18-test polynomial pilot and its negative adaptive-cost result are still historical evidence. The new integration must have its own CI and fresh document-review receipts. No source-lead inventory, metadata comparison or test fixture proves original discovery or scientific applicability.
