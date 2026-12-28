# SDBES V9 — Discovery Workbench and whole-system architecture

**Decision date:** December 5, 2026, America/Chicago.  
**Development branch:** `sdbes/v9-discovery-workbench`.  
**Parent:** `sdbes/v9-research-foundation` at `f414a584b0a03412341a46f0cf0639619458471c`.  
**Original stage:** executable planning and explanation pilot. A finite mathematical execution pilot now exists in [draft PR #26](https://github.com/pjrny/DBE_V0/pull/26); real-source execution and scientific promotion remain separate gates.

## Decision

Build the discovery engine as a new layer of the existing SDBES system. Keep the source ledger, V1/V2 evidence semantics, V3 dependency rules, V4 model authorization, V5–V7 intake records and V8 views as its foundation. A new repository would add a second place to maintain identity, version history and evidence contracts before there is a deployment need for that separation.

The first deliverable is a **Discovery Workbench**. It makes a proposed investigation reviewable: what might change, which bottleneck it addresses, what premises it needs, what it costs, how to test it, and why it should expand, simplify, suspend or recover. It begins with transparent rules and bounded previews. Learned ranking, autonomous experiment execution and general-purpose certificate acceptance come later.

This document extends the [R1 master specification](V9_01_MASTER_SPECIFICATION.md); it does not rewrite the earlier release history. The [LLBP source audit](V9_08_LLBP_SOURCE_AUDIT.md) and [discovery-method audit](V9_09_DISCOVERY_METHODS_AND_SMALL_DATA.md) record the evidence behind the new design choices. Transfers from decoder research remain hypotheses to test.

## Whole-system responsibilities

| Layer | Responsibility | What it contributes to discovery |
| --- | --- | --- |
| Intake and provenance | Preserve source identity, versions, bytes or preservation receipts, scope and metadata defects | A trustworthy input and change signal |
| Evidence ledger | Maintain formal, empirical and applied assessments with their own criteria | A scoped answer to what has and has not been established |
| Dependency and capability map | Represent required premises, alternative routes, interfaces, model assumptions and missing capabilities | An explanation of which gate is blocked and what could unblock it |
| Discovery engine | Propose transformations and investigations; allocate bounded work; simplify and reactivate | A testable plan for obtaining useful new evidence or tools |
| Verification and evaluation | Check eligible mathematical artifacts; assess empirical results; compare against baselines | Independent outcomes and their limitations |
| Authorized models and scenarios | Explore consequences only within registered model-use contracts | Conditional engineering consequences, returned as scoped evidence |
| Human workbench | Show logic, formulas, assumptions, sources, trade-offs and decisions | A way to inspect, challenge and steer the system |

```mermaid
flowchart TD
  S["Papers, artifacts and experiments"] --> L["Versioned evidence ledger"]
  L --> K["Dependencies and capabilities"]
  K --> D["Bounded discovery planning"]
  D --> V["Independent checking and evaluation"]
  V -->|"Scoped outcomes"| L
  V -->|"Model authorization required"| M["Engineering scenarios"]
  M -->|"Conditional results"| L
  K --> U["Human workbench"]
  D --> U
  M --> U
  U -->|"Explicit policy or scenario changes"| D
```

The loop changes what the project knows. A physical capability changes only through a validated intervention and appropriate evidence. The same distinction applies to a computation that proposes a better decoder, a control method, a material, or an energy-system design.

## Four actions, three independent states

| Action | Decision question | Required explanation |
| --- | --- | --- |
| Expand | Is there a bounded next test whose outcome could change an important decision or unblock a required gate? | Missing information, alternative outcomes, cost and stop rule |
| Simplify | Can a cheaper representation or operator serve its specified consumers with acceptable loss? | Invariants, exact certificate or empirical margin, retained original and rollback |
| Suspend | Is the next test unavailable, the allocated budget insufficient, or another investigation currently more useful? | Unresolved obligations, recoverable state, reason and reopen condition |
| Recover | Did a new source, objective, tool, assumption, representation or verified intermediate result change the route? | Trigger, changed dependencies and a new finite budget |

Keep **scientific status**, **work status** and **retention status** separate. A suspended route is not false. A source-reported theorem is not a locally checked certificate. A recovered route is not automatically supported. A smaller active view does not erase its source records.

For a small corpus, empirical screening operates in shadow mode or produces reversible scheduling changes. Exact counterexamples and checked bounds can justify scoped exclusions even with one witness; a low score or a handful of failed runs cannot provide that guarantee. Preserve underrepresented mechanisms, alternatives and adverse results, and budget audits of suspended routes.

## Discovering useful connections and bottleneck breakers

A candidate connection must identify a mechanism and a test, not merely shared vocabulary. Record a proposed capability bridge with:

- Source mechanism, version and evidence class.
- Target capability and the exact missing requirement it might supply.
- An explicit mapping between objects, units, assumptions and representations.
- Invariants to preserve, information lost and known failure regimes.
- Required companion capabilities, alternative routes and affected consumers.
- The cheapest discriminating experiment, independent checker and failure condition.
- Separate construction, retrieval, execution, verification and recovery costs.
- Exposure history and evaluation eligibility.

For example, DAWG motivates testing a smaller working graph with a checked mapping; it does not establish that removing low-centrality nodes preserves a scientific argument. TEMPO-BP motivates local feedback with an explicit response model; its affine identity is not a calibrated formula for research productivity. Streaming decoders motivate a bounded active window; a paper leaving the window remains reachable through provenance and dependency indexes. These proposals are derived from the [five-paper audit](V9_08_LLBP_SOURCE_AUDIT.md).

An AND gate can make tests complementary. If a milestone requires both a verified computational primitive and a compatible hardware interface, improving only one may leave the milestone blocked. The eventual portfolio planner must compare useful **bundles** as well as individual investigations, and preserve alternative OR routes. The current UI demonstrates gate semantics; its simple allocation preview does not solve that portfolio optimization problem.

The [decision-relevant uncertainty paper](https://doi.org/10.1038/s42256-026-01340-7) adds a useful question: which unresolved quantity could actually change the selected action? Large variance alone need not matter. Where calibrated probabilistic models and common utility units exist, a possible experimental criterion is:

\[
\operatorname{EVSI}(e)=
\mathbb E_y\left[\max_a\mathbb E[U(a,\theta)\mid y,e]\right]
-\max_a\mathbb E[U(a,\theta)].
\]

This is a proposed value-of-sample-information calculation, not an implemented success predictor. It requires a specified observation model, action set, utility and prior. With those missing, report conditional scenarios or bounds instead of inventing probabilities. Keep resource vectors explicit; subtract costs from utility only after defining compatible units or a declared policy conversion.

## Explanation and interaction contract

The user should be able to move from a visible outcome back to the substituted formula, assumptions and source. Controls change policies or educational scenarios, never the formal/empirical/applied status of evidence.

The pilot uses one React surface with small labeled SVG/HTML diagrams. It retains the V8 universe and evidence table. The route list, policy controls and inspector share selection; the mobile layout preserves the selected explanation with collapsible detail. Essential values and caveats remain visible without hover. Native controls provide keyboard interaction; diagram information has text equivalents. The small scene does not need a force-layout engine or WebGL.

Budget, research objective, exploration reserve, audit requirement, recovery setting and selected route are encoded in URL query parameters. A JSON export includes the policy, input fixtures, source references and proposed decisions. Educational formula state is separate from the campaign plan. No remote persistence or campaign execution is implied by changing a slider or downloading a plan.

The formula lab illustrates a frozen one-step response `R_next = A + D * gamma`. It shows the constrained projection, partial step and residual error. A zero slope means the control has no leverage; a clipped target remains out of reach. Exact landing requires a reachable target and a full step. The demonstration's arithmetic is distinct from reproducing TEMPO-BP or verifying the entire discovery engine.

## Next release proposal

The [mathematical foundation and Observatory integration roadmap](V9_13_FOUNDATIONS_AND_OBSERVATORY_RELEASE_ROADMAP.md) is the December 6 scope, approved with the federated Observatory correction. It preserves the existing V9 numbering and gives the next implementation this order:

1. Reconcile the paper-intake and executable-pilot tracks, including their versioned outcome definitions.
2. Complete V9.0 real-source intake and catalogue targets for foundations, methods and datasets within the existing ledger.
3. Benchmark fresh assessment on existing documents separately from the frozen V1–V8 contract regressions.
4. Extend V9.1 typed methods/dependency routes and V9.2 resource/recovery receipts using a small set of solved examples.
5. After the existing-document benchmark and admission gates, test a bounded central daily reader of registered independent Observatory catalogues. Preserve upstream autonomy and the existing weekly DBE Discovery Scan. V9.3 can propose gap-directed research briefs without controlling upstream jobs.

Clarity, confidence and creativity remain separate operational views. The current 60/20/20 directed/exploration/checking preview split is a budget policy, not a three-part scientific confidence score. The detailed proposal includes source leads, acceptance criteria, backlog limits and the later V9.4–V9.6 work.

## Staged delivery

| Stage | Deliverable | Release condition |
| --- | --- | --- |
| Current workbench pilot | Bounded policy preview, source-backed transfer hypotheses, gate/formula explanation, JSON export, read-only paper inventory | Tests of budget conservation, status separation, invalid inputs, UI navigation and preservation of legacy gates |
| Evidence activation | Full-text identity reconciliation, scoped claims, development exposure, real verifier receipts | Traceable source/artifact versions; no duplicates counted as independent evidence |
| Campaign execution | Persisted tasks, cancellation, worker/process limits, append-only decisions, bounded queue and recoverable checkpoints | Adversarial exhaustion, concurrency, failure and restore tests; source retention checks |
| Domain adapters | A small typed transformation vocabulary, native baselines, counterexample and exact-check adapters | Soundness and scope checks for every accepted certificate type |
| Transfer and recursive learning | Trajectory reuse, alternate representations, operator simplification and bottleneck-aware bundles | Held-out task-family utility after all training, verification and maintenance costs |
| Comparative evaluation | Frozen policies and evaluation families, matched budgets, ablations and negative-result reporting | Prespecified worthwhile benefit without evidence loss or unsupported promotion |

The original workbench preview does not execute investigations. The later [operational pilot](V9_OPERATIONAL_DISCOVERY_IMPLEMENTATION_REPORT.md) executes a bounded polynomial campaign with an exact scoped checker. General source adapters, physical simulation, universal proof checking, learned policies, trained model factories and the full 150-paper evaluation remain future work. The 150-paper candidate manifest stays provisional; papers used to design these pilots are development exposure.

## Preservation and branch policy

The development branch descends from the V9 R1 commit and keeps the prior framework. New modules and documents are additive. Existing scientific registries and regression conclusions are not rewritten by the pilot. The README and CI configuration may be updated to expose the new surface and run its checks. Merge, deployment and a scientific release are separate actions from committing this development work.

For verification results and the exact implemented scope, see the [pilot implementation report](V9_11_WORKBENCH_IMPLEMENTATION_REPORT.md). For the paper folder/ZIP and small-index workflow, see the [intake guide](V9_10_PAPER_INTAKE_AND_PILOT_GUIDE.md).

