#!/usr/bin/env python3
"""ONE-TIME seed of research/open_issues.json from the two 2026-12-06 studies (Part I dossier, Part II pillar).
After the seed, edit research/open_issues.json directly (see research/OPEN_ISSUES.md 'How to update') and run
  python research/validate_open_issues.py && python research/render_open_issues.py
Every number below traces to a file+page cited in 'gap.source' or to a script in this study folder.
Thresholds in tests are PROPOSED (ours), not sourced."""
import json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
S = 'research/studies/2026-12-06-q1000-industrial/'
P1 = S + 'dossier.md'; P2 = S + 'pillar.md'
issues = []
def add(cat, title, plain, statement, gap, src, tier, kind='gap', test=None, bp=None, studies=('I',)):
    issues.append(dict(category=cat, title=title, kind=kind, statement=statement,
        gap=dict(quantified=gap, source=src), tier=tier, test=test, blueprint=bp, status='open',
        plain=plain, studies=list(studies)))
def T(h, n, k, note=''):
    return dict(hypothesis=h, null=n, kill=k, thresholds='proposed (ours), not sourced', note=note)

# ---------------- confinement
add('confinement', 'IPB98(y,2) confinement unverified in alpha-dominated burn',
    'Nobody has measured how well a plasma holds heat when it is mostly heated by its own fusion products.',
    'The Q ledger takes tau_E from IPB98(y,2) (RMS scatter about 15%). The databases behind IPB98 and the Martin L-H scaling contain no alpha-dominated plasma. H98 has the largest decision-flip index for ITER-size Q=1000.',
    'Decision-flip index H98 0.30 (23 T, A=3, n=320); Spearman with R_min -0.69; JT-60U triple product x10.5-12 short, JET 2021 DT x27-30 short (peak convention)',
    'Part I dossier Phase 4 and Phase 1; phase8_industrial/voi_analysis.json; ledger_restored.json (E); W&H 2505.03834v6 p6',
    'OPEN', 'gap', T('A burning-plasma discharge with alpha heating >= 50% of total holds H98 >= 1.0','H98 < 0.85 in alpha-dominated plasma','H98 < 0.85 at reactor-relevant alpha fraction: withdraw every compact (R <= 3.3 m) stack in Part II NB2'), 'NB2', ('I','II'))
add('confinement', 'Q = 1000 is a knife-edge control set-point, not a design output',
    'Q = 1000 means ignition minus half a percent; a 1% error in heat confinement swings Q from 330 to infinity.',
    'x = nTtau/nTtau_ign = Q/(Q+5), so dlnQ/dlnx = 201. A 15% tau_E error (IPB98 scatter) spans Q 27 to infinity. Q = 1000 equals P_aux/P_alpha = 1/200.',
    'tau_E -1%: Q 330; -5%: Q 86; -15%: Q 27; +1%: ignited', 'phase8_industrial/ledger_restored.py (A); ledger_restored.json',
    'PROVED', 'limitation', None, None, ('I',))
add('confinement', 'L-H power threshold scatter and threshold-free L-mode are unproven',
    'Whether the plasma can stay in good-confinement mode at reactor scale, or avoid needing it, is not settled.',
    'Martin 2008 P_LH has 30.8% RMS scatter; f_LH = 1.1. A threshold-free L-mode (negative-triangularity stand-in) is called "quite speculative" by Federici 2024. P_LH multiplier flip index 0.25.',
    'No L-H floor alone: R_min 6.7 -> 6.15 m; with 23 T magnets 3.85 m; flip index 0.25', 'Federici 2024 NF 64 036025 p5; phase8_industrial/dark_region.json (S2); pillar/beams_stack.json; voi_analysis.json',
    'CONDITIONAL', 'gap', None, None, ('I','II'))
add('confinement', 'Disruption and runaway energy at the Q = 1000 optimum is uncoupled',
    'A machine that stores half a gigajoule and carries 24 million amps has not been checked for what a disruption does.',
    'At the baseline optimum W_th = 532 MJ at I_p = 23.7 MA. The corpus disruption study (zhao NF 24) is simulation only and is not coupled to Q.',
    'W_th 532 MJ; I_p 23.7 MA', 'phase8_industrial/baseline_opt.json; Part I dossier Phase 2 Lens B',
    'OPEN', 'gap', None, None, ('I',))
add('confinement', 'Hot-ion mode and profile shaping are not in the 0-D model',
    'Heating the ions harder than the electrons, or peaking the density, could help; the simple model cannot say.',
    'The 0-D ledger assumes T_i = T_e and fixed parabolic profiles. ST40 reached T_i 9.6 keV. Density peaking alpha_n 0.45 -> 0.9 (our level) gives R_min 6.7 -> 6.1 m, with impurity accumulation not modelled.',
    'ST40 T_i 9.6 +/- 0.4 keV; R_min 6.7 -> 6.1 m at alpha_n 0.9 (ours)', 'McNamara 2024 NF 64 112020 p2; pillar/gradient_beam.json',
    'CONDITIONAL', 'gap', None, None, ('II',))
# ---------------- exhaust
add('exhaust', 'Divertor capability x2 EU-DEMO is undemonstrated and sets compact size',
    'A small machine only works if its exhaust can take twice the heat per size that the EU-DEMO design allows.',
    'The EU-DEMO rule P_sep*B/(q95*A*R) <= 9.2 MW T/m (P_sep = 1.1 P_LH) binds at the Q=1000 optimum (margin 0.999). Divertor x2 alone gives 6.0 m; with 23 T magnets 4.2 m. Federici: "There will always be a field strength above which the divertor protection constraints prevent further size reduction."',
    'Divertor limit x3/x4 hit the same floor (~3.0 m at H98 1.2): another constraint then binds; ARC size needs x2 with H98 >= 1.2, or x3 with H98 >= 1.1',
    'Federici 2024 NF 64 036025 p6; phase8_industrial/dark_region.json (S1); pillar/beams_stack.json',
    'OPEN', 'gap', T('A two-point SOL + detachment model coupled to core seeding predicts published ITER, EU-DEMO 2018, ARC and SPARC P_fus within |ln ratio| <= 0.3 and supports x2 divertor','Coupled model moves R_min by > 30% or fails any design','Coupled model moves R_min by > 30%: withdraw the 0-D headline radii'), 'B2')
add('exhaust', 'Helium ash exhaust rho* <= 5 at reactor scale',
    'The burn dies if spent helium is not removed fast enough; nobody has shown the needed pumping at reactor size.',
    'rho* = tau_He*/tau_E enters the ash fraction. NOMINAL uses rho* = 5. Burn vanishes near rho* 8 in the ledger. DT ignition nTtau 3.0e21 (no ash), 4.9e21 (rho* 5), 8.5e21 (rho* 10) in Nevins 1998.',
    'R_min at div 9.2: rho* 3 -> 5.85 m, 5 -> 6.7, 6.5 -> 7.7, 8 -> none', 'Nevins 1998 p5; phase8_industrial/dark_region.json (S3)',
    'OPEN', 'gap', None, 'B1', ('I',))
add('exhaust', 'Core impurity seeding for detachment conflicts with the Q ledger',
    'The radiation that protects the exhaust also drains the core heat that Q depends on.',
    'Raising core Ar 0.12% -> 0.30% raises R_min by 24% on average over the 120 stacks where both versions work and makes Q = 1000 impossible in 8 of 128 stacks, including the baseline. The model puts all seeded radiation in the core (pessimistic).',
    'R_min +24% mean (range +4% to +238%); Q=1000 lost in 8 of 128 stacks', 'pillar/floor_diag.json; pillar/beams_stack.json',
    'CONDITIONAL', 'gap', T('Radiating in the divertor/SOL instead of the core removes most of the 24% penalty within the divertor limit','Penalty remains >= 15%','No placement keeps both the divertor limit and R_min within 5% of the unseeded stack: detachment and Q=1000 stay in conflict','Paired over the 120 feasible stacks, Wilcoxon signed-rank p < 0.05'), 'NB3', ('II',))
add('exhaust', 'Detachment is bimodal near the operating point',
    'Models that give one average answer for the exhaust may describe a state that never exists.',
    'The detachment surrogate splits into a hot and a cold mode; point estimates average across a bifurcation. Chen 2026 shows DIII-D detachment control within 2% on hardware, but not at reactor P_sep/R.',
    'Chen 2026: within 2% (DIII-D); no reactor-scale data', '2609.28116 abstract; Chen 2026 NF 66 036014',
    'OPEN', 'gap', None, 'B2', ('I',))
add('exhaust', 'Tungsten content and He-induced tungsten damage not coupled to Q',
    'Helium from the burn damages tungsten walls, and tungsten in the core radiates away the heat.',
    'jne-04 (PSI-2 linear device) shows helium causes tungsten bubbles. The Part I Phase-5 DAG carries c_W <= 2e-4 as an OPEN premise; the underlying source of that threshold was not re-verified in this run.',
    'c_W <= 2e-4 (carried from Part I DAG; source not re-verified)', 'jne-04 (corpus); Part I dossier Phase 5',
    'OPEN', 'gap', None, None, ('I',))
# ---------------- magnets
add('magnets', '23 T magnets are necessary for compact Q = 1000 and are not demonstrated at 23 T',
    'Every small-machine recipe we found needs stronger magnets than any built so far.',
    'The 23 T peak field (ARC design B_max) is in all 74 of the stacks that reach R <= 3.3 m; without it the best is 3.9 m. SPARC TFMC demonstrated 20.1 T at 40.5 kA. Alone, 23 T does nothing (6.7 m) because exhaust binds first.',
    '20.1 T demonstrated vs 23 T design (-2.9 T); HTS in 74/74 stacks <= 3.3 m', 'Sorbom 2015 ARC Table 1 p4; SPARC TFMC p1; pillar/beams_stack.json, beams_analysis.json',
    'OPEN', 'gap', T('HTS + divertor x2 + polarised fuel (3.0 m) or HTS + H98 1.2 + polarised fuel (3.15 m) still reach Q_sci = 1000 at R <= 3.3 m in 1-D transport (TORAX) plus a two-point exhaust model','R_min > 3.3 m','Both frozen stacks exceed 3.3 m: withdraw the ARC-size claim'), 'NB2', ('II',))
add('magnets', 'Inboard shield/blanket thickness sets the 2.6 m size floor',
    'Even with every trick, the smallest machine is limited by how thin the wall around the magnet can be.',
    'With all eight beams on, R_min is 2.6 m and is set by the 0.85 m inboard build; a 0.6 m build (our level) makes 2.3 m feasible. ARC shield reduces coil neutron flux by 9e-5, giving at least 9 full-power years.',
    'floor 2.6 m; 0.6 m build allows 2.3 m; coil flux x9e-5, >= 9 FPY', 'pillar/floor_diag.json; Sorbom 2015 p3',
    'CONDITIONAL', 'limitation', None, 'NB2', ('II',))
# ---------------- burn control
add('burn control', 'Burn control at P_aux/P_alpha <= 1/200 has never been shown on hardware',
    'Holding a fusion burn steady at 200 times the heating is unproven anywhere in our 289 papers.',
    'Zero burn controllers on hardware in the corpus. The only paper with a stated Q (funnel controller 2611.32647) benchmarks at ITER Q = 10 with a proof under a compatibility assumption. Our M2 simulation: PPO FAIL, Hybrid PARTIAL (5%).',
    'Hybrid 10/200 and RL 5/200 successes; 0 of 49 Q-path works are burn control on hardware', '2611.32647 p5; phase8_industrial/coding.json; m2_forensics.json',
    'OPEN', 'gap', T('At least one arm holds T within +/-10% for 120 s at P_aux/P_alpha <= 1/200 with zero barrier violations in >= 90% of 1000 held-out scenarios x 5 seeds','Not better than the best classical arm (Lyapunov + fuel + CBF); exact McNemar p >= 0.05/3','No arm reaches >= 0.5 success at rho <= 1/200 under the exhaust constraint: Q=1000 operation is OPEN-FAIL in simulation and the paper restates the target'), 'B1', ('I',))
add('burn control', 'M2 v1 success rates are below the estimability floor',
    'The test ran too few successful episodes to say how often the controller works, only which one is better.',
    'Success counts are 0-10 of 200 episodes. Estimating a 0.5% success rate with E_retained >= 50 needs 10,000 episodes; 5% needs 1,000. Exact McNemar recomputed: Hybrid 9 vs 0 (p = 0.0039), PPO 4 vs 0 (p = 0.125).',
    'n needed: 10,000 at p=0.005; 1,000 at p=0.05; 323 at p=0.155', 'phase8_industrial/power_calc.json; m2_forensics.json',
    'PROVED', 'limitation', None, 'B1', ('I',))
add('burn control', 'M2 plant omits radiation, exhaust and drift; one missing solver check',
    'The practice plant is simpler than the real problem, so passing it would not prove much.',
    'M2 has no line radiation, synchrotron or exhaust constraint; its design point is Q = 2000 with H98 = 1.35 (derived). sim.py never checks sol.success (0 failures and 0 density-floor hits in 47,663 LSODA calls over 160 episodes: latent risk only). Classical controllers rerun byte-equal (160/160).',
    '0/47,663 solver failures; design Q 2000 vs target 1000', 'phase8_industrial/m2_forensics.py, m2_forensics.json (sim/m2 itself is not in this repo)',
    'CONDITIONAL', 'gap', None, 'B1', ('I',))
add('burn control', 'Helium and isotope measurement latency is a control gap',
    'The controller needs to know the helium and fuel mix quickly, and the sensors may be too slow.',
    'n_He and isotope-ratio measurement latency is 0.1-1 s against a 0.25 s control step and a ~1 s equilibrium time. Pellets run at 16 Hz per injector (II = 62.5 ms); NBI thermalisation 0.5 s and gas >= 0.5 s exceed one period.',
    'latency 0.1-1 s vs DT 0.25 s', 'Part I dossier Phase 6; phase6 notes cited there', 'OPEN', 'gap', None, 'B1', ('I',))
add('burn control', 'Spin-polarised depolarising wave as a burn brake is concept-only',
    'A radio wave that scrambles fuel spins could act as an emergency brake on fusion power; it exists only on paper.',
    'Parisi 2610.11080 states that a resonant depolarising wave lowers reactivity faster than transport. No hardware, and no numeric gain is stated in the abstract.',
    'no measured number', 'Parisi arXiv 2610.11080 p1', 'OPEN', 'gap', None, None, ('II',))
# ---------------- plant & Q_eng
add('plant & Q_eng', 'Q_eng is capped by thermal efficiency over coolant pumping, not by plasma physics',
    'Even with perfect fusion gain, the power plant cannot return much more than 3.7-4.6 times what it uses.',
    'As Q_sci -> infinity and fixed loads -> 0, Q_eng -> eta_th/f_pump: 3.75 (37.5%, 10% He pumping) and 4.6 (46%). Q_eng = 1000 needs pumping <= 0.04% of thermal power and Q_sci >= 4,260-5,480 even with zero other loads. Elasticities at Q_sci 1000: eta_th +1.0, f_pump -0.75, F -0.24, M +0.21, Q_sci +0.015.',
    'ceiling 3.75-4.6; Q_eng 1.17 at Q_sci 10, 2.19 at 50, 2.81 at 1000, 2.85 at infinity', 'Kembleton 2022 p5; Sorbom 2015 p3-p4; pillar/qeng.py, qeng.json',
    'PROVED', 'limitation', None, None, ('II',))
add('plant & Q_eng', 'EU-DEMO-class plant loads put Q_eng near 1-5 for any Q_sci',
    'The plant\'s own pumps, cryogenics and buildings already use most of what it produces.',
    'DEMO recirculating power 300-500 MW (Ciattaglia p7). Base load 175-375 MW after removing 125 MW_e H&CD. At P_fus 2 GW Q_eng 5.07/2.40 at Q_sci 1000; at the 675 MW Part-I optimum 1.74/0.82 (loads not scaled with size). Q_eng = 1000 needs 192-411x lower base loads (0.91 MW).',
    'Q_eng 0.82-1.74 at 675 MW; gap 192-411x (2 GW), 569-1218x (675 MW)', 'Ciattaglia 2019 p7; Kembleton 2022 p5; phase8_industrial/ledger_restored.json (B)',
    'CONDITIONAL', 'gap', None, 'NB1', ('I',))
add('plant & Q_eng', 'Fixed plant loads (cryogenics, tritium, vacuum, buildings) are inferred, not measured',
    'We do not know how much of the plant\'s self-use is fixed no matter the size, and that decides whether many small machines lose out.',
    'F = 77 MW is our inference (Kembleton ~450 MW steady minus 125 MW H&CD minus pumping). The size scaling exponent s of fixed loads is unknown. With fixed per-node loads Q_eng falls from 2.81 to 0.90 at 10 nodes and 0.11 at 100.',
    'F 77 MW (inferred); Q_eng 2.81 -> 0.90 (10 nodes, s=0)', 'Kembleton 2022 p5; pillar/qeng.json, network.json (N3)',
    'CONDITIONAL', 'gap', T('Fixed plant loads scale at least linearly with fusion power (s >= 1), so networks of smaller nodes lose no Q_eng','s < 1','Upper 95% CI bound of s < 1: networks of smaller nodes lose Q_eng against one plant','Regress ln F on ln P_f over >= 10 published designs spanning >= 1 decade; bootstrap CI, one-sided alpha 0.05'), 'NB1', ('II',))
add('plant & Q_eng', 'At least 99.4% of plasma current must be bootstrap or inductive',
    'Pushing current with external heating costs too much; the machine must drive its own current or run in pulses.',
    'I_CD,max = 0.137 MA x gamma_20 against I_p = 23.7 MA. Helicon current drive has first MW-level DIII-D evidence; efficiency is not stated in its abstract. Stellarators avoid current drive (Stellaris ~2700 MW design).',
    'I_CD / I_p <= 0.6% at gamma_20 = 1', 'phase8_industrial/ledger_restored.json (C); 2609.12474 p1; Stellaris p2-p3',
    'CONDITIONAL', 'gap', None, None, ('I',))
add('plant & Q_eng', 'Thermal cycle and blanket multiplication assumptions differ across sources',
    'Hotter blankets and better neutron heat capture help the electricity output, but the plant studies assume different values.',
    'Kembleton: M = 1.27, eta_th = 37.5%. ARC: Brayton cycle ~40% at 900 K, ~46% at 1100 K, Qe 3.0 -> 3.5 (fusion power core only; whole-plant Qe is lower per Sorbom). M_ARC = 1.34 is our arithmetic on Table 1.',
    'eta_th 37.5% vs 46%; M 1.27 vs 1.34 (ours)', 'Kembleton 2022 p5; Sorbom 2015 p3-p4; pillar/qeng.json',
    'CONDITIONAL', 'gap', None, None, ('II',))
add('plant & Q_eng', 'Direct energy conversion adds little for D-T',
    'Turning the exhaust directly into electricity works on a bench but helps D-T only a few percent.',
    '48% efficiency measured on a mirror end-loss beam (Barr & Moir 1983); >80% on a bench electrostatic device (PST 2026 054001) but DT puts ~80% of energy in neutrons. +3.0% Q_eng at the 675 MW Q=1000 optimum if P_sep (88 MW) is converted.',
    '+3.0% Q_eng', 'Barr & Moir 1983 p1; PST 28 054001 abstract; pillar/qeng.json', 'CONDITIONAL', 'limitation', None, None, ('I','II'))
# ---------------- network
add('network', 'A side-by-side network cannot beat its best node',
    'Many small machines side by side average out; the average is pulled toward the weakest.',
    'Network Q = sum P_f / sum P_in is the P_in-weighted mean of node Q (fusion-weighted harmonic mean), so it lies between the worst and best node. 0 violations in 100,000 random networks. With every beam on, nodes below ~2.6 m (~410 MW) cannot reach Q = 1000, so neither can a network of them.',
    'identity; 0/100,000 violations', 'pillar/network.py (N1), network.json', 'PROVED', 'limitation', None, None, ('II',))
add('network', 'Cascades only relabel recirculated power',
    'Feeding one machine\'s output into another does not create new gain.',
    'Chain gain per external watt = Q(eta Q)^(N-1) with eta = 0.375 x 0.40 = 0.15, growing only if Q > 6.7; a self-loop diverges at f eta Q = 1. Network Q_eng = sum P_gross / sum P_recirc is routing-invariant (2.180 = 2.180). Direct particle transfer between nodes has no source and is not quantified.',
    'Q_eng invariance 2.180 vs 2.180', 'pillar/network.py (N2), network.json', 'PROVED', 'limitation', None, None, ('II',))
add('network', 'Shared balance of plant never beats one plant of equal total power',
    'Sharing pumps and buildings across a site saves cost but cannot do better than building one big plant.',
    'With partly fixed loads Q_eng at 100 nodes is 1.72 (shared site) vs 1.24 (separate plants), vs 2.81 for one plant; pumping (~10% of thermal) scales with heat removed and cannot be shared, capping every arrangement at 3.75.',
    'shared <= single at all N', 'pillar/network.py (N3), network.json; Kembleton 2022 p5', 'CONDITIONAL', 'limitation', None, 'NB1', ('II',))
add('network', 'Heterogeneous networks with p-11B or D-3He nodes lower network Q',
    'Mixing in cleaner fuels reduces neutrons but drags the average gain down.',
    'p-11B Q < 3 (Nevins p4): 0.1% of network fusion power from p-11B gives network Q 751; 1% gives 231; 10% gives 29. D-3He needs 49x the DT ignition triple product (Nevins p5).',
    'network Q 751 / 231 / 29 at 0.1% / 1% / 10% p-11B', 'Nevins 1998 p2, p4, p5; pillar/network.py (N4)', 'CONDITIONAL', 'limitation', None, None, ('II',))
add('network', 'Distributed burn control cannot create ignition margin',
    'Coordinating many machines smooths total output but does not make any single burn more stable.',
    'Spreading each node\'s ignition fraction by 1/5/15% gives median network Q (100 nodes) of 144/45/16 and P(network Q >= 1000) about 0. Ignited nodes count as zero heating, which assumes they are controllable.',
    'median Q 144/45/16', 'pillar/network.py (N6), network.json', 'CONDITIONAL', 'limitation', None, 'B1', ('II',))
add('network', 'Availability, pulsing and storage lower Q_eng and are not gain levers',
    'Downtime and the pulse cycle use power and store energy with losses; grid tools only smooth them.',
    'Availability 0.5 with standby loads: Q_eng 2.81 -> 2.27. Pulsed duty 0.8 with 80% storage: 2.61. ITER converters are ~1.8 GVA installed; DEMO recirculating 300-500 MW with on-site storage proposed.',
    'Q_eng 2.27-2.61 vs 2.81', 'pillar/network.py (N5); Ciattaglia 2019 p7; p231 p1', 'CONDITIONAL', 'limitation', None, None, ('II',))
# ---------------- fuels
add('fuels', 'Spin-polarised D-T: survival in a burning plasma and fuel supply unproven',
    'Aligned fuel nuclei could fuse up to 50% faster, but nobody has shown the alignment survives or how to supply it.',
    'Parisi 2610.11080 (bare arXiv; author at Marathon Fusion, a commercial interest): cross section up to +50%; heating saved 33% at Q 5 and 50% at Q 8.5; continuous supply ~6 kg/day per GW. Observatory review: REJECT, G4 fail, no number for gain. Part II stack: R_min 6.7 -> 5.05 m assuming full polarisation and no depolarisation.',
    'x1.5 reactivity assumed; R_min 5.05 m alone', 'Parisi 2610.11080 p1, p2, p4; research/reviews/2026-10-09/2610.11080.md; pillar/beams_stack.json',
    'OPEN', 'gap', T('Polarised stacks in NB2 still reach Q = 1000 at R <= 3.3 m when polarisation loss is modelled','R_min > 3.3 m','Both frozen stacks exceed 3.3 m'), 'NB2', ('II',))
add('fuels', 'Advanced fuels need orders of magnitude more confinement',
    'Fuels without neutrons need far better confinement than D-T, and one cannot reach high gain at all.',
    'Ignition nTtau: D-3He 2.4e23 (49x D-T at rho* 5), catalysed D-D 1.1e23 with no ignition with plausible impurities, p-11B limited to Q < 3. Nevins (1998, p7) quotes the then-best advanced-fuel value as nearly seven orders of magnitude below D-3He ignition need (1998 context).',
    '49x (D-3He); Q < 3 (p-11B)', 'Nevins 1998 p2, p4, p5, p7', 'OPEN', 'gap', None, None, ('II',))
add('fuels', 'Laser-assisted fusion cross sections need 5-7 orders more intensity than demonstrated',
    'Using lasers to make fusion easier needs light a million to ten million times brighter than the strongest built.',
    'Bus C needs 1e27-1e29 W/cm2 for a 7-70% gain (PRC 110 034614 p1); ZEUS reports >1e22 W/cm2 (103107 p2). ICRH fast-ion enhancement in SPARC PRD is only 0.7% (062503 p6).',
    '5-7 orders of intensity; ICRH +0.7%', 'PRC 110 034614 p1; ZEUS 103107 p2; 062503 p6', 'OPEN', 'gap', None, None, ('I',))
add('fuels', 'Alpha channeling has no source in the corpus or catalog',
    'A method to steer fusion alpha energy into useful places is on the list, but we have no paper on it.',
    'No hit for "alpha channel*" in the 289 PDFs or the 607-paper catalog. Not quantified (evidence tier E0).',
    'not quantified', 'pillar/inventory.json; keyword search over phase8_industrial/txt (not shipped) and research/catalog.json', 'OPEN', 'gap', None, None, ('II',))
# ---------------- mathematics & modeling
add('mathematics & modeling', 'The Q ledger is 0-D and CONDITIONAL; no independent second code has been run',
    'Our simple model has not yet been checked against a full engineering or transport code.',
    'IPB98 + Mavrin + parabolic profiles + 9.2 rule + Martin P_LH. Reproduces TORAX regression values and EU-DEMO I_p (17.67 vs 17.75 MA) but no PROCESS or TORAX run exists on the optimum; table-vs-exact re-solve agrees within 0.4%.',
    '0.4% self-consistency; no second code', 'phase6/qledger_stress.py; phase7 notes in Part I Phase 5 (G4 partial)', 'CONDITIONAL', 'gap', T('Frozen compact stacks pass in 1-D transport','R_min > 3.3 m','Both exceed 3.3 m'), 'NB2', ('I','II'))
add('mathematics & modeling', 'Phase-7 radii are biased by up to 0.2 m; the minimum machine has zero operating margin',
    'The smallest machine we found fits only at one exact setting, with no room for error, and earlier sizes were slightly too large.',
    'Exhaustive R scan shows feasibility is non-monotone in R. optimise() reported 4.4 m (true 4.2 m, A=3 x2 divertor) and 5.6 m (true 5.4 m, A=2.5). Each earlier radius is a single grid point. Confinement, divertor and L-H margins at the optimum are 1.0115, 0.999, 1.012.',
    '0.2 m (one coarse step); margins within 1.2%', 'phase8_industrial/prune_check.json, prune_detail.json, baseline_opt.json', 'PROVED', 'limitation', None, 'B2', ('I',))
add('mathematics & modeling', 'Beam levels in the Part II stack are illustrative choices, not sourced values',
    'The synergy results depend on assumed improvement sizes that we picked, not ones from papers.',
    'H98 1.2, divertor x2, rho* 3, A 2.5, Ar 0.30%, alpha_n 0.9 and the 0.6 m inboard build are our levels. Only the 23 T field (ARC design), the +50% polarised cross section and the 9.2 baseline are sourced. Interaction signs could change at other levels.',
    'levels labelled OURS in beams_stack.py', 'pillar/beams_stack.py docstring', 'CONDITIONAL', 'limitation', None, None, ('II',))
add('mathematics & modeling', 'Monte Carlo odds depend on our priors and the NOMINAL ledger',
    'The 53% and 6% chances come from our assumed ranges, so they are scenario odds, not predictions.',
    'Priors: H98 logN(0,0.15), m_LH logN(0,0.308), divertor log-uniform 6-18.4, beta_N U[2.6,3.5], f_G U[0.85,1], D_in U[0.7,1.0] (last three ours). No rho* or c_W uncertainty. P(R <= 6.2) = 0.534 +/- 0.028; P(R <= 3.3) = 0.062 +/- 0.014 (23 T); 0 at 11.8 T.',
    'n = 320, seed 20261206', 'phase8_industrial/voi_mc.py, voi_mc_results.json, voi_analysis.json', 'CONDITIONAL', 'limitation', None, None, ('I',))
add('mathematics & modeling', 'No formal (Lean) artifact touches the Q path',
    'Nothing in the Q = 1000 chain has been machine-proved; compiled code would not equal confidence anyway.',
    'There is no Lean in the repo. The only formal artifact (openai/math #362 Vlasov-Maxwell at fd4aeeb2e) binds S-L3 as background only. The SEMANTICALLY UNVERIFIED tier is empty for the Q path.',
    '0 formal artifacts on the Q path', 'Part I dossier Phase 5; research/claims.json (S-L3)', 'SEMANTICALLY UNVERIFIED', 'gap', None, None, ('I',))
add('mathematics & modeling', 'Paper abstract Q = 1000 radius conflicts with the exhaust-constrained result',
    'The paper\'s headline machine size ignores the exhaust limit and is about half the size the exhaust-aware model gives.',
    'The abstract says Q = 1000 needs R ~ 2.9-3.3 m with 23 T. That figure has no divertor constraint; Phase 7 gives 5.4-6.7 m at the EU-DEMO divertor rule and 4.2-4.4 m with x2.',
    '2.9-3.3 m vs 5.4-6.7 m', 'paper/main.tex abstract; phase8_industrial/dark_region.json', 'CONDITIONAL', 'inconsistency', None, None, ('I',))
add('mathematics & modeling', 'dbe/ package holds placeholder physics and a dependency on a CUT claim',
    'The code package must not be quoted as physics; parts of it still use ideas the project cut.',
    'dbe/*.py are labelled Phase 1 placeholders (risk.py; base_chi 0.5; ELM crash 0.2; RMP factor). controller.py uses FractonMemory although E-FR is CUT.',
    'n/a', 'repo dbe/risk.py, dbe/controller.py; research/claims.json (E-FR CUT)', 'OPEN', 'inconsistency', None, None, ('I',))
add('mathematics & modeling', 'Gap in Q terms hides the real distance',
    'Saying we are 1000 times short sounds worse than the real gap, which is about 10-30 times in the triple product.',
    'The Q-gap is x1587 (MCF) and x242 (ICF); the nTtau gap is x10.5-12 (JT-60U) and x27-30 (JET DT). Avg-vs-peak convention changes nTtau by about 2x. Q_sci, P_aux/P_alpha and Q_fuel (W&H Eq. 3) must not be mixed.',
    'x1587 / x242 in Q vs x10.5-30 in nTtau', 'phase8_industrial/ledger_restored.json (E); W&H 2505.03834v6 p6, p9', 'PROVED', 'limitation', None, None, ('I',))
# ---------------- data & provenance
add('data & provenance', 'NIF Q_sci 4.13 shots were not peer reviewed at the time of the census',
    'The best inertial-fusion gain number came from shots not yet in a journal when it was recorded.',
    'W&H cite NIF N250406 Q_sci 4.13 (p3, p9); the eight ignition shots after the first were not peer reviewed at writing. Best MCF Q_sci is 0.63 (JET 42976).',
    'Q_sci 4.13 (ICF), 0.63 (MCF)', 'W&H 2505.03834v6 p3, p9', 'CONDITIONAL', 'limitation', None, None, ('I',))
add('data & provenance', 'Corpus quality: duplicates, corrections and preprint-only sources',
    'Many of the 289 files are copies, notices or unreviewed preprints, so counting them overstates the evidence.',
    '5 byte-identical duplicate pairs; at least 6 further preprint/journal or v1/v2 pairs (about 274 distinct works); 4 files under 300 words are correction or retraction notices; 172 bare arXiv, 96 journal/proceedings, 18 report/unknown; 3 files are not PDFs. Keyword clusters disagree with manual coding (agreement 0.75, kappa 0.47, 73 false positives).',
    '286 PDFs; ~274 distinct; kappa 0.47', 'phase8_industrial/coding.json; study corpus_index.csv', 'PROVED', 'limitation', None, None, ('I',))
add('data & provenance', 'Single-coder Q-path coding and heuristic corpus index fields',
    'One reviewer scored the 49 key papers, and some auto-extracted titles and years are wrong.',
    '5-axis shares have Wilson 95% CIs (e.g. X4 closed loop 20%, 12-34%); coded by one coder. corpus_index.csv title_auto_extracted and year are text heuristics (for example Federici 2024 shows year 2026).',
    'n = 49 unique Q-path works', 'phase8_industrial/coding.py, coding.json; corpus_index.csv', 'CONDITIONAL', 'limitation', None, None, ('I',))
add('data & provenance', 'Third-party PDFs and extracted text cannot be redistributed in this repo',
    'The papers themselves stay out of the public repo; only our notes and numbers are included.',
    'The repo is public via GitHub Pages. This study ships metadata, our scripts and our outputs only. Parisi 2610.11080 was read from a public preprint copy that is not committed. Rerunning the corpus scripts needs the user to supply the PDFs.',
    'n/a', 'study README', 'PROVED', 'limitation', None, None, ('I','II'))
# ---------------- Observatory process
add('Observatory process', 'E-QEC scope inconsistency: G4 verdicts and evidence list disagree',
    'The quantum-error-correction claim is applied unevenly: the same kind of paper passes the platform gate in some runs and fails it in others.',
    'E-QEC (KEEP C4) evidence includes shutty-dense-color-2026, a compilation/layout paper ("Not a hardware demo") reviewed INCLUDE with G4 pass. Of 162 cards bound only to E-QEC, 84 pass G4 and 78 fail it; 155 are HOLD, 7 INCLUDE. 168 of 493 cards (34%) touch E-QEC.',
    'G4 84 pass / 78 fail among 162 E-QEC cards', 'research/claims.json (E-QEC evidence); research/reviews/2026-09-21/shutty-2026.md; research/reviews.json', 'OPEN', 'inconsistency',
    T('After re-binding, the share of E-QEC-bound cards that pass G4 is consistent across runs (narrow scope: Shutty moved to context)','No change in the pass/fail split','Audit finds no card pair with the same evidence type and opposite G4 verdicts: close as consistent','Per-card audit still to be done'), 'B3', ('I',))
add('Observatory process', 'No claim covers exhaust, helium exhaust or Q-level burn control (A1 block)',
    'The Observatory has no slot for the papers that matter most for Q = 1000, so they are rejected on a technicality.',
    '123 of 493 cards have no claim bound; claims.json has E-S3, E-QEC, E-RL, E-MZM, E-TC, E-FR, E-HOL, E-5, S-L1..S-L4, S-Q only. Exhaust (H3), He exhaust (H4) and burn control (H5) have no claim ID, so Auto-Gate A1 misses.',
    '123/493 unbound cards', 'research/reviews.json; research/claims.json; Part I dossier Master Index', 'OPEN', 'gap',
    T('Adding HOLD claims E-EXH, E-HE, E-BURN raises the share of cards binding H2-H5 to >= 30% over the next 8 runs','No change versus the last 8 runs; Fisher exact one-sided p >= 0.05','No OPEN premise moves to CONDITIONAL in 8 runs'), 'B3', ('I',))
add('Observatory process', 'Backlog and cadence: harvest exceeds scoring capacity every run',
    'Hundreds of new papers arrive each week but only fifteen can be scored, so most are never reviewed.',
    'Cap is 15 scored cards and 60 new records per run. Weekly harvests since 28 Oct were 428-619 records, with 15-24 unscored ids carried forward (24 on 2 Dec). 493 cards so far: 282 HOLD, 180 REJECT, 29 INCLUDE, 2 NEW PILLAR. Each new HOLD counts as an A7 miss (Oscar, 3 Dec). Cadence moved from daily (Oct) to weekly.',
    'harvested 565-619/week vs 15 scored; carry-over 15-24', 'research/runs/2026-10-28.json to 2026-12-02.json; research/OBSERVATORY_PROMPT.md step 5 (CAP)', 'OPEN', 'process',
    T('VoI-priced routing of the 15-card cap increases the share of cards that bind OPEN Q premises vs the 34% E-QEC baseline','No change; Fisher exact p >= 0.05','No OPEN premise moves in 8 weeks'), 'B3', ('I',))
add('Observatory process', 'G4 and G5 fail on most cards',
    'Most papers fail the platform-match and held-out-test checks, which says the gates are tuned for different fields than the ones being fed in.',
    'G4 failed on 342 of 493 cards (69%); G5 failed on 111 (23%).',
    'G4 fail 342/493; G5 fail 111/493', 'research/reviews.json', 'OPEN', 'process', None, 'B3', ('I',))
add('Observatory process', 'E-RL C4 rests on magnetic, tearing and detachment control, not burn control',
    'The learned-control claim is strong for shaping the plasma, but is sometimes read as if it covered holding the burn.',
    'E-RL (KEEP C4) evidence: Seo 2024, Degrave 2022, Rothstein 2026, Chen 2026 and others. None is burn control on hardware (0 in the corpus). S-Q ("Net Q = 1000 from L1-L4") is CUT.',
    '0 hardware burn-control papers', 'research/claims.json (E-RL, S-Q); phase8_industrial/coding.json', 'CONDITIONAL', 'inconsistency', None, 'B1', ('I',))
add('Observatory process', 'Plant recirculation (pumping, fixed loads) has no claim although it now limits Q_eng',
    'Power-plant self-use limits electricity gain more than plasma gain does, but the Observatory does not track it.',
    'Part II shows Q_eng is capped at 3.75-4.6 by eta_th/f_pump regardless of Q_sci. No claim or review binds plant loads.',
    'ceiling 3.75-4.6', 'pillar/qeng.json; research/claims.json', 'OPEN', 'gap', None, 'NB1', ('II',))
add('Observatory process', 'Protocol methods are transplanted from other fields (G4 platform mismatch)',
    'The review method was built from quantum-computing and data-centre papers and may not fit fusion without checking.',
    'Disagreement escalation (2609.37629), drift diagnostics (2609.29018), common-mode error (2609.23957) and the 5-axis gap set (2609.03716) come from QEC, materials and data-centre work. 2609.37629 reports the top 20% escalated steps recover 85-92% of the gain (QEC).',
    '85-92% recovery (QEC context)', '2609.37629 p1, p3; 2609.29018 p7; 2609.23957; 2609.03716', 'CONDITIONAL', 'limitation', None, None, ('I',))

# ---------------- ids, dates
cats = ['confinement','exhaust','magnets','burn control','plant & Q_eng','network','fuels','mathematics & modeling','data & provenance','Observatory process']
for i, it in enumerate(issues, 1):
    it['id'] = f'OI-{i:03d}'; it['first_seen'] = '2026-12-06'; it['updated'] = '2026-12-06'; it['history'] = []
    assert it['category'] in cats, it['category']
# reorder keys
order = ['id','title','category','kind','status','tier','plain','statement','gap','test','blueprint','studies','first_seen','updated','history']
issues = [{k: it[k] for k in order} for it in issues]

proposed = [
 # Part I (10)
 ('I','Abstract: replace R ~ 2.9-3.3 m with the exhaust-constrained 5.4-6.7 m (4.2-4.4 m with x2 divertor); 2.9-3.3 m holds only without exhaust and L-H limits.',['OI-%03d'],'abstract'),
 ('I','Add a knife-edge paragraph: dlnQ/dlnx = 201; +/-1% in tau_E spans Q 330 to infinity.',[],'knife'),
 ('I','State the experimental gap in nTtau (x10.5-12 and x27-30, peak convention) beside the Q ratios.',[],'gapq'),
 ('I','Add restored overheads: c_He 8.3%, f_rad 0.35, >= 99.4% bootstrap or inductive current, Q_eng table including 0.8-1.7 at the 675 MW optimum.',[],'overheads'),
 ('I','Correct phase-7 radii for pruning bias (5.6 -> 5.4 m, 4.4 -> 4.2 m) and note the zero-margin windows.',[],'prune'),
 ('I','Add a VoI paragraph with the Monte Carlo probabilities and stated priors.',[],'voi'),
 ('I','M2 section: add the estimability caveat and pre-register B1 (M2 v3).',[],'m2'),
 ('I','sim/m2/sim.py: abort on not sol.success (results unchanged; 0 failures observed).',[],'solcheck'),
 ('I','dbe/: label plasma.py, risk.py and controller.py as placeholders; drop the FractonMemory dependency (E-FR is CUT).',[],'placeholders'),
 ('I','Observatory: add E-EXH, E-HE and E-BURN HOLD claims; narrow E-QEC; state that E-RL C4 is magnetic, tearing and detachment control, not burn control.',[],'claims'),
 # Part II (6)
 ('II','Network-identity paragraph: side-by-side Q is a fusion-weighted harmonic mean; cascades are recirculation; Q_eng does not depend on routing.',[],'netid'),
 ('II','Q_eng ceiling eta_th/f_pump with the elasticity table; Q_eng = 1000 needs pumping <= 0.04% of thermal power and Q_sci >= 4,300-5,500.',[],'qengceil'),
 ('II','Beam inventory with evidence tiers and minimal sets (23 T magnets necessary at ARC size; 2.6 m floor from the inboard build).',[],'inventory'),
 ('II','Seeding caveat: +24% radius on average, and Q = 1000 lost in 8 of 128 stacks.',[],'seeding'),
 ('II','Catalog note for 2610.11080: record the up-to-50% cross section, the 33/50% heating saving and the ~6 kg/day/GW figure with pages; flag the commercial affiliation; keep the REJECT and add no claim unless the user decides otherwise.',[],'catalognote'),
 ('II','Observatory: consider a HOLD claim for plant recirculation (pumping, fixed loads), which now limits Q_eng more than Q_sci does.',[],'recirc'),
]
byt = lambda s: next(i['id'] for i in issues if s in i['title'])
links = {'abstract': [byt('Paper abstract')], 'knife': [byt('knife-edge')], 'gapq': [byt('Gap in Q terms')], 'overheads': [byt('99.4%'), byt('EU-DEMO-class')],
 'prune': [byt('Phase-7 radii')], 'voi': [byt('Monte Carlo odds')], 'm2': [byt('estimability'), byt('Burn control at')], 'solcheck': [byt('M2 plant omits')],
 'placeholders': [byt('dbe/ package')], 'claims': [byt('No claim covers'), byt('E-QEC scope'), byt('E-RL C4')], 'netid': [byt('side-by-side network'), byt('Cascades')],
 'qengceil': [byt('Q_eng is capped')], 'inventory': [byt('23 T magnets'), byt('Inboard shield')], 'seeding': [byt('impurity seeding')],
 'catalognote': [byt('Spin-polarised D-T')], 'recirc': [byt('Plant recirculation')]}
prop = [dict(id=f'PC-{n:02d}', part=p, text=t, status='proposed, awaiting approval', related_issues=links[key]) for n, (p, t, _, key) in enumerate(proposed, 1)]

reg = dict(
  schema_version=1,
  title='Q = 1000 open issues and known limitations register',
  description='Machine-readable list of outstanding issues and known limitations of currently known confinement, exhaust, plant and mathematics, from the two 2026-12-06 studies (Part I Industrial Dossier, Part II Pillar). Not part of the Observatory score; no claim in claims.json is changed by this file.',
  sources=dict(study=S, page='https://cursor.com/canvas/store-f90ab3ff-777d-4783-809d-79bc1994c56f/507aaccf-4262-44ec-8877-81a05e3cca29', part1=P1, part2=P2),
  asOf='2026-12-06',
  categories=cats,
  tiers=['PROVED','SEMANTICALLY UNVERIFIED','CONDITIONAL','OPEN'],
  kinds=['gap','limitation','inconsistency','process'],
  statuses=['open','in-progress','closed','superseded'],
  update_procedure=['Append new issues with the next OI-nnn id; never reuse or renumber an id.',
     'To update an issue, change its fields, set updated to the run date, and append {date, run, change, evidence} to history. Do not delete: close it by setting status to closed or superseded with the evidence in history.',
     'Keep every number traceable: gap.source must name a file and page, or a script in a study folder. Tier changes need the evidence in history.',
     'Proposed paper changes stay status "proposed, awaiting approval" until the user approves; record approval or rejection in the change item, not by silently editing.',
     'Run python research/validate_open_issues.py then python research/render_open_issues.py (rewrites OPEN_ISSUES.md). Observatory daily runs do not read or write this file unless a run explicitly appends to it.'],
  issues=issues,
  proposed_changes=prop,
)
out = os.path.join(ROOT, 'research', 'open_issues.json')
with open(out, 'w', encoding='utf-8') as fh:
    json.dump(reg, fh, indent=2, ensure_ascii=False); fh.write('\n')
print(len(issues), 'issues', len(prop), 'proposed changes')
