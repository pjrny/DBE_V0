#!/usr/bin/env python3
"""Top-10 gap matrix: Impact (1-5) x Tractability (1-5), single coder (this audit). Coding uncertainty: each score
perturbed by an independent uniform integer in {-1,0,+1} (clipped 1-5), 20,000 draws; report P(rank<=3) and median rank."""
import numpy as np, json
G = [('G1 burn control at P_aux/P_alpha<=1/200 never shown on hardware; sim FAIL/PARTIAL', 5, 4),
     ('G2 divertor exhaust capability at Q=1000 power (binding constraint)', 5, 2),
     ('G3 H98 in alpha-dominated burn (largest VoI)', 5, 2),
     ('G4 L-H threshold at reactor scale (30.8% scatter) / no-threshold L-mode', 4, 3),
     ('G5 helium exhaust rho*<=5 at reactor (burn vanishes near 8)', 5, 2),
     ('G6 Q_eng ceiling from plant base loads (Q_sci->inf gives 2.4-5.2)', 4, 4),
     ('G7 steady-state current drive incompatible with Q=1000', 4, 4),
     ('G8 disruption/runaway energy at the Q=1000 optimum (0.53 GJ, 23.7 MA)', 4, 3),
     ('G9 M2 statistics below estimability floor (E_retained<50)', 3, 5),
     ('G10 Observatory cannot bind exhaust/He/burn papers (no claim IDs; G4 fails 69%)', 3, 5)]
rng = np.random.default_rng(1)
I = np.array([g[1] for g in G]); T = np.array([g[2] for g in G])
ranks = []
for _ in range(20000):
    i = np.clip(I + rng.integers(-1, 2, len(G)), 1, 5); t = np.clip(T + rng.integers(-1, 2, len(G)), 1, 5)
    s = i * t + rng.random(len(G)) * 1e-3          # random tie-break
    ranks.append(np.argsort(np.argsort(-s)) + 1)
ranks = np.array(ranks)
out = [dict(gap=g[0], impact=int(g[1]), tractability=int(g[2]), score=int(g[1] * g[2]), p_top3=float((ranks[:, k] <= 3).mean()),
            median_rank=float(np.median(ranks[:, k])), rank_90=[int(np.quantile(ranks[:, k], 0.05)), int(np.quantile(ranks[:, k], 0.95))])
       for k, g in enumerate(G)]
out.sort(key=lambda r: (-r['score'], r['median_rank']))
json.dump(out, open('gap_rank.json', 'w'), indent=1)
for r in out: print(r['score'], r['impact'], r['tractability'], round(r['p_top3'], 2), r['median_rank'], r['rank_90'], r['gap'][:70])
