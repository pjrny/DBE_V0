#!/usr/bin/env python3
"""Phase-1 boundary restoration + canonical reduction for the Q=1000 headline. Pure arithmetic on cited inputs.
Every input carries its source (file + page) or is labelled OURS. Output: ledger_restored.json
"""
import json, math, sys, os
sys.path.insert(0, '../phase7'); sys.path.insert(0, '../phase6')
R = {}
# ---------- A. canonical reduction: Q <-> ignition margin x = nTtau/nTtau_ign = Q/(Q+5)  (paper Eq.; Wurzel&Hsu Eq.3 form)
Qf = lambda x: math.inf if x >= 1 else 5 * x / (1 - x)
x1000 = 1000 / 1005
R['A_knife_edge'] = dict(x_at_Q1000=x1000, ignition_margin_pct=100 * (1 - x1000), dlnQ_dlnx=(1000 + 5) / 5,
    P_aux_over_P_alpha=5 / 1000,
    Q_if_tau_minus_1pct=Qf(x1000 * 0.99), Q_if_tau_plus_1pct=Qf(x1000 * 1.01),
    Q_if_tau_minus_15pct=Qf(x1000 * 0.85), Q_if_tau_minus_5pct=Qf(x1000 * 0.95),
    note='x is the fraction of ignition nTtau at fixed T; IPB98 RMS ~15% (phase7 caveat 2) => a-priori Q is unknowable '
         'between ~28 and infinity; Q=1000 is a CONTROL set-point (P_aux/P_alpha = 1/200), not a design output')
# ---------- B. Q_eng with restored plant loads
M, eta_th, eta_H = 1.27, 0.375, 0.40          # Kembleton 2022 FED 178:113080, sources/kembleton.txt p5
recirc_DEMO = (300.0, 500.0)                  # MW_e, Ciattaglia 2019, sources/ciat.txt p7
P_HCD_e_DEMO = 125.0                          # MW_e to couple 50 MW heating at 40% (Kembleton p5)
base = (recirc_DEMO[0] - P_HCD_e_DEMO, recirc_DEMO[1] - P_HCD_e_DEMO)   # non-H&CD plant loads, OURS (subtraction)
def qeng(Pfus, Qsci, Pbase):
    Paux = Pfus / Qsci
    Pgross = eta_th * ((0.8 * M + 0.2) * Pfus + Paux)
    Prec = Paux / eta_H + Pbase
    return Pgross / Prec, Pgross, Prec
rows = []
for Pfus in (2000.0, 675.0):     # 2 GW: Kembleton p2 ('close to 2GW'); 675 MW: phase7 A=3, 23 T Q=1000 optimum (rerun here)
    for Qs in (10, 50, 1000, 1e12):
        for Pb in base:
            q, g, r = qeng(Pfus, Qs, Pb)
            rows.append(dict(Pfus=Pfus, Qsci=Qs, Pbase=Pb, Qeng=q, Pgross=g, Precirc=r))
R['B_Qeng'] = dict(inputs=dict(M=M, eta_th=eta_th, eta_H=eta_H, recirc_DEMO=recirc_DEMO, P_base_range=base), rows=rows)
for Pfus in (2000.0, 675.0):
    g = eta_th * (0.8 * M + 0.2) * Pfus
    R['B_Qeng'][f'Pbase_needed_for_Qeng1000_at_Pfus{int(Pfus)}'] = g / 1000
    R['B_Qeng'][f'gap_factor_vs_DEMO_base_at_Pfus{int(Pfus)}'] = [b / (g / 1000) for b in base]
# ---------- C. steady-state current drive budget at Q=1000 (formula only; gamma_CD left symbolic)
import optimal_size as os7
d = os7.optimise(3.0, 23.0, 1.0, 1000.0)
Paux = d['Pfus'] / 1000
I_cd_per_gamma = Paux * 1e6 / (d['n20'] * d['R']) / 1e6     # MA per unit gamma_20 [1e20 A W^-1 m^-2]
R['C_current_drive'] = dict(opt=dict(R=d['R'], B0=d['B0'], I_MA=d['I'], n20=d['n20'], Pfus=d['Pfus'], q95=d['q95'], fG=d['fG'],
    T=d['T'], W_MJ=d['W_MJ'], Psep=d['Psep'], PLH=d['PLH'], div=d['div'], Prad=d['Prad'], Palpha=d['Palpha']),
    P_aux_MW=Paux, I_CD_max_MA_per_unit_gamma20=I_cd_per_gamma,
    required_noninductive_fraction_if_gamma20_is_1=1 - I_cd_per_gamma / d['I'],
    note='I_CD = gamma_20 * P_CD /(n20 R). Even at gamma_20 = 1 the whole Q=1000 heating budget drives this many MA; '
         'the rest of I_p must be bootstrap or inductive (pulsed). OURS arithmetic.')
# ---------- D. core radiation required by the divertor rule at the optimum (restored overhead)
Pheat = d['Palpha'] * (1 - 0.005) + Paux
R['D_core_radiation'] = dict(P_heat=Pheat, P_rad_core=d['Prad'], f_rad=d['Prad'] / Pheat, Psep=d['Psep'],
    Psep_over_PLH=d['Psep'] / d['PLH'], div_metric=d['div'],
    note='At the optimum both the L-H floor (Psep>=1.1 PLH) and the divertor ceiling bind; the window between them is the design.')
# ---------- E. experimental gap (Wurzel & Hsu 2505.03834v6)
best = dict(JT60U_E31872_peak=5.6e20, JET_99972_peak=2.2e20)       # p6 table (n_i0 T_i0 tau_E*), keV s m^-3
need_peak = (5.9e21, 6.7e21)                                        # phase6 BEST/NOMINAL peak convention (main.tex l.217)
R['E_gap'] = dict(best_mcf=best, need_peak=need_peak,
    factor_JT60U=[n / best['JT60U_E31872_peak'] for n in need_peak], factor_JET2021=[n / best['JET_99972_peak'] for n in need_peak],
    Qsci_best_MCF=0.63, Qsci_best_MCF_src='W&H Table p9, JET 42976 (1997)', Qsci_best_ICF=4.13, Qsci_best_ICF_src='W&H p3/p9, NIF N250406',
    Q_factor_MCF=1000 / 0.63, Q_factor_ICF=1000 / 4.13,
    note='The Q gap looks like ~3 orders but the confinement gap is ~1 order: near ignition Q diverges. Gap must be stated in nTtau.')
# ---------- F. Bus C laser-assisted tunnelling
R['F_busC'] = dict(required_W_cm2=(1e27, 1e29), enhancement=(0.07, 0.70), src='PhysRevC.110.034614 abstract p1',
    demonstrated_W_cm2=1e22, demo_src='ZEUS 103107_1_5.0283440 p2 ("focused intensities exceeding 10^22 W/cm2")',
    orders_short=(math.log10(1e27 / 1e22), math.log10(1e29 / 1e22)))
# ---------- G. non-thermal ICRH enhancement at high gain
R['G_icrh'] = dict(enhancement_SPARC_PRD=0.007, src='062503_1_5.0204671 p6 ("fusion rate enhancement of only 0.7%")')
json.dump(R, open('ledger_restored.json', 'w'), indent=1, default=float)
print(json.dumps(R, indent=1, default=float))
