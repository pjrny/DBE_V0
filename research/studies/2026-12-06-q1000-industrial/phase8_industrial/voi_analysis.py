#!/usr/bin/env python3
"""Analyse voi_mc_results.json: P(feasible at R<=X), decision-flip importance (binned first-order index for a binary
decision, = Var_bins(E[Y|bin]) / Var(Y), 5 quantile bins), Spearman rank correlation of R_min with each input."""
import json, numpy as np
from scipy.stats import spearmanr
D = json.load(open('voi_mc_results.json'))
out = {}
for Bp, run in D['runs'].items():
    R = np.array(run['R']); S = run['samples']; keys = list(S[0].keys())
    X = {k: np.array([s[k] for s in S]) for k in keys}
    o = dict(n=len(R), n_infeasible_R_gt_14=int(np.sum(~np.isfinite(R))),
             R_quantiles={q: float(np.quantile(R[np.isfinite(R)], q)) for q in (0.05, 0.25, 0.5, 0.75, 0.95)})
    for thr, name in ((6.2, 'ITER_6.2'), (3.3, 'ARC_3.3'), (4.5, 'R4.5')):
        Y = (R <= thr + 1e-9).astype(float)
        p = Y.mean(); se = np.sqrt(p * (1 - p) / len(Y))
        imp = {}
        for k in keys:
            qs = np.quantile(X[k], [0.2, 0.4, 0.6, 0.8]); b = np.digitize(X[k], qs)
            means = np.array([Y[b == i].mean() for i in range(5)])
            imp[k] = dict(index=float(np.var(means) / max(np.var(Y), 1e-12)), p_by_quintile=means.round(3).tolist())
        o[name] = dict(p_feasible=float(p), se=float(se), importance=imp)
    Rf = np.where(np.isfinite(R), R, 15.0)
    o['spearman_R'] = {k: float(spearmanr(X[k], Rf).correlation) for k in keys}
    out[Bp] = o
json.dump(out, open('voi_analysis.json', 'w'), indent=1)
for Bp, o in out.items():
    print('Bpeak', Bp, o['R_quantiles'], 'inf', o['n_infeasible_R_gt_14'])
    for nm in ('ITER_6.2', 'R4.5', 'ARC_3.3'):
        print(' ', nm, round(o[nm]['p_feasible'], 3), '+-', round(o[nm]['se'], 3),
              {k: round(v['index'], 3) for k, v in o[nm]['importance'].items()})
    print('  spearman', {k: round(v, 2) for k, v in o['spearman_R'].items()})
