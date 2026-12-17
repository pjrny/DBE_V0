# UCF-DRP v3.2 — proposed corrections and applicability contract

These are research-review corrections, not an installed runtime policy. Original source IDs map through dbe_sources.json.

## 3. Protocol corrections and retained strengths

The following findings distinguish a demonstrable formula issue, an omitted condition, and a local policy choice. A policy threshold can be useful without being a universal theorem. None of these findings should be turned into an automatic paper penalty when the relevant module is inapplicable.

| ID | Prompt element | Finding and correction | Retained strength / evidence |
|---|---|---|---|
| P01 | “Exact 95% Wilson CIs” | Wilson is a score interval. Use “95% Wilson score interval”; use Clopper–Pearson when exact binomial coverage is intended. State one-sided versus two-sided coverage. | The demand for uncertainty is valuable. FM047–FM049; numerical diagnostic |
| P02 | Wilson intervals for the six-axis matrix | A mean of ordinal scores 0,1,2 is not a binomial proportion. Specify an indicator, an ordinal model, or a suitable resampling estimand. Purposive literature selection does not support a prevalence claim about all science. | Keep descriptive corpus summaries and coding uncertainty separate. FM047, FM057–FM058 |
| P03 | Mandatory inter-coder κ or AC2 | With one audit pass, reliability is `UNKNOWN (not assessed)`. Specify actual independent coders, weights, missingness handling and estimator before reporting a coefficient. | Independent coding is an excellent quality check when performed. FM057–FM058 |
| P04 | Strict zero scoring of omitted/rejected submissions | Zero is perfect for Brier loss. Use a predeclared, direction-aware failure outcome and separately report coverage, missingness, censoring and valid abstention. A worst-case sensitivity analysis is not universally the primary estimand. | Preventing selective omission is essential. FM052–FM053; diagnostic |
| P05 | Four-choice null “0.1875” | For the displayed multiclass sum Brier, the uniform baseline is 0.75. It is 0.1875 only when averaging across the four classes. | Preserve a normalization field on every metric card. Diagnostic; FM050 |
| P06 | Clipped log properness-collapse boundary | The displayed root applies to flooring the outcome score, not to clipping a scalar probability into [ε,1−ε] before both outcome scores. Inspect the actual code path before attributing a flaw. | Full reward-transform inspection is a high-value audit. FM052–FM053; Section 4 |
| P07 | Universal ban on GRPO standard-deviation division | Group-dependent rescaling can alter reward geometry, but the exact failure claim needs the sampling, normalization and policy-gradient assumptions. Treat the ban as a forecasting design rule unless a theorem covers the implementation. | Unstandardized advantages are a meaningful comparator. FM053 |
| P08 | “Kish” N/[1+(N−1)ρ̄] | This is a correlation/design-effect expression for an equally weighted mean under the relevant covariance normalization. Conventional Kish weight ESS is (Σw)²/Σw². Neither universally measures scientific independence. | Correlated fleets need an effective-information analysis. Diagnostic |
| P09 | Spectral N/λmax(Σ) | State whether Σ is a correlation matrix or a scaled covariance. Otherwise the formula changes with units. Interpret it as a bound or model-specific measure, not generic effective sample size. | Spectral dependence diagnostics can reveal dominant shared modes. Linear-algebra derivation |
| P10 | “Ledoit–Wolf” 0.85Cemp+0.15I | A fixed 15% identity mixture is a heuristic unless it matches an estimated shrinkage construction with an appropriate target scale. GLS weights may be negative. | Covariance regularization is useful. FM056 |
| P11 | Poison-pill probability 1−(1−p)^N | This expression assumes independent, equal-probability error events. Shared substrate defects can make errors strongly dependent. Use explicit dependence assumptions or bounds. | Intake taint is worth tracking separately from voting agreement. Probability derivation |
| P12 | Šidák fleet threshold | The familiar threshold requires independence or a justified applicable dependence result. Use Holm/Bonferroni as a dependence-robust p-value baseline where appropriate. | Multiplicity must remain explicit. FM043–FM046 |
| P13 | Stopped e-BH after arbitrary fleet adaptation | Validity at fixed time under arbitrary dependence does not establish validity at a global stopping time for merely local e-processes. Use global validity or a proved adjuster. | e-BH is a strong candidate once inputs are valid. FM034–FM036 |
| P14 | Hedged betting update | Declare d in a bounded interval, the global conditional null, predictable λ and observation order. The displayed nonnegative one-sided bet is not automatically a two-sided hedged test. | Predictable wealth updates provide inspectable evidence. FM038–FM039 |
| P15 | Boosted SPRT b_t | Choose b_t to satisfy the null conditional expected truncated-factor inequality. An arbitrary boost can immediately violate the e-value bound. | Correct boosting can reduce overshoot waste. FM037; diagnostic |
| P16 | Fixed ≥50 failure floor | N=50/(r·p) targets an expected count under assumptions. It does not guarantee 50 retained observed failures. Use an assurance calculation, an appropriate stopping-valid design, or report the realized count. | Planning around rare-event information is valuable. Diagnostic |
| P17 | Universal ≥20 seeds / BSS suppression rule | These are local design policies. Precision, variance structure and scientific effect size determine an appropriate design; no universal twenty-seed theorem was found in the inspected RL reference. | Protect against unstable small-run comparisons. FM055 |
| P18 | Paired exact McNemar for all promotions | McNemar concerns paired binary outcomes. Continuous Brier differences, total cost, censored latency and sequential tests need their own estimands and sampling models. | Preserve pairing whenever arms share tasks or seeds. FM053, FM055 |
| P19 | Beta-posterior quantile pruning called certified | Posterior credible-interval separation depends on a prior and likelihood; it is not the same guarantee as a deterministic bound over all descendants or an anytime frequentist error bound. | Useful heuristic allocation can coexist with a stricter proof-pruning layer. FM024, FM038 |
| P20 | Universal residual ≤10⁻¹³ | A meaningful numerical tolerance depends on units, scale, conditioning, arithmetic precision and the conserved quantity. FP32/TF32 cannot be treated as generic 10⁻¹³ arithmetic. | Conservation checks should be stated in normalized or certified terms. Numerical analysis reasoning |
| P21 | Bit-exact dual-engine agreement | Appropriate for deterministic exact artifacts when justified; often inappropriate for floating-point solvers. Agreement can reproduce a common bad input. Pair it with independent input validation and a checkable witness. | Independent implementations remain a valuable countercheck. FM023–FM026 |
| P22 | `local_def_count == 0` | Lean definitions and local auxiliary constructions are legitimate. The defensible requirement is no unauthorized shadowing, hidden weakening, untrusted axiom, or mismatch of the elaborated expected statement. | Semantic scope auditing should remain stringent. FM026–FM027, FM033 |
| P23 | Compilation treated as proof of prose | Kernel acceptance verifies the formal proposition. Separately inspect whether it matches the intended informal problem and allowed assumptions. | Keep proof correctness and statement fidelity as separate axes. FM026, FM032 |
| P24 | One top tier for formal proof and empirical byte equality | Evidence type and assurance level should be separate fields. Matching outputs are evidence of computational reproducibility, not a theorem about a physical or causal claim. | The four-tier premise graph is useful after disambiguation. FM023–FM033 |
| P25 | Every missing gate implies “falsified” | A failed test of superiority, missing human sign-off, unavailable data or budget timeout can mean unresolved. Separate falsified, unsupported, operationally dropped, deferred and out of scope. | Permanent journals and abstention credit are strengths. Inference logic |
| P26 | “Concave” bridge free energy | The displayed −D exp(−aD²) component changes curvature. Global concavity needs domain restrictions and conditions on the other terms; it is not supplied by the expression. | The utility objective can still be proposed as a heuristic. Diagnostic |
| P27 | OOD penalty J=L+2max(0,L−L0)≤L0 | This inequality is exactly equivalent to L≤L0. The penalty alone establishes no OOD performance bound. | Nonregression is an appropriate acceptance goal when measured or bounded. Diagnostic |
| P28 | Average-load law called backlog-free stability | Mean service demand below capacity is not a deterministic deadline or no-backlog guarantee. Add burst bounds, queue discipline, tail service times and a slack policy. | Distinguishing online and offline stages is sound. Queue counterexample |
| P29 | Automatic 4/5 direction promotion | A count of favorable directions does not itself establish FDR control. Define the hypothesis family, dependence, composite null and evidence rule first. | Multiple transfer directions are useful evidence of breadth. FM034–FM046 |
| P30 | Every repository must satisfy every gate | Activate the gate against the claim and study type. Wet-lab execution, human-value pluralism or network containment can be N/A for a pure mathematical theorem. | The protocol’s applicability masking should govern its later “mandatory” wording. Internal consistency audit |

## 4. The clipping distinction: a concrete code-level correction

Let the true binary probability be q and let ε=0.001. Two superficially similar implementations are different scoring rules.

**Score flooring:** evaluate `log(max(p_y, ε))` for the probability of the realized outcome. If a forecaster reports p=0, its expected score is q log ε. A truthful interior report has expected score q log q+(1−q)log(1−q). Their difference vanishes at the nonzero solution of

\[
q\log(q/\epsilon)+(1-q)\log(1-q)=0.
\]

The Wolfram and Python diagnostics agree on q=**0.0027145914803514063**. The approximation eε=0.002718281828459045 has relative error about 0.136%. At q=0.002, truthful reporting scores **0.0006117043 worse** than the endpoint under this score floor. This is a real properness problem for that implementation.

**Probability clipping:** first set p′=clip(p,ε,1−ε), then score y log p′+(1−y)log(1−p′). Reporting zero now maps to p′=ε and has expected score q log ε+(1−q)log(1−ε). At q=0.002, the truthful interior report scores **0.0003867950 better**. The eε boundary above does not describe this implementation. Probability clipping collapses reports outside the supported interval and therefore changes the strictness/domain claim, but it is a different issue.

The inspected forecasting paper uses the second construction: it clips scalar predictions into [0.001,0.999] before applying the relevant losses. It also uses question-level paired bootstrap resampling for repeated rollouts, which deserves strength credit. Its remaining open questions include limited training-seed replication for most reward settings and unverified total-cost and data-generation boundaries. The appropriate conclusion is **audit reward geometry at the actual implementation boundary**. It would be incorrect to apply the score-floor counterexample directly to that paper. [FM053](https://arxiv.org/abs/2608.28482)

## 5. Executed diagnostics and their limits

`protocol_diagnostics.py` ran successfully using Python, mpmath, SciPy and SymPy. Independently computed Wolfram outputs were captured for the main arithmetic and symbolic checks. The JSON result includes package versions and the script SHA-256. These are reproducible mathematical diagnostics. They are not certified interval proofs, replications of author experiments, or evidence of a deployed DBE improvement.

| Check | Result | Implication |
|---|---|---|
| Score-floor positive root | 0.0027145914803514063 | Confirms the root only for the stated score-floor implementation |
| Four-choice uniform Brier | Sum=0.75; class mean=0.1875 | A normalization mismatch changes the alleged null floor fourfold |
| Zero events in 1,000 trials | One-sided 95% CP upper=0.00299125; two-sided 95% CP upper=0.00368208; two-sided Wilson upper=0.00382676 | Exactness and sidedness must be named separately |
| 100 equally weighted observations, equal variance, pair correlation 0.1 | Mean-variance ESS=9.17431; equal-weight Kish ESS=100 | Correlation and unequal weights are distinct effects |
| p=0.001 and N=50,000 | Probability of ≥50 failures=0.5188365 | Expected 50 is barely a 52% assurance of observing 50 |
| Same p, fixed independent trials, 95% assurance of ≥50 | Minimum N=62,165 | An assurance target requires additional sample size even under known p |
| Local process stopped with future information revealed by another stream | Expected stopped wealth=1.25 | Local e-validity does not survive this richer stopping rule |
| Arbitrary boost b=2 with null likelihood ratio 1 | Updated expected factor=2 | Truncation alone does not preserve null expectation |
| Bridge kernel −D exp(−aD²) | Second derivative=2aD exp(−aD²)(3−2aD²) | Positive for some distances and negative for others; not globally concave |
| Nonregression penalty | Reduces to L−L0≤0 | The penalty is a reformulation of the requirement, not a proof |
| Average-load queue condition | Passes with rare 10-period jobs and one-period arrivals | Average capacity does not establish one-period deadlines |

The rare-event assurance calculation assumes a fixed known error probability and independent Bernoulli trials. Estimating p, clustering tasks, retaining only some outcomes, or stopping adaptively changes the design. The e-process example is an exact four-case enumeration of a lookahead construction; it is not a simulation showing all multi-agent systems fail.

## 9. Proposed protocol amendments ready for integration

1. **Add a metric contract.** Required fields: direction, range, normalization, aggregation unit, missing/invalid/abstention policy, censoring treatment, timestamp cutoff and release version. Reject cross-paper pooling when contracts differ without a conversion.
2. **Add an evidence-information contract.** Required fields: null, filtration, boundedness/tail condition, predictable update, stopping rule, multiplicity family and adaptation rights. Apply this before any e-BH, betting or boosted-SPRT formula.
3. **Split assurance from evidence type.** A theorem’s formal validity, semantic fidelity, artifact reproducibility and external validity are separate dimensions. A human semantic gate cannot be self-certified by this automated audit.
4. **Replace universal numeric gates with typed policies.** Keep local default thresholds where useful, but label their purpose and let a justified design override them. Statistical tests must match binary, continuous, censored or sequential outcomes.
5. **Separate outcome states.** Use `VERIFIED`, `CONDITIONAL`, `REFUTED_BY_COUNTEREXAMPLE`, `EMPIRICALLY_UNSUPPORTED`, `UNRESOLVED`, `DROPPED_FOR_BUDGET`, `WITHDRAWN_AND_CORRECTED`, and `N/A`, with a mapping to the user’s four assurance tiers.
6. **Preserve corrections as positive provenance.** Retain the old claim, the reason for withdrawal, the replacement statement and affected descendants. Do not repeatedly penalize the same historical error after correction.

The immediate priority is to implement the metric and evidence contracts before expanding autonomous promotion. They resolve high-impact ambiguities at modest conceptual cost and make the later DNO, representation and transfer experiments reviewable. The broader mathematical sources provide credible components for that implementation; they do not establish that the assembled DBE system already outperforms a static baseline.

