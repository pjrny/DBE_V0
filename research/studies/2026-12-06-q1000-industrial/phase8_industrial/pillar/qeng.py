#!/usr/bin/env python3
"""Plant (Q_eng) ledger for Part II. Q_eng = P_gross / P_recirc.
  P_th    = M*0.8*P_f + 0.2*P_f + P_aux            (neutrons multiplied in blanket; alphas + aux end up as heat)
  P_gross = eta_th*(P_th - P_dec) + eta_dec*P_dec   (P_dec = charged exhaust sent to a direct converter, <= P_sep)
  P_recirc= P_aux/eta_H + f_pump*P_th + F_other
Sourced inputs: M 1.27, eta_th 0.375, eta_H 0.40, 125 MW_e for 50 MW coupled, pumping ~10% of total thermal power (He
coolant), ~450 MW steady electrical during a pulse, 500 MW net target  (Kembleton 2022 p5).  ARC: P_f 525, P_th 708,
eta 0.40 (Brayton ~40% at 900 K), 46% at 1100 K, LHCD 25 + ICRF 13.6 MW, Qe 3.0 (Sorbom 2015 p3-p4; Qe there is the
fusion power core only, 'the Qe of the entire power plant will be lower', p3).  Direct converter 48% measured on a
mirror end-loss beam (Barr & Moir 1983 p1).  Everything else is labelled OURS.
Output: qeng.json
"""
import json, os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))

def ledger(Pf, Q, M=1.27, eta_th=0.375, eta_H=0.40, f_pump=0.10, F=0.0, P_dec=0.0, eta_dec=0.48):
    Paux = Pf / Q if np.isfinite(Q) else 0.0
    Pth = M * 0.8 * Pf + 0.2 * Pf + Paux
    Pg = eta_th * (Pth - P_dec) + eta_dec * P_dec
    Pr = Paux / eta_H + f_pump * Pth + F
    return dict(Pth=Pth, Pgross=Pg, Precirc=Pr, Pnet=Pg - Pr, Qeng=Pg / Pr if Pr > 0 else float('inf'))

if __name__ == '__main__':
    out = {}
    # 1. DEMO calibration (Pf 2 GW, 50 MW coupled heating => Q_sci 40)
    d = ledger(2000, 40)
    F_other = 450 - 125 - 0.10 * d['Pth']          # OURS: residual of Kembleton's ~450 MW after H&CD and pumping
    d = ledger(2000, 40, F=F_other)
    out['demo_check'] = dict(Pth=d['Pth'], Pgross=d['Pgross'], Precirc=d['Precirc'], Pnet=d['Pnet'], Qeng=d['Qeng'],
                             F_other_inferred=F_other, note='Kembleton target 500 MW net (p5); residual F_other is OURS')
    # 2. ARC-derived blanket multiplication (OURS arithmetic on Sorbom Table 1 p4)
    M_arc = (708 - 0.2 * 525 - 38.6) / (0.8 * 525)
    out['M_arc_derived'] = M_arc
    out['arc_Qsci'] = 525 / 38.6
    # 3. Q_eng versus Q_sci for plant configurations
    Qs = [10, 30, 100, 300, 1000, 3000, np.inf]
    cfg = {
      'DEMO-like (eta .375, M 1.27, pump 10%, F inferred)': dict(F=F_other),
      'DEMO-like, F shared to 0 (network limit)': dict(F=0.0),
      'ARC thermal (eta .46, M 1.34), pump 10%, F 0': dict(eta_th=0.46, M=M_arc, F=0.0),
      'ARC thermal, pump 5% (OURS hypothetical), F 0': dict(eta_th=0.46, M=M_arc, f_pump=0.05, F=0.0),
      'ARC thermal, pump 1% (OURS hypothetical), F 0': dict(eta_th=0.46, M=M_arc, f_pump=0.01, F=0.0),
      'no pumping, no F (H&CD only)': dict(f_pump=0.0, F=0.0),
    }
    out['curves'] = {k: {str(q): ledger(2000, q, **v)['Qeng'] for q in Qs} for k, v in cfg.items()}
    # 4. ceilings: Q_sci -> inf, F -> 0  =>  Q_eng -> eta_th / f_pump (P_dec = 0)
    out['ceiling_eta_over_fpump'] = {f'eta{e}_pump{p}': e / p for e in (0.375, 0.46) for p in (0.10, 0.05, 0.02, 0.01)}
    # H&CD-only bound (f_pump = F = 0): Q_eng = eta_th*eta_H*(M*0.8*Q + 0.2*Q + 1)
    for M in (1.27, M_arc):
        for e in (0.375, 0.46):
            out.setdefault('Qsci_needed_for_Qeng1000_HCD_only', {})[f'M{M:.2f}_eta{e}'] = (1000 / (e * 0.40) - 1) / (M * 0.8 + 0.2)
    # requirement for Q_eng=1000 when ignited: f_pump <= eta_th/1000 ; F <= P_gross/1000 - f_pump*P_th
    out['fpump_needed_Qeng1000'] = {str(e): e / 1000 for e in (0.375, 0.46)}
    # 5. direct conversion of charged exhaust: P_dec = P_sep. At the Part-I Q=1000 optimum P_sep = 88 MW of P_f 675 MW.
    a = ledger(675, 1000, F=0.0); b = ledger(675, 1000, F=0.0, P_dec=88.0)
    out['DEC_on_Psep_675MW'] = dict(Qeng_without=a['Qeng'], Qeng_with=b['Qeng'], gain_pct=100 * (b['Qeng'] / a['Qeng'] - 1))
    # 6. elasticities of Q_eng at DEMO-like point, Q_sci=1000
    base = dict(M=1.27, eta_th=0.375, eta_H=0.40, f_pump=0.10, F=F_other)
    q0 = ledger(2000, 1000, **base)['Qeng']; el = {}
    for k in base:
        v = dict(base); v[k] = base[k] * 1.01
        el[k] = (np.log(ledger(2000, 1000, **v)['Qeng']) - np.log(q0)) / np.log(1.01)
    el['Q_sci'] = (np.log(ledger(2000, 1010, **base)['Qeng']) - np.log(q0)) / np.log(1.01)
    out['elasticity_at_Qsci1000'] = el; out['Qeng_at_Qsci1000_demo'] = q0
    json.dump(out, open(os.path.join(HERE, 'qeng.json'), 'w'), indent=1, default=float)
    print(json.dumps(out, indent=1, default=float))
