#!/usr/bin/env python3
"""Phase 7: the 'efficient and manageable' minimum tokamak (extends paper/scripts/min_machine.py).

Question (Oscar, ignoring cost and materials): what is the smallest tokamak that reaches Q_sci >= Q0 AND respects the
heat-exhaust and operating limits, and how does that change with field B, aspect ratio A and confinement H98?

Physics chain (0-D, volume averages, T_i = T_e):
  * Ledger: required <n_e><T>tau_E(T, Q) from phase6/qledger_stress.py (Bosch-Hale, self-consistent He ash, Mavrin line
    radiation, bremsstrahlung). NEW: synchrotron is recomputed for each machine (Albajar 2001 fit, as in the ledger) instead
    of in ITER geometry. Because every other loss and gain per unit volume scales as n^2 at fixed T and composition, the
    ledger depends on the machine only through x = P_syn/(V n_e^2); we tabulate nTtau(T, Q, x) and interpolate.
  * Geometry, current (PROCESS/Kovari 2014), Greenwald, Troyon-form beta, coil field B0 = B_peak (1-(a+D)/R): as in
    min_machine.py. NEW free operating variables: density n (any value below the limits), B0 <= coil limit, q95 >= 3.
  * Confinement: IPB98(y,2) with P = P_sep = W/tau_E (transport power), as in min_machine.py.
  * NEW constraints:
      divertor  P_sep B0 /(q95 A R) <= 9.2 MW T/m   (EU-DEMO 2017/18 baseline; Kembleton 2022, Siccinio 2019)
                variants: 6.0 (Coleman 2025, re-attachment), 18.4 (illustrative x2 'advanced divertor', e.g. Super-X)
      H-mode    P_sep >= 1.1 P_LH, Martin 2008 scaling x (2/M) isotope factor, Takizuka aspect correction for A <= 2.7
                (as in PROCESS); f_LH = 1.1 as in EU-DEMO (Coleman 2025)
      low-density branch  n >= n_min (Ryter 2014): n_min[1e19] = 0.7 I^0.34 B^0.62 a^-0.95 A^0.4
      neutron wall load   0.8 P_fus / S <= 2 MW/m^2 (indicator; constraint only in the 'NWL' variant)
Objective: minimum major radius R. Among the feasible operating points at that R, report the one with the lowest P_fus.
Run:  /workspace/dbe/phase6/.venv/bin/python optimal_size.py   (from phase7/)
"""
import json, os, sys, time
from dataclasses import replace
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'phase6'))
import qledger_stress as ql  # noqa: E402

MU0 = 4e-7 * np.pi
KEV = 1.602176634e-16
NREF = 1.0e20
D_INBOARD = 0.85
BASE = dict(kappa=1.8, delta=0.4, betaN=2.6, fG=0.85, M=2.5, fLH=1.1, div=9.2, nwl=None, fG_floor=0.0,
            q95_set=(3.0, 3.5, 4.0, 5.0), B0_set=tuple(np.round(np.arange(3.0, 13.01, 0.1), 2)), nmin=True, LH=True)
TG = np.arange(6.0, 30.01, 1.0)
XG = np.concatenate([[0.0], np.geomspace(1e-38, 3e-33, 44)])         # W m^3
FG = np.geomspace(0.06, 0.85, 34)                                     # density as fraction of n_Greenwald
RG = np.round(np.arange(0.9, 14.0001, 0.05), 3)

CASES = {'NOMINAL': ql.NOMINAL,
         'NOMINAL+Ar3e-3': replace(ql.NOMINAL, name='NOMINAL+Ar', imp={'Be': 0.02, 'Ar': 0.003}),
         'NOMINAL+Xe1e-4': replace(ql.NOMINAL, name='NOMINAL+Xe', imp={'Be': 0.02, 'Ar': 0.0012, 'Xe': 1e-4})}


# ------------------------------------------------------------------ ledger with injected synchrotron
def _tau(c, T, cHe, Q, x):
    v = ql.volume_terms(c, T, cHe)
    if v is None:
        return None, None
    heat = (1 - c.f_aloss) * v['Pa'] + v['Pf'] / Q
    rad = v['Pbr'] + v['Pline'] + x * v['ne'] ** 2
    if heat - rad <= 0:
        return None, v
    return v['W'] / (heat - rad), v


def solve_x(c, T, Q, x):
    """Same algorithm as ql.solve_point (smallest He root), with P_syn/V = x n_e^2."""
    grid = np.linspace(0, 0.49, 99)
    prev = None; root = None
    for g0 in grid:
        tau, v = _tau(c, T, g0, Q, x)
        g = (g0 - c.rho_star * tau * v['S'] / v['ne']) if tau is not None else np.nan
        if prev is not None and np.isfinite(prev[1]) and np.isfinite(g) and prev[1] < 0 <= g:
            lo, hi = prev[0], g0
            for _ in range(50):
                mid = 0.5 * (lo + hi)
                tm, vm = _tau(c, T, mid, Q, x)
                gm = mid - c.rho_star * tm * vm['S'] / vm['ne'] if tm is not None else 1.0
                if gm < 0: lo = mid
                else: hi = mid
            root = 0.5 * (lo + hi); break
        if not np.isfinite(g):
            break
        prev = (g0, g)
    if root is None:
        return None
    tau, v = _tau(c, T, root, Q, x)
    return dict(nTt=v['ne'] * T * tau, W=v['W'], Pf=v['Pf'], Pa=v['Pa'], Prad=v['Pbr'] + v['Pline'], cHe=root,
                Zeff=v['Zeff'], tau=tau)


def ledger_table(name, Q):
    fn = os.path.join(HERE, 'cache', f'ledger_{name}_Q{Q:g}.npz')
    if os.path.exists(fn):
        return dict(np.load(fn))
    c = replace(CASES[name], sync=False, ne_avg=NREF)
    keys = ['nTt', 'W', 'Pf', 'Pa', 'Prad', 'cHe', 'Zeff']
    out = {k: np.full((len(TG), len(XG)), np.nan) for k in keys}
    for i, T in enumerate(TG):
        for j, x in enumerate(XG):
            p = solve_x(c, float(T), Q, float(x))
            if p is None:
                break                          # larger x only makes it worse
            for k in keys:
                out[k][i, j] = p[k]
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    np.savez(fn, **out)
    return out


def interp_x(tab, x):
    """tab[k] shape (nT, nX); x shape (..., nT) broadcast over last axis = T index. Linear in x; NaN beyond burn."""
    j = np.clip(np.searchsorted(XG, x, side='right') - 1, 0, len(XG) - 2)
    w = (x - XG[j]) / (XG[j + 1] - XG[j])
    ti = np.arange(len(TG))
    ti = np.broadcast_to(ti, x.shape)
    res = {}
    for k, arr in tab.items():
        a0 = arr[ti, j]; a1 = arr[ti, j + 1]
        res[k] = a0 + w * (a1 - a0)                     # NaN propagates if either node lacks a burn
    res['bad'] = (x > XG[-1]) | ~np.isfinite(res['nTt'])
    return res


# ------------------------------------------------------------------ machine evaluation (vectorised)
def current_MA(R, a, B, kappa, delta, q95):
    e = a / R
    return (5 * a**2 * B / (R * q95) * (1 + kappa**2 * (1 + 2 * delta**2 - 1.2 * delta**3)) / 2
            * (1.17 - 0.65 * e) / (1 - e**2)**2)


def lh_aspect(A):
    return 0.098 * A / (1 - (2 / (1 + A))**0.5) if A <= 2.7 else 1.0


def evaluate(Rv, A, Bpeak, H, tab, s, case, Q, constraints):
    """Return dict of arrays over grid (R, Bfrac, q95, fG, T). constraints: set of names to enforce."""
    kap, dl = s['kappa'], s['delta']
    R = Rv[:, None, None, None, None]
    q = np.array(s['q95_set'])[None, None, :, None, None]
    fg = FG[None, None, None, :, None]
    T = TG[None, None, None, None, :]
    a = R / A
    B0max = Bpeak * (1 - (a + D_INBOARD) / R)
    if s['B0_set'] is None:                                 # field pinned at the coil limit (min_machine.py)
        B0 = np.where(B0max > 0, B0max, np.nan)
    else:                                                   # free on-axis field below the coil limit
        Bg = np.array(s['B0_set'])[None, :, None, None, None] + 0 * R
        Bg = np.concatenate([B0max + 0 * Bg[:, :1], Bg], axis=1)   # always include the coil limit itself
        B0 = np.where((B0max > 0) & (Bg <= B0max + 1e-9), Bg, np.nan)
    I = current_MA(R, a, B0, kap, dl, q)
    nG = I / (np.pi * a**2) * 1e20
    n = fg * nG
    V = 2 * np.pi**2 * R * a**2 * kap
    S = 4 * np.pi**2 * R * a * np.sqrt((1 + kap**2) / 2)
    an, aT = case.alpha_n, case.alpha_T
    Psyn = ql.P_sync_W(R, a, kap, B0, n * (1 + an) / 1e20, T * (1 + aT), an, aT, 2.0, case.refl)
    x = Psyn / V / n**2
    shp = np.broadcast_shapes(x.shape, T.shape)
    L = interp_x(tab, np.broadcast_to(x, shp))
    r = n / NREF
    tau_req = L['nTt'] / (n * T)
    W = L['W'] * r * V                                         # J
    Psep = W / tau_req / 1e6                                   # MW (transport power across separatrix)
    Pf = L['Pf'] * r**2 * V / 1e6
    Pa = L['Pa'] * r**2 * V / 1e6
    Prad = L['Prad'] * r**2 * V / 1e6 + Psyn / 1e6
    tau_ipb = H * 0.0562 * I**0.93 * B0**0.15 * Psep**-0.69 * (n / 1e19)**0.41 * s['M']**0.19 \
        * R**1.97 * (1 / A)**0.58 * kap**0.78
    beta_t = s['betaN'] / 100 * I / (a * B0)
    pmax = beta_t * B0**2 / (2 * MU0)
    p = 2 / 3 * W / V
    div = Psep * B0 / (q * A * R)
    PLH = 0.0488 * (n / 1e20)**0.717 * B0**0.803 * S**0.941 * (2 / s['M']) * lh_aspect(A)
    nmin = 0.7 * I**0.34 * B0**0.62 * a**-0.95 * A**0.4 * 1e19
    NWL = 0.8 * Pf / S
    ok = ~L['bad'] & np.isfinite(B0) & (B0 > 0) & (tau_ipb >= tau_req) & (fg <= s['fG'] + 1e-12)
    m = dict(conf=tau_ipb / tau_req, beta=p / pmax, div=div / s['div'], LH=Psep / (s['fLH'] * PLH), nmin=n / nmin,
             NWL=NWL / (s['nwl'] or 2.0))
    if 'beta' in constraints: ok &= p <= pmax
    if 'div' in constraints: ok &= div <= s['div']
    if 'LH' in constraints: ok &= Psep >= s['fLH'] * PLH
    if 'nmin' in constraints: ok &= n >= nmin
    if 'NWL' in constraints: ok &= NWL <= s['nwl']
    if 'floor' in constraints: ok &= fg >= s['fG_floor'] - 1e-12
    ok &= np.isfinite(tau_req)
    shp = ok.shape
    B = lambda z: np.broadcast_to(z, shp)
    out = dict(ok=ok, R=B(R), a=B(a), B0=B(B0), B0max=B(B0max), q95=B(q), fG=B(fg), T=B(T), I=B(I), n20=B(n / 1e20), V=B(V),
                S=B(S), tau_req=B(tau_req), Psep=Psep, Pfus=Pf, Palpha=Pa, Prad=Prad, W_MJ=W / 1e6, div=div, PLH=PLH,
                NWL=NWL, beta_frac=p / pmax, betaN_used=B(s['betaN'] * p / pmax), cHe=L['cHe'], Zeff=L['Zeff'],
                nTt=L['nTt'], x=B(x), H_req=H * tau_req / tau_ipb)
    out = {k: B(v) for k, v in out.items()}
    out['ok'] = ok
    out['margins'] = {k: B(v) for k, v in m.items()}
    return out


ALL = ('beta', 'div', 'LH', 'nmin')


def optimise(A, Bpeak, H, Q, case_name='NOMINAL', constraints=ALL, **over):
    s = dict(BASE); s.update(over)
    case = CASES[case_name]
    tab = ledger_table(case_name, Q)
    # coarse pass on every 4th R, then fine around the first feasible point
    idx = np.arange(0, len(RG), 4)
    first = None
    for k0 in range(0, len(idx), 6):
        chunk = RG[idx[k0:k0 + 6]]
        e = evaluate(chunk, A, Bpeak, H, tab, s, case, Q, constraints)
        f = e['ok'].reshape(len(chunk), -1).any(axis=1)
        if f.any():
            first = chunk[np.argmax(f)]
            break
    if first is None:
        return None
    fine = RG[(RG > first - 0.2 - 1e-9) & (RG <= first + 1e-9)]
    e = evaluate(fine, A, Bpeak, H, tab, s, case, Q, constraints)
    f = e['ok'].reshape(len(fine), -1).any(axis=1)
    i = int(np.argmax(f))
    ok = e['ok'][i]
    Pf = np.where(ok, e['Pfus'][i], np.inf)
    j = np.unravel_index(np.argmin(Pf), Pf.shape)
    d = {k: float(v[i][j]) for k, v in e.items() if k not in ('ok', 'margins')}
    d['margins'] = {k: float(v[i][j]) for k, v in e['margins'].items()}
    d['frad'] = d['Prad'] / (d['Palpha'] * (1 - case.f_aloss) + d['Pfus'] / Q)
    d['n_feasible_points_at_Rmin'] = int(ok.sum())
    # range of P_fus over all feasible operating points at R_min
    d['Pfus_range_at_Rmin'] = [float(np.min(e['Pfus'][i][ok])), float(np.max(e['Pfus'][i][ok]))]
    return d


def exact_check(d, Q, case_name='NOMINAL', H=1.0):
    """Re-solve the ledger at the optimum with the machine's own geometry and density (no table)."""
    case = CASES[case_name]
    c = replace(case, ne_avg=d['n20'] * 1e20, R=d['R'], a=d['a'], kappa=BASE['kappa'], B=d['B0'], V=d['V'])
    p = ql.solve_point(c, d['T'], Q)
    return None if p is None else dict(nTt_exact=float(p['nTt_avg']), nTt_table=d['nTt'],
                                       rel_err=float(p['nTt_avg'] / d['nTt'] - 1))


def main():
    t0 = time.time()
    res = dict(assumptions=dict(BASE, D_inboard=D_INBOARD, TG=TG.tolist(), FG=FG.tolist(), dR=0.05,
                                q95_set=list(BASE['q95_set']), B0_set=list(BASE['B0_set'])),
               grid={}, nested={}, sens={}, checks={})
    Bs, As, Hs, Qs = [11.8, 16.0, 20.0, 23.0], [1.7, 2.5, 3.0, 4.0], [0.8, 1.0, 1.2], [10.0, 50.0, 1000.0]
    for Q in Qs:
        for case_name in CASES:
            ledger_table(case_name, Q)
    print('ledger tables', round(time.time() - t0), 's', flush=True)
    # 0. reproduce min_machine (q95 = 3, density at limit, B0 at coil limit, no exhaust) for calibration
    for Bp in [11.8, 23.0]:
        d = optimise(3.0, Bp, 1.0, 1000.0, constraints=('beta',), q95_set=(3.0,), B0_set=None)
        res['checks'][f'repro_minmachine_Bpeak{Bp}'] = d
    # 1. main grid: Q-only (plasma limits) vs full set vs advanced divertor
    for Q in Qs:
        for A in As:
            for Bp in Bs:
                for H in Hs:
                    key = f'Q={Q:g}|A={A}|Bpeak={Bp}|H={H}'
                    res['grid'][key] = dict(
                        Q_only=optimise(A, Bp, H, Q, constraints=('beta',)),
                        full=optimise(A, Bp, H, Q),
                        adv_div=optimise(A, Bp, H, Q, div=18.4))
        print('Q', Q, round(time.time() - t0), 's', flush=True)
    # 2. nested constraint sets (which constraint binds) at Q=1000, H=1
    sets = {'Q+limits': ('beta',), '+divertor': ('beta', 'div'), '+H-mode': ('beta', 'div', 'LH'),
            '+n_min (=full)': ALL, '+NWL<=2': ALL + ('NWL',)}
    for A in As:
        for Bp in Bs:
            res['nested'][f'A={A}|Bpeak={Bp}'] = {lab: optimise(A, Bp, 1.0, 1000.0, constraints=c, nwl=2.0)
                                                   for lab, c in sets.items()}
    # 3. sensitivities at Q=1000, H=1 (A = 3 and the best A)
    sens = {'div<=6.0 (Coleman 2025)': dict(div=6.0), 'div<=18.4 (x2, advanced)': dict(div=18.4),
            'betaN<=3.5': dict(betaN=3.5), 'q95=3 fixed': dict(q95_set=(3.0,)), 'B0 pinned at coil limit': dict(B0_set=None),
            'fLH=1.0': dict(fLH=1.0), 'P_LH -30% (Martin -1 RMS)': dict(fLH=1.1 * 0.692), 'P_LH +30% (Martin +1 RMS)': dict(fLH=1.1 * 1.308), 'no H-mode/n_min checks': dict(), 'NWL<=2': dict(nwl=2.0)}
    for A in [2.5, 3.0]:
        for Bp in Bs:
            for lab, ov in sens.items():
                c = ALL
                if lab == 'no H-mode/n_min checks': c = ('beta', 'div')
                if lab == 'NWL<=2': c = ALL + ('NWL',)
                res['sens'][f'A={A}|Bpeak={Bp}|{lab}'] = optimise(A, Bp, 1.0, 1000.0, constraints=c, **ov)
            for fl in [0.5, 0.7, 0.85]:
                res['sens'][f'A={A}|Bpeak={Bp}|density floor fG>={fl}'] = optimise(
                    A, Bp, 1.0, 1000.0, constraints=ALL + ('floor',), fG_floor=fl)
            for cn in ['NOMINAL+Ar3e-3', 'NOMINAL+Xe1e-4']:
                res['sens'][f'A={A}|Bpeak={Bp}|{cn}'] = optimise(A, Bp, 1.0, 1000.0, case_name=cn)
                res['sens'][f'A={A}|Bpeak={Bp}|{cn}|Q_only'] = optimise(A, Bp, 1.0, 1000.0, case_name=cn,
                                                                         constraints=('beta',))
    print('sens', round(time.time() - t0), 's', flush=True)
    # 4. exact (non-tabulated) ledger check at headline optima
    for key in [f'Q=1000|A={A}|Bpeak={Bp}|H=1.0' for A in As for Bp in Bs]:
        for lab in ['Q_only', 'full', 'adv_div']:
            d = res['grid'][key][lab]
            if d:
                d['exact_check'] = exact_check(d, 1000.0)
    json.dump(res, open(os.path.join(HERE, 'optimal_size_results.json'), 'w'), indent=1,
              default=lambda o: None if (isinstance(o, float) and not np.isfinite(o)) else float(o))
    print('done', round(time.time() - t0), 's')
    return res




# ------------------------------------------------------------------ figure
def plot():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    r = json.load(open(os.path.join(HERE, 'optimal_size_results.json')))
    g = r['grid']
    Bs = [11.8, 16.0, 20.0, 23.0]
    get = lambda Q, A, H, lab, f='R': [(g[f'Q={Q}|A={A}|Bpeak={B}|H={H}'][lab] or {}).get(f, np.nan) for B in Bs]
    plt.rcParams.update({'font.size': 8.5})
    fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.2))
    ax = axs[0]
    rq, rf, ra = get(1000, 3.0, 1.0, 'Q_only'), get(1000, 3.0, 1.0, 'full'), get(1000, 3.0, 1.0, 'adv_div')
    ax.fill_between(Bs, rq, rf, color='tab:red', alpha=0.15, lw=0, label='exhaust-bound gap (divertor + H-mode window)')
    ax.plot(Bs, rq, '-o', color='tab:blue', label='Q-limited only (Q$\\geq$1000 + density, $\\beta$, q, coil)')
    ax.plot(Bs, rf, '-s', color='tab:red', label='all constraints, divertor $\\leq$ 9.2 (EU-DEMO)')
    ax.plot(Bs, ra, '-^', color='tab:orange', label='all constraints, divertor $\\leq$ 18.4 (x2, advanced)')
    for H, ls in [(0.8, ':'), (1.2, '--')]:
        ax.plot(Bs, get(1000, 3.0, H, 'full'), ls, color='tab:red', lw=0.9, label=f'all constraints, H98={H}')
    ax.plot(Bs, get(10, 3.0, 1.0, 'Q_only'), '-', color='tab:blue', lw=0.7, alpha=0.5, label='Q-limited only, Q=10')
    ax.plot(Bs, get(10, 3.0, 1.0, 'full'), '-', color='tab:red', lw=0.7, alpha=0.5, label='all constraints, Q=10')
    for t, y in [('ITER 6.2 m', 6.2), ('ARC 3.3 m', 3.3), ('EU-DEMO 9 m', 9.0)]:
        ax.axhline(y, color='grey', lw=0.6, ls=':'); ax.text(11.9, y + 0.1, t, fontsize=7, color='grey')
    ax.set_xlabel('peak TF-coil field $B_{\\rm peak}$ (T)'); ax.set_ylabel('minimum major radius $R$ (m)')
    ax.set_title('(a) A=3, Q$_{\\rm sci}\\geq$1000 (H98=1 unless noted)', fontsize=8.5)
    ax.set_ylim(0, 12); ax.grid(alpha=0.3); ax.legend(fontsize=6.2, loc='upper right')
    ax = axs[1]
    cols = {1.7: 'tab:purple', 2.5: 'tab:green', 3.0: 'tab:red', 4.0: 'tab:brown'}
    for A, c in cols.items():
        ax.plot(Bs, get(1000, A, 1.0, 'full'), '-s', color=c, label=f'A={A}, all constraints')
        ax.plot(Bs, get(1000, A, 1.0, 'Q_only'), '--', color=c, lw=0.9, label=f'A={A}, Q-limited only')
    ax.set_xlabel('$B_{\\rm peak}$ (T)'); ax.set_ylabel('minimum $R$ (m)'); ax.set_ylim(0, 12); ax.grid(alpha=0.3)
    ax.set_title('(b) aspect-ratio comparison, Q$_{\\rm sci}\\geq$1000, H98=1', fontsize=8.5)
    ax.legend(fontsize=6.2, ncol=2, loc='upper right')
    ax = axs[2]
    for A, c in cols.items():
        ax.plot(Bs, get(1000, A, 1.0, 'full', 'B0'), '-s', color=c, label=f'A={A}: $B_0$ used (all constraints)')
        ax.plot(Bs, get(1000, A, 1.0, 'Q_only', 'B0'), '--', color=c, lw=0.9)
    ax.set_xlabel('$B_{\\rm peak}$ (T)'); ax.set_ylabel('on-axis field $B_0$ at the optimum (T)'); ax.grid(alpha=0.3)
    ax.set_title('(c) field actually used (dashed: Q-limited only)', fontsize=8.5); ax.legend(fontsize=6.2)
    fig.suptitle('Smallest tokamak reaching Q$_{\\rm sci}\\geq$1000 under density, beta, q95, coil, divertor '
                 '($P_{\\rm sep}B/q_{95}AR$) and H-mode-access ($P_{\\rm sep}\\geq1.1P_{\\rm LH}$) limits - 0-D, IPB98(y,2), '
                 'ITER-like (NOMINAL) ledger', fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    os.makedirs(os.path.join(HERE, 'figures'), exist_ok=True)
    fig.savefig(os.path.join(HERE, 'figures', 'optimal_size.png'), dpi=180)
    fig.savefig(os.path.join(HERE, 'figures', 'optimal_size.pdf'))


if __name__ == '__main__':
    if '--plot' not in sys.argv:
        main()
    plot()
