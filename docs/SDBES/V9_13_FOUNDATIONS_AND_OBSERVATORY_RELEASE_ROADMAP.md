# V9 next release: mathematical foundation and Observatory integration

**Proposal date:** December 6, 2026, America/Chicago.  
**Status:** Scope R1–R4 approved by O on December 6, 2026, with federated Observatory correction. Integration remains in draft review; the live daily read is gated. See [canonical roadmap](ROADMAP.md) for current execution status.  
**Audited development base:** [8ffb80136e9cb6c0691c0efe92c0a6a47170b774](https://github.com/pjrny/DBE_V0/commit/8ffb80136e9cb6c0691c0efe92c0a6a47170b774), branch sdbes/v9-operational-discovery.  
**Existing roadmap:** [V9 master specification](V9_01_MASTER_SPECIFICATION.md), [whole-system architecture](V9_06_NEXT_PHASE_AND_SYSTEM_ARCHITECTURE.md), [operational plan](V9_OPERATIONAL_DISCOVERY_EXECUTION_PLAN.md).

## 1. Release decision

Mathematics is a shared foundation for DBE's scientific pillars. Its objects, assumptions, operations, proofs and numerical procedures can reinforce several pillars at once. It does not need a new competing pillar or a separate evidence system.

The next release should connect the existing source intake, evidence ledger, mathematical methods, dependency reasoning and bounded discovery pilot. Its immediate scope is the unfinished real-source work in **V9.0–V9.2**, with a defined research-request interface for V9.3. First establish a benchmark using existing documents. Then evaluate a small daily Observatory pilot.

The purpose is clearer investigations, justified confidence and useful creative exploration. Cost, memory, latency and the owner's review time constrain that purpose. A cheaper process that misses valuable alternatives is not automatically better.

This proposal preserves V1–V8 history and the existing V9.0–V9.6 numbering. Earlier conversational suggestions to add V8 R1–R3, to install nine separate learning engines, or to treat mathematics as another pillar are superseded.

### Audited implementation state

| Track | Inspected source | State at this review |
| --- | --- | --- |
| Integrated SDBES framework | SDBES at 6f721bdef3cd2e24d9db4c2049352ed62c98282d | V1–V8 foundation and visual interface |
| V9 research specification | sdbes/v9-research-foundation at f414a584b0a03412341a46f0cf0639619458471c | Proposed discovery contracts and benchmark design |
| Discovery Workbench | sdbes/v9-discovery-workbench at 0f2920790059b2eedcd9466f99ae690dab978be0 | Planning preview and source/method audits |
| Local PDF verification | [Draft PR #25](https://github.com/pjrny/DBE_V0/pull/25), head 083d05fceec897675d556fc250e699133cb2f5ef | Source provenance and reviewed intake handoff |
| Executable mathematical campaign | [Draft PR #26](https://github.com/pjrny/DBE_V0/pull/26), audited base above | Finite synthetic pilot of parts of V9.0–V9.2 |
| Latest dated Observatory snapshot located | observatory/2026-12-02 at dd3c21d7a04af3fbe3f5278b205f9610e2af9ba0 | Recorded collection/review run; independent of a complete V9 release |

Both draft PRs target the Discovery Workbench branch. Their existence does not establish integration, deployment or completion of all V9 gates. Reconcile their source IDs, schemas and release receipts before assembling the release.

## 2. Phase map

| Version | Responsibility | Addition from this proposal |
| --- | --- | --- |
| V1 | Typed source/evidence ledger and mathematical method descriptors | Register methods, mathematical results, datasets and source versions through the existing ledger |
| V2 | Scoped claim assessment | Keep source-reported results, local verification, empirical support and transfer hypotheses distinct |
| V3 | Joint-premise inferences, structural gates and alternative routes | Trace proof routes backward; reopen affected assessments forward |
| V4 R2 | Authorized models, composition, transfers and research tests | Specify how a proposed mathematical method will be tested and what its result establishes |
| V5/V6 R2 | Evidence workbench and staged concepts | Expose the new records in existing views and review queues |
| V7 | Corpus integrity and failure-mode checks | Stress-test source identity, duplicate lineage, revisions and admission |
| V8 | Knowledge Universe and receipt-backed views | Add a mathematical-foundation lens and source/assumption tracing when backed by records |
| V9 | Bounded discovery, scheduling, reuse and evaluation | Deliver the staged work below |
| V1.0 | Validated research-platform milestone | Demonstrate reproducible operation, appropriate assessment, bounded maintenance and recovery |

V1–V8 are reused contracts, not a request to rebuild eight releases. The historical SDBES V8 registry is a pinned baseline; its empty receipt collections must not be described as the current state of every development branch.

### Existing V9 stages, with the new work placed in them

| Stage | Existing purpose | Next addition and exit evidence |
| --- | --- | --- |
| **V9.0** | Source integrity, identity/equivalence and protected retention | Import reviewed real-source records; add typed foundation/method/dataset targets; preserve source and exposure lineage; enforce admission receipts |
| **V9.1** | Campaign vocabulary, transformations and reconstruction | Small method/operator descriptions; scoped checker interfaces; two or more mathematical families; backward routes and forward reassessment |
| **V9.2** | Finite resources, suspension and recovery | Complete cost receipts, bounded queue, incremental invalidation, owner-time budget, recovery and storage tests |
| **V9.3** | Gate-aware portfolio and shared prerequisites | Convert identified gaps into bounded Observatory research requests; compare bundles and alternative routes |
| **V9.4** | Learning from verified trajectories | Evaluate reuse and learned routing on frozen separate families, including failures |
| **V9.5** | Experimental mathematical representations | Compare learned landscape, tensor, graph/sheaf or generated representations against the simpler registry and native solvers |
| **V9.6** | Comparative validation and simplification | Matched-budget evaluation, ablation, adverse results, removal of mechanisms without worthwhile benefit |
| **V1.0** | Validated platform | Release a supported scope with reproducibility, recovery, maintenance and evidence-integrity receipts |

Validation starts in V9.0 and accompanies each stage. V9.6 integrates the comparative evidence; it is not the first time anything gets tested.

## 3. Scope of the next release

### 3.1 Reuse existing records and ownership

The V1 method descriptors already cover algebra, probability, optimization, information, graphs, topology, tensors, control, numerical methods and logic. V1 Evidence Objects already accommodate datasets, proofs and theorems. V2 owns assessment, V3 owns logical/dependency semantics, and V4 owns research-test and model-use contracts.

Use those owners. Add method-specific fields only where the existing schemas do not express the required contract. A method description should identify:

- Objects and domain, including units, dimensions and admissible inputs.
- Operations or representation changes.
- Objective, decision rule, solver or search procedure where applicable.
- Assumptions, invariants, approximations and failure regimes.
- Output and the appropriate check or evaluation.
- Source references, versions, computational cost and applicability to DBE.
- Development exposure and evaluation eligibility.

Use applicable fields by method kind. KNN retrieval, closed-form estimation, gradient optimization, symbolic search and proof checking do not share one mandatory training procedure.

A small extension inside the existing sdbes package and Navigator is sufficient for this release. No separate mathematics service, independent foundation ledger or provider-specific evidence database is justified yet.

### 3.2 The nine learning methods are the initial catalogue

| Initial method | Shared mathematical structure to record | Distinction to preserve |
| --- | --- | --- |
| Naive Bayes | Conditional probability, factorization, likelihood and decision rule | Conditional-independence assumptions and probability calibration |
| Perceptron | Affine score, threshold, margin and update rule | A classification procedure with its own convergence assumptions |
| Linear regression | Affine model, least-squares objective, projections and solvers | Model, estimator and numerical solver are different objects |
| K-nearest neighbors | Representation, metric, neighborhood and aggregation | Retrieval/index construction and prediction costs differ |
| Neural networks | Composed transformations, nonlinearities and parameters | Function family, backpropagation and optimizer are separate |
| PCA | Centering, covariance/SVD, orthogonal projection and reconstruction | Variance retained is not scientific importance or proof relevance |
| SVM | Margin objective, regularization, kernels and constrained optimization | Kernel validity, class separation and probability calibration differ |
| Gradient descent | Differentiable objective, gradient, step rule and convergence conditions | It is an optimizer usable by several models |
| Logistic regression | Affine score, logit link, logistic inverse link and Bernoulli/log-loss fitting | Applying a sigmoid to fitted least squares does not reproduce logistic fitting |

These records should expose shared operations without imposing a universal geometry or a universal model of learning. Symbolic reasoning, SAT/SMT, theorem proving, probabilistic programming, discrete optimization, active learning, causal inference and experimental design can enter through the same applicable contracts.

Catalogue every initial method; implement only the small examples needed to exercise the integration. Established mathematical guarantees do not automatically validate a method's use in DBE.

### 3.3 Source catalogue and evidence coverage

Reconcile the earlier 45 foundational references and five integration references against primary publications. That conversational list is a candidate bibliography, not 50 independently verified results. The entry attributed to "Jolliffe 1966, Latent Roots and Vectors of Random Data" needs bibliographic reconciliation before admission.

For each initial method, aim for:

1. At least one verified primary foundational reference with an exact claim/assumption locator.
2. Additional sources up to five when they add a distinct role, such as a theorem, empirical benchmark, limitation, extension or reproducible implementation.
3. A small appropriate benchmark or known-solution example.
4. A documented DBE transfer hypothesis and its discriminating test.

Track bibliographic verification separately from result verification and independence. Five publications repeating one result are not five confirmations. Do not pad a method to five sources merely to meet a count.

### 3.4 Datasets and research resources

Register metadata first. Bind an actual dataset version, task, license, split, leakage risks, lineage and evaluation protocol before use. Large downloads are unnecessary for this integration release.

| Resource lead | Resource type | First use |
| --- | --- | --- |
| [UCI](https://archive.ics.uci.edu/) | Dataset repository | A small, versioned classification or regression task |
| [Matbench](https://github.com/materialsproject/matbench) | Materials benchmark suite | Select one task after the general pipeline works |
| [Materials Project](https://materialsproject.org/) | Scientific materials database | Scope and provenance catalogue |
| [Open Catalyst](https://facebookresearch.github.io/fairchem/open-catalyst-project/) | Scientific datasets and evaluation resources | Catalogue; defer large atomistic workloads |
| [JARVIS](https://jarvis.nist.gov/) | Materials data and tools | Scope and provenance catalogue |
| [SuperCon](https://supercon.nims.go.jp/) | Superconductivity data resource lead | Check current access, license and data provenance |
| [OpenAlex](https://openalex.org/) | Bibliographic index | Discovery and reference lineage, not experimental corroboration |
| [OpenAI Math](https://github.com/openai/math) | Mathematical manuscripts and formalization artifacts | Statement, assumption and proof-artifact catalogue |

These links are inventory leads. They do not assert that access, licensing or all underlying results have been verified in this release review.

### 3.5 Backward decomposition and forward reassessment

Store mathematical derivations using the existing joint-premise inference and gate objects. A proof may require several premises together; another independent route may reach the same conclusion.

Backward work should identify the exact question, assumptions, established partial results, blocked lemmas, alternative routes and the cheapest useful next test. Historical citation lineage may help discovery, but is not automatically logical necessity.

Forward work should identify which assessments and cached computations depend on a changed result, source, assumption, operator or checker version. It should reopen those obligations. A newly proved lemma does not automatically prove every descendant, and a failed proof route does not automatically falsify its conclusion.

Test incremental updates against full recomputation on finite fixtures before claiming lower latency. Retain failed routes and counterexamples. Scope cache keys to source, statement, assumptions, context, representation, operator and verifier versions.

## 4. Clarity, confidence and creativity

Keep these as separate views. No combined "CCC truth score" is proposed.

| Aim | Initial measure | Required interpretation |
| --- | --- | --- |
| Clarity | Complete investigation briefs divided by briefs selected for review | A complete brief has a question, sources, scope, assumptions, dependencies, next test, budget and stop rule; this measures documentation readiness |
| Confidence | Applicable assessment/check coverage, outcomes and unresolved obligations, separated by F/E/A | A percentage of checked obligations is coverage, not probability of truth; empirical predictions require event-specific calibration |
| Creativity | Protected exploration work, distinct proposed routes, tested transfers, useful verified outcomes and recovered alternatives | Exploration allocation is policy; novelty and utility require explicit assessment, and paraphrases are not new discoveries |

Every displayed percentage needs its numerator, denominator, population, time window and policy/schema version. Show missing evidence and sample counts. Model agreement, citations and popularity do not create independent confirmation.

### The actual existing allocation

The inspected [planning code](../../navigator/src/v9Discovery.ts) defaults to 90 illustrative work units, 20% exploration and 20% checking. The remaining 60% is directed work: 54/18/18 units. It allows an exploration range of 15–40%.

Those are preview allocations. The master specification also contains earlier proposed allocation dimensions. They must not be added together or presented as measured CCC percentages.

For the first integration pilot, record the existing preview allocation as a versioned starting policy. Measure actual work spent, and preserve checking and exploration capacity. Do not transfer illustrative work units directly into dollars, wall time, or scientific confidence.

## 5. Benchmark the documents already available

The next benchmark must separate software contracts, document assessment and discovery performance.

### A. Existing contract regression

Rerun the frozen V1–V4 cases and relevant V5–V8 integrity checks after integration. Preserve the prior source cases. Any changed conclusion needs a source-backed change record; unexpected change blocks the release.

The historical 15-case suite compares stored fixtures and contracts. Passing it does not establish fresh extraction accuracy, experimental replication or classification quality.

### B. Existing-document assessment replay

Begin with a manageable development sample, approximately 12–20 scoped claims from existing documents, covering formal, numerical, empirical and engineering material. The exact manifest and expected assessments must be selected and reviewed before the run.

Evaluate source identity, passage locators, claim scope, evidence direction, assumptions, duplicates, correction handling, dependency routes, transfer limits and the next useful research question. Compare new outputs with independently curated assessment records and retain disagreements.

Include adverse cases: an unsupported transfer, a changed paper version, duplicate evidence, a negative finding, a missing premise, an evidence-free idea and inaccessible full text. Source unavailability must remain unknown.

This replay is development evidence because these materials have already informed the design. Holding an answer out of retrieval does not establish that it was absent from model pretraining.

### C. Mathematical capability checks

Keep the existing polynomial pilot. Add only enough known-solution families to test the reusable contracts, initially a regression/projection derivation and a small exact search or stability example.

Test source-domain checks, joint premises, alternative derivations, scope mismatches, failed candidates and cache invalidation. These examples measure reconstruction and checking, not original discovery.

### D. Frozen comparative evaluation

Follow [V9_05](V9_05_EXPERIMENTAL_BENCHMARK_PROTOCOL.md). Choose separate evaluation families, freeze sources/prompts/policies/checkers/budgets, and compare the current fixed process, a transparent heuristic and the proposed controller. Include native domain tools where appropriate.

Count verified useful outcomes and missed recoverable outcomes, not output volume. Include retrieval, generation, failed work, checking, storage, restore, API cost and human review. Set worthwhile-benefit thresholds and noninferiority margins after the development pilot, then freeze them before opening the evaluation outcomes. A negative result is a valid outcome.

### Reproduction performed during this roadmap review

At the audited commit, the existing 12 campaign tests and six checker tests passed on Python 3.12.16, Linux x86_64. The clean 4,628-byte fixture had SHA-256 f1a6520d79e624ef208fdab2c5dabfc5e4288427ca2d9f8f208dc256be58ca04.

The existing comparison was rerun with work/check/event budgets 18/16/64:

| Policy | Checker-verified synthetic targets | Synthetic work | Runtime checks | Additional input checks | Recovered routes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Exhaustive | 2 | 15 | 7 | 4 | 0 |
| Frozen heuristic | 2 | 6 | 5 | 4 | 0 |
| Adaptive | 2 | 9 | 6 | 4 | 1 |

Scientific status stayed NOT_ASSESSED. Adaptive recovery worked but cost more than the frozen heuristic on this fixture. This confirms the [existing report](V9_OPERATIONAL_DISCOVERY_IMPLEMENTATION_REPORT.md), not a general performance advantage. The previously illustrated "+68%" result must not enter release claims.

This review did not run a fresh full V1–V8 regression or source-document classification benchmark.

### Outcome-definition issue to resolve first

The general V9_05 protocol describes C as "never observed" and X as unresolved/failed verification/logging. The executable pilot uses C when all declared routes to a released target are rejected; its remaining unverified or unreleased cases are X.

Freeze and version the target-outcome contract before combining results. Distinguish target observation, route exhaustion, verifier outcome, exposure/release state and logging completeness. Publish an explicit mapping for old receipts and preserve their original meanings. B is structurally unavailable in the preserving pilot, so zero B does not establish a benefit over a lossy comparator.

## 6. Federated Observatories: independent research, central SDBES admission

O clarified on December 6 that upstream Observatories retain their own research direction, sourcing, classification and schedules. The central SDBES Observatory reads their published catalogues. It does not run their agents, replace their prompts or require their legacy claim identifiers.

The first registered feed is the independent quantum/fusion Observatory maintained by Grok:

- Human view: [research lab](https://pjrny.github.io/DBE_V0/research/lab.html#papers).
- Machine-readable source: [research/catalog.json](https://github.com/pjrny/DBE_V0/blob/feature/research-grade-physics/research/catalog.json) on feature/research-grade-physics.
- The registry may later describe other repositories/branches/catalogue formats. No provider adapter or shared provider API key is needed to read this feed.

The existing weekly **DBE Discovery Scan** is the central research function, not a competing upstream scout. Preserve its current weekly broad scan. Add a separate bounded daily read of registered upstream catalogues after baseline and admission gates pass. Do not modify Grok's schedule or prompts. Neither a catalogue review nor a model vote verifies a theorem or experiment.

### Read/compare/stage contract

1. Resolve each registered branch to a pinned commit, retrieve the catalogue at that commit, record the file identity and measured bytes/hash; on failure record incomplete coverage without replacing the previous good snapshot.
2. Validate and compare row identities and canonical row hashes. A changed record is not necessarily a new paper or scientific revision. Source-local IDs and exact identifier associations are distinct. Conflicting identities remain unresolved; no fuzzy or automatic scientific merge.
3. Preserve all source observations, including unbound, rejected and adverse records. An upstream removal signals a discrepancy, not retraction or permission to delete local evidence. An unchanged catalogue is a valid no-change run.
4. Stage changed records through one central admission boundary; external tags, claim bindings, scores and decisions remain provenance. New mathematical, method, dataset and open-problem records may have zero legacy claim bindings. V1/V2 own scientific evidence and assessment; V3/V4 own dependencies and test/model authorization.
5. Read all bounded metadata deltas; separately cap expensive review work. Do not advance a durable processing cursor until the delta and pending work are safely persisted. Retry without double-counting. Prioritize corrections to accepted records; do not make an upstream review backlog a central queue.
6. V9.3 may formulate scoped gap briefs and suggested research directions for the owner's use. The upstream Observatories remain free to pursue their own direction. No automatic rewriting of their tasks.

### Initial pinned comparison

At feature/research-grade-physics commit bd14f90fbb7de28cbc04e0adfb3a2c08b3a59426 the catalogue records generatedAt 2026-12-02T09:50:50-06:00. A direct metadata comparison with the historical V7 pinned 405-row catalogue at SDBES commit 6f721bdef3cd2e24d9db4c2049352ed62c98282d found 607 unique current local IDs, 202 additions, 3 changed existing rows, 402 unchanged and zero missing. 150 current rows have no nonempty legacy claimIds array. These are source-local metadata counts, not 202 new verified claims, and do not measure scientific classification quality.

### Interfaces and ownership

| Record/action | Minimum content | Owner |
| --- | --- | --- |
| Registered source | Stable source ID, repository, branch, catalogue path, human view, adapter kind | SDBES configuration |
| Snapshot observation | Source ID, pinned commit, content hash, source row identity and hash, external metadata | Read-only adapter |
| Candidate staging | Typed target or UNCLASSIFIED, source reference, unresolved identity issues, evidence status NOT_ASSESSED | Central intake |
| Admission/assessment | Source/claim scope, applicable rules, evidence and verification receipts | Existing V1/V2 contracts |
| Reassessment | Changed assumptions, joint premises, alternative paths, authorized research tests | V3/V4 |
| Research request | Scoped gap, desired evidence/alternative, bounded work, stop/reopen conditions | Workbench/V9.3 |

Use the existing corpus identity parser rather than a new competing normalization system. The manual read/compare preview deliberately makes no network requests, modifies no upstream source, creates no claim and does not commit a queue cursor. It requires a pinned snapshot supplied by an authorized reader. Cross-source identity associations must be checked before deduplication can change evidence lineage.

### Pilot and acceptance

After the existing-document benchmark and intake/admission checks pass, run a manual pinned catalogue read. Then trial the daily reader for seven days in shadow mode. Preserve the existing weekly task. Start with one registered feed, a bounded snapshot size/record count, three detailed reviews per day and an active unresolved review target of 20, subject to measured costs and owner review time. Metadata inventory and review capacity are different; a large delta must be durably staged, not truncated or silently dropped. The 24 unscored carry-over items in the independent December 2 run belong to that upstream process, not automatically to the central SDBES queue.

No daily job is enabled by this change. Scheduler owner/time and resource caps require a release decision after gates. A second source is an additional registry entry plus a compatible adapter, not a new SDBES ledger.

## 7. Open problems stay in the catalogue

The earlier problem scores were illustrative judgments. They do not establish industrial value or justify automatic priority. Keep the following as unranked candidate leads while the engine is validated on solved examples:

| Candidate | Proposed capability to investigate |
| --- | --- |
| [Refined BMV lower bound](https://lefttosolve.com/physics/p/refined-bmv-general-lower-bound) | Scoped noncommutative inequalities and proof methods |
| [Couette stability](https://lefttosolve.com/physics/p/couette-2d-global-stability-reynolds) | Search for stability functions with rigorous certification |
| [Pyrochlore ground-state energy](https://lefttosolve.com/physics/p/ground-state-energy-spin-half-pyrochlore-heisenberg-antiferromagnet) | Certified many-body bounds and reusable numerical methods |
| [Golay logical-zero circuit](https://lefttosolve.com/physics/p/golay-logical-zero-five-cnot-layers) | Bounded combinatorial circuit search |
| [Permutation-invariant quantum code](https://lefttosolve.com/physics/p/minimum-symmetric-qubit-code-three-errors) | Code constructions, constraints and optimality obligations |
| [Chirikov standard map](https://lefttosolve.com/physics/p/standard-map-no-invariant-circles-above-greene-threshold) | Certified nonlinear dynamics and invariant structures |

These URLs are carried-forward research leads, not newly verified problem statements or active assignments. Refresh problem status and primary references during catalogue admission; avoid a hard-coded claim that the full external catalogue still has a particular size.

A problem record needs its exact statement/domain, source revision, partial results, alternative proof routes, assumptions, unresolved obligations, formalization readiness, checker environment, review requirements and proposed DBE relevance. A website's "Lean" or "certified computation" label alone is insufficient to establish an executable benchmark.

Separate contract listed, exact statement prepared, statement reviewed, verifier environment reproduced and actual result checked. Begin research from tractable prerequisites, while preserving alternative approaches. Catalogue work can proceed in V9.0; autonomous open-problem work remains deferred until the relevant domain and evaluation gates pass.

## 8. Delivery order and acceptance

| Step | Change | Acceptance |
| --- | --- | --- |
| **R0: Confirm scope** | Adopt this roadmap and branch integration order | Approved December 6 with independent upstream/central reader correction; no implied approval of unattended scientific promotion |
| **R1: Reconcile and benchmark contracts** | Connect PR #25 intake and PR #26 pilot; freeze source manifests; resolve outcome definitions | Existing conclusions preserved or explicitly explained; outcome schemas compatible and versioned |
| **R2: Real evidence and method records** | Typed catalogue targets, source adapter, nine method descriptions and resource metadata | Foundation material enters without a fabricated pillar; every reviewed assertion has a source/assumption locator |
| **R3: Run existing-document replay** | Fresh assessment on existing sources plus applicable frozen regressions | Unsupported promotions and false independent-evidence counts are release failures; disagreements and exposure are visible |
| **R4: Exercise decomposition and resources** | Small additional mathematical families, dependency updates, full resource receipts and recovery | Incremental/full recomputation agree in declared scope; budgets stop safely; protected records restore |
| **R5: Observatory manual and shadow pilot** | One registry, durable change staging, admission checks and bounded daily catalogue read | Manual batch passes; scheduler ownership/budgets confirmed; seven-day shadow workload is manageable |
| **R6: V9.3 feedback** | Gap/blocked-route signals propose future research briefs; independent upstreams retain control | Compared with fixed search under matched budgets; useful novelty and counterevidence are retained |
| **Later: V9.4–V9.6** | Learned routing, advanced representations and broader evaluation | Demonstrated benefit after all costs; remove unnecessary mechanisms |

The initial next-release implementation comprises R1–R4. R5 activation follows the existing-document benchmark, manual admission/cursor checks and confirmed scheduling limits. R6 defines the next feedback milestone. This keeps the owner’s first release small enough to review.

### Explicitly deferred

- A universal ontology of all mathematics.
- Provider-specific SDBES ledgers or control of independent upstream Observatories.
- Learned truth/confidence scores from model agreement.
- Training a new model factory before reliable labelled outcomes exist.
- Large-scale dataset downloads or a new distributed service stack.
- Automatic solution claims for open conjectures.
- Automatic scientific promotion, merges or deployments from upstream catalogue output.
- Global discarding of evidence based on PCA, low centrality, low frequency or an uncalibrated score.

Preserve protected source/evidence records and decision receipts. Bound active work and retained transient logs through the existing [AIRBD](V9_ADAPTIVE_INFORMATION_RETENTION.md) contract. Store large source files outside Git with identity and preservation receipts; keep manifests, small fixtures and code in the repository.

## 9. Review corrections and sources

The following distinctions are required in the release documentation:

- Affine structure is shared across several learning methods; their fitting objectives and guarantees differ. See the official [linear-model documentation](https://scikit-learn.org/stable/modules/linear_model.html).
- Neural-network architecture, backpropagation and optimization are separate. See [neural-network documentation](https://scikit-learn.org/stable/modules/neural_networks_supervised.html).
- PCA is a numerical representation transformation. It cannot certify removal of mathematical assumptions or scientific evidence. See [decomposition documentation](https://scikit-learn.org/stable/modules/decomposition.html).
- A mathematical tensor price or unchanged convex hull does not imply zero real research, compute, checking or storage cost. The existing [research register](V9_03_MATHEMATICAL_RESEARCH_REGISTER.md) and master correction ledger already limit that transfer.
- Existing learning methods are established within specific assumptions; new DBE combinations still require appropriate evaluation.
- Paper count, citation graph, proof dependency, independent evidence and scientific applicability remain separate.
- The 18 passing tests and two-target reproduction above demonstrate the stated software pilot only. Corpus reliability and creative discovery performance remain open measurements.

This document records the approved direction, a targeted prior reproduction and a source-local metadata comparison. Runtime implementation status and remaining gates are tracked in [ROADMAP.md](ROADMAP.md). No scientific result or daily automation is implied.

