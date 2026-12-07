#!/usr/bin/env python3
"""Gate-4 destructive counter-test of phase7 optimise(): its coarse pass looks at every 4th R and refines only the 0.2 m
below the first coarse hit. If feasibility is non-monotone in R, a smaller feasible R could be pruned. Here we evaluate
EVERY R on the grid (0.9-14 m, 0.05 m) and compare the true minimum with optimise()."""
import sys, os, json, numpy as np
sys.path.insert(0, '../phase7'); sys.path.insert(0, '../phase6')
import optimal_size as os7
cfgs = [(3.0, 23.0, 1.0, {}), (3.0, 23.0, 1.0, dict(div=18.4)), (2.5, 23.0, 1.0, {}), (3.0, 11.8, 1.0, {}),
        (3.0, 23.0, 1.2, {}), (3.0, 23.0, 0.85, dict(div=6.0))]
out = []
for A, Bp, H, over in cfgs:
    s = dict(os7.BASE); s.update(over)
    tab = os7.ledger_table('NOMINAL', 1000.0)
    feas = []
    for k in range(0, len(os7.RG), 8):
        chunk = os7.RG[k:k + 8]
        e = os7.evaluate(chunk, A, Bp, H, tab, s, os7.CASES['NOMINAL'], 1000.0, os7.ALL)
        feas += list(e['ok'].reshape(len(chunk), -1).any(axis=1))
    feas = np.array(feas)
    Rtrue = float(os7.RG[np.argmax(feas)]) if feas.any() else None
    d = os7.optimise(A, Bp, H, 1000.0, **over)
    # monotonicity: any infeasible R above the first feasible one?
    nonmono = bool(feas.any() and (~feas[np.argmax(feas):]).any())
    out.append(dict(A=A, Bpeak=Bp, H=H, over=over, R_exhaustive=Rtrue, R_optimise=None if d is None else d['R'],
                    nonmonotone_above_first=nonmono))
    print(out[-1], flush=True)
json.dump(out, open('prune_check.json', 'w'), indent=1)
