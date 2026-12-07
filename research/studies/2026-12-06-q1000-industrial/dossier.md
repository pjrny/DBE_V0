# Q = 1000 Industrial Deep-Research Dossier (DBE Phase 8)

Completed Sunday 6 Dec 2026, around noon CT (America/Chicago). Target: maximise Q and find what limits it. The moonshot is Q_sci ≥ 1000, with Q_eng reported separately.

Scope: 289 files from the user's folder, the repo `pjrny/DBE_V0` on branch `feature/research-grade-physics` (pulled to commit 40b54df), paper v2 (`paper/main.tex`), and the phase 4–7 folders.

Nothing was committed, pushed or edited in the repo or the paper. All scripts and outputs are in `/workspace/dbe/phase8_industrial/`.

Every number below traces to one of three things: a file and page, a script in this folder, or a prior-phase file (named).

## Bottom line

**Verdict: CONDITIONAL. Q_sci = 1000 is not ruled out, and it is not supported.**

1. **No physics law forbids it.** Q_sci = 1000 is ignition minus 0.5%.
2. **Our own 0-D model allows it, but only in ITER-class machines.** The machine needs R ≈ 5.4–6.7 m with the EU-DEMO divertor rule. It also needs the NOMINAL ITER-like ledger, H98 = 1 and A = 2.5–3.
3. **Three margins all bind within about 1% at the optimum:** confinement, divertor exhaust and the L-H floor.
4. **What we lack is evidence, not formulas:**
   - **Confinement gap:** the best tokamak triple product is 10.5–12× too low (JT-60U), and the best DT result is 27–30× too low (JET 2021). Both are in the peak convention.
   - **Burn control:** no machine has held a burn at P_aux/P_α ≤ 1/200. Our own simulation verdict is FAIL (pure RL) or PARTIAL (hybrid).
   - **Divertor:** the divertor capability needed for a compact machine (about 2× EU-DEMO) is undemonstrated.
5. **Q_eng = 1000 is not reachable under any evidence we hold.** Even at Q_sci → ∞, DEMO-like plant loads give Q_eng ≈ 2.4–5.2. Q_eng = 1000 would need plant base loads of about 0.9 MW, which is 190–410× below EU-DEMO.

**What would have to be true for a compact (ARC-size, R ≤ 3.3 m) Q = 1000:** any one of these combinations (dark-region scan, `dark_region.json`):

- divertor ≥ 2× EU-DEMO **and** H98 ≥ 1.2;
- divertor ≥ 3× **and** H98 ≥ 1.1;
- a no-threshold L-mode that confines like H-mode (H98 ≥ 1.2), which Federici 2024 (p5) calls "quite speculative".

**Monte-Carlo odds** (labelled priors, 23 T coil, A = 3, n = 320; `voi_mc.py`):

| question | P(Q = 1000 feasible) |
|---|---|
| R ≤ 6.2 m | 0.53 ± 0.03 |
| R ≤ 3.3 m | 0.06 ± 0.01 |
| R ≤ 3.3 m with an 11.8 T Nb3Sn coil | 0 |

## Master Artifact & Epistemic Standing Index

| artifact | what it is | standing |
|---|---|---|
| 289 user files | 286 PDFs + tracker CSV + OSTI JSON/XML (CQL3D record) | All 286 extracted, 4.64 M words. 4 PDFs under 300 words are Nature correction or retraction notices, not extraction failures. 5 byte-identical duplicate pairs, plus at least 6 preprint/journal or v1/v2 pairs; about 274 distinct works. |
| Q-path subset | 56 files (49 unique works), manually coded | 28 read in depth (claims extracted with page refs), 28 triaged |
| other deep reads | method sources: 2609.37629, 2609.29018, 2609.23957, 2609.03716; Bus B in a prior session: GraphMP 2610.41398, 2611.00404 | method transplants, so the G4 platform caveat applies |
| Wurzel & Hsu 2505.03834v6 | Lawson record census | bare arXiv update of a journal paper; data tables pp. 6–9 |
| Federici 2024 NF 64 036025 | B-versus-size systems study | journal; 9.2 MW T/m at P_sep = 1.1 P_LH, ~70 MW m⁻² on reattachment (p6) |
| Kembleton 2022, Ciattaglia 2019 (`/sources`) | EU-DEMO plant ledger | journal; M = 1.27, η_th = 37.5%, η_H = 40% (Kembleton p5); recirculating 300–500 MW (Ciattaglia p7) |
| phase6 `qledger_stress.py` | 0-D ledger | **CONDITIONAL.** Reproduces TORAX L_Z regression values and the paper to 0.2%. |
| phase7 `optimal_size.py` | exhaust-constrained minimum machine | **CONDITIONAL.** EU-DEMO 2018 check: I_p 17.67 vs 17.75 MA. **This audit found a pruning bias of 0.2 m (below).** |
| `sim/m2` | 0-D burn-control simulation (M2 v1) | T2 simulation. Verdict FAIL (PPO) / PARTIAL (hybrid), re-verified here. |
| M2 v2 (phase6 `m2_constraints.md` §7) | CBF pre-registration | designed, not run |
| `repo/dbe/*.py` | plasma/controller/risk package | **placeholder physics** (`risk.py` returns "Phase 1 placeholder"; `controller.py` instantiates FractonMemory although E-FR is CUT) |
| Lean / formal proofs | none in the repo or the Q path | The only formal artifact (openai/math #362, Vlasov–Maxwell Lean) binds S-L3 as background only. **The SEMANTICALLY-UNVERIFIED tier is empty for Q = 1000.** |
| Observatory (`reviews.json`) | 493 cards | 168 (34%) bind E-QEC; G4 fails on 342 (69%); 29 INCLUDE; no claim ID exists for exhaust, He exhaust or Q-level burn control |

## Phase 0: Retrieval and discovery graph

**Plain language:** we sorted the 289 files, found the handful that actually bear on Q, and mapped which assumptions everything else depends on.

**Corpus shares.**
- **Keyword clusters:** QEC 96, topology 37, "burn control/ML" 32, "exhaust" 31, "magnets" 28, ICF 20, confinement 13, other 26.
- **These keyword clusters are unreliable.** Against manual coding of Q-path relevance, the keyword classifier agrees 75% of the time, with κ = 0.47. It produced 73 false positives (solar cells, batteries, dark matter and so on) and 0 misses.
- **Manual count:** 56 of 286 files (20%) are on the Q path.

**Venue split** (DOI-heuristic, error rate not measured): 172 bare arXiv, 96 with a journal or proceedings DOI, 18 reports or unknown.

**Hub premises.** These are the nodes that the most downstream claims depend on:

1. **H1, the ignition-margin identity.** nTτ(Q) = nTτ_ign·Q/(Q+5), so x = Q/(Q+5). Every Q statement routes through it.
2. **H2, confinement scaling.** IPB98(y,2) feeds τ_E, R_min and P_sep.
3. **H3, the exhaust window.** 1.1·P_LH ≤ P_sep ≤ 9.2·q95·A·R/B0.
4. **H4, helium exhaust.** ρ* = τ_He*/τ_E sets the ash fraction c_He and the burn existence.
5. **H5, controllability.** P_aux/P_α ≤ 1/200 can be held.
6. **H6, plant loads.** These set Q_eng.

Tightening H3 or H2 propagates to every size result. H5 is the hub for Bus A.

**Historical cutoffs and dark regions.**

1. **No MCF experiment has Q_sci > 1** (best 0.63, JET 42976; W&H Table p9). ICF's best is 4.13 (NIF N250406, p9). Of the eight NIF ignition shots after the first, W&H note none were peer-reviewed at writing (p3).
2. **The confinement databases behind IPB98 and Martin contain no alpha-dominated plasma.** This is the largest extrapolation.
3. **Burn-control literature in the corpus never operates near ignition.**
   - The only paper with a stated Q is the funnel controller 2611.32647, which benchmarks at ITER Q = 10 (p5).
   - Our M2 is the only Q ≥ 1000 study, and it is a simulation.
   - **No burn controller in the corpus has run on hardware.**
4. **Our own solver had hidden ceilings:**
   - R ≤ 14 m (beyond that it returns "None");
   - T 6–30 keV;
   - q95 ∈ {3, 3.5, 4, 5};
   - B0 grid capped at 13 T.
5. **No L-H floor** (negative-triangularity-like L-mode) was never scanned before this run. Scan S2 now covers it.

## Phase 1: Canonical reduction, substrate hygiene, boundary restoration

**Plain language:** "Q = 1000" sounds three orders of magnitude away. Physically it means "ignition, minus half a percent, held steady by control". The real distance is about one order of magnitude in confinement, plus problems nobody has solved with exhaust and control.

**Canonical reduction** (`ledger_restored.py`):
- x = nTτ/nTτ_ign = Q/(Q+5). At Q = 1000, x = 0.99502, an ignition margin of 0.50%.
- Equivalently P_aux/P_α = 5/Q = 1/200, the M2 target.
- **Sensitivity:** d ln Q / d ln x = (Q+5)/5 = 201.

| τ_E error | resulting Q |
|---|---|
| −1% | 330 |
| +1% | ∞ (ignited; needs control) |
| −5% | 86 |
| −15% (the IPB98 RMS scatter) | 27 |

**Conclusion: Q = 1000 is a control set-point, not a design output.** Two separate claims hide inside it:
- (i) ignition is reachable (static, machine size);
- (ii) the burn can be held at ρ = 1/200 (dynamic).

**Multi-face invariance checks.**

1. **Gap expressed in Q:** ×1587 (MCF) and ×242 (ICF). **Gap expressed in nTτ:** ×10.5–12 (JT-60U) and ×27–30 (JET DT).
   - The Q-gap is a convention artifact of the divergence near ignition. **Always state the gap in nTτ, and name the convention.**
   - The avg-versus-peak convention changes nTτ by about 2× (phase 6).
2. **Q_sci (P_fus/P_aux) and P_aux/P_α** are equivalent definitions and give identical constraints.
3. **Q_fuel (W&H Eq. 3)** differs; never mix them.

**Substrate audit (input objects before solvers).**

1. **M2 plant omissions.**
   - The plant has no line radiation, synchrotron or exhaust constraint.
   - Its design point needs H98 = 1.35, and its design Q_sci is 2000 (`r_aux_eq = 1/400`), not 1000.
   - **Wrong-object check:** `sim.py` never checks `sol.success` and floors densities at 1e12 m⁻³.
   - **Instrumented rerun** (`m2_forensics.py`): 47,663 LSODA calls over 160 episodes gave **0 failures and 0 floor hits**. The risk is latent, not realised.
2. **Repo `dbe/` package.**
   - The constants are placeholders: χ = 0.5, ELM crash 0.2, RMP factor 1 + 0.5·I/I_max, pellet drop 5%, stability index 0–1.
   - The controller depends on a CUT claim (FractonMemory).
   - **It must not be cited as physics.**
3. **Phase-7 grid pruning.** An exhaustive scan of all R (`prune_check.py`) shows that feasibility is **non-monotone in R**.
   - optimise() missed smaller feasible radii: 4.2 vs 4.4 m (A = 3, divertor ×2) and 5.4 vs 5.6 m (A = 2.5).
   - Each missed point is a **single grid point** (`prune_detail.json`): the minimum machine has zero operating volume.
   - The bias is ≤ 0.2 m and conservative.
4. **Proxy traps.**
   - The EU-DEMO 9.2 MW T/m metric is a proxy for a heat-flux calculation. Federici p6 says it corresponds to ~70 MW m⁻² on reattachment.
   - The SOL steady state is bimodal near detachment, so a point surrogate averages the hot and cold modes (2609.28116 abstract).
   - The Martin P_LH scaling has 30.8% RMS scatter.

**Restored boundary overheads at the baseline optimum** (A = 3, 23 T, H98 = 1, divertor 9.2; `baseline_opt.json`):

- **Machine:** R 6.7 m, B0 6.3 T, q95 3, f_G 0.48, T 13 keV.
- **Powers:**
  - P_fus 675 MW, P_α 135 MW, P_aux 0.67 MW.
  - P_sep 88 MW, which is 1.11 P_LH.
  - P_rad,core 47 MW, so f_rad = 0.35.
- **Composition:** c_He 8.3% (versus 4.5% at Q = 10), Z_eff 1.77.
- **Confinement:** τ_E required 6.05 s, H98 required 0.989.
- **Stored energy:** I_p 23.7 MA, W_th 532 MJ.

**Overhead 1, steady-state current drive.**
- I_CD,max = γ_20·P_aux/(n20·R) = 0.137 MA per unit γ_20, against I_p = 23.7 MA.
- So ≥ 99.4% of the current must be bootstrap or inductive even at γ_20 = 1. **A Q = 1000 tokamak is pulsed or fully bootstrapped.**

**Overhead 2, Q_eng** (Kembleton/Ciattaglia inputs; base load = 300–500 MW minus 125 MW of H&CD = 175–375 MW, our subtraction):

| P_fus | Q_sci = 10 | 50 | 1000 | ∞ |
|---|---|---|---|---|
| 2 GW | 1.13–1.46 | 1.95–3.37 | 2.40–5.07 | 2.43–5.21 |
| 675 MW (the Phase-7 optimum) | 0.61–0.97 | 0.77–1.50 | 0.82–1.74 | 0.82–1.76 |

- **The exhaust-optimal Q = 1000 machine is barely net-electric** if its plant base loads do not shrink with size. That scaling is not modelled; it is a pessimistic bound.
- Q_eng = 1000 needs P_base ≤ 0.91 MW at 2 GW, or ≤ 0.31 MW at 675 MW. That is 190–1220× below DEMO.

**Overhead 3, non-thermal routes give nothing measurable.**
- ICRH fast-ion fusion enhancement is 0.7% in the SPARC high-gain scenario (062503, p6).
- Laser-assisted DT gives a 7–70% enhancement, but needs 10²⁷–10²⁹ W cm⁻² (PRC 110 034614, abstract). That is **5–7 orders** above the demonstrated >10²² (ZEUS, p2).
- Electrostatic direct conversion reached >80% on a bench (PST 28 054001, abstract). But DT puts 80% of its energy in neutrons, and the alphas heat the plasma, so this does not move DT Q.

## Phase 2: Four lenses and the 5-axis gap matrix

**Plain language:** we read the literature from four angles and scored what it leaves out. The pattern: hardware results never close the loop on burn, and simulations that close the loop never touch hardware.

1. **Lens A (invariants and multimodality).**
   - The invariant is x (the ignition margin), together with the exhaust window ratio P_sep/P_LH ∈ [1.1, 9.2·qAR/(B·P_LH)].
   - The plasma has bifurcations: the burn S-curve (two He-ash roots; phase 6 takes the accessible smaller root) and the detachment hot/cold modes (2609.28116).
   - Point surrogates of either would predict an unphysical mean.
2. **Lens B (omitted channels).**
   - Never coupled to Q in the corpus: the Reinke/SOLPS detachment criterion; ELM and transient heat loads (Horacek 2022 sweeping, design only); W bubble formation under He (jne-04, PSI-2 linear device); disruption and runaway energy at 0.53 GJ / 24 MA (zhao NF 24 is simulation only).
   - Plant life cycle is absent from the corpus.
3. **Lens C (sequential paradoxes).**
   - **Cleaner-resource paradox:** pumping helium (lower ρ*) shrinks R (5.85 m at ρ* = 3 versus 7.7 m at ρ* = 6.5). But in a real divertor the stronger pumping and the higher separatrix density it needs compete with the detachment window. Not modelled.
   - **Misclassification:** PPO failed by "choosing to die" because the reward made early termination optimal (phase6 §6). A converged-but-wrong policy is not the same as an unstable plant.
4. **Lens D (relaxations).**
   - Removing the L-H floor (S2) gives R = 3.85 m at H98 = 1 and 3.15 m at 1.2.
   - Doubling the divertor gives 4.2–4.4 m.
   - A = 2.5 gives 5.4–5.6 m.
   - A = 3.5 gives 7.95 m.

**5-axis deficiency matrix** (49 unique Q-path works, single coder, Wilson 95% CI; `coding.py`):

| axis | full (2) | any (≥1) |
|---|---|---|
| X1 joint multi-objective coupling | 1 (2%, CI 0.4–11%) | 27% |
| X2 hard safety/invariant projection | 1 (2%, 0.4–11%) | 29% |
| X3 resource & noise breadth | 0 (0%, 0–7%) | 37% |
| X4 closed-loop feedback | 10 (20%, 12–34%) | 29% |
| X5 physical validation venue | 20 (41%, 28–55%) | 63% |

- **Closed loop + hardware + coupling ≥ 1:** 4 works (Degrave 2022, Seo 2024, Rothstein 2026, Chen 2026). **None is burn control.**
- **Burn control on hardware:** 0.

**Ranked top-10 gaps.** Impact × Tractability, each 1–5. Coding uncertainty: ±1 on every score, 20,000 draws (`gap_rank.py`).

| # | gap | I | T | I×T | P(top-3) | 90% rank |
|---|---|---|---|---|---|---|
| 1 | Burn control at ρ ≤ 1/200 never shown on hardware; sim FAIL/PARTIAL | 5 | 4 | 20 | 0.73 | 1–6 |
| 2 | Q_eng ceiling from plant loads | 4 | 4 | 16 | 0.48 | 1–8 |
| 3 | Steady-state current drive incompatible with Q = 1000 | 4 | 4 | 16 | 0.49 | 1–8 |
| 4 | M2 statistics below the estimability floor | 3 | 5 | 15 | 0.36 | 1–9 |
| 5 | Observatory cannot bind exhaust/He/burn papers | 3 | 5 | 15 | 0.36 | 1–9 |
| 6 | L-H threshold at reactor scale / no-threshold L-mode | 4 | 3 | 12 | 0.21 | 2–10 |
| 7 | Disruption energy at the optimum | 4 | 3 | 12 | 0.21 | 2–10 |
| 8 | Divertor exhaust capability (binding) | 5 | 2 | 10 | 0.05 | 3–10 |
| 9 | H98 in alpha-dominated burn (top VoI) | 5 | 2 | 10 | 0.05 | 3–10 |
| 10 | He exhaust ρ* ≤ 5 | 5 | 2 | 10 | 0.06 | 3–10 |

**Two rankings:**
- **Most actionable now (I×T):** #1, #2/#3.
- **Biggest physics blockers (Impact and VoI):** #8, #9, #10.
- Rows 6–10 are statistically indistinguishable under coding noise.

## Phase 3: Typed pipeline and hidden-constants ledger

**Plain language:** we unpacked our own code into stages and listed every hard-coded number that could quietly decide the answer.

**Typed stages, Q ledger to minimum machine:**
1. **Prepare.** Case definitions (BEST/NOMINAL/...), Bosch-Hale, Mavrin L_Z (copied from TORAX c0d7936), Albajar synchrotron.
2. **Rank.** Not applicable in physics; the Observatory score.py fills this role.
3. **Reduce.** Ledger tabulated as nTτ(T, Q, x), with x = P_syn/(V n²), linear interpolation.
4. **Solve.** Grid search over R, B0, q95, f_G and T. The helium root takes the smallest root.
5. **Project.** Minimum R, then the lowest-P_fus point.

**Typed stages, M2:**
1. **Prepare.** design_point solves H98 = 1.35.
2. **Triage.** Scenario draw.
3. **Reduce.** 0-D 5-state plant.
4. **Solve.** LSODA, rtol 1e-6, atol 1e-9.
5. **Project.** Saturation, rate limit and delay buffer.

There is no intra-block shared state between controllers. There is no fallback mode: a failed integrator would silently continue.

**Hidden constants:**

- **phase7 solver:** D_inboard 0.85 m; κ 1.8; δ 0.4; β_N 2.6; f_G ≤ 0.85; M = 2.5; f_LH 1.1; q95 set {3, 3.5, 4, 5}; B0 grid 3–13 T in 0.1 T steps; T grid 6–30 keV in 1 keV steps; f_G grid of 34 points; R grid 0.9–14 m.
- **Search behaviour:** a coarse pass at 4×ΔR, then a 0.2 m refinement (pruning bias found). If no R ≤ 14 m is feasible it returns None, a silent censor.
- **phase6 ledger:** T 3–40 keV; NR 400; smallest He root.
- **M2 timing and limits:**
  - DT 0.25 s; episode 120 s; hard stop at T < 4 or > 40 keV; window 0.8–1.2 T_ref.
  - P_aux ≤ 73 MW at 10 MW/s; S ≤ 6.4e22 s⁻¹.
  - Density floor 1e12; k_He nominal 4 (true value U[3, 5]); f_sp 0.01.
- **M2 reward:** weights 0.1 / 0.5 / cap 4 / 0.05 / −50.
- **M2 seeds:** evaluation 10000–10199, tuning 500–539, tuning RNG 12345, sensor seed offset +7,777,777.

**Omitted operators:** profile transport (TORAX not coupled); SOL/divertor model; impurity-seeding actuator; He pumping actuator; disruption physics; plant power model.

**Unestimated feedback parameters:** how plant base load scales with P_fus; how ρ* depends on separatrix density.

**Reproducibility:**
- No `PATH_TO` placeholders in DBE code; the only one is in the vendored TORAX docs.
- phase6 and phase7 run on numpy/scipy (the old venvs had been wiped; we rebuilt `venv_p8`).
- M2 classical controllers are **byte-equal on rerun: 160/160 episodes**. PPO was not rerun.
- The Wurzel-Hsu `lawson-criterion-paper` repo is present in phase6/src.
- Third-party PDFs stay out of the repo, as required.

## Phase 4: Value of information, drift and estimator bias

**Plain language:** which unknowns would change the decision if we learned them? Confinement quality, the H-mode power threshold and divertor capability. Everything else is noise.

**Monte Carlo** (n = 320, seed 20261206; `voi_mc.py`, `voi_analysis.py`).

Priors:
- H98 ~ logN(0, 0.15);
- P_LH multiplier ~ logN(0, 0.308);
- divertor log-uniform 6.0–18.4 MW T/m (18.4 is our illustrative ×2);
- β_N U[2.6, 3.5], f_G,max U[0.85, 1.0] and D_in U[0.70, 1.00] are our own ranges.

**Results at 23 T, A = 3:**
- **R_min quantiles:** 5% 3.2 m, 25% 4.35, 50% 5.9, 75% 8.0, 95% 11.0. 9/320 have no solution at R ≤ 14 m.
- **Decision-flip index** for "feasible at R ≤ 6.2 m": H98 0.30, divertor 0.27, P_LH 0.25; D_in 0.03, β_N 0.01, f_G 0.005.
- **Spearman correlation with R_min:** H −0.69, P_LH +0.58, divertor −0.58.

**At 11.8 T:** P(R ≤ 6.2) = 0.42 and P(R ≤ 4.5) = 0.02. H98 dominates (index 0.53).

**Classification:**
- **High-VoI parameters:** H98, P_LH, divertor limit, and ρ* (scan S3: 3 → 5.85 m, 5 → 6.7 m, 6.5 → 7.7 m, 8 → no burn).
- **Nuisance parameters:** β_N, f_G and the inboard build.
- **Low-headroom flag:** all three binding margins sit within 1.2% of 1.

**Drift.**
- The M2 plant draws k_He and f_sp per episode, but its range is stationary.
- I(Y; W | Δ) (from 2609.29018 p7) has not been computed, because no learned confidence signal exists in M2 v1.
- Defined for M2 v3 below.

**Estimator bias and estimability.**
- **McNemar recomputed exactly:** Hybrid 9 vs 0 discordant, p = 0.0039; PPO 4 vs 0, p = 0.125.
- **Success counts are 0–10 of 200**, so expected retained events are far below 50.
- Estimating a 0.5% success rate needs 10,000 episodes, and 5% needs 1,000.
- **The M2 v1 success-rate claims are below the estimability floor.** Only the paired McNemar direction is supportable.


**Dark region: R_min (m) for Q = 1000 at 23 T, A = 3** (`dark_region.json`; divertor in MW T/m; from optimise(), so up to 0.2 m conservative):

| divertor | H 0.8 | 0.9 | 1.0 | 1.1 | 1.2 | 1.4 |
|---|---|---|---|---|---|---|
| 6.0 | 12.8 | 10.55 | 9.25 | 7.9 | 6.75 | 5.25 |
| 9.2 | 9.8 | 7.85 | 6.7 | 5.8 | 5.0 | 4.0 |
| 13.8 | 7.55 | 6.15 | 5.15 | 4.45 | 3.75 | 2.95 |
| 18.4 | 6.15 | 4.95 | 4.4 | 3.6 | 3.2 | 2.75 |
| 27.6 | 4.75 | 3.8 | 3.45 | 3.2 | 3.0 | 2.7 |
| 36.8 | 4.05 | 3.65 | 3.35 | 3.15 | 3.0 | 2.7 |

**No L-H floor** (div 9.2 / 18.4):

| H98 | div 9.2 | div 18.4 |
|---|---|---|
| 0.5 | none | 10.85 |
| 0.6 | 11.1 | 7.5 |
| 0.7 | 7.95 | 5.35 |
| 0.8 | 6.3 | 4.3 |
| 0.9 | 4.7 | 3.8 |
| 1.0 | 3.85 | 3.5 |
| 1.2 | 3.15 | 3.05 |

**Helium exhaust ρ\*** (div 9.2 / 18.4): 3 → 5.85 / 3.5; 4 → 6.2 / 3.85; 5 → 6.7 / 4.4; 6.5 → 7.7 / 5.2; 8 → no burn.

**Aspect ratio** (div 9.2 / 18.4): A 2.5 → 5.6 / 3.5; A 3.5 → 7.95 / 5.0.

## Phase 5: Causal premise DAG and six soundness gates

**Plain language:** we traced the headline back to its foundations. Nothing in it is formally proved. A few calculations are verified. Most links hold only under stated conditions, and the ones that matter most are open.

**Headline H:** "Q_sci = 1000 is reachable in a tokamak (R ≈ 5.4–6.7 m baseline; 4.2–4.4 m with a ×2 divertor)."

**[PROVED / VERIFIED]**
- The algebra of H1, x = Q/(Q+5) (exact).
- Our Bosch-Hale and Mavrin implementations reproduce TORAX regression values (phase 6).
- The ledger reproduces the paper to 0.2%.
- The M2 McNemar values are recomputed byte-for-byte, and the classical M2 episodes are byte-equal on rerun.
- These verify **computations**, not physics.

**[SEMANTICALLY UNVERIFIED FORMALIZATION]**
- Empty. No Lean or Coq artifact touches the Q path.

**[CONDITIONAL]**
- IPB98(y,2) applied to alpha-dominated burn.
- 0-D parabolic profiles with T_i = T_e.
- Coronal Mavrin radiation.
- The divertor proxy at 9.2 MW T/m (ITER-like divertor).
- Martin P_LH with f_LH = 1.1.
- Greenwald 0.85 and Troyon β_N 2.6.
- NOMINAL ledger: ρ* = 5, Be 2%, Ar 0.12%.
- A = 2.5–3 with a fixed inboard build.

**[OPEN GATE]**
- G1 burn control at ρ ≤ 1/200 on real actuators.
- ρ* ≤ 5 at reactor.
- c_W ≤ 2e-4.
- Detachment at reactor P_sep/R.
- A ×2 divertor.
- Disruption survival at 0.53 GJ.
- Q_eng plant loads.

**Gate status for H:**

| gate | status | basis |
|---|---|---|
| G1 substrate hygiene | partial | ledger inputs checked; M2 lacks a sol.success check (no failures observed); repo dbe/ is placeholder |
| G2 invariants | pass for the algebra | x identity, unit closure in the ledger |
| G3 conservation | partial | steady 0-D power balance is closed by construction; no discrete-entropy or time-stepping residual audit, since there is no PDE solver |
| G4 dual engine / counter-tests | partial | the table-versus-exact re-solve agrees within 0.4% (phase 7); the exhaustive-R counter-test broke the pruning; the EU-DEMO benchmark reproduced. No second independent code (PROCESS or TORAX) has been run on the optimum. |
| G5 frozen holdout | fail for M2 v1 | below the estimability floor (≤ 10 successes in 200) |
| G6 human sign-off | pending | Oscar line-by-line |

## Phase 6: Latency tiers and two-tier triage

**Plain language:** the fast safety checks run on chips in microseconds. The burn controller runs four times a second. Design work runs offline. A cheap "two opinions disagree" signal decides when to call in the slow, careful solver.

**Tiers:**

1. **Tier A (ns–µs): FPGA/PCS.**
   - Covers vertical displacement and fast MHD: τ ~ 10⁻³ ms (2610.00845 p1).
   - Measured inference: one CPU core 3.6 µs at p99, an A100 28 µs (2610.00845v2 abstract).
2. **Tier B (µs–100 µs): ML inference.**
   - Kinetic profiles evolve over ~1 ms.
3. **Tier C (≥ 100 µs to days):**
   - the burn loop (DT 0.25 s);
   - equilibrium (~1 s);
   - He-ash response (ρ*·τ_E ≈ 30 s at τ_E 6 s);
   - offline design and VoI.

**Modulo calendar:**
- Pellets run at 16 Hz per injector, so II = 62.5 ms; one burn period is 4·II.
- NBI thermalisation (0.5 s) exceeds one control period, and gas fuelling takes ≥ 0.5 s, so t_cyc = k·II with k ≥ 2.
- n_He and isotope-ratio measurement latency is 0.1–1 s, which is a GAP (phase6 §2).

**Two-tier triage for M2 v3:**

- **Fast path:** two cheap predictors of the state d seconds ahead:
  - ê1 = the Lyapunov/funnel model-based prediction under fixed τ;
  - ê2 = the same under the IPB98 closure.
- **Disagreement:** d = max_i |ê1,i − ê2,i|/x_ref,i ≥ τ.
- **Surprisal:** S_α = 1 − F̂_Δ(Δ) + α·F̂_W(W), where:
  - Δ = min_i h_i(x̂)/h_i,ref is the CBF margin;
  - W = the normalised innovation squared of the state observer.
- **Escalation:** escalate when d ≥ τ or S_α ≥ s_cut, capped at the top 20% of steps. This follows 2609.37629, where escalating the top 20% recovered 85–92% of the gain at 3.6× lower cost (QEC, so G4-transplanted).
- **Escalated path:** the full CBF-QP over all closure branches, plus (offline) a 1-D TORAX check of that scenario class.
- **Calibration:** τ, α and s_cut are calibrated on tuning seeds 500–539 and frozen. They are evaluated once on the held-out seeds.
- **Same pattern for design:** the 0-D optimum goes to TORAX/PROCESS when two closures disagree by > 10% in R_min.
- **Same pattern for corpus triage:** the keyword-versus-manual disagreement goes to a deep read. This run did exactly that (κ = 0.47).

## Phase 7: Invention blueprints with (a)/(b)/(c) accounting

**Plain language:** three concrete experiments, each with a pass/fail rule fixed in advance, and each able to kill part of the Q = 1000 claim.

### B1: M2 v3, exhaust-coupled minimax-safe burn control (top blueprint)

**Transformation.** A residual policy on a funnel/Lyapunov base, with hard projection over every active branch: â_t = ∩_m Proj_m(a_t).
- The branches m cover two closures (fixed-τ unstable, IPB98 stable) × two He-exhaust branches (ρ* ∈ [3, 8]).
- Seeding and pumping are actuators.
- **The exhaust window 1.1 P_LH ≤ P_sep ≤ P_div,max becomes a state constraint.**
- The plant adds Mavrin line radiation and synchrotron (from the phase-6 ledger).

**Hypothesis.** At least one arm holds T within ±10% for 120 s with P_aux/P_α ≤ 1/200 and zero barrier violations in ≥ 90% of held-out episodes.

**Null.** The success rate is not above the best classical arm (Lyapunov+fuel+CBF).

**Design.** 1000 held-out scenarios × 5 training seeds. Includes a stress set and a drift set (k_He drifting 3 → 10 within an episode, never seen in training).

**Test.** Paired exact McNemar on scenario-level outcomes (majority across seeds), α = 0.05/3. Power simulation: n = 1000 gives power ≈ 1 to detect 0.155 → 0.30 or 0.005 → 0.05. The E_retained ≥ 50 floor is satisfied for p ≥ 0.01 per arm-seed.

**(a)/(b)/(c) accounting:**
- **(a)** Episodes that pass all six gates and Pareto-dominate the incumbent on (success, mean ρ).
- **(b)** Scenarios where the baseline hard-stopped and escalation recovered.
- **(c)** Drift-set and stress-set coverage.

**Kill criterion.** If no arm reaches ≥ 0.5 success at ρ ≤ 1/200 under the exhaust constraint, then Q = 1000 operation is OPEN-FAIL in simulation, and the paper restates the burn target as the highest Q with ≥ 0.9 success.

### B2: Exhaust-first reduced-order design model with conservation audit

**Transformation.**
- Replace the 9.2 MW T/m proxy with a two-point SOL plus detachment-impurity model, coupled to core seeding (structure-preserving: the energy residual is audited to ≤ 1e-12 relative).
- Make c_Xe and the separatrix density free variables.
- Replace the coarse-to-fine R search with an exhaustive or bisection-free scan, and report an **operating-volume margin**: the minimum R at which ≥ 5% of the local grid is feasible.

**Benchmark.** Predict the published operating points of ITER, EU-DEMO 2018, ARC and SPARC as a frozen holdout.

**Pass rule.** |ln(P_fus,pred/P_fus,pub)| ≤ 0.3 on all four, without retuning.

**Honest limit.** With n = 4 there is no significance test. Only a pass/fail on every design is defensible. Adding PROCESS-published designs (≥ 20) would allow a paired Wilcoxon.

**(b)** Radii rescued from pruning (found here: 0.2 m).
**(c)** The new A < 2.5, q95 < 3, no-L-H-floor and ρ* < 4 regions.

**Kill criterion.** If the coupled model moves R_min by more than 30%, the 0-D headline radii are withdrawn.

### B3: VoI-priced premise router for the Observatory

**Transformation.**
- Add HOLD claims for the binding premises: exhaust window (H3), He exhaust (H4) and Q-level burn control (H5).
- Route the 15-card cap by VoI × P(gate survival)/cost.
- The sheaf language is not used literally: this is a priced DAG.

**Baseline.** 168/493 cards (34%) bind E-QEC; there is no claim for H3–H5.

**Hypothesis.** Over the next 8 runs, ≥ 30% of cards bind H2–H5 premises.

**Null.** No change versus the last 8 runs.

**Test.** Fisher exact, one-sided, p < 0.05.

**Kill criterion.** No OPEN premise moves to CONDITIONAL in 8 runs, i.e. the routing buys no evidence.

## Proposed paper and repo changes (for Oscar's approval; none applied)

1. **Abstract, minimum-machine claim.** Replace "Q_sci = 1000 needs R ≈ 2.9–3.3 m with 23 T REBCO" with the exhaust-constrained result: R ≈ 5.4–6.7 m at the EU-DEMO divertor rule, 4.2–4.4 m with a ×2 divertor. Say that 2.9–3.3 m holds only without exhaust and L-H constraints.
2. **Q = 1000 as a control set-point.** Add one paragraph with the knife-edge sensitivity: d ln Q/d ln x = 201; ±1% τ_E gives 330 to ∞.
3. **State the experimental gap in nTτ.** Use ×10.5–12 (JT-60U) and ×27–30 (JET DT), peak convention, next to the Q ratios.
4. **Add the restored overheads to Sec. 3/5:**
   - c_He 8.3% at the optimum;
   - f_rad,core 0.35;
   - the current-drive arithmetic (≥ 99.4% bootstrap or inductive, so a pulsed tokamak);
   - the Q_eng table, including the 675 MW optimum at 0.8–1.7.
5. **Correct the phase-7 radii** for the pruning bias: 5.6 → 5.4 m (A = 2.5) and 4.4 → 4.2 m (×2 divertor). Note that both minima are single-grid-point windows (zero operating margin).
6. **VoI paragraph:** H98, P_LH and divertor capability dominate; β_N, f_G and inboard build are nuisance. Give the MC probabilities with the priors stated.
7. **M2 Sec. 6:** add the estimability caveat (success counts ≤ 10/200, so a success rate cannot be estimated) and the latent sol.success issue. Pre-register B1 (M2 v3) to replace or extend the M2 v2 spec.
8. **Repo, `sim/m2/sim.py`:** add an `if not sol.success` hard abort with logging (the M2 rerun showed 0 failures, so results do not change).
9. **Repo, `dbe/`:** mark `dbe/plasma.py`, `risk.py` and `controller.py` as non-physics placeholders in their docstrings and the README. Remove the FractonMemory dependency (E-FR is CUT).
10. **Observatory:** add HOLD claims E-EXH (exhaust window), E-HE (helium exhaust) and E-BURN (Q-level burn control). Resolve the E-QEC scope (keep it narrow and move Shutty/denser colour codes to context, as recommended earlier). Clarify that E-RL's C4 rests on magnetic, tearing and detachment control, **not burn control** (burn control on hardware in the corpus: 0).

## Scripts and outputs (`/workspace/dbe/phase8_industrial/`)

**Corpus:**
- `build_index.py`, `relevance.py`, `pgrep.py`, `abstr.py` → `corpus_index.csv`, `txt/`.
- `coding.py` → `coding.json`.

**Ledger:**
- `ledger_restored.py` → `ledger_restored.json`.
- `baseline_opt.json`.

**VoI:**
- `voi_mc.py`, `voi_analysis.py` → `voi_mc_results.json`, `voi_analysis.json`.

**Dark region:**
- `dark_region.py` → `dark_region.json`.

**Pruning counter-test:**
- `prune_check.py`, `prune_detail.py` → `prune_check.json`, `prune_detail.json`.

**M2 forensics:**
- `m2_forensics.py` → `m2_forensics.json`.

**Statistics:**
- `power_calc.py` → `power_calc.json`.
- `gap_rank.py` → `gap_rank.json`.

**Environment:** `venv_p8` (numpy, scipy, pandas, matplotlib).
