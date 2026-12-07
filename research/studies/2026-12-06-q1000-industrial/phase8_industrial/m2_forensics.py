#!/usr/bin/env python3
"""Phase-1/3/5 forensics on sim/m2 (read-only use of the M2 code; nothing in sim/m2 is modified).
 (1) Gate-5 check: recompute the exact McNemar p-values of the headline verdict from results/episodes_fixed_main.csv.
 (2) Gate-1 'wrong-object success' check: sim.Plant.step() calls solve_ivp but never checks sol.success and then floors
     densities at 1e12 m^-3. We wrap solve_ivp to count integrator failures and count floor activations.
 (3) Gate-4 determinism: re-run classical controllers on headline seeds and compare with the stored CSV.
"""
import sys, os, json, math
import numpy as np, pandas as pd
M2 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sim', 'm2')
sys.path.insert(0, M2); os.chdir(M2)
from scipy.stats import binomtest
import sim as S
from model import Params, design_point
from dataclasses import replace
import evaluate as E
from metrics import episode_metrics, R_TARGET

out = {}
# (1) McNemar recompute
df = pd.read_csv('results/episodes_fixed_main.csv')
df['success'] = df['in_window'] & (df['ratio'] <= R_TARGET)
piv = df.pivot_table(index='seed', columns='controller', values='success', aggfunc='first')
def mcn(a, b):
    b10 = int((a & ~b).sum()); b01 = int((~a & b).sum()); n = b10 + b01
    p = 1.0 if n == 0 else binomtest(b10, n, 0.5).pvalue
    return dict(a_only=b10, b_only=b01, p=p)
out['success_counts'] = {c: int(piv[c].sum()) for c in piv.columns}
out['mcnemar'] = {f'{c} vs LyapunovIso': mcn(piv[c].astype(bool), piv['LyapunovIso'].astype(bool)) for c in piv.columns if c != 'LyapunovIso'}
out['E_retained_failures_note'] = 'successes are the rare class: E_retained (expected successes) per arm = n*p'
# (2)+(3) instrumented rerun
stats = dict(calls=0, fail=0, floor=0)
_orig = S.solve_ivp
def wrapped(*a, **k):
    sol = _orig(*a, **k); stats['calls'] += 1
    if not sol.success: stats['fail'] += 1
    return sol
S.solve_ivp = wrapped
_orig_step = S.Plant.step
def step(self, cmd):
    r = _orig_step(self, cmd)
    if np.any(self.x[1:5] <= 1e12 + 1): stats['floor'] += 1
    return r
S.Plant.step = step
N = int(sys.argv[1]) if len(sys.argv) > 1 else 40
rer = {}
for name in ['OpenLoop', 'PID', 'LyapunovGS', 'LyapunovIso']:
    for k in stats: stats[k] = 0
    match = 0; held = 0
    for seed in range(10000, 10000 + N):
        p, eq = design_point(Params()); p = replace(p, tau_mode='fixed')
        ctrl = E.make(name, 'fixed')
        rows, res = S.run_episode(ctrl, p, eq, S.draw_scenario(seed, dset='main'))
        m = episode_metrics(rows, res, p)
        ref = df[(df.controller == name) & (df.seed == seed)].iloc[0]
        match += int(bool(m['in_window']) == bool(ref['in_window']) and abs(m['t_end'] - ref['t_end']) < 1e-9
                     and abs(m['ratio'] - ref['ratio']) <= 1e-9 * max(1, abs(ref['ratio'])))
        held += int(m['in_window'])
    rer[name] = dict(episodes=N, exact_match_with_csv=match, held=held, ivp_calls=stats['calls'],
                     ivp_failures=stats['fail'], density_floor_steps=stats['floor'])
    print(name, rer[name], flush=True)
out['rerun'] = rer
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'm2_forensics.json'), 'w'), indent=1, default=float)
print(json.dumps({k: out[k] for k in ('success_counts', 'mcnemar')}, indent=1, default=float))
