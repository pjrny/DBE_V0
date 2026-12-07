#!/usr/bin/env python3
"""Sample-size for the Blueprint-1 paired test (exact two-sided McNemar) and the E_retained>=50 estimability floor.
Scenario: baseline (Lyapunov+fuel) held-rate 0.155 [M2 v1 headline, README], success-rate 0.005; new arm targets.
Assumes independent outcomes given scenario (conservative for discordance). alpha = 0.05/3 (Bonferroni, 3 arms)."""
import numpy as np, json
from scipy.stats import binomtest
rng = np.random.default_rng(7)
def power(n, p0, p1, alpha, sims=2000):
    hit = 0
    for _ in range(sims):
        a = rng.random(n) < p1; b = rng.random(n) < p0
        x = int((a & ~b).sum()); y = int((~a & b).sum())
        if x + y and x > y and binomtest(x, x + y, 0.5).pvalue < alpha: hit += 1
    return hit / sims
alpha = 0.05 / 3
out = {}
for p0, p1 in ((0.155, 0.30), (0.155, 0.50), (0.005, 0.05), (0.005, 0.20), (0.05, 0.15)):
    row = {}
    for n in (200, 400, 600, 1000, 2000):
        row[n] = power(n, p0, p1, alpha)
    out[f'{p0}->{p1}'] = row
    print(p0, p1, row, flush=True)
# E_retained: expected count of the rarer outcome in each arm
out['E_retained_rule'] = {'p=0.005': 50 / 0.005, 'p=0.05': 50 / 0.05, 'p=0.155': 50 / 0.155}
json.dump(out, open('power_calc.json', 'w'), indent=1)
print(out['E_retained_rule'])
