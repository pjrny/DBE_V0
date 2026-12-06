# SDBES V9 — Discovery Workbench implementation report

**Status:** implemented planning and intake pilot; full discovery executor remains proposed.

**Review date:** December 5, 2026, America/Chicago.

**Development branch:** `sdbes/v9-discovery-workbench`.

**Parent foundation:** `f414a584b0a03412341a46f0cf0639619458471c` on `sdbes/v9-research-foundation`, descended from SDBES `6f721bdef3cd2e24d9db4c2049352ed62c98282d`.

## What this phase delivers

The discovery direction is implemented as an additional surface inside the existing navigator. The whole-system design keeps source provenance, scientific assessments, structural dependencies, research allocation, independent verification, authorized scenarios, and human explanation as distinct responsibilities. Earlier specifications and scientific registries are preserved.

The pilot makes the four requested actions inspectable: **expand, simplify, suspend, recover**. These are work-allocation recommendations. They neither establish a scientific conclusion nor remove source information.

| Component | Implemented behavior | Current boundary |
| --- | --- | --- |
| Discovery workbench | Eight source-linked transfer questions, policy sliders, route inspector, action reasons, next tests, falsifiers and reopening conditions | Inputs are illustrative; no investigations execute |
| Bounded planner | Finite budget, separate directed/exploration/checking allocations, explicit reservations, deterministic ordering, at most 128 routes | Fixed transparent policy; no calibrated EVSI or learned scheduler |
| Small-data treatment | Audit-breadth control funds a simplification trial; weak results can remain suspended and retained | A count alone supplies no passing audit result or universal equivalence |
| Recovery | Retains dormant routes and recommends reassessment when the objective changes or recovery is enabled | No persisted event subscriptions, checkpoint restoration or autonomous resumption |
| Formula lab | Frozen-input affine response, projection, partial update, reachable target and zero-leverage cases | Educational local algebra; no global decoder or research-campaign convergence claim |
| Derivation lab | Existing V3 ALL/ANY evaluator applied to a separate premise/alternative example | Sandbox inputs do not update registered scientific dependencies |
| Reproducible plan | URL policy/selection state and JSON export with inputs, policy, decisions, source URLs and limitations | Browser export only; no server database or execution ledger |
| Local paper intake | Standard-library directory/ordinary ZIP inventory, SHA-256, relative paths, duplicate groups and explicit partial results | No PDF text parsing, canonical metadata reconciliation or scientific review |
| Source audit | Five versioned LLBP paper audits plus companion-method review and transfer tests | Primary-source reading, not independent reproduction of experiments or proofs |

The workbench's transfer proposals keep `TRANSFER_HYPOTHESIS` status, and the inspector explicitly displays scientific transfer status `UNKNOWN`. Sliders cannot promote a hypothesis into a verified result. Source papers and their reported results are distinguished from the proposed DBE application.

## Preservation and integration

The existing Knowledge Universe remains the default surface. The Evidence Record Table and other existing navigator views remain available. The new route is selected through navigation or `?surface=discovery`.

V1–V8 core scientific implementations and existing evidence registries are unchanged. The R1 master specification, backward-compatibility review, research register, corpus design, benchmark protocol and adaptive-retention document are preserved. This pilot does not claim to satisfy every requirement in that foundation.

The primary-source design papers are marked development-only. They are not silently promoted into independent evaluation data. The existing V9 candidate corpus remains unchanged; the planned 150-paper evaluation collection is not complete or evaluated by this work.

No dependency was added to the navigator. The paper inventory uses the Python standard library. The existing GitHub workflow is extended to run on V9 development-branch pushes, validate the source-audit JSON, and include the new intake tests. Local results below do not by themselves establish that hosted CI has run.

## Verification performed

| Check | Observed result |
| --- | --- |
| V3 core logic reference checks | Passed |
| V4 R2 core logic reference checks | Passed |
| Frozen V1–V4 regression gate | Passed; 13 expected refinements, 2 unchanged cases, 0 unexpected regressions |
| V4 R2 requirement audit | Passed |
| V5/V6 integrity checks | Passed |
| V7 stress checks | Passed |
| Selected Python suite | **26 tests passed**, including **21 new intake tests** |
| Complete navigator suite | **40 tests passed**, including **17 new V9 tests** |
| TypeScript and Vite production build | Passed |
| Independent planner review | **35,724 policy configurations** checked across allowed integer budgets, exploration percentages, objectives and recovery settings |
| Visual browser review | **Not completed**; local Chromium was unavailable and the remote browser could not reach the local preview |

The independent sweep verified total and per-lane allocation limits, positive checking reservations for funded work, unchanged scientific status, and unmodified inputs. It was an additional review exercise, not a claim of exhaustive verification over all possible route inputs. Targeted automated tests also exercise malformed raw inputs, inherited-object keys, URL state, export boundaries, insufficient budgets and arithmetic overflow.

Intake tests cover exact-byte duplicate retention, version-hint separation, invalid PDF signatures, byte/file/entry limits, unsafe archive paths, symlinks, output non-overwrite, file changes, and ZIP metadata/count checks before `ZipFile` allocation. These are software checks; they are not evidence about paper correctness.

The local Python run used Python 3.12.16. The configured CI matrix also targets 3.10 and 3.11; those interpreters were not run locally. The local navigator run used Node 24.22.3; hosted CI is configured for Node 22. The build emitted a bundle-size advisory for its roughly 516 kB main chunk, not a build failure. A runtime-owned pytest plugin emitted a deprecation warning; the selected tests passed.

## Intake assumptions and access status

The user's Windows folder and oversized ZIP have not been accessed from this workspace. No complete paper archive, filename CSV or sharing link had been received when this report was prepared. The tiny PowerShell CSV index described in the [intake guide](V9_10_PAPER_INTAKE_AND_PILOT_GUIDE.md) is the immediate next input.

The Python inventory preserves all exact duplicate paths and produces a new manifest without extracting, deleting, uploading or modifying the sources. Filename-derived arXiv hints remain unverified. Byte identity is not paper-family identity, and a PDF header is not validated full text.

The tool assumes trusted, stable local sources. It is not an atomic filesystem snapshot or an isolation boundary against changing directory ancestors. The wall deadline is cooperative and cannot interrupt blocked operating-system reads. Payload byte budgets and archive metadata caps are separate from total physical I/O. ZIP64 directories, multipart archives and unsupported directory layouts are rejected; ordinary source-folder intake is available for large collections. OneDrive reparse points may require a copied ordinary folder or supported ZIP.

## Remaining execution gates

1. **Inventory the real collection.** Confirm source identities and versions; keep immutable originals, exact duplicate groups, related families and development exposure distinct.
2. **Bind real claims and mechanisms.** Connect a small reviewed set to typed requirements, target capabilities, transfer assumptions, alternative routes and falsifiable tests.
3. **Implement durable investigations.** Add persisted state, checkpointing, event-triggered reopening, resource accounting, cancellation and auditable failure reasons.
4. **Integrate scoped verifiers.** Record inputs, versions, scope and receipts. Distinguish source-reported evidence, independently executed checks and domain-specific correctness.
5. **Measure the policy.** Compare explicit baseline allocation strategies, track useful verified outcomes, wasted work, false eliminations, recovery and coverage. Freeze policies and family-level splits before held-out evaluation.
6. **Add learning when justified.** Admit learned ranking, quality-diversity search, trajectory distillation or domain executors only after their costs, correctness gates and evaluation contracts exist.

The next milestone is a small real evidence-to-investigation loop with a bounded executor and checked outcomes. It does not require filling the entire planned corpus before learning whether the architecture works.

## Source and design documents

- [Next phase and system architecture](V9_06_NEXT_PHASE_AND_SYSTEM_ARCHITECTURE.md)
- [LLBP primary-source audit](V9_08_LLBP_SOURCE_AUDIT.md)
- [Machine-readable source audit](data/V9_LLBP_SOURCE_AUDIT.json)
- [Discovery-method review and small-data safeguards](V9_09_DISCOVERY_METHODS_AND_SMALL_DATA.md)
- [Workbench and paper intake guide](V9_10_PAPER_INTAKE_AND_PILOT_GUIDE.md)

Research claims and their qualifications are linked to primary sources in those audits. The source reviews do not turn this software pilot into a replicated decoder benchmark, a checked Lean artifact, or a certified scientific discovery engine.
