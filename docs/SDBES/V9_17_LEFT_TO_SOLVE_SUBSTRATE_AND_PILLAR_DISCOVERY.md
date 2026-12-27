# V9 — Left to Solve source leads and mathematical discovery substrate

**Date:** 2026-12-07. **Status:** staged source leads and design proposal; not an enabled adapter or scientific assessment.

## Decision and boundary

Add Left to Solve's physics catalogue as an independent, read-only source lead. Also stage the mathematics library for review as a source of mathematical problems, formal statements, verified artifacts and reusable methods. Preserve the existing field-based pillars. Mathematics is the shared foundation and discovery substrate: it can strengthen existing pillars, reveal missing capabilities and motivate candidate pillars not anticipated by the current taxonomy.

This is an extension of [the V9 foundations roadmap](V9_13_FOUNDATIONS_AND_OBSERVATORY_RELEASE_ROADMAP.md), not a new pillar, evidence ledger, version sequence, mathematical claim or production service. Do not change the independent physics Observatory or activate the daily scheduler. The current catalogue parser expects a DBE paper catalogue, not these upstream formats.

## Research priority: foundational amplifiers, not problem completion

Open problems serve as investigative probes. The primary objective is to discover and verify reusable mathematical structures, methods, invariants, proof techniques, bounds and computational instruments that amplify DBE capabilities or expose a previously unrecognized route. A checked partial result, failure regime or transferable method can be more valuable than a complete solution. The original problem's resolution is optional and separately assessed. Allocate bounded work by explicit target bottleneck, mechanism, transfer test, independent check, cost and downstream decision relevance, not difficulty or number of solved problems. See the [open research and amplifier library](research/README.md) and [machine-readable catalogue](research/catalog.json).

## Source leads

Machine-readable staging: [V9_LEFT_TO_SOLVE_SOURCE_LEADS.json](data/V9_LEFT_TO_SOLVE_SOURCE_LEADS.json).

| Source | Read-only discovery input |
| --- | --- |
| [Physics catalogue](https://lefttosolve.com/physics) | Open physical problems with specified proof or certified-computation contracts |
| [Mathematics library](https://wiki.lefttosolve.com/library) | Formal declarations and reusable mathematical building blocks |
| [Proof graph](https://wiki.lefttosolve.com/graph), [unlock atlas](https://wiki.lefttosolve.com/unlocks), [reuse](https://wiki.lefttosolve.com/reuse), [frontier](https://wiki.lefttosolve.com/frontier) | Leads for premise, dependency, proof reuse and research routes; not imported scientific dependencies |
| [Impact catalogue](https://lefttosolve.com/impact) | Editorial application hypotheses, not measured utility or DBE priority |
| [Upstream repository](https://github.com/lefttosolve2/open-math-agents), [API documentation](https://lefttosolve.com/join) | Source lineage, public formal artifacts and documented read endpoints |

The public physics page lists 68 targets on the inspection date (20 Lean-proof, 48 certified-computation contracts). These counts are source-reported, not a completeness or validity guarantee. API responses and pinned snapshots have not yet been inspected successfully. No source artifact is admitted, no external contribution is made, and no proof has been independently checked.

## Representation: foundation first, graph before tensor

Use the existing typed ledger and dependency semantics. Represent mathematical objects, operators, invariants, assumptions, proof obligations, certificates and counterexamples through their existing owners; introduce only the smallest extension required for a missing relationship. A typed directed dependency graph with explicit joint-premise gates is the baseline. A relation tensor indexed by method, capability, evidence axis or context may be evaluated later as a representation, not assumed to be the substrate itself. Test any candidate representation against the graph for preservation of scope, AND/OR semantics, costs, interpretability, retrieval, and downstream decision quality. No dense tensor or graph rewrite is justified before comparative evidence.

A mathematical result may be formally valid within its assumptions while its physical or engineering applicability is unresolved. Preserve F (formal), E (experimental), A (applied) assessments separately, including adverse evidence, uncertainty and alternative paths. A certified interval is not a theorem about every physical regime or an industrial performance guarantee. A shared mathematical structure is a candidate bridge, not proof of causal transfer.

## Emergent pillar discovery

1. Ingest a source lead with stable provenance, exact statement and zero legacy claim bindings. Keep problem, conjecture, source-reported result, independently checked result, certified bound, reduction and failed approach distinct.
2. Extract a capability-relevant mathematical structure and the assumptions/invariants that govern it. Match to existing method/capability records, including alternative mechanisms. Preserve unfamiliar or unmatched candidates instead of forcing them into existing pillar labels.
3. Propose a cross-domain bridge in V4 terms: source mechanism, target capability or presently unserved capability, explicit mapping and scope, cheapest discriminating test, independent check, cost, failure condition.
4. Where an unmatched capability addresses DBE's objective, stage a candidate focus area in the existing concept workbench. Investigate whether it is genuinely distinct from existing focus areas or better treated as a reusable method/shared capability. A cluster or highly connected node alone is insufficient.
5. Promote a candidate pillar only through an explicit human-reviewed decision: distinct research purpose, plausible mechanism and testable DBE relevance, supported dependencies and alternative paths, identified boundaries, separate evidence statuses and a maintenance/research scope compatible with the project. Preserve unsuccessful routes and reasons for rejection. This is a proposal for pillar discovery, not authority to assign pillars automatically.

Example hypothesis: proof and control structures from nonlinear dynamics might be reusable across fusion stability, network dynamics and industrial optimization. First verify each mapping. If they reveal a distinct enabling capability not covered by existing focus areas, investigate it as an emergent pillar; otherwise retain the common method as a cross-pillar foundation. This example establishes no causal claim.

## Roadmap placement and acceptance gates

- R2a: reconcile source leads and exact assumptions; investigate reusable mathematical objects and methods.
- R2b: design a separate bounded read-only adapter for each upstream format; preserve raw source snapshots, stable source-local IDs, version/hash, checks and credit. Test missing and changed entries, duplicates, interrupted pagination and retry. Do not use mutable web metadata as a proof receipt.
- R3: confirm the existing V1–V8 contracts remain unchanged and replay reviewed examples; validate statement equivalence and checking scope. Keep imported status and independent assessment separate.
- R4/R5: permit a bounded manual/shadow read only after adapter, source resolution, durable staging, resource and recovery gates pass. No daily read is activated by this proposal.
- V9.3: use decision-relevant gaps and bounded transfer tests to investigate emergent focus areas.
- V9.5/V9.6: compare experimental graph/tensor representations against the simpler baseline; retain only mechanisms that justify their cost.

Initial campaign proposal: use the Chirikov-map, Lieb–Oxford, SK spin-glass, quantum Golay and square-lattice Heisenberg targets as bounded probes of reusable structures, starting with prior attempts and partial results. Investigate verified transfer before choosing whether a full solution merits resources; do not presume priority, causality or successful solution. The first review is bounded to these examples; mathematics as a whole is a source of leads, not a mandate to import or solve the entire corpus.

## Non-goals and current state

No live integration, automatic source ingestion, agent leases, public submissions, research execution, source-ledger mutation, pillar promotions or production changes. This staging does not establish proof validity, endpoint compatibility, or scientific relevance; implementation and validation remain separate gates. 

## Living mathematical mechanism registry (2026-12-17)

The [mechanism registry](research/trials/MECHANISM_REGISTRY.json) is the cumulative research-only index of mathematical amplifiers extracted from daily trials. It records reusable mathematics, transfer hypotheses, limitations and negative findings. The initial backfill is explicitly summary-derived; original artifacts and independent verification must precede any evidence upgrade. Keep F/E/A and clarity/confidence/creativity separate, preserve source revisions and trial IDs, and link existing method owners. Future authorized daily research pushes may update this registry and trial evidence on this research branch only. No production activation, scientific promotion, new pillar or legacy binding follows from publication.

### Research-only continuation (2026-12-26)

[MLE-002-ATTEMPT-005](research/trials/math-learning/MLE-002-ATTEMPT-005/README.md) records a scoped follow-up to the future-observable linear closure mechanism in the existing register, including an adverse DDF objective-revision test. [DBE-BENCH-SURPRISE-001](research/trials/benchmarks/DBE-BENCH-SURPRISE-001/README.md) is an approved synthetic discovery selection benchmark. Neither establishes actual project transfer, independent formal replication nor scientific promotion.

[Assumption Domain Packs](research/trials/assumption-domain-packs/README.md) — proposed explicit, versioned assumption overlays and separately adjustable exploration policy. Conditional results remain scoped; mathematical, physical and engineering transfer gates are not interchangeable.

[Recent scan routing and bounded controls](research/trials/discovery-scan-routing/2026-12-26/README.md) link proposed active rival-law discrimination, hidden relationships and exact numerical tool verification to the research trail. These are not new canonical mathematical mechanisms; actual holdout and review are required.
