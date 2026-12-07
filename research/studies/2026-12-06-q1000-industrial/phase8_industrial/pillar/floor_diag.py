#!/usr/bin/env python3
"""Why does R_min stop near 2.6 m with all beams on? At each R below the floor, drop one constraint (or relax a grid
bound) and test feasibility. Also: SEED effect where both seeded and unseeded stacks are feasible. Output floor_diag.json"""
import json, os, sys, numpy as np
import beams_stack as bs
os7 = bs.os7
for rho in (3.0, 5.0):
    for pol in (1.0, 1.5):
        for seed in (0, 1): bs.register(rho, pol, seed)
c = bs.case_name(3.0, 1.5, 0)
tab = os7.ledger_table(c, 1000.0); case = os7.CASES[c]
out = {}
base_cons = ('beta', 'div')                                 # NOLH on
for R in (2.0, 2.3, 2.5, 2.55):
    row = {}
    for label, cons, over in [('all', base_cons, {}),
                              ('drop beta', ('div',), {}),
                              ('drop div', ('beta',), {}),
                              ('betaN 3.5', base_cons, dict(betaN=3.5)),
                              ('fG 1.0', base_cons, dict(fG=1.0)),
                              ('inboard 0.6 m', base_cons, 'D06')]:
        s = dict(os7.BASE); s.update(dict(div=18.4, LH=False, nmin=False))
        if over == 'D06':
            old = os7.D_INBOARD; os7.D_INBOARD = 0.6
        else:
            s.update(over)
        e = os7.evaluate(np.array([R]), 2.5, 23.0, 1.2, tab, s, case, 1000.0, cons)
        if over == 'D06': os7.D_INBOARD = old
        ok = e['ok'][0]
        conf = np.where(np.isfinite(e['margins']['conf'][0]), e['margins']['conf'][0], 0)
        row[label] = dict(feasible=bool(ok.any()), best_conf_margin=float(conf.max()))
    out[f'R{R}'] = row
# SEED conflict: ln R(with SEED) - ln R(without) over all stacks where both are feasible
D = json.load(open(os.path.join(bs.HERE, 'beams_stack.json')))
Rm = {tuple(r['bits']): r['R'] for r in D['results']}
k = bs.BEAMS.index('SEED'); diffs = []; rescued = 0; lost = 0
for bits, R0 in Rm.items():
    if bits[k] == 0:
        b1 = list(bits); b1[k] = 1; R1 = Rm[tuple(b1)]
        if R0 and R1: diffs.append(np.log(R1 / R0))
        elif R0 and not R1: lost += 1
out['SEED_dlnR_when_both_feasible'] = dict(n=len(diffs), mean=float(np.mean(diffs)), min=float(np.min(diffs)), max=float(np.max(diffs)),
                                         mean_pct=float(100 * (np.exp(np.mean(diffs)) - 1)))
out['SEED_makes_infeasible_count'] = lost
json.dump(out, open(os.path.join(bs.HERE, 'floor_diag.json'), 'w'), indent=1)
print(json.dumps(out, indent=1))
