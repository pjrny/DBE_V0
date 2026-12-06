# SDBES V9 — 01 Master specification (research draft R1)

Status: proposed, not a released engine. Base SDBES commit 6f721bdef3cd2e24d9db4c2049352ed62c98282d. This consolidates the December 5, 2026 research package and the subsequent scalability review. See [02 audit](V9_02_BACKWARD_COMPATIBILITY.md), [03 research register](V9_03_MATHEMATICAL_RESEARCH_REGISTER.md), [04 corpus](V9_04_EVALUATION_CORPUS.md), [05 benchmark](V9_05_EXPERIMENTAL_BENCHMARK_PROTOCOL.md), and [AIRBD](V9_ADAPTIVE_INFORMATION_RETENTION.md). Earlier versions remain frozen.

## Mission and design
The objective is verified discovery of mathematical instruments, scientific capabilities and cross-domain routes relevant to a civilization beyond energy scarcity, not a universal ranking of truth or a fusion-only model. Preserve information first, aggregate second, simulate last. Chronology is provenance, never mathematical distance.

Seven requirements: (1) chronology-independent structural difference; (2) typed higher-order objects and transformations; (3) separate structural and empirical costs; (4) directed prerequisites and alternative routes; (5) backward revision, reconstruction and recursive policy learning; (6) explicit uncertainty and model mismatch; (7) demonstrate or refute performance advantage with matched-budget experiments. Requirements 1–6 have candidate designs, not universal mathematical solutions; 7 is open.

## Minimal architecture
1. Immutable source/object/version ledger, reusing V1/V2 claims and Evidence Objects, original source IDs, hashes, scopes and negative findings. Preserve F/E/A evidence type; verification receipts are not interchangeable.
2. Context-scoped equivalence witnesses (context, relation, source/target IDs, checked proof, verifier version); retain representations and their computational properties. Exact equality/congruence differs from analogy, graph isomorphism, approximation and empirical transfer. Only merge active work under a witnessed equivalence valid for its consumers. E-graphs are optional bounded implementations, not proof by themselves.
3. Directed derivation-event hypergraph over versioned inputs, premises and outputs, AND within events and OR between independently valid alternative routes; no circular proof. Broader knowledge graph may cycle. Reuse V3 StructuralAssessment/gates; do not replace four-valued epistemic and three-valued scenario semantics. A failed premise invalidates affected support routes, not all conclusions. A missing route is unknown, not impossibility.
4. Reuse V4 ResearchTest, DecisionRule, MilestoneBinding, model-use authorization and evidence transition. Research result -> Evidence Object -> V2 assessment -> V3 predicate reassessment -> milestone expression. Simulation is not physical verification.
5. Research orchestration with independent budget and retention policy (AIRBD), resource-aware portfolio, independent verifier and immutable decision records. Preserve V5/V6 dormancy and view/compute/work simplification distinctions. Use V7 intake defects and V8 receipt-backed views, never turn catalog association or visual proximity into truth.

TransformationRecord fields: id/version, context and assumption versions, input/premise/output object IDs, operator kind/definition/version, relation kind (equivalence/derivation/approximation/analogy/transfer), invariants and losses, reversibility and inverse witness, domain/regime/units/tolerance, verifier artifact/status/independence, falsifiers, primitive expansion, cost receipt and provenance. Candidate -> screened -> independently verified in scope/falsified in scope -> superseded. Separate workflow disposition from scientific status.

## Distance and resource accounting
Keep separate foundational, structural, representational, degrees-of-freedom, explanatory and generative differences; these are candidate coordinates, not calibrated metrics. A quotient distance needs well-definedness under the equivalence relation; no universal Euclidean embedding. Directed transformation cost is infimum over legal multi-input state paths of nonnegative fixed primitive costs, asymmetric and possibly infinite in a specified complete model. Unknown reachability is not proven infinite distance; truncated search returns a bound/incomplete. Keep representation-level costs and learned macro runtime costs separately. Record CPU/GPU seconds, wall seconds, peak RAM/disk, bytes retained/read/written, API/tokens, money, human/lab hours and measured energy where available. Raw vectors precede policy scalarization. End-to-end costs include retrieval, preprocessing, training, development, search, verification, storage/recovery and overhead. Report macro development cost and amortization separately.

## Recursion and research allocation
Four distinct operations: dependency invalidation, abductive reconstruction, counterfactual context forks and procedural learning from successful AND failed trajectories. No converse implication or training-derived evidence. A candidate mathematical instrument needs checked semantics, scoped proof/counterexample, held-out downstream utility and primitive expansion/checkable proof where applicable. Preserve uncertainty types: epistemic, aleatory, measurement, model, representational, search, provenance. Anomalies trigger competing diagnostic hypotheses, not automatic new physics.

Portfolio optimization should compare explicit expected decision-changing value under a constrained vector budget, not divide by a vector or confuse disagreement with truth. Use bounded scenarios if probabilities uncalibrated; account for complementary AND gates. Pilot compute allocation 35/30/20/15 screening/directed/verification/frontier (6 cross-domain, 6 representations, 3 novelty); separate 70/20/10 constructive/reconstruction/counterfactual orientation. These are hypotheses, orthogonal dimensions, not additive. Protect exploration and mandatory verification; freeze pilot-adjusted policies before evaluation. AIRBD is mandatory before experimental learned mechanisms.

## Release gates
| Stage | Scope | Gate |
|---|---|---|
| V9.0 | Evidence activation, identity/equivalence, immutable protected retention | Source/receipt/schema integrity; no promotion by deduplication |
| V9.1 | Campaign engine, typed transformation records, reconstruction | Alternative routes, scope, cycle and reopen tests |
| V9.2 | Adaptive compute, witness-first bounds, AIRBD caps and two ladders | Certified prune soundness, budget exhaustion and restore tests |
| V9.3 | Gate-aware portfolio and retention/compute cost accounting | Matched budget, protection and complementarity tests |
| V9.4 | Recursive trajectory/operator library and reactivation | Held-out reuse; no circular proof or stale prune |
| V9.5 | Experimental tensor pricing, learned landscape/message passing, generated representations | Each beats simpler V9.4 and native baseline with all costs counted |
| V9.6 (proposed) | Validation and simplification | Regression, ablation, negative result and retirement rules |

No new engine code or scientific validation is implied by these documents. AIRBD is a proposed contract, not a benchmark result.

## Correction ledger (consolidated)
- DBE-S simulation versions are not SDBES releases; Q=1000 inverse design is not experimental gain. V3 documented sandbox exists; V8 strict registry is empty pending receipts. Earlier default-branch-only search missed the SDBES branch.
- October 8 pinned Observatory has 405 papers/291 cards; December 2 commit dd3c21d7a04af3fbe3f5278b205f9610e2af9ba0 has 607 distinct IDs/493 cards (405 overlap, 202 additions, zero removals). Both are valid different snapshots; the report's withdrawal of 607/493 is reversed by direct blob retrieval. Review cards are workflow decisions, not truth.
- Tensor mean-width price holds for its stated shared-label construction; interior location does not prove zero research cost. No universal geometry or supported percent Lean verified. Formalization is theorem- and hypothesis-specific.
- Synthetic +68%/illustrative curves were not experiments. EBBI distance-five best-identified target is not a certified global optimum; disagreement is a routing feature, not a truth signal. Conditional mutual information indicates additional predictive information, not necessarily new physical dynamics. Distillation is learning, not reverse inference.
- AIRBD corrections: no use in one proof is not universal axiom redundancy; finite validation agreement is not exact equivalence; decay is not exact zero; a failed convergence regime is not a disproof of the underlying physical model. A branch bound is scoped to the objective/context and must cover all descendants. No universal termination or safe forgetting theorem follows.
- Chain Theory's specific wash/order/axiom claims remain unresolved primary-artifact checks; finite sums in one framework do not establish obsolescence of QFT renormalization. Carleman threshold cited is an observed numerical convergence threshold in tested settings. OpenAI forced Navier–Stokes and unforced Euler results have distinct premises. See research register and AIRBD for scope.
- All corpus, allocation and effect thresholds remain proposed; no live benchmark, Lean build or GPU run has been performed here.
