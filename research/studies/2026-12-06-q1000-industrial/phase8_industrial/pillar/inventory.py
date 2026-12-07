#!/usr/bin/env python3
"""Beam (method) inventory for the Q=1000 pillar. Every lever is (file + page) or a script in this folder.
Evidence tiers: E1 hardware at reactor-relevant level | E2 hardware, sub-scale or partial | E3 simulation/design only |
E4 concept/theory or needs orders of magnitude beyond demonstrated | E0 no source in corpus/catalog (not quantified).
Outputs inventory.json and inventory_table.md"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
I = [
 # family, beam, mechanism, ledger term, lever, tier, source
 ('Core', 'Better confinement (H98 1.0 -> 1.2)', 'plasma holds heat longer', 'tau_E -> x (Q_sci)', 'R_min 6.7 -> 5.3 m; ARC design assumes H98 1.8', 'E2', 'beams_stack.py; Sorbom 2015 p4'),
 ('Core', 'High-field HTS magnets (11.8 -> 23 T)', 'stronger field allows denser, better-confined plasma in a smaller machine', 'B -> n, beta, tau_E', 'alone 6.7 -> 6.7 m (exhaust binds); with x2 divertor 4.2 m; SPARC coil 20.1 T demonstrated', 'E2', 'beams_stack.py; TFMC p1; Federici 2024 p6'),
 ('Core', 'Lower aspect ratio (A 3 -> 2.5)', 'fatter torus for the same size', 'geometry -> I_p, tau_E', 'R_min 6.7 -> 5.7 m; A 2.6-4.1 no show-stopper', 'E2', 'beams_stack.py; Kembleton p3'),
 ('Core', 'Threshold-free L-mode (negative triangularity stand-in)', 'remove the H-mode power floor', 'exhaust window lower edge', 'alone 6.7 -> 6.15 m; with HTS 3.85 m; "quite speculative"', 'E3', 'beams_stack.py; Federici 2024 p5'),
 ('Core', 'Profile / gradient shaping (density peaking 0.45 -> 0.9)', 'more fuel in the hot centre', 'reactivity profile', 'R_min 6.7 -> 6.1 m (OURS level); core impurity accumulation not modelled', 'E2', 'gradient_beam.py; NOMINAL fit Kovari 2014 via phase6'),
 ('Core', 'Hot-ion mode (T_i > T_e)', 'put heat into ions that fuse', 'reactivity at fixed pressure', 'ST40 T_i 9.6 keV; not modelled (0-D assumes T_i = T_e)', 'E2', 'McNamara 2024 p2'),
 ('Fuel', 'Spin-polarised D-T', 'aligned nuclear spins fuse more often', 'reactivity <sigma v>', 'cross-section up to +50%; R_min 6.7 -> 5.05 m; heating saved 33% at Q 5, 50% at Q 8.5; ~6 kg/day per GW continuous', 'E4', 'Parisi 2610.11080 p1, p2, p4; beams_stack.py'),
 ('Fuel', 'Advanced fuels (D-3He, catalysed D-D, p-11B)', 'fewer neutrons, more charged products', 'reactivity, radiation', 'ignition triple product D-3He 2.4e23 (49x DT at rho* 5); cat-DD 1.1e23, no ignition with impurities; p-11B Q < 3', 'E3', 'Nevins 1998 p2, p4, p5'),
 ('Fuel', 'Non-thermal enhancement (ICRH fast ions)', 'fast tail fuses more', 'reactivity', '+0.7% fusion in SPARC PRD', 'E3', '062503 p6'),
 ('Fuel', 'Laser-assisted cross sections', 'strong fields help nuclei tunnel', 'reactivity', '+7-70% needs 1e27-1e29 W/cm2, 5-7 orders above ZEUS 1e22', 'E4', 'PRC 110 034614 p1; ZEUS p2; 2204.08667'),
 ('Fuel', 'Alpha channeling', 'route alpha energy to waves/ions', 'alpha heating split', 'no source in corpus or catalog', 'E0', '-'),
 ('Exhaust', 'Stronger divertor (x2 EU-DEMO)', 'divertor survives more heat per size', 'exhaust window upper edge', 'alone 6.7 -> 6.0 m; with HTS 4.2 m', 'E3', 'beams_stack.py; Federici 2024 p6'),
 ('Exhaust', 'Strike-point sweeping', 'spread heat over more surface', 'transient heat load', 'ELM temperature rise cut x3', 'E2', 'Horacek 2022'),
 ('Exhaust', 'Detachment feedback control', 'keep the divertor plasma cold and detached', 'divertor protection', 'DIII-D control within 2%', 'E1', 'Chen 2026 NF'),
 ('Exhaust', 'Impurity seeding (core Ar 0.12% -> 0.30%)', 'radiate power before it reaches the divertor', 'core radiation (Q_sci ledger)', 'R_min +24% on average; Q=1000 lost in 8 of 128 stacks, incl. the baseline', 'E1', 'beams_stack.py; floor_diag.py'),
 ('Exhaust', 'Helium-ash pumping (rho* 5 -> 3)', 'remove spent fuel faster', 'ash dilution c_He', 'R_min 6.7 -> 5.9 m; DT ignition 3.0e21 (no ash), 4.9e21 (rho* 5), 8.5e21 (rho* 10)', 'E2', 'beams_stack.py; Nevins 1998 p5'),
 ('Exhaust', 'Low alpha losses', 'keep alphas in to heat', 'alpha heating', 'stellarator design ~0.8% alpha energy loss (NOMINAL tokamak 0.5%)', 'E3', 'Stellaris p5'),
 ('Control', 'Burn control (model-based / CBF / RL)', 'hold the plasma at 1/200 heating ratio', 'P_aux/P_alpha (holds Q)', 'M2 sim FAIL (RL) / PARTIAL (hybrid); funnel controller benchmarked at Q 10', 'E3', 'Part I M2; 2611.32647 p5'),
 ('Control', 'Magnetic shape control by RL', 'learned controller shapes the plasma', 'operating window', 'TCV hardware', 'E1', 'Degrave 2022'),
 ('Control', 'Tearing-mode avoidance by RL', 'avoid disruptive instabilities', 'availability, beta', 'DIII-D hardware', 'E1', 'Seo 2024'),
 ('Control', 'Fast inference hardware', 'react in microseconds', 'control latency', '3.6 us CPU, 28 us A100 at p99', 'E2', '2610.00845v2 p1'),
 ('Control', 'Depolarising wave as burn brake', 'switch reactivity down fast', 'P_alpha actuator', 'faster than transport; no hardware', 'E4', 'Parisi 2610.11080 p1'),
 ('Current', 'Helicon current drive', 'efficient RF current drive', 'P_aux / P_recirc', 'first MW-level evidence; efficiency not stated in abstract', 'E2', '2609.12474 p1'),
 ('Current', 'Bootstrap / pulsed operation', 'plasma drives its own current', 'P_aux for current', '>= 99.4% bootstrap or inductive needed at Q 1000', 'E2', 'Part I ledger_restored.py'),
 ('Current', 'Stellarator (no current drive)', 'coils, not plasma current, confine', 'P_recirc, disruptions', 'no current drive, no current-driven disruptions; ~2700 MW design', 'E3', 'Stellaris p2-p3'),
 ('Plant', 'Heating wall-plug efficiency (0.40)', 'less electricity per watt of heating', 'P_aux/eta_H', 'elasticity of Q_eng 0.015 at Q_sci 1000', 'E1', 'Kembleton p5; qeng.py'),
 ('Plant', 'Blanket energy multiplication (1.27 -> 1.34)', 'neutron reactions add heat', 'M', 'elasticity 0.21', 'E3', 'Kembleton p5; Sorbom p4 (OURS arithmetic); qeng.py'),
 ('Plant', 'Hotter thermal cycle (37.5% -> 46%)', 'Brayton cycle at 1100 K blanket outlet', 'eta_th', 'elasticity 1.0; ARC Qe 3.0 -> 3.5', 'E3', 'Kembleton p5; Sorbom p3; qeng.py'),
 ('Plant', 'Lower coolant pumping (10% of thermal)', 'less power to move coolant', 'f_pump (P_recirc)', 'elasticity -0.75; ceiling Q_eng = eta_th/f_pump = 3.75', 'E3', 'Kembleton p5; qeng.py'),
 ('Plant', 'Lower fixed loads (cryo, tritium, buildings)', 'smaller house load', 'F (P_recirc)', 'inferred 77 MW for EU-DEMO (OURS); elasticity -0.24', 'E3', 'Kembleton p5; qeng.py'),
 ('Plant', 'Direct energy conversion', 'turn charged exhaust straight into electricity', 'eta on P_sep', '48% measured on a mirror beam; +3% Q_eng at the Q=1000 optimum', 'E2', 'Barr & Moir 1983 p1; qeng.py'),
 ('Grid', 'Pulsed-power storage / grid integration', 'buffer the pulse cycle', 'time-averaged P_recirc', 'ITER converters 1.8 GVA; DEMO recirc 300-500 MW, on-site storage proposed', 'E2', 'p231 p1; Ciattaglia p7; network.py'),
 ('Grid', 'Waste-heat and grid-stress management', 'use low-grade heat; avoid heatwave bottlenecks', 'none in Q ledgers', 'not a Q lever (data-centre and grid studies)', 'E3', '2607.26324; s41560-026-02151-1'),
 ('Network', 'Many nodes side by side', 'add machines together', 'none (averaging)', 'network Q = P_f-weighted harmonic mean of node Q', 'proved', 'network.py N1'),
 ('Network', 'Cascades (node output heats next node)', 'recirculate output as input', 'P_recirc relabelled', 'Q_eng unchanged by routing (2.180 vs 2.180)', 'proved', 'network.py N2'),
 ('Network', 'Shared balance of plant', 'one site pays fixed loads once', 'F', 'never exceeds one plant of equal total power', 'E3', 'network.py N3'),
]
cols = ['family', 'beam', 'mechanism', 'term', 'lever', 'tier', 'source']
J = [dict(zip(cols, r)) for r in I]
json.dump(J, open(os.path.join(HERE, 'inventory.json'), 'w'), indent=1)
md = ['| # | family | beam | moves | lever (sourced or computed) | tier | source |', '|---|---|---|---|---|---|---|']
for k, r in enumerate(J, 1):
    md.append(f"| {k} | {r['family']} | {r['beam']} | {r['term']} | {r['lever']} | {r['tier']} | {r['source']} |")
open(os.path.join(HERE, 'inventory_table.md'), 'w').write('\n'.join(md) + '\n')
from collections import Counter
print(len(J), Counter(r['tier'] for r in J))
