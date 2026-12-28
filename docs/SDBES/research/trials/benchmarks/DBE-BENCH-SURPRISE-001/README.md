# DBE-BENCH-SURPRISE-001 — Retain and validate initially implausible hypotheses

Owner approved 2026-12-26; source candidate DBE-1226-B04, checkpoint DBE-SDBES-2026-12-26-1720. Source: Nicholas Chen, _Approval Is Not Discovery: When Can a Model of the Scientist Steer a Discovery Agent?_, arXiv:2612.39205v1 (2026-12-23), https://arxiv.org/abs/2612.39205. Preprint; its mathematical review results require explicit assumptions, the retrospective CRISPR simulation is not a DBE replication, and its LLM experiment indicates violations of repeated-review assumptions. Source abstract checked, full paper audit not completed.

## Claims and objective

Agent consensus is not scientific validity. Selection for conventional plausibility may suppress useful exploration. Aggregate success can conceal a shift in what is discovered. Measure retention and independent validation of initially low-plausibility hypotheses, without weakening evidence gates. Initial plausibility is a time-stamped operational rating, not proof of implausibility or novelty.

## Stages
P1 approved: develop fixture and frozen protocol. P2 synthetic pilot: 60 seeded populations, 800 hypotheses across eight synthetic domains per seed; compare approval-ranked selection, uniform selection, 25% protected low-plausibility exploration. All use 120 simulated validation opportunities per population. Selectors see no hidden outcomes; a separate evaluator checks simulated truth. The synthetic approval proxy is not actual agent consensus. Results are deterministic same-code replay and deliberately illustrate a known selection-bias failure, not empirical effectiveness. Costs are matched assay opportunity counts only, not reviews, compute, latency or human effort. Quota is a design choice, not a production recommendation.

P3 real validation (pending): freeze initial scores, domain, timestamp, model/reviewer IDs and evidence without showing delayed labels; hold out a time-split hypothesis cohort and independent outcomes. Compare current production selector, approval-only, random, diversity/uncertainty-aware, protected-stratum policies with matched total cost. Use independent replication, experiment, formal proof or verified outcome labels; unresolved is a separate state, not false. Stratified randomized follow-up of rejected candidates is needed to estimate missed positives; report sampling weights and uncertainty rather than treat unknown outcomes as negatives. Audit correlations among reviewers, calibration, disagreement and approval-vs-outcome separately. Log scope, source, IDs, rejection reasons, revisions and recoverability. Pre-register thresholds, budget, metrics, and adverse criteria before real evaluation; test sensitivity to plausibility thresholds and quota levels. Do not promote claims merely for being surprising.

## Metrics
- Primary: low-initial-plausibility validated-hit recall among eventual verified positives in the eligible cohort (if ascertainable), and validated low-plausibility hits per validation budget. Report retention and validation separately.
- Total independently verified hit rate, share of verified hits from low-plausibility stratum, domain coverage and entropy; no single composite hides a tradeoff.
- Real evaluation additionally requires cost, uncertainty intervals, review dependence, unknown outcomes, false admissions, opportunity cost, and reproducible seeds.
- Success criterion: outperform native policy on surprising-hit recall/yield at matched budget without relaxing validation criteria; report changes in all-hit yield, diversity and cost. No numeric acceptance threshold set before actual baseline characterization.

## Reproduce
`python3 benchmark.py > replay.json; cmp results.json replay.json; sha256sum -c SHA256SUMS`

## Pilot
Approval-only: 28.36% aggregate hit rate, 0% low-plausibility yield and recall; protected: 24.57%, 3.19% yield, 6.07% recall; uniform: 19.78%, 8.24% yield, 15.68% recall. Domain entropy did not improve with protection in this setup. This negative finding is retained: diversity must be defined and measured independently of surprise. No real data or production policy modified.
