#!/usr/bin/env python3
"""Node / network tests for Part II (Phase 1 reduction + Phase 7 blueprints). All inputs sourced or labelled OURS.
N1 identity: side-by-side network Q = sum P_f / sum P_in = P_in-weighted mean of node Q  (<= best node).
N2 cascades: chain and loop with conversion efficiency eta; and Q_eng invariance under any routing of electricity.
N3 shared balance of plant: per-node vs site-shared fixed loads.
N4 heterogeneous nodes: D-T with p-11B (Q < 3, Nevins 1998 p4) share of fusion power.
N5 availability and pulsed duty with storage (time-averaged Q_eng).
N6 distributed burn control: knife-edge spread across N nodes (Monte Carlo).
Output: network.json
"""
import json, os, numpy as np
from qeng import ledger
HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(20261206)
out = {}
# ---------------- N1 identity (numerical check on random networks)
viol = 0
for _ in range(100000):
    k = rng.integers(2, 20); Pin = rng.lognormal(0, 1, k); Qi = rng.lognormal(3, 2, k)
    Qn = (Pin * Qi).sum() / Pin.sum()
    viol += not (Qi.min() - 1e-9 <= Qn <= Qi.max() + 1e-9)
out['N1_identity_violations_in_1e5_random_networks'] = int(viol)
# ---------------- N2 cascades
eta_e = 0.375 * 0.40          # thermal->electric x electric->plasma heating (Kembleton p5): 0.15
def chain(Q, eta, N):
    """Node 1 gets external P0; every node's whole fusion output is converted (eta) into the next node's heating.
    Delivered power = last node's fusion power. Gain per external watt = Q (eta Q)^(N-1)."""
    return Q * (eta * Q) ** (N - 1)
def loop(Q, eta, f):
    """One node returns fraction f of its fusion power, converted with eta, as its own heating.
    External input P_ext = P_in - f eta P_f ; 'external Q' = Q/(1 - f eta Q) (diverges at f eta Q = 1)."""
    d = 1 - f * eta * Q
    return Q / d if d > 0 else float('inf')
out['N2_eta_e'] = eta_e
out['N2_chain_gain'] = {f'Q{Q}_N{N}': chain(Q, eta_e, N) for Q in (5, 6.67, 10, 1000) for N in (1, 2, 3)}
out['N2_loop_divergence_Q'] = {f'f{f}': 1 / (f * eta_e) for f in (0.01, 0.1, 1.0)}
# routing invariance: network Q_eng = sum P_gross / sum P_recirc for any routing; verify numerically
nodes = [ledger(Pf, Q, F=F) for Pf, Q, F in ((2000, 1000, 77), (675, 1000, 77), (500, 30, 77))]
G = sum(n['Pgross'] for n in nodes); R = sum(n['Precirc'] for n in nodes)
w = np.array([n['Precirc'] for n in nodes]) / R
out['N2_network_Qeng'] = G / R
out['N2_weighted_mean_node_Qeng'] = float((w * np.array([n['Qeng'] for n in nodes])).sum())
out['N2_node_Qeng'] = [n['Qeng'] for n in nodes]
# ---------------- N3 shared balance of plant: total 2 GW fusion split over N equal nodes at Q_sci=1000
# fixed loads F_other (77 MW inferred for one 2 GW DEMO-like plant, OURS) split into a per-node part phi*F_other*(Pnode/2000)^s
# (s = size-scaling exponent of per-node fixed loads, OURS: s=1 proportional, s=0.6 sub-linear, s=0 fixed per node)
# and a site part (1-phi)*F_other paid once.
F0 = 77.0; res = {}
for phi in (0.0, 0.5, 1.0):
    for s in (1.0, 0.6, 0.0):
        row = {}
        for N in (1, 2, 5, 10, 30, 100):
            Pn = 2000.0 / N
            Fnet = N * phi * F0 * (Pn / 2000.0) ** s + (1 - phi) * F0
            n1 = ledger(Pn, 1000, F=0.0)
            Fsep = N * F0 * (Pn / 2000.0) ** s           # N stand-alone plants, each paying its own fixed loads
            row[N] = dict(shared_site=N * n1['Pgross'] / (N * n1['Precirc'] + Fnet),
                          separate_plants=N * n1['Pgross'] / (N * n1['Precirc'] + Fsep))
        res[f'phi{phi}_s{s}'] = row
out['N3_shared_bop_Qeng'] = res
out['N3_ceiling_pump10pct'] = 0.375 / 0.10
out['N3_note'] = 'phi = fraction of fixed loads that must sit at every node; s = size exponent of those loads (OURS). Shared site never beats one plant of the same total power; it only recovers part of the splitting penalty.'
# ---------------- N4 heterogeneous: fraction phi of network fusion power from a p-11B node at Q<=3
out['N4_Qnet_with_pB11_share'] = {f'{phi:g}': 1 / ((1 - phi) / 1000 + phi / 3) for phi in (0.0, 0.001, 0.01, 0.1, 0.5)}
# ---------------- N5 availability / pulsed duty (time-averaged Q_eng); OURS parametric
n = ledger(2000, 1000, F=F0)
avail = {}
for A in (0.5, 0.75, 0.9):
    for sb in (0.0, 0.3, 1.0):   # standby load during outage as a fraction of F_other + cryo-like loads (OURS)
        avail[f'A{A}_standby{sb}'] = A * n['Pgross'] / (A * n['Precirc'] + (1 - A) * sb * F0)
out['N5_availability'] = avail
pulsed = {}
for d in (0.5, 0.8, 0.95):
    for es in (1.0, 0.8, 0.6):   # storage round-trip efficiency (OURS); dwell-time loads F0 supplied from storage
        need = (1 - d) * F0                      # energy per unit time drawn during dwell
        pulsed[f'duty{d}_storage{es}'] = d * n['Pgross'] / (d * n['Precirc'] + need / es)
out['N5_pulsed_single_node'] = pulsed
out['N5_note'] = 'staggered nodes remove the storage loss (need/es -> need) but not the dwell load itself'
# ---------------- N6 distributed burn control: x_i = x0 (1 + eps_i), eps ~ N(0, sigma); Q_i = 5x/(1-x)
x0 = 1000 / 1005.0
mc = {}
for sigma in (0.01, 0.05, 0.15):
    for N in (1, 10, 100):
        eps = rng.normal(0, sigma, (20000, N)); x = x0 * (1 + eps)
        Pf = x                                   # P_f proportional to x at fixed T and size (OURS simplification)
        Paux = np.where(x < 1, 5 * Pf * (1 - x) / (5 * x), 0.0)     # P_aux = P_f/Q
        Qn = Pf.sum(1) / np.maximum(Paux.sum(1), 1e-300)
        ign = (x >= 1).mean()
        sub = np.where(x < 1, x, np.nan)        # policy B: ignited nodes not allowed -> clamp at the edge is unphysical; report fraction
        mc[f's{sigma}_N{N}'] = dict(P_Qnet_ge_1000=float((Qn >= 1000).mean()), median_Qnet=float(np.median(Qn)),
                                    frac_nodes_ignited=float(ign), P_all_subignited_and_Qnet_ge_1000=float(((Qn >= 1000) & (x < 1).all(1)).mean()))
out['N6_distributed_burn'] = mc
json.dump(out, open(os.path.join(HERE, 'network.json'), 'w'), indent=1, default=float)
print(json.dumps(out, indent=1, default=float))
