# Discovery intake and integration handoff

## December 20, 2026 · What to use

Open the [combined research directory](DISCOVERY_RESEARCH_INDEX.md) for 136 paths across the stable foundation, daily research, intelligence pilot and forensic dossier. It links six identical files once and retains both versions of two differing notes. The [intake check](data/v9_incoming_checks/2026-12-20-three-sources.json) and [archive comparison](data/v9_incoming_checks/2026-12-20-discovery-links.json) are development receipts. The [stable run index](data/V9_DISCOVERY_RUNS.json) still owns its ten recorded investigations.

**The manual foundation is available.** [Foundation handoff](FOUNDATION_INTAKE_HANDOFF.md) and [manual source registry](data/OBSERVATORY_SOURCES.json) are on [stable SDBES](https://github.com/pjrny/DBE_V0/tree/bc671606e0a17813ece994c2a8fc39f0c9ad1abd/docs/SDBES). All three source registrations disable automatic reads. The separate operational branch, complete runtime store and automatic feed manifest expected by the daily reader were unavailable in the inspected branches. A temporary replay cannot establish a production cursor. Continue shadow review without advancing a queue.

### Responsibilities and folders

| Work | Owner and write location | What crosses the boundary |
| --- | --- | --- |
| Collection and native classification | Q=1000, Authentic Human and PoliSim maintain their own catalogs, reviews and schedules. The central scan also performs the broader DBE search. | Independent source commit, record, native decision, policy, claim and limits. A mirrored report carries the same lineage. |
| Source verification and recovery | Discovery intake, [PR 40](https://github.com/pjrny/DBE_V0/pull/40). Readers in `sdbes/`, checks in `scripts/` and `tests/`, dated receipts in `docs/SDBES/data/v9_incoming_checks/`. | V0 source snapshots and V0.1 candidate identities, prior revisions, discrepancies and replay evidence. Preserve unbound work and adverse evidence. |
| Ontology and evaluation | SD-BES framework owners maintain [V1–V9 semantics](ROADMAP.md) and regression gates. Intake proposes matches into existing IDs. | Keep observations, publication versions, claims, methods, evidence and dependencies distinct. V1–V4 own registration, assessment, structure and authorized use. Only reviewed decisions change canonical status. |
| Research and mathematical learning | Daily Amplifier owns the [trial archive](https://github.com/pjrny/DBE_V0/tree/dc5c1570e68031c3cc6dd1f458ec110cda6243b1/docs/SDBES/research/trials), mechanism registry and `math-learning/`. | Mathematical foundations serve all pillars. Experiments keep prior attempts, limitations, costs and falsifiers. A reconstruction stays separate from an original run. |
| Interpretation and exploration | [V8 Knowledge Universe](V8_MULTIDIMENSIONAL_KNOWLEDGE_UNIVERSE.md) and [V9 discovery](V9_01_MASTER_SPECIFICATION.md). | Preserve alternatives, outliers, counterexamples and directional hypotheses. Conceptual proximity is an exploration cue. Reopen only affected work when its assumptions or inputs change. |
| Reporting, feedback and Navigator | [PR 61](https://github.com/pjrny/DBE_V0/pull/61) owns `docs/SDBES/research/intelligence/`. [PR 63](https://github.com/pjrny/DBE_V0/pull/63) owns the stable Navigator link proposal. [PR 57](https://github.com/pjrny/DBE_V0/pull/57) holds the forensic dossier. | Consume pinned receipts and source gaps. Keep proposed Flywheel questions at desk review. No repeated search, simulated admission, publication or trial dispatch. |

### Source verification

Three manual comparisons used the Dec 9 Physics and Authentic Human references and the Dec 7 PoliSim reference. A second pass reconstructed each delta from staged bytes without making duplicate batches. Source freshness follows the file, even when unrelated commits advance the branch.

| Source and reporting alias | Rows now | Added / changed / missing | No DOI or arXiv ID parsed | Finding |
| --- | ---: | ---: | ---: | --- |
| [DBE Physics](https://github.com/pjrny/DBE_V0/blob/718267909e14d192cf3c78cd5fa74a277990ec9f/research/catalog.json) · `q1000` | 699 | 92 / 0 / 0 | 7 | Catalog and reviews dated Dec 16. The 92 added rows matched 92 added cards and all local actions agreed, including 64 HOLD and 28 REJECT. Claims and version files retained identical blobs. |
| [Authentic Human](https://github.com/pjrny/authentichuman/blob/b2b6ce44b06432c29003bc429882ec9520fa75e0/data/observatory.tsv) · `authentic_human` | 61 | 0 / 0 / 0 | 46 | The TSV is byte-identical across the compared commits. This says nothing about unrelated project updates. |
| [PoliSim](https://github.com/pjrny/PoliSim-DBE-Game/blob/bc09bfc68199004f45ce014ca344a698f6300fa6/game/observatory/data/discovered_online.json) · `pes` | 16 | 0 / 0 / 0 | 0 | All tier U. Preserved the quality policy and directory counts separately. Three optional files were absent, covering foundations, scholar discovery and the foundation registry snapshot. No current nightly completion inferred. |

The 776 observations contain no shared DOI or arXiv identifier **detected across these feeds**. The 53 rows without a parsed identifier and possible aliases limit coverage. Never infer 776 distinct studies. In the reporting registry, `dbe` and `amplifier` are additional reporting inputs. A second route to the same work supplies provenance without adding independent support.

**Primary checks and open exceptions**

- [W23](data/V9_W23_CHECKED_DECISION.json) matched the exact v2 article and appendix listing. The existing ideal circuit checker reproduced the saved decision. The upstream link remains unversioned. The [Helios v3](https://arxiv.org/html/2512.08027v3) check verified the asserted revision and recorded article bytes only.
- All six [previously identified v2 PDFs](V9_14_ARXIV_REVISION_REVIEW.md) matched the archived lengths and SHA-256 values when fetched again. All six upstream rows still specify v1 with HOLD. Preserve both versions of each work and review the changed scope before changing any judgment. Start with ModeCast's comparison boundary.
- Two older review references lack matching catalog IDs, `2609.20725` and `2609.20985`. No exact [Kong DOI](V9_15_DIRECT_CONVERSION_SOURCE_REVIEW.md) appeared in the parsed catalog. Resolve aliases before proposing additions. The two [bibliographic holds](data/V9_FOUNDATION_BIBLIOGRAPHY.json) at 14 and 28 remain open.
- The temporary stage retained three batches, six source pins and four distinct catalog byte streams. No admission tables, acknowledgments or scientific promotions. An unavailable input aborts this fixed replay. It cannot produce a partial success or replace any operational state.

### Branch consolidation sequence

1. **Keep existing history.** Stable `bc671606` contains the #25, #26, #31, #32, #35 and #36 foundation heads and the earlier shared #27/#34 work. #34 subsequently merged into the active daily research line. Do not apply the older patches again. Keep the independent physics, paper, simulation and backup branches separate. PRs 54 and 56 remain pending upstream.
2. **Use pinned links now.** The active research branch at `dc5c1570` and stable share `347326bc`. Git counted 37 commits exclusive to research and 20 exclusive to stable. A local merge preview against the incoming branch at `b389b549` conflicted on the trials README. Preserve the stable receiving disposition and both trial histories. Trial 001 has an identical Git tree. Stable 002/003 are contributor fixtures. Their hashes differ from the two missing Amplifier originals recorded by Trial 004. Keep the dated reconstructions separate. Match on origin, run ID and manifest hash. A repeated label is insufficient.
3. **Review by directory.** The preview against #61 also conflicted on `navigator/src/App.tsx`. Review the intelligence directory independently and use the stable-specific #63 proposal for the UI. #57 and #63 each produced a clean individual merge preview against the intake pin. Those checks cover Git paths only. They grant no release approval. Recheck branch heads before any merge.
4. **Next operational gate.** First establish the actual owner, transaction contract and complete store for the scheduled reader. Exercise interrupted persistence, duplicate restart, changed and withdrawn rows, and the admission budget in isolation. Then link bounded research requests and responses. An unresolved source, a suspended investigation and evidence against a claim remain separate states.

### Repeat these checks

Use Python 3.10+ and Git. The source check reads public Git and arXiv revisions into temporary storage. The directory check needs the pinned commits for stable SDBES, the research branch and the two review branches. No archived trial code runs.

```sh
python -m unittest tests.test_sdbes_v9_observatory tests.test_sdbes_v9_admission tests.test_sdbes_v9_polisim tests.test_sdbes_v9_w23 -q
python -m scripts.verify_discovery_intake --verify docs/SDBES/data/v9_incoming_checks/2026-12-20-three-sources.json
python scripts/verify_discovery_links.py --verify docs/SDBES/data/v9_incoming_checks/2026-12-20-discovery-links.json
```

The archive check compared seven original and seven replay ZIPs for 004–010 with their recorded Git references, plus three archives for 011–013. It checked the three linked MLE attempts and source aliases. This is an integrity check with zero new scientific runs. The dates and pending work below describe the earlier handoff.

## Original receiving handoff — December 8, 2026

Development only. No merge, deployment, new scheduler, automatic assessment or claim promotion.

## Pinned base and overlap

The owner accepted the clarification at d276e1fb8f203de6654e09f7075d89fd35edfbc8. The maintainer's cumulative PR #36 explicitly publishes the supported stable descendant bc671606e0a17813ece994c2a8fc39f0c9ad1abd; this is the isolated branch's base, 27 commits ahead with zero divergence. The original PR #25, #26, #27 and final #34 pins are ancestors. No re-import of the open-problem trial, no changes to prior receipts. The stable framework CI passed; the separate unchanged legacy simulator diagnostic reported 9 failures, 156 passed and 40 subtests passed. This is not a claim of full legacy compatibility.

- V0 = upstream acquisition, V0.1 = central staging/admission. Existing V9.0–V9.2 implement these responsibilities; V1–V4 retain frozen scientific ownership. No new release numbers or evidence database.
- Existing V9.1 execution, V9.2 retention, V9.3 bottlenecks, V9.4 procedural learning, V9.5 experimental mathematics, V9.6 validation remain the owners. The stable Discovery Runs index already links ten investigations including Trial 001–003; retain their original inputs and negative results. Do not pool historical C/X labels across incompatible definitions or claim adaptive speedup.
- Preserve anomalies, alternative representations, counterexamples, regime-specific amplification/damping, pillar challenges and protected exploration as investigation purposes, not as scientific grades. The existing retention and assessment contracts are unchanged. Outgoing request linkage and explicit purpose/relationship extensions are later scoped work; no parallel request, candidate, admission or pillar schema is introduced by this slice.
- The stable Navigator already has Read and Discovery entry points; do not rebuild it here. The remaining shared live intake adapter is downstream of tested incoming staging.

## Catalog handoff verification (metadata, not recataloging)

The preserved reconciliation and verification receipts refer to the December 2 physics snapshot at 40b54df6b00febdcbb399b17d7564c15514cac11, catalog blob 1a514511d8b860c3d65b1fcbe1c327bf8d156b17, review blob 5bf90b009f0525bace587692fc64f6f30d572c31. 607 catalog records; 286 local inventory entries, 133 matched metadata rows covering 129 distinct catalog records, 97 of those with review cards. 127 unmatched rows, 18 DOI-suffix candidates, 3 partial identifier hints, 5 title-only candidates; 222 unknown versions, 6 local-newer. The subsequent foundation byte audit reports 286 verified PDFs and 281 unique byte streams, not 286 scientific admissions. Bibliography: 48 distinct matches, two unresolved out of 50; 15 development replay cases, nine method records, seven adverse controls, 32 locally verified primary artifacts. These are different populations and evidence scopes. The receiving run does not possess the owner-held PDF bytes or independently redo the paper review. Retain the unresolved queue; no inferred identities or scientific credit.

## Incoming updates — first implementation slice

Use one versioned envelope SDBES.ObservatoryIncoming.1 around the existing ObservatoryLocalStage.1 and ObservatoryDelta.1 receipts. The existing registered-source resolver checks official branch ancestry and exact Git blob bytes; the stage uses the same SQLite tables and replays the candidate delta from stored raw bytes. The outer receipt records the verified revision, artifact SHA-256, blob, coverage and previous pin; the inner staging binding label is deliberately unchanged. Catalog coverage is not completeness of science or upstream collection. A missing prior, bad blob or unsupported adapter raises before staging; cap failure preserves the prior staged inventory. Missing IDs are discrepancy signals, not deletion or refutation. Same work from different feeds remains separate observations, not independent evidence. No cursor acknowledgement or primary-artifact admission occurs.

Manual command (from this branch, local SQLite outside Git):
```sh
python -m sdbes.v9_incoming --db ../incoming.sqlite --source-id authentic-human --commit 10ceefa3aeffa0edde8d7e31f1472c13f360708c --previous-commit 10ceefa3aeffa0edde8d7e31f1472c13f360708c
python -m pytest -q tests/test_sdbes_v9_observatory.py tests/test_sdbes_v9_admission.py tests/test_sdbes_v9_polisim.py
```
At the original December 8 handoff, the first command was a pinned real-source no-change replay recipe only. The same source pin and catalog blob 420db30bc9f0efe611f1fdd0e3304d9cd02b822f had been verified through repository metadata. Actual December 9 execution and durable replay are recorded below. The wrapper handles DBE Physics and Authentic Human. PoliSim continues to use its existing companion-aware manual reader; do not bypass quality gates. Left to Solve remains a staged lead, not a live source. Partial or unavailable snapshots do not advance cursors; the runner reports errors, not durable partial batches. Persist returned receipts alongside local run outputs if needed; the existing SQLite staging contract persists the raw bytes and inner receipt only. No production queue, generalized multi-format admission, request/response linkage, or continuous watcher is claimed. The weekly DBE Discovery Scan remains unchanged.

## Validation boundary

New fixture cases exercise pinned revision change, missing rows, same-pin replay, cross-feed identity candidates without admission, invalid prior/blob, unsupported source and cap exhaustion using the existing stage and restore path. Existing framework CI includes this test file. The original handoff deferred live remote resolver replay and affected framework validation; the dated results below supersede that pending status for the specified pin and checks. Independent source and scientific review, broader exploration acceptance cases, held-out benchmarks, aggregate costs, legacy simulator failures and final publication remain separate gates.

## December 9 cross-check and actual source replay

The reviewed incoming code is PR #40 head `ce9e8a149b0223c6e3d5f45077511e046965ae50`. Its [push framework run 48219017451](https://github.com/pjrny/DBE_V0/actions/runs/48219017451) and [pull-request framework run 48238616959](https://github.com/pjrny/DBE_V0/actions/runs/48238616959) both completed successfully. A separate local invocation of `python -m unittest tests.test_sdbes_v9_observatory tests.test_sdbes_v9_admission tests.test_sdbes_v9_polisim -q` passed all 40 tests. These receipts apply to the incoming implementation, not to later changes on its descendants.

The full local SDBES adapter sweep (`python -m pytest -q tests/test_sdbes*`) then passed **152 tests and 40 subtests** on Python 3.12. The V3 reference checks, foundation inventory/adverse-control check, frozen 10-case G4 pilot, 15-case V1–V4 regression and V4 R2 requirement audit also passed; the foundation inventory check does not re-read the 32 historical primary artifacts. Navigator passed **46 tests in six files** and its TypeScript/Vite production build. One pytest environment deprecation warning did not affect the test outcomes. No runtime implementation defect was identified in this cross-check.

The [independent legacy simulator run 48219017416](https://github.com/pjrny/DBE_V0/actions/runs/48219017416) still returned **9 failed, 161 passed, 40 subtests passed**. The failures remain the unchanged simulator API mismatches described in the canonical roadmap. The earlier 156-pass stable receipt above remains historical evidence at its own pin. No simulator assertions were skipped or weakened by this cross-check.

Both adapters were then exercised through the actual remote resolver, with identical current and previous pins, and restored from their local SQLite staging databases:

| Source | Pinned source commit | Actual result | Preserved evidence |
|---|---|---|---|
| Authentic Human | `10ceefa3aeffa0edde8d7e31f1472c13f360708c` | 61 current and unchanged; 0 added, changed or missing; all 61 without legacy bindings. A second live receive into the existing database returned the identical stored stage and delta. | [Full incoming receipt](data/v9_incoming_checks/2026-12-09-authentic-human.json); [before/after replay check](data/v9_incoming_checks/2026-12-09-authentic-human-replay-check.json) |
| DBE Physics | `cf32182926e23c11046cd8fb909fd39d0902ebf9` | 607 current and unchanged; 0 added, changed or missing; 150 without legacy bindings. A live receive into a fresh database reproduced the delta through offline restore. | [Full incoming receipt](data/v9_incoming_checks/2026-12-09-dbe-physics.json); [durable restore check](data/v9_incoming_checks/2026-12-09-dbe-physics-replay-check.json) |

Authentic Human resolved **39,345 bytes**, Git blob `420db30bc9f0efe611f1fdd0e3304d9cd02b822f`, SHA-256 `b59e95dfb6808711bde7d5fd49e33b2e0bca0dfa197e762fc4e30e69a3399577`. Its batch is `3839d8602412c5bd6b1c9b85dd5fd1314b2fc950bd89af5edd5caf48201d3b4c`. The second call preserved exactly one batch, one snapshot and one source pin. DBE Physics resolved **1,373,391 bytes**, Git blob `1a514511d8b860c3d65b1fcbe1c327bf8d156b17`, SHA-256 `55c581da864114f379e2f24952dd786d02b20f89db090d179f348da8a0bce558`; batch `fb7948ab3961ab870980b2412cc41e693179f37a70fb1b9ee9c7dfe57caeb570`. Its fresh database contains one batch, one snapshot and one source pin.

Each returned zero candidates, admissions and scientific promotions; the outer cursor status remained `STAGED_NOT_ACKNOWLEDGED`. Neither database contains admission tables. The underlying delta retains its existing `PREVIEW_NOT_ACKNOWLEDGED` label. Full receipts retain `resource_measurements: null`; separate check logs record host wall time for these actual calls (12.791 seconds for Authentic Human and 7.750 seconds for DBE Physics), without treating those observations as aggregate resource costs or a discovery-performance comparison.

This validates live immutable no-change receipt generation and local durable restoration for these two snapshots. A changed live-source replay, primary-artifact admission, scientific review, generalized source coverage, continuous watching and production operation remain unverified by this check. The local SQLite databases stay outside Git; the linked JSON files preserve the returned receipts and the observed replay assertions. Existing source histories, schedules and scientific ledgers are unchanged.
