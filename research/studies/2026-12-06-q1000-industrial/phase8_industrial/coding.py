#!/usr/bin/env python3
"""Manual coding of the Q-path corpus (single coder: this audit) + corpus shares with Wilson 95% CIs.
Axes (0 = absent, 1 = partial, 2 = full):
  X1 joint multi-objective coupling (Q with exhaust / control / plant, not one metric alone)
  X2 hard safety / invariant projection (constraints enforced by construction or proven bounds)
  X3 resource & noise breadth (impurities, ash, delays, sensor noise, drift, plant loads)
  X4 closed-loop feedback (a controller or feedback loop is in the result)
  X5 physical validation venue (0 theory/sim, 1 bench / small or non-reactor device, 2 tokamak/NIF-class hardware)
depth: D = read in depth (claims extracted with page refs in this audit or prior sessions); T = triaged (title/abstract)
"""
import csv, json, math, collections
CODE = {  # id-prefix: (cluster, depth, X1..X5, note)
 '2505.03834': ('lawson_metrics', 'D', 1, 0, 1, 0, 2, 'W&H Lawson update: records, conventions'),
 'Federici_2024': ('magnets_size_exhaust', 'D', 2, 1, 1, 0, 0, 'B vs size; 9.2 MW T/m; exhaust caps B'),
 's41598-022-18748': ('exhaust', 'D', 1, 0, 1, 0, 0, 'fast divertor sweeping (design+sim)'),
 'p231': ('plant_power', 'D', 1, 1, 1, 0, 1, 'ITER converters 1.8 GVA installed'),
 'paper_877a2e878ac': ('magnets_HTS', 'D', 0, 1, 1, 0, 2, 'SPARC TFMC 20.1 T (dup)'),
 'The_SPARC_Toroidal': ('magnets_HTS', 'D', 0, 1, 1, 0, 2, 'SPARC TFMC 20.1 T'),
 'jne-04': ('exhaust_materials', 'D', 0, 0, 1, 0, 1, 'W bubbles under D/He + ELM loads (PSI-2)'),
 '2025-07-08-ignition-energy': ('ICF', 'D', 1, 0, 0, 0, 2, 'IFE needs gain >=30'),
 '2025-07-08-future-ignition': ('ICF', 'D', 0, 0, 0, 0, 2, 'NIF campaign history'),
 '2025-07-08-cracking': ('ICF', 'T', 0, 0, 0, 0, 0, 'HYDRA codes'),
 'PhysRevC.110': ('busC_laser_nuclear', 'D', 0, 0, 0, 0, 0, 'laser-assisted DT 7-70% at 1e27-1e29 W/cm2'),
 'Laser-assisted-deuterium': ('busC_laser_nuclear', 'D', 0, 0, 0, 0, 0, 'duplicate of PRC 110'),
 'Keldysh': ('busC_laser_nuclear', 'D', 0, 0, 0, 0, 0, 'nuclear Keldysh parameter'),
 '2204.08667': ('busC_laser_nuclear', 'D', 0, 0, 0, 0, 0, 'p-11B in high-frequency fields'),
 '1902.04905': ('busC_laser_nuclear', 'D', 0, 0, 0, 0, 0, 'dynamically assisted fusion (XFEL)'),
 '2312.16777': ('busC_laser_nuclear', 'T', 0, 0, 0, 0, 0, 'multiphoton fusion'),
 'Enhancing-the-creation': ('busC_laser_nuclear', 'T', 0, 0, 0, 0, 0, 'laser-assisted heavy-ion'),
 'Dynamically-assisted-tunneling': ('busC_laser_nuclear', 'T', 0, 0, 0, 0, 0, 'Floquet tunnelling'),
 'Chen_2026': ('exhaust_control', 'D', 1, 1, 0, 2, 2, 'DIII-D camera detachment control'),
 '2507.02897': ('exhaust_control', 'T', 1, 1, 0, 2, 2, 'arXiv version of Chen 2026'),
 '2611.32647': ('burn_control', 'D', 1, 2, 1, 2, 0, 'funnel burn+density control, proof under compatibility assumption; ITER Q=10 benchmark'),
 '2610.00845v1': ('control_latency', 'T', 0, 1, 0, 1, 2, 'v1'),
 '2610.00845v2': ('control_latency', 'D', 0, 1, 0, 1, 2, '3.6 us CPU / 28 us A100 p99 at DIII-D'),
 '062503': ('heating_fast_ions', 'D', 0, 0, 1, 0, 1, 'ICRH fusion enhancement 0.7% in SPARC PRD'),
 '2609.12474': ('current_drive', 'D', 0, 0, 0, 0, 2, 'first helicon CD evidence DIII-D'),
 'Experimental+study': ('direct_conversion', 'D', 0, 0, 0, 0, 1, 'electrostatic DEC >80% bench'),
 '2609.28116': ('exhaust_surrogate', 'D', 0, 0, 1, 0, 0, 'bimodal detachment surrogate'),
 'McNamara': ('confinement_ST', 'D', 0, 0, 1, 0, 2, 'ST40 Ti 9.6 keV'),
 '103107': ('laser_facility', 'D', 0, 0, 0, 0, 2, 'ZEUS >1e22 W/cm2 context'),
 '024402': ('laser_facility', 'T', 0, 0, 0, 0, 2, 'ELI-NP'),
 'lattice-confinement': ('alt_concept', 'T', 0, 0, 0, 0, 1, 'NASA LCF brief'),
 '2610.11769': ('MTF', 'T', 0, 0, 0, 0, 2, 'LM26 Te 1.09 keV'),
 's41586-021-04301': ('plant_control_RL', 'D', 1, 1, 1, 2, 2, 'Degrave 2022 TCV magnetic RL'),
 's41586-024-07024': ('plant_control_RL', 'D', 1, 1, 1, 2, 2, 'Seo 2024 tearing avoidance'),
 'paper_028c9915903': ('plant_control_RL', 'T', 1, 1, 1, 2, 2, 'dup Seo 2024'),
 'Rothstein_2026': ('plant_control_RL', 'D', 1, 1, 1, 2, 2, 'PACMAN DIII-D'),
 'Subbotin_2026': ('plant_control_RL', 'D', 0, 1, 1, 2, 2, 'reconstruction-free DIII-D'),
 '2506.13267': ('plant_control_RL', 'T', 0, 1, 1, 2, 2, 'arXiv of Subbotin'),
 '2307.11546': ('plant_control_RL', 'T', 0, 0, 1, 2, 2, 'TCV RL accuracy'),
 '2608.23976': ('plant_control_RL', 'T', 0, 0, 0, 2, 1, 'inverse GS NN'),
 '2608.28468': ('plant_control_RL', 'T', 0, 0, 0, 2, 2, 'virtual circuits emulators'),
 '2609.34076': ('plant_control_RL', 'T', 0, 1, 0, 2, 1, 'observer MPC EXL-50U'),
 '2609.24443': ('disruption', 'T', 0, 1, 1, 1, 2, 'horizon-aware alarms 3 machines'),
 '2609.30452': ('error_field', 'T', 0, 0, 0, 1, 2, 'EF ID in one discharge'),
 '2609.31424': ('edge_transport', 'T', 0, 0, 0, 0, 2, 'TCV Er'),
 '2610.00919': ('edge_transport', 'T', 0, 0, 0, 0, 1, 'island-chain transport'),
 'zhao_NF': ('disruption', 'D', 1, 0, 1, 0, 1, 'M3D-C1 Ar pellet + RE'),
 'epjconf': ('heating_fast_ions', 'T', 0, 0, 0, 0, 0, 'CQL3D helicons ITER'),
 '2610.23844': ('MHD_surrogate', 'T', 0, 0, 0, 0, 0, 'ModeCast'),
 '2610.13428': ('MHD', 'T', 0, 0, 0, 0, 0, 'RWM free boundary'),
 '2609.22915': ('transport_theory', 'T', 0, 0, 0, 0, 0, 'staircase'),
 'smiet2015': ('topology_plasma', 'T', 0, 0, 0, 0, 0, 'knotted fields'),
 'applsci-15': ('plant_power', 'T', 1, 1, 1, 0, 0, 'DTT divertor coil PS'),
 's41598-026-79996-9': ('plant_power', 'T', 1, 1, 0, 1, 1, 'Thailand Plasma Focus-2 control+power (2 copies)'),
 's41893-026-01986': ('thermoelectric', 'T', 0, 0, 0, 0, 1, 'ZnSb 8% at dT 400 K'),
}
QPATH = set(CODE)
rows = list(csv.DictReader(open('corpus_index.csv')))
def match(rid):
    for k in CODE:
        if rid.startswith(k): return k
    return None
coded = []
for r in rows:
    k = match(r['id'])
    if k:
        c = CODE[k]; coded.append(dict(id=r['id'], key=k, cluster=c[0], depth=c[1], X=c[2:7], note=c[7], venue=r['venue'], kw=r['cluster']))
def wilson(k, n, z=1.96):
    if n == 0: return (0, 0)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)
# unique papers (drop duplicates: same paper in two files)
DUP = {'s41598-026-79996-9_reference (1)', 'paper_877a2e878ac', 'Laser-assisted-deuterium', 'paper_028c9915903', '2507.02897', '2506.13267', '2610.00845v1'}
uniq = [c for c in coded if c['key'] not in DUP and c['id'] not in DUP]
n = len(uniq)
ax = {}
for i, name in enumerate(['X1_coupling', 'X2_safety', 'X3_breadth', 'X4_closed_loop', 'X5_validation']):
    full = sum(1 for c in uniq if c['X'][i] == 2); part = sum(1 for c in uniq if c['X'][i] == 1)
    ax[name] = dict(full=full, partial=part, n=n, share_full=full / n, ci_full=wilson(full, n),
                    share_any=(full + part) / n, ci_any=wilson(full + part, n))
# the joint gap: papers that are 2 on BOTH X4 closed loop and X5 hardware AND >=1 on X1 coupling with Q/burn
joint = [c['id'] for c in uniq if c['X'][3] == 2 and c['X'][4] == 2 and c['X'][0] >= 1]
burn_hw = [c['id'] for c in uniq if c['cluster'] == 'burn_control' and c['X'][4] == 2]
# keyword-vs-manual agreement on the coarse 'is fusion/plasma Q-path' label (coding uncertainty proxy)
fus_kw = {'plasma_confinement_transport', 'exhaust_divertor', 'magnets_HTS', 'burn_control_ML', 'alpha_ash_impurities',
          'pB11_aneutronic', 'direct_conversion', 'ICF_laser_driver'}
kw_q = {r['id'] for r in rows if r['cluster'] in fus_kw}
man_q = {c['id'] for c in coded}
allids = {r['id'] for r in rows}
a = len(kw_q & man_q); b = len(kw_q - man_q); c_ = len(man_q - kw_q); d = len(allids - kw_q - man_q); N = len(allids)
po = (a + d) / N; pe = ((a + b) * (a + c_) + (c_ + d) * (b + d)) / N ** 2; kappa = (po - pe) / (1 - pe)
clusters = collections.Counter(r['cluster'] for r in rows)
venue = collections.Counter(r['venue'] for r in rows)
out = dict(n_files=len(rows), n_qpath_files=len(coded), n_qpath_unique=n,
           depth=collections.Counter(c['depth'] for c in coded), axes=ax, joint_closedloop_hardware_coupled=joint,
           burn_control_on_hardware=burn_hw, keyword_vs_manual=dict(both=a, kw_only=b, manual_only=c_, neither=d,
           agreement=po, kappa=kappa, kw_only_ids=sorted(kw_q - man_q), manual_only_ids=sorted(man_q - kw_q)),
           keyword_clusters=clusters, venue=venue, coded=coded)
json.dump(out, open('coding.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ('coded',)}, indent=1)[:6000])
