#!/usr/bin/env python3
"""Analyse beams_stack.json: single-beam effects, exact Shapley attribution of ln(R_min) reduction, pairwise interaction
(ln R_AB - ln R_A - ln R_B + ln R_0: <0 synergy beyond multiplicative, >0 overlap/conflict), minimal beam sets per size
class. Infeasible (no R <= 14 m) is scored as R = 14 m (censored; flagged). Output: beams_analysis.json"""
import json, os, itertools, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'beams_stack.json')))
B = D['beams']; n = len(B)
R = {tuple(r['bits']): (r['R'] if r['R'] is not None else 14.0) for r in D['results']}
cens = [r['on'] for r in D['results'] if r['R'] is None]
lr = {k: math.log(v) for k, v in R.items()}
z = tuple([0] * n)
def key(S): return tuple(1 if b in S else 0 for b in B)
out = dict(baseline=R[z], censored=cens)
out['single'] = {b: R[key({b})] for b in B}
out['all_on'] = R[tuple([1] * n)]
# exact Shapley on v(S) = ln R0 - ln R(S)
sh = {}
for b in B:
    others = [x for x in B if x != b]; tot = 0.0
    for k in range(n):
        for S in itertools.combinations(others, k):
            w = math.factorial(k) * math.factorial(n - k - 1) / math.factorial(n)
            tot += w * (lr[key(S)] - lr[key(set(S) | {b})])
    sh[b] = tot
out['shapley_lnR'] = sh
out['shapley_share'] = {b: v / sum(sh.values()) for b, v in sh.items()}
# pairwise interactions from baseline
pi = {}
for a, b in itertools.combinations(B, 2):
    pi[f'{a}+{b}'] = lr[key({a, b})] - lr[key({a})] - lr[key({b})] + lr[z]
out['pair_interaction_lnR'] = dict(sorted(pi.items(), key=lambda kv: kv[1]))
# minimal sets per size class
mins = {}
for th in (6.2, 4.5, 3.3, 3.0, 2.7):
    ok = [frozenset(b for b, x in zip(B, k) if x) for k, v in R.items() if v <= th + 1e-9]
    minimal = [S for S in ok if not any(T < S for T in ok)]
    mins[str(th)] = sorted([sorted(S) for S in minimal], key=lambda s: (len(s), s))
out['minimal_sets'] = mins
out['floor'] = min(R.values())
json.dump(out, open(os.path.join(HERE, 'beams_analysis.json'), 'w'), indent=1)
print(json.dumps({k: out[k] for k in ('baseline', 'single', 'all_on', 'floor', 'censored')}, indent=0))
print('shapley share', {k: round(v, 3) for k, v in out['shapley_share'].items()})
print('pairs', {k: round(v, 3) for k, v in out['pair_interaction_lnR'].items()})
for th, s in mins.items(): print(th, len(s), s[:8])
