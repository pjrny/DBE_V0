#!/usr/bin/env python3
"""Phase-0.3 / Lens-D dark-region scan for Q_sci=1000 (solver = phase7 optimise(), NOMINAL ITER-like ledger unless stated).
Maps 'what would have to be true' for a compact (R <= 3.3 m, ARC-size) or ITER-size (R <= 6.2 m) Q=1000 tokamak:
  S1  divertor capability (x EU-DEMO 9.2 MW T/m) x confinement H98, A=3, B_peak=23 T
  S2  no L-H floor (OURS: stand-in for an L-mode regime with no threshold power, e.g. negative triangularity, which
      Federici 2024 p5 calls 'quite speculative'); H98 then means confinement relative to the H-mode scaling
  S3  helium exhaust rho* = tau_He*/tau_E (ledger dark region), H98=1, div 9.2
  S4  aspect ratio A in {2.5, 3, 3.5} at div 9.2 and 18.4
Output: dark_region.json
"""
import sys, os, json, time
from dataclasses import replace
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'phase7')); sys.path.insert(0, os.path.join(HERE, '..', 'phase6'))
import optimal_size as os7, qledger_stress as ql
RHO = (3.0, 4.0, 5.0, 6.5, 8.0)
for r in RHO:
    os7.CASES[f'NOM_rho{r}'] = replace(ql.NOMINAL, name=f'NOM_rho{r}', rho_star=r)

def job(a):
    tag, A, Bp, H, Q, case, cons, over = a
    d = os7.optimise(A, Bp, H, Q, case_name=case, constraints=cons, **over)
    return dict(tag=tag, A=A, Bpeak=Bp, H=H, Q=Q, case=case, cons=list(cons), over=over,
                R=None if d is None else d['R'], B0=None if d is None else d['B0'], Pfus=None if d is None else d['Pfus'],
                fG=None if d is None else d['fG'], I=None if d is None else d['I'], W_MJ=None if d is None else d['W_MJ'])

if __name__ == '__main__':
    t0 = time.time()
    for r in RHO: os7.ledger_table(f'NOM_rho{r}', 1000.0)
    print('ledgers', time.time() - t0, flush=True)
    J = []
    for dm in (6.0 / 9.2, 1.0, 1.5, 2.0, 3.0, 4.0):
        for H in (0.8, 0.9, 1.0, 1.1, 1.2, 1.4):
            J.append(('S1', 3.0, 23.0, H, 1000.0, 'NOMINAL', os7.ALL, dict(div=9.2 * dm)))
    for dm in (1.0, 2.0):
        for H in (0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2):
            J.append(('S2', 3.0, 23.0, H, 1000.0, 'NOMINAL', ('beta', 'div'), dict(div=9.2 * dm, LH=False, nmin=False)))
    for r in RHO:
        J.append(('S3', 3.0, 23.0, 1.0, 1000.0, f'NOM_rho{r}', os7.ALL, dict(div=9.2)))
        J.append(('S3', 3.0, 23.0, 1.0, 1000.0, f'NOM_rho{r}', os7.ALL, dict(div=18.4)))
    for A in (2.5, 3.0, 3.5):
        for dv in (9.2, 18.4):
            J.append(('S4', A, 23.0, 1.0, 1000.0, 'NOMINAL', os7.ALL, dict(div=dv)))
    with Pool(7) as p:
        res = p.map(job, J)
    json.dump(dict(doc=__doc__, results=res, secs=time.time() - t0), open(os.path.join(HERE, 'dark_region.json'), 'w'), indent=1)
    for r in res: print(r['tag'], r['A'], r['H'], r['case'], r['over'], r['R'], r['B0'], r['Pfus'])
