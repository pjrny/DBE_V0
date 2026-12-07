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
