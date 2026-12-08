# DBE Open Research & Proof Library

**Status:** draft, read-only research staging. Start with the [machine-readable catalogue](catalog.json), [canonical roadmap](../ROADMAP.md), [mathematical discovery substrate](../V9_17_LEFT_TO_SOLVE_SUBSTRATE_AND_PILLAR_DISCOVERY.md) and [V9 architecture](../V9_06_NEXT_PHASE_AND_SYSTEM_ARCHITECTURE.md). The catalogue indexes the existing release contracts; it is neither a new evidence ledger nor a claim of released functionality.

## Research mission

Discover verified mathematical instruments, physical capabilities and new routes toward civilization beyond energy scarcity. Mathematics is the underlying cross-pillar discovery substrate, including the possibility of finding previously unrecognized capabilities and candidate pillars. Do not force a discovery into an existing field or assume that a mathematical similarity establishes physical transfer.

## Two complementary tracks

**DBE-owned research families:** precise proof obligations, algorithm and representation tests, and empirical hypotheses motivated by our own discovery bottlenecks. The first four have [informal elementary proof starters](PROOF_STARTERS.md); the remaining implementation and research questions are open for investigation. These are research briefs, not assertions of novel unresolved theorems.

| ID | Research family |
| --- | --- |
| DBE-M001 | Context-scoped equivalence |
| DBE-M002 | Sound branch pruning |
| DBE-M003 | Incremental dependency reconstruction |
| DBE-M004 | Certified approximation and truncation |
| DBE-M005 | Gate-aware adaptive allocation |
| DBE-M006 | Cross-domain transfer |
| DBE-M007 | Emergent pillar discovery |
| DBE-M008 | Verified operator invention and reuse |
| DBE-M009 | Mathematical representation optimization |
| DBE-M010 | Dynamic discovery performance |

**External physics targets:** the five previously selected from Left to Solve. The source catalogue listed them as open on 2026-12-07. DBE does not own these problems or their upstream verification contracts. The DBE transfer hypotheses are separate from solving an upstream target.

| ID | Target | Upstream verification class |
| --- | --- | --- |
| DBE-P001 | [Chirikov standard map](https://lefttosolve.com/physics/p/standard-map-no-invariant-circles-above-greene-threshold) | Certified computation |
| DBE-P002 | [SK spin glass](https://lefttosolve.com/physics/p/sherrington-kirkpatrick-ground-state-energy) | Certified computation |
| DBE-P003 | [Lieb–Oxford constant](https://lefttosolve.com/physics/p/lieb-oxford-inequality-optimal-constant) | Certified computation |
| DBE-P004 | [Golay logical-zero circuit](https://lefttosolve.com/physics/p/golay-logical-zero-five-cnot-layers) | Lean proof/disproof |
| DBE-P005 | [Square-lattice Heisenberg energy](https://lefttosolve.com/physics/p/square-lattice-heisenberg-ground-state-energy) | Certified computation |

The [LTS mathematics library](https://wiki.lefttosolve.com/library) is a source of formal-artifact and reusable-lemma leads, not an independently checked DBE proof library. Preserve original authorship, source revisions and license obligations. Link to source statements; do not substitute our short paraphrases for exact upstream problems.

## Agent workflow

1. Resolve this branch to a commit; load the catalogue and canonical roadmap. Select a stable task ID and resolve its linked method and phase documents. Check the scope and status of each upstream prerequisite.
2. For an external problem, obtain the precise current upstream statement and verification contract, reconcile any changes and preserve the original revision/hash. Do not run upstream lease or submission commands from this read-only workflow.
3. Define a bounded attempt: exact statement, domain, assumptions, expected capability change, candidate method, independent checker, alternative approaches, resource limits and stop/reopen condition. A missing dependency is a research question, not a disproof.
4. Return an artifact and verification recipe. For formal proofs, review statement fidelity, pin toolchain and dependencies, prohibit placeholder proofs or unauthorized axioms, and record an axiom audit. For computational bounds, use exact endpoints and reviewed error analysis, not floating-point output alone. For empirical performance claims, follow the matched-budget [benchmark protocol](../V9_05_EXPERIMENTAL_BENCHMARK_PROTOCOL.md).
5. Submit a candidate contribution for human review with the fields below, including failures and uncertainty. Do not modify scientific assessment statuses, create pillars, execute unbounded searches, or promote results from this catalogue. Existing V1–V4 evidence/transfer gates own those decisions.

## Minimum contribution manifest

A proposed contribution should use a unique artifact path under `docs/SDBES/research/contributions/<task-id>/<attempt-id>/` on its own reviewed branch. Include a manifest and linked proof, checker, experiment or counterexample artifacts as applicable. No automatic acceptance, hosted API, public write endpoint or live worker is provided here.

```json
{
  "task_id": "DBE-M001",
  "attempt_id": "contributor-unique-attempt",
  "catalog_commit": "<resolved SHA>",
  "source_revisions": [],
  "exact_statement": "",
  "domain_and_assumptions": [],
  "method_and_artifact_paths": [],
  "checker_recipe_and_environment": "",
  "verification_receipts": [],
  "cost_vector": {},
  "negative_results_and_limitations": [],
  "formal_empirical_applied_scope": {},
  "status": "PROPOSED_FOR_REVIEW",
  "independent_review": "PENDING"
}
```

An attempt may report incomplete, counterexample, scoped formal result, certified computation or experimental outcome. It does not itself establish scientific applicability. Protect checked artifacts, failed routes and negative results; reuse stable IDs and revisioned evidence owners rather than creating another ledger.

## Research ordering

Begin with M001–M004 to develop scoped verification and conservative reductions (R2–R4). Use P001–P005 as candidate externally grounded test families only after source and checker review; keep development exposure separate from held-out evaluation. M005–M007 inform V9.3 research requests; M008 informs V9.4; M009 informs V9.5; M010 evaluates the whole system in V9.6. An elementary proof does not satisfy a release gate without checking its application to the implementation.

**Entry prompt for a research agent:** Read this index, the catalogue and the roadmap at the resolved commit. Pick one task, explain the exact bottleneck and assumptions, then propose a finite test or proof attempt and independently checkable artifact. Report adverse outcomes and limitations. Do not perform external submissions or change DBE scientific status without separate authorization.

No automatic execution, claim bindings, proof acceptance or release activation.
