# SDBES — Search for Dimensions Beyond Energy Scarcity

This branch is the continuously versioned framework branch for **SDBES: the Search for Dimensions Beyond Energy Scarcity**.

It grows out of the DBE project but has a different job from the repository's simulation and paper-research branches: **SDBES defines the evidence ledger, claim taxonomy, dependency mathematics, visualization grammar, and eventual simulation rules used to organize and connect the research.**

## Current development: V9 workbench and bounded pilot

The `sdbes/v9-discovery-workbench` branch builds on the preserved V9 research foundation and V1–V8 framework. It provides a **discovery-planning preview**, source/method audits and a read-only paper inventory. Draft PR #25 adds local PDF verification; draft PR #26 adds a finite mathematical campaign on `sdbes/v9-operational-discovery`. These development tracks are not a completed scientific platform release.

The [next-release roadmap proposal](docs/SDBES/V9_13_FOUNDATIONS_AND_OBSERVATORY_RELEASE_ROADMAP.md) places mathematics beneath the scientific pillars and connects real-source intake, method records, dependency reasoning and bounded resources in V9.0–V9.2. It schedules an existing-document benchmark before a limited daily Observatory pilot, subject to the requested scope confirmation and activation checks.

Open the navigator and select **Discovery workbench**, or use `?surface=discovery`. Adjust the campaign objective, finite work budget, exploration reserve, audit breadth, and recovery policy. Inspect why each example route should **expand, simplify, suspend, or recover**. Separate formula and derivation sandboxes explain the local mathematics.

The eight example routes use real research sources with explicitly illustrative campaign inputs. The preview does not execute investigations, certify transfers, or change scientific evidence. The original Knowledge Universe and Evidence Record Table remain available.

- [Next phase and whole-system architecture](docs/SDBES/V9_06_NEXT_PHASE_AND_SYSTEM_ARCHITECTURE.md)
- [LLBP primary-source audit](docs/SDBES/V9_08_LLBP_SOURCE_AUDIT.md)
- [Discovery methods and small-data safeguards](docs/SDBES/V9_09_DISCOVERY_METHODS_AND_SMALL_DATA.md)
- [Run the workbench and inventory a large paper collection](docs/SDBES/V9_10_PAPER_INTAKE_AND_PILOT_GUIDE.md)
- [Implementation status and verification](docs/SDBES/V9_11_WORKBENCH_IMPLEMENTATION_REPORT.md)
- [Local paper index and Observatory reconciliation](docs/SDBES/V9_12_LOCAL_CORPUS_RECONCILIATION.md)
- [Operational discovery development plan and research handoff](docs/SDBES/V9_OPERATIONAL_DISCOVERY_EXECUTION_PLAN.md)
- [First executable campaign and pilot result](docs/SDBES/V9_OPERATIONAL_DISCOVERY_IMPLEMENTATION_REPORT.md)

## Why this branch exists

Other branches in this repository are being used to explore or collect research in areas such as:

- ignition-barrier / fusion research
- nuclear fusion
- topology and advanced mathematics
- quantum computing
- research-grade physics
- ongoing observatory/research pulls

The `SDBES` branch is intended to become the **common framework those research streams can eventually feed into**.

It should not treat a paper count as knowledge, a graph score as truth, or a speculative relationship as a causal law.

## Thread summary

The framework began with a visualization idea:

- classify papers and concepts by scientific field
- represent mathematical, empirical, and applied confidence in a visual matrix/vector
- allow evidence supporting and refuting a claim to interact
- identify "pillar" claims that many other claims depend upon
- connect apparently separate research areas such as AI, quantum computing, materials, and fusion
- use matrix powers to expose possible bridge pathways
- eventually simulate how breakthroughs, failures, or bottlenecks propagate across the network
- visualize the entire system in linked 2D/3D views using glyph size, color, opacity, edge width, animation, and time

The framework was then stress-tested for mathematical failure modes.

That review preserved the overall architecture but changed several critical assumptions:

1. **Evidence quality and evidence direction must be separate.**
2. **A score in [0,1] is not automatically a probability.**
3. **Formal, empirical, and engineering evidence establish different things.**
4. **A paper is not necessarily one independent unit of evidence.**
5. **Claims require explicit scope before evidence can truly support or refute them.**
6. **Dependency, causation, similarity, and graph importance require different mathematical types.**
7. **A failed derivation premise does not automatically falsify a conclusion.**
8. **AND/OR and alternative pathways must be represented explicitly.**
9. **Matrix powers expose walks/candidate pathways, not automatic causal effects.**
10. **Eigenvectors are useful for selected dynamical/structural questions but are not universal pathway detectors.**
11. **What the project knows and what physical reality is doing are separate states.**
12. **Time and revision history must be preserved from the beginning.**

## Version history on this branch

### V1 — Typed Evidence & Dependency Ledger

File:

- `docs/SDBES/V1_TYPED_EVIDENCE_DEPENDENCY_LEDGER.md`

Defines the safe mathematical architecture, typed values, evidence profile, dependencies, influence layers, time, graph rules, and project invariants.

### V2 — Claim Evaluation Rules

File:

- `docs/SDBES/V2_CLAIM_EVALUATION_RULES.md`

Defines how individual claims are specified and how formal, empirical, numerical, engineering, causal, and forecast claims are evaluated without forcing them through one universal confidence formula.

### V3 — Dependency Mathematics & Structural Semantics

Files:

- `docs/SDBES/V3_DEPENDENCY_MATHEMATICS_STRUCTURAL_SEMANTICS.md`
- `docs/SDBES/V3_STRUCTURAL_SCHEMA_TEMPLATE.json`
- `tests/sdbes_v3_core_logic_checks.py`

V3 was formalized after the V1/V2 10-paper stress test and Pro mathematical review. It introduces Structural Predicates, Structural Assessments, typed translation links, epistemic versus structural dependency layers, gate-aware ALL/ANY/k-of-n semantics, four-valued knowledge state, three-valued scenario state, alternative routes, minimal path/cut analysis, SCC/bootstrap handling, and snapshot-versioned structural diagnostics.

The required core-logic verification passed with `ALL_CHECKS_PASSED`.

V4 R2 is now implemented and preserves the V3 invariant:

```text
Structural Requirement ≠ Causal Effect
```

### V4 R2 — Causal Dynamics, Model Composition & Research Intervention

Files:

- `docs/SDBES/V4_R2_CAUSAL_DYNAMICS_MODEL_COMPOSITION.md`
- `docs/SDBES/V4_R2_SCHEMA_TEMPLATE.json`
- `sdbes/v4.py`
- `tests/sdbes_v4_r2_core_logic_checks.py`
- `tests/sdbes_v1_v4_regression.py`

V4 R2 adds use-bounded dynamic models; separate state, control, disturbance,
parameter and observation response maps; ordered finite-horizon propagation;
typed model composition; V3 predicate bindings; multi-fidelity promotion;
platform/regime transfer assessments; typed resource balances; and explicit
research tests, decision rules and milestone bindings.

The frozen regression suite reuses the ten V1/V2 paper cases and the five
previous DBE/DBE-S cases. It introduces no new papers and fails the release if
any prior scientific conclusion becomes an `UNEXPECTED_REGRESSION`.

### V5/V6 R2 — Read-only Evidence Workbench and 90-concept pilot

Files:

- `docs/SDBES/V5_V6_R2_EVIDENCE_WORKBENCH.md`
- `docs/SDBES/data/V6_CONCEPT_INVENTORY.json`
- `docs/SDBES/data/V5_RUNTIME_VIEW.json`
- `sdbes/v5_v6.py`
- `navigator/`

V5/V6 R2 provides a read-only research navigator, stages all 90 Phase-1
concept candidates, preserves the 13 Observatory program claims separately,
and exposes only the 10 explicitly reviewed paper-to-concept relations. It
quarantines the corrupted `SEARCH_AND_GAPS.md` artifact and keeps scientific
ranking, pruning, and V4 scenarios disabled until their respective provenance
and authorization gates are satisfied.

## Development sequence

Current sequence (updated for the implemented visual workbench and discovery direction):

```text
V1  Typed ledger and mathematical safety rules
V2  Claim evaluation rules
V3  Dependency mathematics and structural semantics — committed
V4  Causal dynamics, composition and research intervention — R2 implemented
V5  Read-only Evidence Workbench — R2 implemented
V6  90-concept staging pilot — R2 implemented; source reconciliation incomplete
V7  Observatory-scale failure-mode and consistency checks — implemented
V8  Multidimensional Knowledge Universe and gated model views — implemented
V9  Bounded discovery — workbench implemented; finite V9.0–V9.2 pilot in draft PR #26
V1.0 Validated research platform milestone
```

Version labels here describe SDBES framework progression. They do not imply that the underlying scientific claims have been validated.

Calibrated inference, autonomous research execution, and scaled domain simulation remain later integration work; the version sequence does not imply they already exist.

### V7 — Observatory-scale stress run

Files:

- `docs/SDBES/V7_OBSERVATORY_SCALE_STRESS_TEST.md`
- `docs/SDBES/data/V7_OBSERVATORY_STRESS_REPORT.json`
- `docs/SDBES/data/v7_observatory_snapshot/`
- `sdbes/v7.py`

V7 pins the 2026-10-08 Observatory structured corpus and stress-tests 405
paper records, 291 review cards, 13 program claims, and their declared
associations. It preserves known broken joins and vocabulary drift as visible
findings. The run applies zero automatic scientific promotions: a catalog
record, review decision, or claim binding is not independent confirmation.


### V8 — Multidimensional Knowledge Universe (visual first release)

- `docs/SDBES/V8_MULTIDIMENSIONAL_KNOWLEDGE_UNIVERSE.md`
- `navigator/src/components/KnowledgeUniverse.tsx`
- `navigator/src/knowledgeUniverse.ts`

V8 restores the project's original broad visual mission: six source research domains, a linked 2D concept universe, the Formal/Empirical/Applied matrix display, strict evidence-versus-dependency separation, model-gated dynamics, time/revision snapshot navigation, and explicitly exploratory cross-domain tag candidates. The prior V5 evidence table and focused V7 Observatory remain available. Formal/empirical/applied method tags never substitute for structured V/I/G verification, model authorization, or causal simulation.

### V8 — Completed cross-domain visualization interface

The V8 Knowledge Universe includes accessible 2D and optional object-kind 3D taxonomy, the receipt-validated Formal/Empirical/Applied evidence-cell registry, source/application evidence tracing, V3 registered dependency-graph projection and a separate logic sandbox, V4 model-gated scenario interfaces and a dimensionless educational dynamics sandbox, recorded snapshot provenance, and exploratory cross-domain comparison. The scientific registry is intentionally empty for concepts without verification receipts; interactive examples are not scientifically calibrated models.

- [V8 complete release specification](docs/SDBES/V8_COMPLETE_RELEASE.md)
- [V8 typed visual registry](docs/SDBES/data/V8_VIEW_RECORDS.json)
- [Interactive navigator source](navigator/)

## Pilot strategy

The framework should be tested in stages rather than waiting for a perfect schema.

### Design examples

Use a small diverse set of real papers/results to challenge the schema while it is still changing.

Target: approximately **3–5 source papers** yielding **10–20 useful scoped claims**, chosen for diversity rather than quantity.

### Operational pilot

After the schema and dependency/influence rules stabilize, expand toward approximately **100 reviewed, scoped claims** across several research areas.

The unit counted should be the **reviewed claim**, while papers, studies, results, concepts, and ideas remain separate counts.

## Fundamental SDBES rule

> **Preserve the source and meaning of every value before aggregating it.**

The long-term objective is not merely a literature database. It is a research-navigation and scenario-analysis system capable of showing:

- what is known
- what is uncertain
- what contradicts what
- what depends upon what
- where the bottlenecks are
- which unresolved claims have large downstream consequences
- which cross-field pathways deserve investigation
- and, only when a defensible causal model exists, what may happen under defined interventions

## Relationship to the existing DBE simulator

The repository's existing simulator on `main` explores a specific fusion/DBE implementation and explicitly uses simplified models.

SDBES is a broader evidence and research architecture. It should eventually be capable of evaluating and contextualizing models like the existing simulator rather than inheriting their assumptions as established facts.

For the original repository simulator documentation, see the `main` branch.

## Verify the SDBES framework

```bash
python tests/sdbes_v3_core_logic_checks.py
python tests/sdbes_v4_r2_core_logic_checks.py
python tests/sdbes_v1_v4_regression.py
python tests/sdbes_v4_r2_requirement_audit.py
python scripts/build_v5_v6_assets.py
python tests/sdbes_v5_v6_integrity_checks.py
python tests/sdbes_v7_stress_checks.py
python -m pytest -q tests/test_sdbes_v4_r2.py tests/test_sdbes_v1_v4_regression.py tests/test_sdbes_v4_r2_requirement_audit.py tests/test_sdbes_v5_v6.py tests/test_sdbes_v7.py tests/test_sdbes_corpus_intake.py tests/test_sdbes_corpus_reconcile.py

cd navigator
npm ci
npm run test
npm run build
```

The legacy DBE simulator tests are intentionally separate from the SDBES
release gate because the inherited `SDBES` branch already contains nine
simulator API/test mismatches at its V3 baseline. V4 R2 does not touch those
simulator modules or reinterpret their outputs.

## V9 — Proposed discovery-engine research package (R1)

Preserved R1 specification and benchmark design. These documents are the research foundation; the development tracks implement the planning/intake pilot and a finite synthetic mathematical campaign described above. R1's full real-source execution, verification and comparative benchmark requirements are not yet implemented. The foundation preserves the V1–V8 baseline and incorporates the V5/V6 simplification rule into adaptive bounded discovery.

- [01 Master specification](docs/SDBES/V9_01_MASTER_SPECIFICATION.md)
- [02 Backward compatibility audit](docs/SDBES/V9_02_BACKWARD_COMPATIBILITY.md)
- [03 Mathematical research register](docs/SDBES/V9_03_MATHEMATICAL_RESEARCH_REGISTER.md)
- [04 Evaluation corpus](docs/SDBES/V9_04_EVALUATION_CORPUS.md)
- [05 Experimental benchmark protocol](docs/SDBES/V9_05_EXPERIMENTAL_BENCHMARK_PROTOCOL.md)
- [Adaptive Information Retention and Bounded Discovery](docs/SDBES/V9_ADAPTIVE_INFORMATION_RETENTION.md)

