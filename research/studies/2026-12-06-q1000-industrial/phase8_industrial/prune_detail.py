import sys, numpy as np, json
sys.path.insert(0, '../phase7'); sys.path.insert(0, '../phase6')
import optimal_size as os7
res = {}
for A, over in ((3.0, dict(div=18.4)), (2.5, {}), (3.0, {})):
    s = dict(os7.BASE); s.update(over); tab = os7.ledger_table('NOMINAL', 1000.0)
    Rs = np.round(np.arange(3.9 if A == 3.0 and over else 5.0, 7.0, 0.05), 3)
    if A == 3.0 and not over: Rs = np.round(np.arange(6.3, 7.0, 0.05), 3)
    e = os7.evaluate(Rs, A, 23.0, 1.0, tab, s, os7.CASES['NOMINAL'], 1000.0, os7.ALL)
    f = e['ok'].reshape(len(Rs), -1).any(axis=1)
    pat = ''.join('#' if x else '.' for x in f)
    i = int(np.argmax(f)); ok = e['ok'][i]; Pf = np.where(ok, e['Pfus'][i], np.inf); j = np.unravel_index(np.argmin(Pf), Pf.shape)
    pt = {k: float(e[k][i][j]) for k in ('R', 'B0', 'B0max', 'q95', 'fG', 'T', 'Pfus', 'div', 'Psep', 'PLH', 'I', 'W_MJ')}
    pt['n_feasible_points'] = int(ok.sum())
    res[f'A{A}_{over}'] = dict(R_from=float(Rs[0]), pattern=pat, first_point=pt)
    print(A, over, Rs[0], pat); print(pt)
json.dump(res, open('prune_detail.json', 'w'), indent=1)
