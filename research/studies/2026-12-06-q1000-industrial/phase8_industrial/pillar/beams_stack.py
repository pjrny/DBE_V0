#!/usr/bin/env python3
"""Beam-stack factorial for Q_sci = 1000 (Part II, Phase 2/4).
Solver: phase7 optimal_size.evaluate() + phase6 ledger (NOMINAL ITER-like case), but with an EXHAUSTIVE ascending R scan
(fixes the 0.2 m coarse-pass pruning bias found in Part I). Output: minimum major radius R_min [m] for Q_sci = 1000.

Eight binary beams (baseline -> beam level). Every level is either sourced (file + page) or labelled OURS.
  HTS  : B_peak 11.8 T (ITER-class Nb3Sn, phase7 case) -> 23 T (ARC design B_max 23 T, Sorbom 2015 Table 1 p4;
         SPARC TFMC demonstrated 20.1 T, TFMC paper p1)
  H    : H98 1.0 -> 1.2 (OURS illustrative; ARC design assumes 1.8, Sorbom Table 1 p4; IPB98 scatter ~15%)
  DIV  : divertor limit P_sep B/(q95 A R) 9.2 -> 18.4 MW T/m (x2, OURS illustrative; 9.2 from Federici 2024 p6)
  RHO  : helium exhaust rho* = tau_He*/tau_E 5 -> 3 (OURS; Nevins 1998 p5 tabulates DT ignition at rho* 0, 5, 10)
  POL  : spin-polarised D-T, reactivity x1.5 (Parisi arXiv 2610.11080 p1: 'up to 50%'; full polarisation, OURS assumes
         the whole fuel inventory polarised and no depolarisation)
  NOLH : no L-H power floor and no low-density limit (stand-in for a threshold-free L-mode regime such as negative
         triangularity, Federici 2024 p5 'quite speculative'; H98 then means confinement relative to IPB98)
  A25  : aspect ratio 3.0 -> 2.5
  SEED : core argon 0.12% -> 0.30% (phase7 case NOMINAL+Ar3e-3): more core radiation (detachment-style seeding)
Outputs: beams_stack.json (all 256 combinations), printed summary.
"""
import sys, os, json, time, itertools
import numpy as np
from dataclasses import replace
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'phase7')); sys.path.insert(0, os.path.join(HERE, '..', '..', 'phase6'))
import optimal_size as os7, qledger_stress as ql
os7.HERE = HERE                      # ledger cache -> pillar/cache (phase7 cache copied in, not modified)
BEAMS = ['HTS', 'H', 'DIV', 'RHO', 'POL', 'NOLH', 'A25', 'SEED']
Q = 1000.0
_orig_sv = ql.sigmav_dt

def case_name(rho, pol, seed):
    return f'B_rho{rho:g}_pol{pol:g}_seed{int(seed)}'

def register(rho, pol, seed):
    n = case_name(rho, pol, seed)
    imp = {'Be': 0.02, 'Ar': 0.003 if seed else 0.0012}
    os7.CASES[n] = replace(ql.NOMINAL, name=n, rho_star=rho, imp=imp)
    return n

def build_ledger(args):
    rho, pol, seed = args
    n = register(rho, pol, seed)
    ql.sigmav_dt = (lambda T, k=pol: k * _orig_sv(T))
    t = os7.ledger_table(n, Q)
    ql.sigmav_dt = _orig_sv
    return n, int(np.isfinite(t['nTt']).sum())

def minR(A, Bp, H, cname, cons, over):
    s = dict(os7.BASE); s.update(over)
    case = os7.CASES[cname]; tab = os7.ledger_table(cname, Q)
    RG = os7.RG
    for k in range(0, len(RG), 6):
        ch = RG[k:k + 6]
        e = os7.evaluate(ch, A, Bp, H, tab, s, case, Q, cons)
        f = e['ok'].reshape(len(ch), -1).any(axis=1)
        if f.any():
            i = int(np.argmax(f)); ok = e['ok'][i]
            Pf = np.where(ok, e['Pfus'][i], np.inf); j = np.unravel_index(np.argmin(Pf), Pf.shape)
            g = lambda key: float(e[key][i][j])
            return dict(R=float(ch[i]), B0=g('B0'), Pfus=g('Pfus'), T=g('T'), I=g('I'), fG=g('fG'), Psep=g('Psep'),
                        Prad=g('Prad'), cHe=g('cHe'), W_MJ=g('W_MJ'), n_ok=int(ok.sum()))
    return None

def job(bits):
    on = dict(zip(BEAMS, bits))
    for rho in (3.0, 5.0):
        for pol in (1.0, 1.5):
            for seed in (0, 1): register(rho, pol, seed)
    cname = case_name(3.0 if on['RHO'] else 5.0, 1.5 if on['POL'] else 1.0, on['SEED'])
    A = 2.5 if on['A25'] else 3.0
    Bp = 23.0 if on['HTS'] else 11.8
    H = 1.2 if on['H'] else 1.0
    over = dict(div=18.4 if on['DIV'] else 9.2)
    cons = ('beta', 'div') if on['NOLH'] else os7.ALL
    if on['NOLH']: over.update(LH=False, nmin=False)
    d = minR(A, Bp, H, cname, cons, over)
    return dict(bits=list(bits), on=[b for b in BEAMS if on[b]], R=None if d is None else d['R'], detail=d)

if __name__ == '__main__':
    t0 = time.time()
    combos = [(r, p, s) for r in (3.0, 5.0) for p in (1.0, 1.5) for s in (0, 1)]
    with Pool(8) as pool:
        print(pool.map(build_ledger, combos), time.time() - t0, flush=True)
        res = pool.map(job, list(itertools.product((0, 1), repeat=len(BEAMS))), chunksize=2)
    json.dump(dict(doc=__doc__, beams=BEAMS, Q=Q, results=res, secs=time.time() - t0),
              open(os.path.join(HERE, 'beams_stack.json'), 'w'), indent=1)
    base = next(r for r in res if not any(r['bits']))
    print('baseline', base['R'], base['detail'])
    for r in sorted(res, key=lambda r: (r['R'] or 99))[:12]: print(r['on'], r['R'])
    print('secs', time.time() - t0)
