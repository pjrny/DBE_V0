# SDBES V9 — Discovery methods and conservative small-data policy

**Audit date:** 2026-12-05, America/Chicago.  
**Status:** Research audit and proposed engineering policy. No paper experiments, proof builds, hardware runs, or formal replications were performed for this audit. Reading a published verification report is not an independently reproduced verification receipt.

This document complements [Adaptive Information Retention and Bounded Discovery](V9_ADAPTIVE_INFORMATION_RETENTION.md). It translates a selected group of papers into testable SDBES design proposals. The discovery engine should allocate work, preserve useful alternatives, and explain its decisions while remaining part of the wider evidence, modeling, and evaluation system.

The papers support several useful mechanisms, but do not establish one universally validated discovery methodology. Mathematical results, finite experimental results, implementation budgets, and proposed deployment architectures need different evidence labels. Their numerical gains do not transfer to SDBES without a new evaluation.

## 1. Evidence classes must remain separate

These classes supplement existing SDBES evidence fields; they are not a replacement grading scale.

| Class | What the record establishes | Required boundary |
| --- | --- | --- |
| Mathematical theorem reported | A source states a result with assumptions and a proof | Record exact statement, assumptions, version and locator; source reporting is not local verification |
| Machine-checked result reported | A source reports a proof artifact accepted by a specified checker | Separate reported status from locally reproduced checker receipt and inspect the formal statement's meaning |
| Locally checked certificate | A particular witness, equivalence or bound passes an independent check | Store checker version, inputs, scope and receipt; descendants are covered only when explicitly justified |
| Algorithmic resource cap | The procedure restricts iterations, states, width or depth | A work cap alone establishes neither successful completion nor physical wall-clock latency |
| Empirical comparison | Observed outcomes on a stated dataset and implementation | Preserve denominator, failures, selection procedure, hardware, baselines, uncertainty and adverse outcomes |
| Transfer hypothesis | A mechanism may help a new domain | State the proposed adaptation and the experiment that could reject it |
| Operational disposition | Work is active, deferred, interrupted or budget exhausted | No automatic change to scientific truth or evidential support |

## 2. Primary-source audit

The prose below is a compact source audit. Proposed SDBES behavior appears separately in Section 3. Version uncertainty is recorded rather than silently resolved.

### 2.1 Typed decoder search and simplification

**Source:** [Evolving Decoding Algorithms for Quantum Error Correction, arXiv:2611.25880v1](https://arxiv.org/html/2611.25880v1), 19 November 2026. Locators: Sections 2–3; Table 1; Appendix B, Table 3; Appendix D.

The paper expresses decoders in a typed DSL and searches with grammatical evolution and MAP-Elites. Its 17.1–41.0× damping speedups are within-engine comparisons with higher logical error rates; damping is exposed before evolutionary search. Evolution then finds additional measured trade-offs. Table 3 reduces C10 from **33 to 5** operation calls. Four-call examples are C03, reduced from 5, and C14, reduced from 8. Pruning preserves predictions on **32,768 validation shots**; it is finite validation, not proof of equivalence on all inputs or proof of a globally minimal kernel. The experiment separates search, validation and final adjudication. These results motivate typed transformations and measured simplification, with independent checks and cost accounting.

### 2.2 Disagreement routing and its negative hardware result

**Source:** [Adaptive decoding of quantum LDPC codes through decoder disagreement, arXiv:2609.37629](https://arxiv.org/abs/2609.37629). Locators: Sections III–IV, V.2–V.3, VI and Appendix A. **Version limitation:** full text was retrieved from the unversioned arXiv endpoint; a separately pinned v1 rendition was unavailable in this audit. Capture the exact revision and source hash before treating these details as version-frozen evidence.

The reported **0.951 AUROC** belongs to a radial-code simulation at physical error rate 0.008; it is a ranking statistic, not an individual correctness probability. At **20% escalation**, that case recovers 93.9% of the available improvement. A universal “90% easy” split is unsupported. The Quantinuum H2 study performs offline decoding of **300 shots**: OSD-0 has 83 logical failures; a full stronger search rescues three failures and introduces three failures, leaving **83/300 unchanged**. The paper distinguishes detecting risk from having a stronger method that can repair it. Routing benefit depends on both. These results are empirical, not a certificate that low-disagreement cases are correct.

### 2.3 Search trajectories and the model factory

**Source:** [Distilling Knowledge from Search: Decoder Model Factory for Quantum LDPC Codes, arXiv:2610.41398v1](https://arxiv.org/html/2610.41398v1), 30 October 2026. Locators: Sections 3–5; Appendix D.3; Appendices E.1–E.2 and E.6.

The v1 factory trains generations **G0→G3** from accumulated successful search trajectories. A retained trajectory must finish syndrome-consistent and logically correct. In the demonstrated collection, simulation provides the sampled error needed to test the logical outcome. Dedicated experiments with known logical-state preparation are a proposed hardware route. Ordinary protected-state decoding receives no logical outcome; it ranks syndrome-consistent candidates by their score. Thus simulation's outcome checker cannot be assumed available in ordinary deployment. The paper reports diminishing gains and says later generations need not improve. Timing comparisons use GPU GraphMP and single-core CPU baselines, so they do not isolate an equal-hardware algorithmic speedup. This supports trace reuse and independently evaluated generations, not unrestricted self-certification.

### 2.4 Witness-first code screening

**Source:** [Bicycle Race, arXiv:2610.13880v2](https://arxiv.org/html/2610.13880v2), revision 12 October 2026. Locators: Section 2.4; Appendix C.4, Table 6; discussion following Table 7.

A short logical operator below a target distance can reject a candidate because it is a concrete counterexample to the distance requirement. Upper bounds are used for rejection, not acceptance. The search allocates up to **0.1–0.2 seconds** to the short-witness attempt; a witness, when present, is usually found in about **1 ms**. This is not a guaranteed sub-millisecond bound. Table 6's 3+3 example reduces **44,333** canonical candidates to **98** survivors through combined bound/witness screening: over 99% in that pipeline, not a universal witness-only rejection rate. The paper states that the pruning bounds do not improve worst-case complexity. It also retains uniform sampling alongside targeted sampling. Failure to find a witness does not certify the candidate.

### 2.5 Lean verification and dependency scheduling

**Source:** [A proof of the Aaronson–Ambainis conjecture, arXiv:2611.09773v1](https://arxiv.org/html/2611.09773v1). Locators: Section 1.2, Theorem 1.1 and Corollary 1.2; Appendix A, discovery timeline. Supporting artifact: [authors' formalization repository](https://github.com/physical-superintelligence/aaronson-ambainis), README verification and trust-boundary sections, `AXIOM_AUDIT.md`, `VERIFICATION.md` and `PAPER_TO_LEAN.md`.

The paper reports Lean-checked results and a discovery timeline in which proposal order differs from proof order. This supports considering intermediate results as reusable dependencies. The repository reports independent checker runs and an axiom audit, while separating kernel acceptance from whether the formalized statement faithfully expresses the intended mathematics. This audit did not rebuild those artifacts. The defensible transfer is dependency-aware scheduling with scoped checker receipts. Neither a narrative of agent collaboration nor a passed proof of one lemma establishes correctness of an entire research system.

### 2.6 Decision-relevant uncertainty and the scope of formal guarantees

**Source:** [Interpretable attribution of decision-relevant uncertainty in AI](https://www.nature.com/articles/s42256-026-01340-7), DOI **10.1038/s42256-026-01340-7**, published 2 December 2026. Locators: “Formal guarantees”; “Discussion”; Supplementary Information Sections 1–2 and Supplementary Table 1. The publisher's indexed primary text was accessible; proof artifacts were not executed.

The paper separates uncertainty in a model from uncertainty that affects a decision. It reports seven Lean-checked results, including both unconditional and explicitly conditional statements. Its sparse-recovery argument combines checked inequalities with classical reasoning and does **not** claim an end-to-end certified bound. The surrogate also has an applicability diagnostic and held-out approximation error; attribution is limited to what the surrogate captures. The authors identify closed-loop active learning as further validation work. For SDBES this motivates testing which unresolved assumptions could change an action, while recording model error and dependence. It does not validate a universal probability-of-discovery score or certify an autonomous investigation controller.

## 3. Proposed SDBES transfers

Everything in this section is an engineering proposal. It is not a claim that the papers proved SDBES will achieve the same results.

### 3.1 Expand, simplify, suspend and recover

| Action | Evidence and context that should trigger consideration | Required receipt |
| --- | --- | --- |
| Expand | A decision may change; a valuable dependency is blocked; relevant methods disagree; or an uncovered family needs exploration | Named uncertainty, proposed discriminating experiment, available capability, cost cap and stopping condition |
| Simplify | A checked equivalence applies, or a measured ablation supports a scoped operational replacement | Equivalence certificate or explicitly empirical evidence, affected consumers, retained original and rollback path |
| Suspend | No viable next test is available, expected operational benefit is low, a required premise is missing, or a budget is exhausted | Recoverable state, reason, unresolved obligations and a concrete reopen condition |
| Recover | New evidence, tools, assumptions, objectives or verified intermediate results change a suspended investigation's prospects | Trigger, changed dependencies, restored context and newly allocated finite budget |

Disagreement is an invitation to identify a useful test. It does not require unlimited expansion. A stalled branch may be valuable because one result would unblock several siblings. The scheduler should represent those dependencies and separately estimate the cost of resolving the blocker. A broad uncertainty score alone does not identify the most useful next action.

Keep resource status, scientific status and retention status independent. A suspended investigation can remain scientifically plausible; an exact falsifier can remain protected evidence; a failed experiment can remain useful training data for choosing future experiments.

### 3.2 Small-data elimination rules

1. **Use exact evidence where available.** One independently checked counterexample can refute a universal claim within its stated scope. One checked equivalence can justify sharing work. A certified bound can exclude a branch only if it covers every excluded descendant under the same objectives and assumptions. Sample count does not weaken a valid exact witness, and cannot repair an invalid one.
2. **Treat sample-based weakness as a reason to defer.** A few unproductive searches, low similarity, low citation frequency or weak surrogate rank should ordinarily change scheduling priority. They do not establish impossibility. Preserve candidates, negative results and their context.
3. **Preserve represented diversity.** Define coverage by relevant mechanism, assumptions, source lineage, regime and method family. Reserve explicit review capacity for underrepresented or surprising paths. A percentage chosen for this reserve is a budget policy, not an estimated success probability.
4. **Keep ties and unresolved trade-offs visible.** A cheaper candidate with worse accuracy is a trade-off. Do not declare dominance by selecting the objective that makes one candidate win. Empirical noninferiority requires a prespecified margin and a suitable evaluation.
5. **Do not count copies as independent confirmation.** Paper revisions, shared datasets, common simulation generators, overlapping authorship and derived claims require lineage records. Cluster membership is useful context, but arbitrarily replacing paper count with an “effective n” does not make a binomial confidence formula valid.
6. **Budget rechecks.** Every heuristic disposition should be auditable and reversible. Audit a protected sample of deferred paths, include rare families, and record recovery failures explicitly. Unavailable evidence is unknown, not negative evidence.

The smallest dataset may support useful organization and exact local deductions while being inadequate for reliable ranking calibration. The interface must allow “unknown” instead of manufacturing a probability.

### 3.3 A valid zero-failure bound, and when it is invalid

This is a direct mathematical derivation for a specific evaluation model, not a result transferred from the decoder papers.

Let a **frozen** pruning policy be audited on a prespecified sample of `n` independent trials drawn from the same target distribution. Let each trial have a reliably observed binary outcome: `1` means the policy suppressed a result that the audit's declared reference procedure would have recovered; `0` means it did not. Assume a common failure probability `p`. If the audit observes zero failures, then:

\[
\Pr(X=0\mid p)=(1-p)^n.
\]

Inverting this probability gives the exact one-sided `1−α` binomial upper confidence bound:

\[
p_U = 1-\alpha^{1/n},\qquad n>0.
\]

At `α=0.05`, zero observed failures gives:

| Independent prespecified audit trials | One-sided 95% upper bound |
| ---: | ---: |
| 10 | 25.9% |
| 30 | 9.5% |
| 100 | 3.0% |
| 300 | 1.0% |

This is a frequentist coverage statement for the defined sampling procedure. It is not a posterior probability that a claim is true. It bounds misses relative to the declared reference procedure, which may itself be incomplete; it does not bound undiscovered scientific truth. With `n=0`, report no empirical bound.

**Do not apply this calculation** to the number of papers in a corpus, multiple states from the same trajectory, adaptively selected examples, repeated measurements with shared hidden causes, or data already used to change the policy. For heterogeneous families, define and audit the target mixture or report separate family results; an aggregate bound does not protect every rare family. Repeatedly checking the interval and stopping when it becomes favorable requires an appropriate sequential design. Simultaneous claims about many policies or families require a multiplicity plan. These assumptions must be visible beside any displayed bound.

### 3.4 Development exposure and protected evaluation

All papers discussed in this audit have been exposed to development. They may inform mechanisms, examples and tests. They cannot subsequently serve as unseen evidence for a claim that the new controller generalizes to unexamined research.

Recommended separation:

- **Development material:** paper claims, derived examples, synthetic cases, source-audit corrections and cases inspected while designing the controller.
- **Calibration material:** used to choose thresholds or fit ranking scores; explicitly recorded as such.
- **Locked evaluation material:** selected independently, withheld from transformations, prompts, threshold selection and model training until a frozen candidate is evaluated under the declared protocol.

Record source and family lineage across partitions, not just file names. A revision, translation or paraphrase of an exposed paper is still related exposure. Store split manifests and hashes; do not put hidden answers into ordinary logs, model-factory traces or exploratory dashboards. A test result used to tune the next policy becomes development feedback for that next policy. Repeatedly optimizing on a nominally hidden set makes it a development set even when the files keep their original names.

This audit did not inspect evaluation-corpus records. No holdout performance claim is made here. Any future independent evaluation must count the baseline, pruning overhead, verification, recovery and storage costs, and report missed results as well as saved computation.

### 3.5 Trace reuse without self-certification

Maintain a fast investigation loop with finite budgets and a slower improvement loop that curates traces, proposes changes and evaluates frozen successors. A trace should retain source versions, assumptions, intermediate decisions, costs, verification outcomes and adverse outcomes. Link every training label to the procedure that supplied it. A model agreeing with its own prior output is not an independent label.

Where an exact checker is available, use it within scope. Where truth is unavailable, retain uncertainty and reviewer provenance instead of relabeling an unresolved trace as verified. A successor may be better at one family and worse at another. Promote it only through the declared evaluation procedure, keep a rollback path, and preserve earlier useful trajectories. These safeguards are proposed SDBES behavior; no autonomous model-training implementation or improvement result is asserted by this document.

## 4. Explainable controls and UI requirements

The first interface should make the controller reviewable before learning more complex policies.

| Control or view | Meaning | Avoid |
| --- | --- | --- |
| Search-budget slider | Additional states, calls or time available to this investigation | Implying that more budget certifies the answer |
| Exploration reserve | Capacity protected for rare, novel or deferred families | Labeling the reserve as a confidence level |
| Evidence detail | Claim, source/version, assumption, checker and empirical-result panels | A single score that hides incompatible evidence types |
| Decision explanation | Why this action was chosen, what could change it, what remains unresolved | A fabricated numerical probability from paper count |
| Counterfactual preview | How a proposed policy or assumption changes the queue and affected dependencies | Applying changed thresholds silently to scientific status |
| Recovery view | Dormant branches, triggering new information and resumable checkpoints | Treating a missing record as a falsified path |
| Audit panel | Raw sample sizes, failures, family coverage, dependence and applicable bounds | A confidence badge without its sampling assumptions |

A formula view can show terms and their units, then highlight which terms change as a control moves. A dependency view can show the blocked result and the shared intermediate concept that would release multiple investigations. These views explain the proposed controller's behavior; they do not transform an unvalidated score into a theorem.

## 5. Acceptance evidence for an initial implementation

These are proposed checks, not completed results:

- Exact prune decisions reject missing, stale or out-of-scope certificates and preserve the relevant witness.
- Finite synthetic problems with known answers distinguish correct exclusions from suppressed recoverable results.
- A rare-path case survives heuristic scheduling long enough for its protected review.
- A suspended investigation is restored when its missing dependency becomes available, with provenance intact.
- Changing a budget does not alter evidence grade; exhausting a budget returns an incomplete disposition.
- Source revisions and shared families remain linked across development and evaluation boundaries.
- The UI distinguishes empirical equivalence, exact equivalence and unknown equivalence.
- Total cost includes failed investigations, checking, audit and recovery. Claimed savings use the same task and outcome criteria as the baseline.

The initial policy should remain explicit and reversible. Learned ranking, broader operator search and trajectory distillation can be added after the evidence ledger, recovery behavior and evaluation separation work reliably.
