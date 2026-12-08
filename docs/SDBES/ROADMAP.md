# SDBES canonical development and release index

Scope approved December 6, 2026, with O's federated Observatory correction. The historical V1–V8 release contracts stay frozen. This file is the current navigation index and delivery sequence; referenced specifications retain their original scope and history.

## One integration line

- Stable framework: SDBES at 6f721bdef3cd2e24d9db4c2049352ed62c98282d.
- V9 research foundation and discovery workbench are ancestors of the integration line.
- Draft PR #25 (local PDF intake) and #26 (finite campaign) are independent development contributions. Their exact history and intake artifacts are preserved in the integrated #27 line. Review the combined diff; do not delete branches, squash away provenance or close their PRs before integration acceptance.
- The physics Observatory branch feature/research-grade-physics remains independent; no change to its prompt, scoring, schedule, or catalogue.
- main and dimensions-beyond-energy remain distinct research/simulation tracks. They are not SDBES release numbers.

## Intake-layer definitions and integration baseline

**December 8, 2026 — clarified and accepted for development.** V0 and V0.1 name logical responsibilities ahead of the V1 ledger, not new scientific release numbers, databases, or replacements for the V9.0–V9.6 roadmap. The following contract maps the existing implementation; any broader adapter or admission behavior still needs a scoped test.

| Layer | Responsibility | Existing contracts and implementation |
| --- | --- | --- |
| V0 — upstream acquisition | Register independent sources, fetch or accept a pinned snapshot, retain exact bytes and upstream identity, compare revisions and report omissions. Independent Observatories own their collection policies. | `SDBES.ObservatorySources.1`, `SDBES.ObservatorySnapshot.1`, `SDBES.ObservatoryDelta.1`; `v9_observatory.py`, Git commit/blob resolution in `v9_admission.py`, `v9_polisim.py` |
| V0.1 — central intake and staging | Normalize identity candidates, stage and restore exact source batches, record source observations separately from work versions, admit selected verified artifacts, and acknowledge the staged inventory only under the implemented transaction contract. | `SDBES.ObservatoryLocalStage.1`, `SDBES.ManualArxivAdmission.1`; bounded local staging and selected versioned arXiv admission. PoliSim DOI and directory records remain staged leads, not admitted primary artifacts. |
| V1–V4 — scientific foundation | Register typed evidence and scoped claims, assess evidence and dependencies, authorize research tests and models. | Frozen V1–V4 R2 contracts remain the authority; an intake receipt is not itself an evidence assessment or proof of applicability. |
| V5–V8 and V9 — views and discovery | Read existing records; propose, execute and check bounded investigations using those contracts. | V9.0–V9.2 implement or extend the above intake and execution interfaces; V9.3+ consume them rather than creating another catalogue or claim system. |

Compatibility and handoff rules:

- Preserve immutable source identity, source-local record ID, pinned commit, blob and snapshot hash where verified, source row, work/version identity, and provenance. Offline caller-supplied pins are explicitly unverified until the remote-resolution path checks them.
- An upstream status, tag, importance, review, or absence of a legacy claim binding is not a scientific grade. Missing records, inaccessible sources and unrecognized schemas are unresolved or require review; no automatic refutation or promotion follows.
- Work/version identity and source observation are distinct. Do not equate a DOI candidate, an unversioned arXiv lead, a source row, or an exact-byte duplicate with a verified scientific claim. Preserve the exact raw source and its lineage when normalizing.
- Reuse the existing versioned receipt schemas and V1/V2 owners. Breaking semantics require an explicit schema version, migration or read adapter, preservation of prior receipts, and compatibility tests; unknown input must not be silently admitted. Do not introduce a competing ledger. V0/V0.1 are architectural labels; their scope is implemented across the existing V9.0–V9.2 code.
- The acknowledged cursor in the manual arXiv path denotes the durably staged inventory plus the selected admission transaction, not review of every record. The documented W23 recovery case and staged PoliSim read do not establish general unattended multi-format admission. Daily ingestion, broader primary-source adapters, and scientific promotion have separate gates.

**Accepted development integration baseline (December 8, 2026):** the owner's instruction to proceed accepts the clarified foundation at [PR #35 commit d276e1fb8f203de6654e09f7075d89fd35edfbc8](https://github.com/pjrny/DBE_V0/commit/d276e1fb8f203de6654e09f7075d89fd35edfbc8), with [successful CI](https://github.com/pjrny/DBE_V0/actions/runs/48022441463), built on PR #32 at 24b4ff20bda19360053bae9d22ca508d297c0f70. Earlier receipts retain their own pins. This accepts the isolated development starting point, not stable release, merging stacked PRs, scientific promotion, deployment or scheduler activation. The foundation handoff records R1–R4 evidence and remaining scope. PR #34 is incorporated into the isolated discovery development line at the reviewed pin 347326bc50c160e8479bd8e0a6c8b9bb7e8a6c28, including its final Trial 001 handoff. The original trial is linked, not retroactively executed against this foundation.

## Phase index

| Phase | Canonical reference | Integration responsibility |
| --- | --- | --- |
| V0 | [Upstream acquisition and compatibility](#intake-layer-definitions-and-integration-baseline) | Independent source snapshots and provenance |
| V0.1 | [Central intake and staging](#intake-layer-definitions-and-integration-baseline) | Identity candidates, durable staging and scoped artifact admission |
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
| R1 integration | Approved scope | Can both intake and pilot histories be reproduced? Are C/X labels scoped to their original benchmark contract? | Replayed the finite campaign and verified 286 local source files on the draft branch. [Handoff](FOUNDATION_INTAKE_HANDOFF.md) |
| R2a foundation leads | R1 schema compatibility | Does each shared operation have one meaning and explicit assumptions? Can a method enter with zero legacy claim bindings? | Reviewed nine method records. Reconciled 50 bibliographic leads, with two unresolved. [Bibliography](data/V9_FOUNDATION_BIBLIOGRAPHY.json) |
| R2b upstream read | R1 schema compatibility | Does the parser detect changes, preserve source lineage and withhold scientific promotion? Does retry duplicate any review work? | Authentic Human W23 passed manual remote intake, interrupted recovery and checked decision. [Decision](data/V9_W23_CHECKED_DECISION.json) |
| R3a contract regression | R1/R2 | Do existing V1–V8 conclusions still pass? Do changes retain scope and receipts? | Foundation branch passed framework checks on three Python versions and the Navigator tests and build. [CI](https://github.com/pjrny/DBE_V0/actions/runs/47917242209) |
| R3b existing-document replay | R2 + reviewed source manifests | Can independent reviewers trace each fresh assessment to a source? Is agreement actually independent evidence? | Fresh review of 15 cases with a second reader. Verified 32 source artifacts locally. [Replay](data/V9_FOUNDATION_REPLAY_2026-12-07.json) |
| R4 reconstruction/resources | R3 + scoped checker adapters | Do incremental and full reevaluation agree? Are alternatives, budget exhaustion and protected records preserved? | Two development families agreed on all 40 decisions. Incremental evaluation performed 19 fresh checks. [Benchmark](data/v9_operational_demo/reconstruction_receipt.json) |
| R5 manual/daily shadow read | R3/R4 + durable queue/admission + agreed limits | Can interruption recover without lost candidates or duplicate promotion? Is weekly review manageable? | Disabled pending gates |
| R6/V9.3 | R5 results | Would this gap brief change a downstream decision? Are alternative AND/OR routes and exploratory opportunities retained? | Later |
| V9.4–V9.6 | Verified trajectories + frozen evaluation families | Is a learned method worth its end-to-end cost; can redundant components retire safely? | Later |

At each join, check upstream inputs, downstream consumers, adverse evidence, and stop/reopen rules. A failing spot check reopens only dependent work; it does not authorize changes to scientific truth. Clarity, confidence coverage and creative exploration remain separate observations. The 60/20/20 preview allocation is a policy, not a measured quality score.

## Implementation and evidence references

### Discovery runs and methodological feedback

The [Discovery Runs index](data/V9_DISCOVERY_RUNS.json) points to existing V4 research tests and V9 campaign, reconstruction, intake and bottleneck receipts, with exposure, findings, limits, lessons, affected phases and next tests. No competing evidence ledger is introduced. The existing Discovery Workbench exposes a small searchable, collapsible read-only view. V9.1 owns execution, V9.2 resources and retention, V9.3 bottlenecks, V9.4 procedural learning, V9.5 experimental mathematics, and V9.6 comparative validation/simplification. V0/V0.1 and V1/V2 retain intake and evidence ownership.

Open-problem [DBE-SHADOW-001](research/trials/DBE-SHADOW-001/README.md) has original script, results, archival replay and manifest. The single run index links this archive, keeps development exposure, distinguishes observed counts from transfer hypotheses and retains negative findings. The original and replay agree on deterministic fields; a separate count/matrix check corroborated the finite cases. No general speed advantage or scientific promotion follows. The old intake slot redirects to the original archive.


The first bottleneck run followed the green foundation checks. OI-046 remains open after two surface-code simulations revealed conflicting interpretations of the same platform rule. [Run and reopening condition](V9_OI046_BOTTLENECK.md)

The [blinded pilot](V9_G4_PILOT.md) passed for rule 1.0. The canonical physics prompt change awaits human review. The [first proposed Goal 2 batch](V9_GOAL2_QUESTION.md) examines the 77 MW electrical-load assumption that can change a design's breakeven conclusion.

- [Whole-system architecture](V9_06_NEXT_PHASE_AND_SYSTEM_ARCHITECTURE.md)
- [Operational execution plan](V9_OPERATIONAL_DISCOVERY_EXECUTION_PLAN.md) and [pilot result](V9_OPERATIONAL_DISCOVERY_IMPLEMENTATION_REPORT.md)
- [Corpus reconciliation](V9_12_LOCAL_CORPUS_RECONCILIATION.md), [byte audit](V9_13_LOCAL_PDF_BYTE_AUDIT.md), [revision reviews](V9_14_ARXIV_REVISION_REVIEW.md), [direct conversion review](V9_15_DIRECT_CONVERSION_SOURCE_REVIEW.md), [intake checklist](V9_16_EXECUTION_CHECKLIST.md)
- [Research register](V9_03_MATHEMATICAL_RESEARCH_REGISTER.md), [evaluation corpus](V9_04_EVALUATION_CORPUS.md), [benchmark protocol](V9_05_EXPERIMENTAL_BENCHMARK_PROTOCOL.md), [bounded retention](V9_ADAPTIVE_INFORMATION_RETENTION.md)
- [Foundation source leads](data/V9_FOUNDATION_LEADS.json), [upstream source registry](data/OBSERVATORY_SOURCES.json), [existing-document replay manifest](data/V9_EXISTING_DOCUMENT_REPLAY_PLAN.json)

The source-leads file is a staging inventory, not a second evidence ledger. The two historically named V9_13 documents have distinct roles; the canonical index uses their descriptive names instead of treating the number as a release.

## Manual Observatory preview

Three independent upstreams are registered. For PoliSim, use the [manual first-read procedure](V9_POLISIM_FIRST_READ.md#repeat-the-manual-read) to verify the paper feed, policy and source directories at one upstream revision.

Use a locally obtained, immutable catalogue file from the registered source and its resolved commit. This preview does not perform or verify network retrieval. Preserve the exact source bytes and commit/blob binding separately.

```bash
python -m sdbes.v9_observatory current.json --source-id dbe-physics --commit <resolved-40-character-commit> --previous-catalog previous.json --previous-commit <previous-40-character-commit>
python -m unittest tests.test_sdbes_v9_observatory -v
```

Review all metadata deltas; stage them durably before cursor acknowledgement. A no-change run is valid; missing IDs are discrepancy signals. Independent upstreams may add more feeds without changing the SDBES scientific ledger. The central weekly DBE Discovery Scan is unchanged; no daily scheduler is activated here.

## Verification boundary

The previously reproduced 18-test polynomial pilot and its negative adaptive-cost result are still historical evidence. The new integration must have its own CI and fresh document-review receipts. No source-lead inventory, metadata comparison or test fixture proves original discovery or scientific applicability.


## Consolidation and deployment review — December 7, 2026 (historical checkpoint)

The paragraphs in this checkpoint describe the PR #31 stage, before the later PR #32 implementation and its source replay. Use the current execution tree, foundation handoff, and pinned baseline above for present readiness.

Audited integrated draft [6cdd2b4](https://github.com/pjrny/DBE_V0/commit/6cdd2b4770d952875495c1d1eb520ebeda5ae9cd), with PR #25 as a merge parent and PR #26 in its ancestry. [CI 47748514839](https://github.com/pjrny/DBE_V0/actions/runs/47748514839) passed the Python 3.10/3.11/3.12 framework jobs (V1–V7 checks and V9 adapters) and Navigator test/build. Contract verification is not fresh document assessment; the 15-case replay and nine method records remain staged. PR #27 is draft. Preserve the local PDF audit and unresolved identities/versions, not just successful matches.

[PR #30](https://github.com/pjrny/DBE_V0/pull/30) merged a tested minimal Observatory explorer: AND/OR filters, grouping, sorting, saved views and corrected time windows. [Pages deployment 47851946535](https://github.com/pjrny/DBE_V0/actions/runs/47851946535) succeeded at d012c0b6af180e72d7691c80250bd7070203d52d; direct live inspection unavailable in this review. The existing publisher checks out stable SDBES and replaces only the compiled navigator subtree. It does not publish the V9 draft. Complete R1–R4 gates and agree the exact release commit before advancing stable SDBES. Verify the scoped Pages build/live build identity and preserve a rollback path. Deployment, scientific validation and schedule activation are separate.

### First actual upstream comparison

Connector retrieval of research/catalog.json at dd3c21d7a04af3fbe3f5278b205f9610e2af9ba0 (December 2) and d012c0b6af180e72d7691c80250bd7070203d52d (published) returned the same Git blob 1a514511d8b860c3d65b1fcbe1c327bf8d156b17: 607 unique IDs, 39 runs, 150 without legacy bindings, 322 without sourceTier. Thus 0 added/changed/missing, 607 unchanged. This is a connector-backed content comparison, not an executed Python reader or admission. Reviews blob 5bf90b009f0525bace587692fc64f6f30d572c31: 493 cards, 492 distinct referenced IDs, including two previously identified orphan IDs. PR #28's 52 open issues and 16 proposed changes are a separate candidate artifact feed, not automatic evidence.

The local delta reader now has an optional `--stage-db` SQLite staging path using the existing parser: preserve exact bytes once per SHA-256, source/commit pins and deterministic batch receipts; replay without adding an identical batch; restore and recheck original bytes. Default caps: 100 batches and 64 MiB unique logical source bytes per local database, not physical file-size limits or optimized policies. No network identity verification, cursor advancement, scientific promotion, central deduplication/admission or scheduler. A stale caller-provided previous pin can still stage overlapping work: authenticated cursor and exactly-once admission remain gates. Keep staging DB outside Git; do not equate pending batches with active review items. Test cap rollback, tampering, no-change, source isolation and restore in existing CI.

### Consolidated architecture decisions

| Decision | Component | Acceptance criterion |
| --- | --- | --- |
| Retain | V1/V2 evidence, V3 joint-premise AND/OR routes, V4 tests/authorization | One scientific ledger and dependency semantics; no competing status model. |
| Consolidate | Independent Observatory inputs, shared parser and admission | Versioned identity/lineage, zero-legacy-binding methods, protected adverse evidence, no-change and partial-coverage receipts. |
| Extend | V9 Workbench, finite executor, AIRBD | Typed bounded campaigns, substrate/computation/applicability checks, measured resource and retention receipts, safe suspend/recover and scope-specific certified pruning. |
| Extend | V9.3 bottlenecks | End-to-end costs, blocked prerequisites, alternative routes and shared gates, coupled/parallel constraints. Centrality alone is not evidence of value. |
| Protect | Surprises, counterexamples, alternative representations and pillar reconstruction | Novelty, utility, uncertainty, evidence and cost separate; reserve unfamiliar routes with unknown immediate usefulness. Directional amplification/damping requires input/output, regime, units and evidence. Versioned pillar-revision proposals with discriminating tests. |
| Experiment | Sheaves, tensor pricing, learned landscape/message passing and invented operators | Compare native solvers and simple graph/fixed policies under matched total budgets; remove or suspend if no benefit. No global geometry or free research cost assumed. |
| Consolidate | Read and Discovery views | Reuse PR #30 explorer behavior and V8/V9 visualization, one shared typed query/read adapter, no second catalogue. |

Historical finite pilot: all policies retained two synthetic targets; exhaustive 15 work/7 runtime checks, fixed heuristic 6/5, adaptive 9/6 with a recovered route. Adaptive is not automatically superior. Preserve versioned target outcomes: SDBES.V9.FiniteRoutePilot.1 C = all declared routes rejected; general benchmark C = never observed. X meanings also differ. Do not combine incompatible totals. Keep 60/20/20 directed/exploration/checking as current preview budget policy, not a scientific quality score or measured optimum. Compare policies on frozen families with all resource and review costs.

### Two-area Navigator after integrated foundation

**Read:** plain searchable table, record-type filters/exclusions, grouping/sort, optional existing-data columns, saved views, detail drawer; reuse PR #30's interaction semantics/tests. Optional metrics/charts use typed queries, units, denominators and missing-value rules; upstream harvest gauges are not SDBES confidence.

**Discovery:** primary visual workspace shows the question, bottleneck, alternative derivations, methods, novelty or representation change, directional effects, expand/simplify/suspend/recover reason, budget, verification receipt and pillar-revision proposal. Paper cloud optional scoped neighborhood. Formula/if-then panels show sources, variables, units, allowed ranges, assumptions and policy-preview/hypothetical/measured distinctions. Lazy-load visual modules, bound relationships, stop hidden layouts; measure initial bytes, usable table latency, interaction cost and memory on same data and scaled fixtures. Preserve old evidence and links.

### Next ordered gates

1. Complete R1 acceptance and R2 reviewed source/method adapters, primary locators, unique work/version accounting, authenticated remote resolution and durable admission/cursor. Do not fabricate missing assessments.
2. R3 fresh document replay separately from regression; R4 additional mathematical families, incremental/full parity, resource receipts, conservative small-data suspension and restore tests.
3. Publish the accepted integrated foundation via scoped existing publisher; verify deployment and rollback. Report exact blockers rather than calling green CI deployment.
4. R5 bounded manual then daily shadow reads; preserve weekly central DBE Discovery Scan and independent upstream schedules. No overlapping timer or unattended promotion.
5. R6/V9.3 send bounded requests for bottleneck breakers, discriminating evidence, surprises, counterexamples, alternative methods and pillar challenges. Upstreams choose their own search approach. V9.4–V9.6 compare reusable operators, reconstruction and representation experiments; simplify by ablation. Integrate Read/Discovery on these same contracts.

No production deployment, scheduler change, scientific admission or fresh benchmark is claimed by this consolidation change.

## Foundation development run from PR #31

The [intake handoff](FOUNDATION_INTAKE_HANDOFF.md) records the W23 decision, historical regression, 15-case fresh replay, nine method assessments and two additional mathematical families. The [W23 receipt](data/V9_W23_CHECKED_DECISION.json) can be regenerated from the authenticated catalog and versioned primary paper. The stable publication and scheduled-reader decisions remain separate from this development run.


## December 8 integration review and contribution boundary

The cumulative PR #36 line contains PR #25/#26 by ancestry, followed by #27, #31, #32 and #35. The earlier integration merged PR #34 at 219ed1820c20ab9d4b3fabe080cb5f05a10eaaef (CI 48026912313); its subsequent handoff at 347326bc50c160e8479bd8e0a6c8b9bb7e8a6c28 is now reconciled as a second parent, preserving the exact trial archive. No changed-file overlap existed between these lines after #27 before reconciliation. Keep all PRs open for review; no force push, stable merge, deployment or upstream policy activation. PR #33 concerns prospective E-QEC review-rule adoption on the independent physics branch and is not part of this merge. Its small blinded development test does not authorize historical regrades. Later PR #34 edits must be compared against this pin; do not silently ingest moving heads.

The [research library](research/README.md) is the task catalogue and contribution entry point; the [Discovery Runs index](data/V9_DISCOVERY_RUNS.json) is the run/lesson index, not a second task catalogue or scientific ledger. Trial 001 retains its original source ID and immutable archive. The original run was standalone and same-author oracle-checked; archived deterministic replay and separate finite-count corroboration do not establish a held-out performance result. Existing V9 methods own pruning and equivalence; two bounded follow-up development trials exercised constrained search/native baselines and context-scoped equivalence/adversarial review. Do not activate additional schedules or public execution during this development step. See the research library's contributor pilot boundary. License/rights, maintainer approval, protected branches and untrusted-code isolation must be resolved before broader public contribution or hosted execution. The repository is public already; public read visibility is not permission to write or execute workloads.

### Consolidated review disposition

Compared the stable SDBES pin 6f721bdef3cd2e24d9db4c2049352ed62c98282d against the pre-review cumulative development pin 07be6526e7d5acabaac4b43bd2c7d857fca92700: 35 commits ahead, none behind, 111 changed paths, no removed paths; four-job CI 48027474481 passed there. All 25 phase/method file references and all 15 indexed artifact blob pointers matched the reviewed tree. The sole remaining PR #34 delta was the received handoff. PRs #25, #26, #27, #31, #32, #35 and #34 are inherited by the cumulative line; retain ancestry, do not separately squash/duplicate. Keep #33 on the independent physics policy track. Review a single cumulative diff against stable before any release. No PR is closed, stable branch advanced, or deployment triggered here. Public licensing/rights, branch protection (stable reported unprotected; no repository rulesets returned), contributor isolation and human release approval remain open. Repository-wide local execution is unavailable in this session because the local environment cannot resolve GitHub; use pinned connector reads and hosted CI, not a claim of fresh local full-suite verification.

### Executed contributor pilot and release boundary

[Trials 002 and 003](research/trials/README.md) were frozen at 0dce9d0fee232b3ac461d701041fc05663e5387f and executed at 0e67b0e1b72d696779c797aedfe4fbebb88a0cde. Their original artifacts are indexed, not copied to a second ledger. Green #39's 530 finite source cases and 16 development cases matched; retain the objective-change counterexample. Graph partitions, matrix families and 12 adverse certificate controls matched their scoped expectations; preserve the no-compression result. These are same-author bounded fixtures and not an integrated engine benchmark, independent contributor run, measured runtime gain or scientific promotion. Reuse the existing GATES/AIRBD and EQUIV/REUSE/BENCHMARK contracts. Before any admission, use the [single contribution workflow](research/README.md#submit-a-discovery-run--manual-preflight); its preflight checks only packet structure, trusted catalogue membership and bounded artifact bytes, never runs submitted code. Wider contribution and release require independent review, rights/license decision, protected branches and isolated execution policy. Keep upstream schedules unchanged.

### Cumulative release review and Navigator development slice

The preflight/trial integration at cf4480d332c2179bda8c6e3fb774c07d99a05b5d passed all four jobs in [CI 48030818659](https://github.com/pjrny/DBE_V0/actions/runs/48030818659), including exact Node replay of the two maintainer-curated fixtures, Python preflight tests on three versions, and Navigator tests/build. Against stable SDBES 6f721bdef3cd2e24d9db4c2049352ed62c98282d that candidate was 40 commits ahead, zero behind, 122 changed paths, no removed paths. PR #36 is the cumulative draft candidate; #33 remains separate. Readiness is development review, not stable acceptance. Required before broader contributor operation: explicit licensing/rights decision, enforced branch protection and PR review, independent contributor and checker review, trusted isolated execution policy and measured costs. Required before publication: explicit owner release decision, exact build identity and live/rollback verification; no automatic scheduler activation. R5 and cross-domain transfer gates remain independent.

The Navigator development slice now defaults to the existing evidence table with Read and Discovery as top-level areas; the optional Universe and Discovery modules are lazy imports. Explicit records/discovery/universe URLs and legacy lens-only URLs are preserved; bare entry intentionally opens Read. Read adds basic sorting and reversible exclusion of staged rows, and links the separate live Observatory explorer. Discovery links the single research library/preflight. These are scoped source-level improvements on existing adapters, not a new catalogue, scientific grade or a full configurable taxonomy redesign. Measure actual bundle and interaction costs and verify live/mobile rendering before asserting performance. Shared live query adapter, arbitrary columns/group/filter metrics and on-demand charts remain further UX work, not implemented by this slice.

## December 8 — owner-authorized stable publication review

The owner approved stable publication of the supported consolidated framework, subject to passing checks. Reviewed input c5c0c924425ea0b327642e1b2395c6e417aa36d8 passed all four jobs in [CI 48031480684](https://github.com/pjrny/DBE_V0/actions/runs/48031480684), including Navigator production build and exact shadow fixture replays. The stable and default-branch predecessors are 6f721bdef3cd2e24d9db4c2049352ed62c98282d and 39c5a17f80d5a0d40747af8cf9b9687cb0905377. The supported release contains all ten indexed records with zero scientific promotions. Previous development-only instructions above are historical checkpoints, superseded for this explicitly authorized publication only. Do not interpret the authorization as permission to run arbitrary external contributions, change scientific assessments, merge the independent physics rule PR #33, or start daily operation.

The release preflight also executes the original repository-wide pytest command as a distinct legacy compatibility job, without weakening its assertions. A failure in this separate job must be disclosed and reconciled before moving the default simulator branch. It does not invalidate the separately passing SDBES contract checks. The original simulator source and tests are unchanged from main; full-suite compatibility is checked rather than assumed. Rights/licensing, branch protection, independent review and hosted sandbox authorization remain gates to expanded contributor operation, not claims of completion. Publish the compiled Navigator alone on the existing Pages branch, retaining its original subtree 99f4b322312238ae3982156f0bd3aa3fec0f8a2d as a rollback reference and preserving the independent research catalog and reviews. Verify actual publication separately.

### Release preflight disposition

At 881e8429c2f63bc19e75873f472002e66769dd82 [run 48033308298](https://github.com/pjrny/DBE_V0/actions/runs/48033308298), all three framework jobs and the Navigator job passed. The independent repository-wide diagnostic returned 156 passed, 9 failed, 40 subtests passed. Nine failures: pellet initialization (list vs PlasmaParams); three controller constructor failures (HolographicEncoder block_size); fracton write signature; time-crystal clock missing time argument; holographic encoder constructor; two risk tests missing PlasmaState arguments. These source and test paths are unchanged relative to main, not new discovery failures. Maintain the original full-suite command as a separately reported legacy workflow; no skips, xfail, or altered scientific simulator behavior. Stable SDBES publication is scoped to its verified framework and read-only site. Default main promotion remains blocked by legacy compatibility; retain original simulator and physics branch histories. Preserve all existing PR histories and release the validated source through a non-force fast-forward only after its supported checks pass. Public contributor execution remains disabled.
