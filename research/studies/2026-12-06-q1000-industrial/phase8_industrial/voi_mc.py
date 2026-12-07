#!/usr/bin/env python3
"""Phase 8 (Phase-4 of the protocol): Value-of-Information / decision-flip analysis for the Q_sci=1000 minimum machine.

Solver: phase7/optimal_size.py optimise() (0-D, NOMINAL ITER-like ledger, IPB98(y,2), Greenwald, Troyon-form beta,
EU-DEMO divertor figure of merit, Martin-2008 L-H floor, Ryter low-density branch). This script does NOT change physics;
it samples uncertain inputs and records the minimum major radius R_min and two binary decisions:
   D_ITER : Q=1000 feasible at R <= 6.2 m (ITER major radius)     D_ARC : feasible at R <= 3.3 m (ARC major radius)
Priors (every one labelled):
   H98      lognormal(0, 0.15)    IPB98(y,2) ~15% RMS scatter (as stated in phase7/optimal_size.md caveat 2)
   m_LH     lognormal(0, 0.308)   Martin 2008 RMS 30.8% (phase7 table)  -> enters as f_LH = 1.1*m_LH
   div      log-uniform[6.0,18.4] MW T/m: 6.0 Coleman 2025 (re-attachment), 9.2 EU-DEMO, 18.4 = OUR illustrative x2
   betaN    uniform[2.6,3.5]      design value / sensitivity value used in phase7 (OUR range)
   fGmax    uniform[0.85,1.0]     OUR range (Greenwald 0.85 ITER-like; 1.0 = at the limit)
   D_in     uniform[0.70,1.00] m  OUR range around the ARC-calibrated 0.85 m inboard build
Fixed: A=3, B_peak=23 T (REBCO/ARC design value), Q=1000, NOMINAL ledger. A second run uses B_peak=11.8 T.
Seeds fixed (rng 20261206). Output: voi_mc_results.json
"""
import sys, os, json, time
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'phase7')); sys.path.insert(0, os.path.join(HERE, '..', 'phase6'))
import optimal_size as os7

def draw(n, rng):
    return dict(H=np.exp(rng.normal(0, 0.15, n)), mLH=np.exp(rng.normal(0, 0.308, n)),
                div=np.exp(rng.uniform(np.log(6.0), np.log(18.4), n)), betaN=rng.uniform(2.6, 3.5, n),
                fG=rng.uniform(0.85, 1.0, n), Din=rng.uniform(0.70, 1.00, n))

def run_one(args):
    Bpeak, Q, s = args
    os7.D_INBOARD = s['Din']
    d = os7.optimise(3.0, Bpeak, s['H'], Q, div=s['div'], fLH=1.1 * s['mLH'], betaN=s['betaN'], fG=s['fG'])
    return None if d is None else dict(R=d['R'], B0=d['B0'], Pfus=d['Pfus'], fG=d['fG'], div=d['div'], q95=d['q95'])

def main(n=320, Bpeaks=(23.0, 11.8), Q=1000.0):
    rng = np.random.default_rng(20261206)
    S = draw(n, rng)
    out = dict(n=n, Q=Q, priors=__doc__, runs={})
    os7.ledger_table('NOMINAL', Q)
    for Bp in Bpeaks:
        t0 = time.time()
        samples = [{k: float(v[i]) for k, v in S.items()} for i in range(n)]
        with Pool(7) as p:
            res = p.map(run_one, [(Bp, Q, s) for s in samples])
        R = np.array([r['R'] if r else np.inf for r in res])
        out['runs'][str(Bp)] = dict(samples=samples, results=res, R=R.tolist(), secs=time.time() - t0)
        print(Bp, 'done', time.time() - t0, 'median R', np.median(R), flush=True)
        json.dump(out, open(os.path.join(HERE, 'voi_mc_results.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
