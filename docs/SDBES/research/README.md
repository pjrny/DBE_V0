# DBE Open Research & Proof Library

**Status:** draft, read-only research staging. Start with the [machine-readable catalogue](catalog.json), [canonical roadmap](../ROADMAP.md), [mathematical discovery substrate](../V9_17_LEFT_TO_SOLVE_SUBSTRATE_AND_PILLAR_DISCOVERY.md) and [V9 architecture](../V9_06_NEXT_PHASE_AND_SYSTEM_ARCHITECTURE.md). The catalogue indexes the existing release contracts; it is neither a new evidence ledger nor a claim of released functionality.

## Research mission

Discover verified mathematical instruments, physical capabilities and new routes toward civilization beyond energy scarcity. Mathematics is the underlying cross-pillar discovery substrate, including the possibility of finding previously unrecognized capabilities and candidate pillars. Do not force a discovery into an existing field or assume that a mathematical similarity establishes physical transfer.

## Foundational amplifier discovery (primary objective)

An open problem is an investigative probe, not an obligation to solve it. DBE seeks reusable mathematical structures, invariants, proof techniques, certified bounds, representations, algorithms, counterexamples and failure regimes that can remove a specific bottleneck or reveal a previously unserved capability. A scoped, verified and transferable partial result is valuable even if the source problem remains open. Proof counts, completion counts, mathematical difficulty and graph centrality do not measure DBE utility.

Evaluate a candidate amplifier by its explicit mechanism, assumptions, verification scope, target bottleneck (or unserved capability), transfer test and alternative routes, downstream decision relevance, and end-to-end costs against an appropriate baseline. Preserve exploratory leads with a bounded budget; stop or defer a source-problem attempt when its expected decision-relevant value no longer justifies the resources. Do not sacrifice scientific integrity or the existing clarity, confidence and creativity principles for speed.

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

**External physics targets:** the five previously selected from Left to Solve. The source catalogue listed them as open on 2026-12-07. DBE does not own these problems or their upstream verification contracts. The DBE transfer hypotheses are separate from solving an upstream target. The upstream verification class applies when claiming a solution to the original problem; an independently checkable amplifier contribution instead has its own scoped statement and acceptance test.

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
3. First investigate existing proof attempts, partial results, methods, bounds, invariants and failure regimes. Identify a potential foundational amplifier and define the cheapest bounded test of its DBE relevance: exact statement, domain, assumptions, target bottleneck or unserved capability, explicit transfer mapping, independent checker, alternative approaches, baseline, resource limits and stop/reopen condition. A missing dependency is a research question, not a disproof. Pursue the original problem only if the investigation supports its decision-relevant value.
4. Return an artifact and verification recipe. For formal proofs, review statement fidelity, pin toolchain and dependencies, prohibit placeholder proofs or unauthorized axioms, and record an axiom audit. For computational bounds, use exact endpoints and reviewed error analysis, not floating-point output alone. For empirical performance claims, follow the matched-budget [benchmark protocol](../V9_05_EXPERIMENTAL_BENCHMARK_PROTOCOL.md).
5. Submit a candidate contribution for human review with the fields below, including failures and uncertainty. Do not modify scientific assessment statuses, create pillars, execute unbounded searches, or promote results from this catalogue. Existing V1–V4 evidence/transfer gates own those decisions.

## Submit a discovery run — manual preflight

Use one pinned task catalogue and one contribution directory. The authoritative packet contract is SDBES.DiscoveryContribution.1 in [catalog.json](catalog.json), enforced by the maintainer-authored data-only preflight. No API, service, separate ledger or automatic admission.

1. Choose a task from the catalogue and resolve its exact published/authorized development commit. Work locally in an isolated fork, with no production credentials. Before broad external use, repository licensing/rights and branch protection require maintainer approval.
2. Create a packet using the trusted checkout:

```sh
python -m sdbes.v9_submission prepare DBE-M002 my-attempt --catalog-commit <40-character-DBE-catalogue-commit>
```

3. Fill the generated manifest, add the original bounded method and result artifacts, source locators/revisions, assumptions, exact statement, native baseline, verification receipts, resource scope, adverse findings, F/E/A scope and credit. Use null for unknown resource measurements; do not assert a solved original problem or self-approve. Preserve an immutable run ID and parent references; corrections are new attempts.
4. Run data-only preflight from the trusted checkout (no network retrieval or submitted code execution):

```sh
python -m sdbes.v9_submission check docs/SDBES/research/contributions/DBE-M002/my-attempt --catalog-commit <same-trusted-commit>
```

5. Open one reviewed PR changing only your unique contribution directory. The reviewer checks the PR diff and reruns the trusted preflight on a static isolated copy, then checks source fidelity/rights, assumptions, code safety, verification, actual costs, independent review and transfer scope. Hash receipts identify bytes, not validity. No submitted code is executed automatically by the preflight. Only maintainers update the canonical run index, ledger, methods, production code, schedules or release configuration. Propose core changes separately.

Examples: [Trial 002 packet](trials/DBE-SHADOW-002/manifest.json) and [Trial 003 packet](trials/DBE-SHADOW-003/manifest.json). These are internal development fixtures, not independent contributor successes. The archive directories are maintainer-owned; external attempts use the contribution directory.

An attempt may be incomplete, a counterexample, a scoped formal result, certified computation, experiment, or reusable instrument. Preserve negative and incomplete outcomes; original-problem resolution and amplifier applicability remain independent questions.

## Research ordering

Begin with M001–M004 to develop scoped verification and conservative reductions (R2–R4). Use P001–P005 as candidate externally grounded probes of foundational amplifiers after source and checker review; investigate their methods before committing resources to full solutions. Keep development exposure separate from held-out evaluation. M005–M007 inform V9.3 research requests; M008 informs V9.4; M009 informs V9.5; M010 evaluates the whole system in V9.6. An elementary proof does not satisfy a release gate without checking its application to the implementation.

**Entry prompt for a research agent:** Read this index, the catalogue and the roadmap at the resolved commit. Pick one task, identify a potential reusable mathematical mechanism and the exact DBE bottleneck or unserved capability it might address, then propose the least expensive informative scoped transfer test and independently checkable artifact. The original open problem need not be solved. Report adverse outcomes and limitations. Do not perform external submissions or change DBE scientific status without separate authorization.

No automatic execution, claim bindings, proof acceptance or release activation.


## Contributor pilot boundary (draft for two controlled trials)

Public read/use, submitting a proposed run, admitting a result, changing the scientific ledger, changing execution code and activating a release are distinct privileges. Researchers and agents work from a pinned read-only task catalogue in an isolated local sandbox or fork; submit a PR containing only their scoped contribution manifest and artifacts. No direct write to canonical assessments, run index, source registries, credentials, budgets, upstream queues, schedulers or deployment configuration. A proposed core change belongs in a separate reviewed code PR linked to the originating run. Maintain distinct task ID, original run ID, attempt ID, source versions, parent run references and exposure. The maintainer reviews identity/rights, schema, assumptions, provenance, code safety, scope and independent checks before linking the result into the existing run index. Source problem status, verified mathematical result, transfer applicability, and methodological benefit remain separate. Rejected, incomplete and negative attempts retain their scoped outcomes; no automatic credit or scientific/pillar promotion.

Use the current minimum contribution manifest above rather than another submission system. A run ID is immutable, with unique new attempts and linked corrections, not overwritten outputs. Archive the original script/results and review receipts once. Include finite limits (wall time, CPU, memory, candidate count, bytes and network access as applicable); distinguish declared limits and measured costs; missing cost is unknown. Test strong native baselines and preserve ties, invalid bounds, context changes and adverse examples. Do not run arbitrary fork-provided scripts in a privileged CI job or give submitted code credentials, host access or write access. Review before any bounded isolated execution; disable network by default, use read-only inputs and capped outputs, and do not automatically publish raw logs. This draft is not a hosted submission or execution API.

**Trial 002 — constrained search (executed development fixture; external contributor review pending).** Use the existing M002/GATES/AIRBD contracts: at most 16 small constrained finite cases, fixed before evaluation, including AND/OR obligations, ties, misleading partial scores and changed objectives. Compare exhaustive oracle, strongest relevant native solver and bounded policy; include verification, retention and restore costs. Use a 60 CPU-second ceiling plus explicit wall/memory/output caps; stop incomplete rather than discard unresolved routes. Submit one complete contribution packet; a different reviewer checks the oracle and disposition. Measure what required clarification or needless work during submission.

**Trial 003 — scoped equivalence and adversarial verification (executed development fixture; external contributor review pending).** Use M001/M008/M010 and EQUIV/REUSE/BENCHMARK: two finite operator families, phase-sensitive or consumer/context-change cases, and at most 12 deliberately malformed/misleading certificates. Compare native representation against proposed reuse, checking cost and recovery. Freeze acceptance/falsifiers and finite budgets before running; use at most 60 CPU seconds per declared test and cap wall/memory/output too. An independently authored checker or exact property oracle must reject any invalid certificate. Use a fresh contributor following only the documented contract, then review independently. Do not label exploratory outcomes held-out or use exposed fixtures for an evaluation claim.

The two trials test the interaction model as well as discovery. Record submission errors, review disagreements, time to reproducibility, missing fields, false admissions, failed attempts and any extra process overhead; simplify the contract only where the evidence justifies it. Keep this pilot manual. Wider public participation is gated on a deliberate licensing/rights decision, maintainer responsibilities, branch protection, review policy and an approved sandbox. No scheduler, public worker, release, or new subsystem is authorized here.

Actual trial plans and receipts live in the [trial archive](trials/README.md). Earlier proposed budgets are not claims of enforced or measured resources for these executions. The two executed packets test format and deterministic local computations; independent user experience, time/cost accounting, and production-engine transfer remain open. Do not silently upgrade them to held-out evidence.

### Publication scope

The owner authorized publication of the supported SDBES framework. This manual contribution pilot remains review-only: no automatic admission, public execution service, or expanded rights. Use the stable SDBES pin when it is published. Licensing and contribution rights must be explicitly resolved before wider external contributions; do not infer permission from public visibility. Independent review and the sandbox/branch protection policy remain outstanding.



## Forensic discovery dossier — 17 December 2026

The [UCF-DRP research dossier](forensic/2026-12-17/README.md) contains a bounded 374-artifact source index, 90 targeted full-text assessments, explicit epistemic/gate records, 30 protocol corrections and three proposed matched-budget amplifiers. It preserves the distinction between reviewed literature, executed mathematical diagnostics and scientific promotion. The proposed experiments are inactive; this documentation does not change the canonical run index, assessments, schedules or release status.
