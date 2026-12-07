# Part II: The Q = 1000 Pillar and its Beams

Written Sunday 6 Dec 2026, about 8 PM CT. This is an add-on to `dossier.md` (Part I).

Scripts are in `/workspace/dbe/phase8_industrial/pillar/`. One public preprint, Parisi arXiv:2610.11080, was downloaded to `pillar/src/` to read its page numbers. It is **not** in the repo.

Nothing was committed, nothing was pushed, and `main.tex` was not edited.

## Plain-language summary

Think of Q = 1000 as one tall pillar. The "beams" are every method that could help hold it up. There are 36 of them: better magnets, better plasma, cleaner exhaust, smarter control, new fuels, better power plants, and networks of machines.

**Q_sci = 1000 needs ignition, held by control.**
- No single beam does it at small size.
- Groups of three beams reach it at ARC size (R ≤ 3.3 m) in our model. **Every such group includes the 23 T magnets.**
- The magnets do nothing on their own. They only pay off when the divertor or power-floor limit is also relaxed.

**One common detachment method fights Q.** Extra core radiation from seeded argon pushes the machine size up by 24% on average. In 8 of 128 beam combinations it makes Q = 1000 impossible.

**Networks of many smaller machines cannot beat their best machine.**
- A network's Q is an average that leans toward its weakest members.
- Feeding one machine's output into another only relabels who pays for the recirculated power.
- Sharing one site's pumps, cryogenics and buildings never beats one plant with the same total power. It only wins back part of the cost of splitting.

**Q_eng is capped by coolant pumping, not by plasma physics.**
- With documented numbers the cap is about 3.7–4.6. The cap equals thermal efficiency divided by the fraction of heat spent pumping coolant.
- Raising Q_sci past about 50–100 barely moves Q_eng.
- Q_eng = 1000 would need coolant pumping cut about 250× below EU-DEMO, and Q_sci above about 4,300.

## Glossary (plain words)

| term | plain meaning |
|---|---|
| Q_sci (scientific gain) | Fusion power out of the plasma divided by heating power put in. Q_sci = 1000: put 1 kW of heat in, get 1,000 kW of fusion out. |
| Q_eng (engineering gain) | The whole plant's electricity out divided by the electricity it uses to run itself (heaters, pumps, magnets, cryogenics, buildings). Q_eng = 1 means it only powers itself. |
| Ignition | The plasma heats itself with its own alpha particles; Q_sci = ∞. Q_sci = 1000 is 0.5% short of ignition. |
| nTτ (triple product) | Density × temperature × energy confinement time. Ignition needs it high enough; it is the honest measure of distance to ignition. |
| H98 | How well a plasma holds heat compared with the standard ITER scaling (1.0 = standard). |
| P_sep | Heat crossing the plasma edge into the exhaust (divertor). |
| Divertor metric | P_sep·B/(q95·A·R), in MW·T/m: how hard the exhaust is being hit. EU-DEMO allows 9.2. |
| L-H threshold (P_LH) | Minimum edge heat needed to stay in high-confinement mode. It is a floor on P_sep. |
| ρ* (rho-star) | How long a helium "ash" atom stays relative to the energy confinement time. Lower means cleaner fuel. |
| Burn control | Keeping the heating at 1/200 of the self-heating, steadily. That is what holding Q = 1000 means. |
| Beam | One method that helps the pillar (this Part's term). |
| G1–G6 gates | Soundness checks: G1 clean inputs, G2 invariants, G3 conservation, G4 a second independent method agrees, G5 frozen held-out test, G6 human sign-off. |
| Tiers | PROVED (mathematics), VERIFIED (computation checked), CONDITIONAL (holds if stated assumptions hold), OPEN (not known). |
| E1–E4 | Evidence tiers: E1 shown on hardware at reactor level, E2 hardware but sub-scale or partial, E3 simulation or design only, E4 concept or needs orders of magnitude more, E0 no source. |
| Elasticity | % change in output per 1% change in an input. |
| Shapley share | A fair split of credit for a joint result among the beams that produced it. |

## Phase 0–1: Beam inventory and reduction

**Plain words:** we listed every method that appears in the 289 papers, the repo catalog or the plant studies. For each we say what it touches in the gain arithmetic, how much it helps (only with a source or our own script), and how proven it is.

**Corpus gaps (honest):**
- **Alpha channeling:** no source in the 289 files or the 607-paper catalog. Not quantified.
- **Spin-polarised fuel:** only reachable via the catalog entry 2610.11080 (bare arXiv; the author's affiliation is Marathon Fusion, a commercial interest). The corpus hits for "polarized" are condensed-matter papers.

**Evidence tiers across the 36 beams:**
- **Hardware at reactor level (E1):** 5, and none of them is a Q lever by itself. They are detachment control, seeding, RL shape control, tearing avoidance, and heating wall-plug efficiency.
- **Hardware, sub-scale or partial (E2):** 12.
- **Simulation or design only (E3):** 13.
- **Concept / far beyond demonstrated (E4):** 3.
- **No source (E0):** 1.
- **Proved identities:** 2.

| # | family | beam | moves | lever (sourced or computed) | tier | source |
|---|---|---|---|---|---|---|
| 1 | Core | Better confinement (H98 1.0 -> 1.2) | tau_E -> x (Q_sci) | R_min 6.7 -> 5.3 m; ARC design assumes H98 1.8 | E2 | beams_stack.py; Sorbom 2015 p4 |
| 2 | Core | High-field HTS magnets (11.8 -> 23 T) | B -> n, beta, tau_E | alone 6.7 -> 6.7 m (exhaust binds); with x2 divertor 4.2 m; SPARC coil 20.1 T demonstrated | E2 | beams_stack.py; TFMC p1; Federici 2024 p6 |
| 3 | Core | Lower aspect ratio (A 3 -> 2.5) | geometry -> I_p, tau_E | R_min 6.7 -> 5.7 m; A 2.6-4.1 no show-stopper | E2 | beams_stack.py; Kembleton p3 |
| 4 | Core | Threshold-free L-mode (negative triangularity stand-in) | exhaust window lower edge | alone 6.7 -> 6.15 m; with HTS 3.85 m; "quite speculative" | E3 | beams_stack.py; Federici 2024 p5 |
| 5 | Core | Profile / gradient shaping (density peaking 0.45 -> 0.9) | reactivity profile | R_min 6.7 -> 6.1 m (OURS level); core impurity accumulation not modelled | E2 | gradient_beam.py; NOMINAL fit Kovari 2014 via phase6 |
| 6 | Core | Hot-ion mode (T_i > T_e) | reactivity at fixed pressure | ST40 T_i 9.6 keV; not modelled (0-D assumes T_i = T_e) | E2 | McNamara 2024 p2 |
| 7 | Fuel | Spin-polarised D-T | reactivity <sigma v> | cross-section up to +50%; R_min 6.7 -> 5.05 m; heating saved 33% at Q 5, 50% at Q 8.5; ~6 kg/day per GW continuous | E4 | Parisi 2610.11080 p1, p2, p4; beams_stack.py |
| 8 | Fuel | Advanced fuels (D-3He, catalysed D-D, p-11B) | reactivity, radiation | ignition triple product D-3He 2.4e23 (49x DT at rho* 5); cat-DD 1.1e23, no ignition with impurities; p-11B Q < 3 | E3 | Nevins 1998 p2, p4, p5 |
| 9 | Fuel | Non-thermal enhancement (ICRH fast ions) | reactivity | +0.7% fusion in SPARC PRD | E3 | 062503 p6 |
| 10 | Fuel | Laser-assisted cross sections | reactivity | +7-70% needs 1e27-1e29 W/cm2, 5-7 orders above ZEUS 1e22 | E4 | PRC 110 034614 p1; ZEUS p2; 2204.08667 |
| 11 | Fuel | Alpha channeling | alpha heating split | no source in corpus or catalog | E0 | - |
| 12 | Exhaust | Stronger divertor (x2 EU-DEMO) | exhaust window upper edge | alone 6.7 -> 6.0 m; with HTS 4.2 m | E3 | beams_stack.py; Federici 2024 p6 |
| 13 | Exhaust | Strike-point sweeping | transient heat load | ELM temperature rise cut x3 | E2 | Horacek 2022 |
| 14 | Exhaust | Detachment feedback control | divertor protection | DIII-D control within 2% | E1 | Chen 2026 NF |
| 15 | Exhaust | Impurity seeding (core Ar 0.12% -> 0.30%) | core radiation (Q_sci ledger) | R_min +24% on average; Q=1000 lost in 8 of 128 stacks, incl. the baseline | E1 | beams_stack.py; floor_diag.py |
| 16 | Exhaust | Helium-ash pumping (rho* 5 -> 3) | ash dilution c_He | R_min 6.7 -> 5.9 m; DT ignition 3.0e21 (no ash), 4.9e21 (rho* 5), 8.5e21 (rho* 10) | E2 | beams_stack.py; Nevins 1998 p5 |
| 17 | Exhaust | Low alpha losses | alpha heating | stellarator design ~0.8% alpha energy loss (NOMINAL tokamak 0.5%) | E3 | Stellaris p5 |
| 18 | Control | Burn control (model-based / CBF / RL) | P_aux/P_alpha (holds Q) | M2 sim FAIL (RL) / PARTIAL (hybrid); funnel controller benchmarked at Q 10 | E3 | Part I M2; 2611.32647 p5 |
| 19 | Control | Magnetic shape control by RL | operating window | TCV hardware | E1 | Degrave 2022 |
| 20 | Control | Tearing-mode avoidance by RL | availability, beta | DIII-D hardware | E1 | Seo 2024 |
| 21 | Control | Fast inference hardware | control latency | 3.6 us CPU, 28 us A100 at p99 | E2 | 2610.00845v2 p1 |
| 22 | Control | Depolarising wave as burn brake | P_alpha actuator | faster than transport; no hardware | E4 | Parisi 2610.11080 p1 |
| 23 | Current | Helicon current drive | P_aux / P_recirc | first MW-level evidence; efficiency not stated in abstract | E2 | 2609.12474 p1 |
| 24 | Current | Bootstrap / pulsed operation | P_aux for current | >= 99.4% bootstrap or inductive needed at Q 1000 | E2 | Part I ledger_restored.py |
| 25 | Current | Stellarator (no current drive) | P_recirc, disruptions | no current drive, no current-driven disruptions; ~2700 MW design | E3 | Stellaris p2-p3 |
| 26 | Plant | Heating wall-plug efficiency (0.40) | P_aux/eta_H | elasticity of Q_eng 0.015 at Q_sci 1000 | E1 | Kembleton p5; qeng.py |
| 27 | Plant | Blanket energy multiplication (1.27 -> 1.34) | M | elasticity 0.21 | E3 | Kembleton p5; Sorbom p4 (OURS arithmetic); qeng.py |
| 28 | Plant | Hotter thermal cycle (37.5% -> 46%) | eta_th | elasticity 1.0; ARC Qe 3.0 -> 3.5 | E3 | Kembleton p5; Sorbom p3; qeng.py |
| 29 | Plant | Lower coolant pumping (10% of thermal) | f_pump (P_recirc) | elasticity -0.75; ceiling Q_eng = eta_th/f_pump = 3.75 | E3 | Kembleton p5; qeng.py |
| 30 | Plant | Lower fixed loads (cryo, tritium, buildings) | F (P_recirc) | inferred 77 MW for EU-DEMO (OURS); elasticity -0.24 | E3 | Kembleton p5; qeng.py |
| 31 | Plant | Direct energy conversion | eta on P_sep | 48% measured on a mirror beam; +3% Q_eng at the Q=1000 optimum | E2 | Barr & Moir 1983 p1; qeng.py |
| 32 | Grid | Pulsed-power storage / grid integration | time-averaged P_recirc | ITER converters 1.8 GVA; DEMO recirc 300-500 MW, on-site storage proposed | E2 | p231 p1; Ciattaglia p7; network.py |
| 33 | Grid | Waste-heat and grid-stress management | none in Q ledgers | not a Q lever (data-centre and grid studies) | E3 | 2607.26324; s41560-026-02151-1 |
| 34 | Network | Many nodes side by side | none (averaging) | network Q = P_f-weighted harmonic mean of node Q | proved | network.py N1 |
| 35 | Network | Cascades (node output heats next node) | P_recirc relabelled | Q_eng unchanged by routing (2.180 vs 2.180) | proved | network.py N2 |
| 36 | Network | Shared balance of plant | F | never exceeds one plant of equal total power | E3 | network.py N3 |

**Reduction: two ledgers.**
1. **Q_sci ledger.** In the 0-D model every beam moves one of a few terms: τ_E (via H98, B, A), reactivity, the exhaust window [1.1·P_LH, divertor limit], ash c_He, or core radiation. The output is the minimum major radius R_min that reaches Q_sci = 1000.
2. **Q_eng ledger** (`qeng.py`):
   - P_th = M·0.8·P_f + 0.2·P_f + P_aux
   - P_gross = η_th·P_th (+ direct conversion)
   - P_recirc = P_aux/η_H + f_pump·P_th + F
   - Q_eng = P_gross / P_recirc

**Calibration against EU-DEMO** (Kembleton p5):
- Our ledger gives 481 MW net versus the 500 MW target. Recirculating power comes out at 450 MW, against "~450 MW steady".
- The residual fixed load F = 77 MW is our inference.

**Consequences (algebra plus `qeng.py`):**
- **Ceiling:** with Q_sci → ∞ and F → 0, Q_eng → η_th / f_pump. That is 3.75 for DEMO (37.5%, 10% helium-coolant pumping) and 4.6 for ARC-style Brayton (46%).
- **Elasticities at Q_sci = 1000, DEMO-like:**

| input | elasticity of Q_eng |
|---|---|
| η_th | +1.00 |
| f_pump | −0.75 |
| F | −0.24 |
| M | +0.21 |
| η_H | +0.015 |
| Q_sci | +0.015 |

- **Q_sci barely matters past about 100:** Q_eng is 1.17 at Q_sci 10, 2.19 at 50, 2.81 at 1000 and 2.85 at ∞.
- **What Q_eng = 1000 needs:**
  - f_pump ≤ 0.04% of thermal power (versus 10%);
  - and, even with zero pumping and zero fixed loads, Q_sci ≥ 4,260–5,480 (heating at 40% wall-plug).

## Phase 2: Interconnection map and combined stacks

**Plain words:** we switched eight model-ready beams on and off in all 256 combinations and measured the smallest machine that reaches Q_sci = 1000. When two beams together help more than their separate effects multiplied, that is a synergy. When they help less, they overlap or conflict.

**Factorial setup** (`beams_stack.py`, exhaustive R scan with no pruning bias; `analyze_beams.py`):
- **Baseline:** 6.7 m (reproduces Part I).
- **All eight beams on:** 2.7 m.
- **Floor:** 2.6 m across all combinations.

**Single-beam R_min** (from 6.7 m):

| beam | R_min (m) |
|---|---|
| POL | 5.05 |
| H | 5.3 |
| A25 | 5.7 |
| RHO | 5.9 |
| DIV | 6.0 |
| NOLH | 6.15 |
| HTS | 6.7 |
| SEED | no solution ≤ 14 m |

**Profile peaking** (separate run): 6.1 m.

**Shapley credit for shrinking the machine:**

| beam | share |
|---|---|
| HTS | 0.34 |
| POL | 0.33 |
| H | 0.21 |
| RHO | 0.17 |
| A25 | 0.11 |
| DIV | 0.10 |
| NOLH | 0.065 |
| SEED | −0.34 |

**How beams combine**, measured as an interaction in ln R:
- **≈ 0:** the beams multiply independently.
- **< 0:** synergy, where the beams unlock each other.
- **> 0:** overlap, where they relieve the same binding limit.

**Top synergies:**
1. **HTS + threshold-free L-mode:** −0.47 (3.85 m, versus 6.7 m and 6.15 m apart).
2. **HTS + ×2 divertor:** −0.36 (4.2 m).
3. **HTS + spin polarisation:** −0.17 (4.25 m).
4. **Unmodelled:** spin polarisation + burn control. A depolarising wave cuts reactivity faster than transport (Parisi p1), so it could serve as a fast brake.

**Top conflicts:**
1. **Core impurity seeding (detachment radiation) versus the Q ledger.**
   - R_min rises 24% on average (range 4–238%) across the 120 stacks where both versions are feasible.
   - Q = 1000 is lost entirely in 8 of 128 stacks, including the baseline.
   - Caveat: the 0-D model puts all seeded radiation in the core. Divertor-localised radiation would cost less, which is untested here.
2. **Thin inboard build versus magnet shielding.**
   - The 2.6 m floor is set by the 0.85 m inboard build: at 2.5 m only confinement fails.
   - Cutting the build to 0.6 m (our level) makes 2.3 m feasible.
   - But that is the shield that ARC uses to cut neutron flux to the coil by 9×10⁻⁵ for ≥ 9 full-power years (Sorbom p3).
3. **Splitting into nodes versus fixed per-node loads.** See Phase 3: Q_eng falls from 2.81 to 0.90 for 10 nodes if each node carries fixed loads.
   - **Overlaps, mild:** spin polarisation + ash pumping +0.10, divertor + polarisation +0.09, divertor + no L-H floor +0.09. These beams relieve the same limit, so their gains do not fully stack.

**Minimal beam sets** (no smaller subset works):

| size target | minimal sets |
|---|---|
| ITER size (≤ 6.2 m) | any single one of H, POL, A25, RHO, DIV, NOLH |
| ≤ 4.5 m | {HTS, DIV}, {HTS, NOLH}, {HTS, POL}, {H, POL}, plus 4 others |
| ARC size (≤ 3.3 m) | {HTS, DIV, H} 3.2 m; {HTS, DIV, POL} 3.0 m; {HTS, H, NOLH} 3.15 m; {HTS, H, POL} 3.15 m; {HTS, NOLH, POL}; plus 5 four-beam sets |
| ≤ 2.7 m | {HTS, H, POL} + one of A25, DIV or NOLH |

- **HTS is in 100% of the stacks that reach ≤ 3.3 m.**
- **Without HTS the best is 3.9 m.**
- **No stack goes below 2.6 m** without thinning the inboard build.

## Phase 3: Node and network organisation

**Plain words:** can many smaller machines, together, act like one Q = 1000 machine? Adding machines side by side only averages them, and the average leans toward the weakest. Chaining them only moves power around. Sharing a site saves on fixed costs, but one big plant of the same total power is still at least as good.

### N1: The core identity

Network Q = ΣP_f / ΣP_in = Σ(P_in,i·Q_i)/ΣP_in = ΣP_f / Σ(P_f,i/Q_i).

- It is a heating-weighted **arithmetic** mean of node Q, or equivalently a fusion-weighted **harmonic** mean.
- So it always lies between the worst node and the best node.
- Checked numerically: 0 violations in 100,000 random networks.
- **Smaller nodes:** with every beam on, Q = 1000 needs R ≥ 2.6 m (each node about 410 MW). Nodes below about 2.3–2.6 m cannot reach 1000, so neither can any network made of them.

### N2: Cascades

Here the output of node i is converted, with efficiency η, into heating for node j. With thermal-to-electric-to-heating η = 0.375 × 0.40 = 0.15:

- **Chain of N nodes:** delivered power per external watt = Q·(ηQ)^(N−1). This grows only if Q > 1/η = 6.7.
- **Loop** (fraction f of a node's own output fed back): the "external" Q = Q/(1 − f·η·Q), which diverges at f·η·Q = 1.

Both are recirculation renamed: the same thing as a plant powering its own heaters.

- **The proper measure, network Q_eng = ΣP_gross/ΣP_recirc, does not depend on routing.** Verified: 2.180 for the network versus 2.180 for the weighted mean of its nodes.
- **Verdict:** cascades cannot raise physical gain unless a node changes another node's physics (fuel supply, or direct particle transfer). Direct transfer has no source and is not quantified.

### N3: Shared balance of plant

Setup: 2 GW of total fusion split into N equal nodes at Q_sci 1000, with 77 MW of fixed loads.
- φ is the fraction of fixed loads that must sit at every node.
- s is how those loads scale with node size (our parametric values).

| case | N = 1 | 10 | 100 |
|---|---|---|---|
| loads scale with power (s = 1) | 2.81 | 2.81 | 2.81 |
| s = 0.6, half per-node (shared site) | 2.81 | 2.38 | 1.72 |
| s = 0.6, separate plants | 2.81 | 2.07 | 1.24 |
| fixed per node (s = 0), half per-node, shared | 2.81 | 1.36 | 0.22 |
| s = 0, separate plants | 2.81 | 0.90 | 0.11 |

- **Shared sites never exceed one plant of the same total power.**
- **The hard ceiling for any arrangement is η_th/f_pump = 3.75.** Pumping scales with heat removed (about 10% of thermal power, Kembleton p5), so it cannot be shared away.

### N4: Heterogeneous nodes

- **p-11B nodes** (Q < 3, Nevins p4). If a share φ of network fusion power comes from p-11B nodes, network Q = 1/((1−φ)/1000 + φ/3):

| p-11B share | network Q |
|---|---|
| 0.1% | 751 |
| 1% | 231 |
| 10% | 29 |

- **D-3He nodes** need 49× DT's ignition triple product (Nevins p5).
- **Verdict:** heterogeneous networks can reduce neutrons or supply fuel (T, ³He). They **lower** network Q.

### N5: Availability, pulsing and storage

These are time-averaged Q_eng figures; inputs are ours.

- **Availability A = 0.5 with outage standby load = F:** Q_eng drops from 2.81 to 2.27.
- **Pulsed duty 0.8 with 80%-efficient storage:** 2.61.
- **Staggered nodes** remove the storage loss but not the dwell load.
- **Grid and load management** steady the output and cut peak demand. They are not Q levers.

### N6: Distributed burn control (knife-edge)

Each node's ignition fraction is spread by σ around the Q = 1000 design. Ignited nodes count as zero heating, which assumes they can be controlled.

| spread σ | median network Q, N = 100 | P(network Q ≥ 1000), N = 10 / 100 |
|---|---|---|
| 1% | 144 | 0.001 / 0 |
| 5% | 45 | 0.002 / 0 |
| 15% | 16 | 0.001 / 0 |

- A single node has P ≈ 0.35–0.49 of Q ≥ 1000, but mostly by igniting.
- **Networks pull Q toward the sub-ignited nodes.** Coordination reduces variance in delivered power; it does not create ignition margin.

### Network verdict

- **No network architecture reaches network Q_sci = 1000 unless its nodes individually do.**
- **No network raises Q_eng above a single plant of equal total power.** Sourced numbers cap Q_eng at about 3.5–4.6:
  - 3.48 for ARC thermal with fixed loads;
  - 4.51 with fixed loads at zero.
- **What does raise Q_eng:** thermal efficiency and lower coolant pumping, not networking.

## Phase 4: Value of information and sensitivity

**Plain words:** what should we learn first? For "compact Q = 1000": whether 23 T magnets plus one of a stronger divertor, better confinement or polarised fuel truly work. For Q_eng: thermal efficiency and pumping power.

- **For the ARC-size decision:**
  - HTS is necessary: it appears in 100% of the 74 stacks that reach ≤ 3.3 m.
  - Next by presence: POL 0.72; H, DIV and NOLH 0.62 each; RHO and A25 0.57 each.
- **For Q_eng:** η_th (elasticity +1.0) and f_pump (−0.75) dominate. Q_sci beyond 1000 has elasticity 0.015 and is irrelevant.
- **Highest-VoI unknowns:**
  1. Does spin polarisation survive in a burning tokamak plasma (E4)?
  2. Do H98 ≥ 1.2 and a ×2 divertor hold at reactor scale (Part I)?
  3. How do fixed plant loads scale with plant size (decides every network question)?
  4. How much coolant pumping can a high-temperature blanket avoid?

## Phase 5: Premise DAG

**Plain words:** the network mathematics is proved. The beam numbers are conditional on a simple model. The beams that matter most are unproven.

**[PROVED]**
- Network Q is a weighted mean.
- Network Q_eng is invariant to routing.
- The chain and loop formulas.
- Q_eng → η_th/f_pump as Q_sci → ∞ and F → 0, within the ledger form.

**[VERIFIED]**
- 0 identity violations in 100,000 networks.
- The factorial reproduces the Part I points (6.7 m baseline; 4.2 m for HTS + ×2 divertor).
- The ledger reproduces EU-DEMO's 481 vs 500 MW net and 450 MW recirculating.

**[SEMANTICALLY UNVERIFIED]** none.

**[CONDITIONAL]**
- The 0-D model and IPB98.
- Each beam's level (H 1.2, ×2 divertor, ρ* 3, polarisation ×1.5 with full polarisation and no depolarisation, A 2.5, Ar 0.30% placed in the core).
- The pumping fraction of 10% (helium coolant).
- F = 77 MW (inferred).
- The load-scaling exponent s.

**[OPEN]**
- Polarisation survival in a tokamak and the 6 kg/day/GW supply (Parisi p2).
- H98 ≥ 1.2.
- A ×2 divertor.
- Threshold-free L-mode confinement.
- ρ* 3.
- Burn control.
- Pumping ≤ 1%.
- A thin inboard shield.
- Direct particle transfer between nodes.

**Gates for "a network reaches Q = 1000 or raises Q_eng":**

| gate | status | basis |
|---|---|---|
| G2 invariants | pass | the identity |
| G4 second method | partial | the analytic result and a Monte Carlo agree; no external systems code |
| G5 frozen holdout | not applicable yet | — |
| Verdict | KILLED for network Q_sci above best node and for Q_eng above a single plant; OPEN for compact-node feasibility | — |

## Phase 6: Latency and triage (network case)

**Plain words:** nothing new is needed for the fast layers. A network adds one slow supervisory layer that schedules nodes and shares power. It does not hold any node's burn.

- **Per node:** Tier A, B and C as in Part I.
- **New Tier D (minutes to hours):** a network dispatcher for pulse staggering, maintenance and grid commitments.
- **Triage trigger:** escalate a node to the careful solver when its two burn predictors disagree, or when the network's harmonic-mean Q forecast drops below target.

## Phase 7: Blueprints (a/b/c)

**Plain words:** three tests that could prove us wrong.

### NB1 (best node-network blueprint): fixed-load scaling test

**Hypothesis.** Fixed plant loads scale at least linearly with fusion power (s ≥ 1), so a network of smaller nodes loses no Q_eng against one plant.

**Null.** s < 1.

**Method.** Extract fixed loads (cryogenics, tritium plant, vacuum, buildings) and fusion power from ≥ 10 published plant designs spanning at least one decade of P_f. Regress ln F on ln P_f with a bootstrap 95% CI.

**Decision rule** (one-sided, α = 0.05):
- **Kill the network-for-Q_eng idea** if the upper bound of s is < 1.
- Network neutral if the CI contains 1.

**Our prior:** cryogenics and buildings have fixed parts, so s < 1 is expected.

**(a)/(b)/(c):**
- **(a)** Designs where a shared site matches or beats a single plant.
- **(b)** MW recovered by sharing.
- **(c)** Decades of plant size covered.

### NB2: Minimal compact stack verification

**Hypothesis.** {HTS, ×2 divertor, polarisation} (3.0 m) or {HTS, H 1.2, polarisation} (3.15 m) still reaches Q_sci = 1000 at R ≤ 3.3 m when the 0-D model is replaced by 1-D transport (TORAX) plus a two-point SOL model.

**Null.** R_min > 3.3 m.

**Pass rule.** Each frozen stack passes or fails; no tuning after the freeze.

**Kill.** If both stacks exceed 3.3 m, the ARC-size claim is withdrawn.

**(a)/(b)/(c):**
- **(a)** Stacks that pass G1–G4.
- **(b)** Radii recovered beyond the 0-D results.
- **(c)** Coverage of the 2.6–4.5 m range.

### NB3: Seeding placement test

**Hypothesis.** Moving seeded radiation from the core to the divertor/SOL removes most of the 24% radius penalty while keeping the divertor metric within limits.

**Null.** The penalty remains ≥ 15%.

**Test.** Paired comparison over the 120 feasible stacks, with a Wilcoxon signed-rank test, p < 0.05.

**Kill.** If no placement keeps both the divertor limit and R_min within 5% of the unseeded stack, then detachment and Q = 1000 stay in conflict.

**(a)/(b)/(c):**
- **(a)** Stacks rescued.
- **(b)** Stacks where Q = 1000 was lost and is regained.
- **(c)** Impurity species and amounts covered.

## Proposed paper and repo changes (approval only; none applied)

1. **Network-identity paragraph:**
   - side-by-side network Q is the fusion-weighted harmonic mean of node Q;
   - cascades are recirculation;
   - Q_eng does not depend on routing.
2. **Q_eng ceiling η_th/f_pump**, with the elasticity table. State that Q_eng = 1000 needs pumping ≤ 0.04% of thermal power and Q_sci ≥ 4,300–5,500.
3. **Beam inventory table** with evidence tiers, plus the minimal-set result (HTS necessary for ARC size; floor 2.6 m set by the inboard build).
4. **Seeding conflict caveat:** +24% R, with Q = 1000 lost in 8 of 128 stacks.
5. **Catalog note for 2610.11080:**
   - record the "up to 50%" cross-section, the 33/50% heating saving and the ~6 kg/day/GW figures, with pages;
   - flag the commercial affiliation;
   - keep REJECT and add no claim. That stays the user's call.
6. **Observatory:** consider a HOLD claim for plant recirculation (pumping, fixed loads), since it now caps Q_eng more than Q_sci does.
