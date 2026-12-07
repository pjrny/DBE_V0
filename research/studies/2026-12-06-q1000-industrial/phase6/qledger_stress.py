#!/usr/bin/env python3
"""Q-ledger stress test for the DBE paper (phase 6).

Extends the paper's 0-D D-T power balance  (nT tau_E)(Q) = (nT tau_E)_ign * Q/(Q+5)
with the effects that the paper's headline (2.9e21 keV s m^-3 for Q_sci = 1000) leaves out:

  * helium-ash dilution + He radiation, with He density set self-consistently by
    tau_He*/tau_E = rho*  (Reiter, Wolf & Kever 1990 particle balance, as used in Puetterich 2019 Sec. 3.1)
  * impurity line + recombination + bremsstrahlung radiation from coronal cooling rates L_Z(T_e)
    (Mavrin 2018 polynomial fits, coefficients as implemented in DeepMind TORAX, commit c0d7936)
  * fuel-ion bremsstrahlung  P_br = C_B n_e n_DT sqrt(T)  (C_B = 5.35e-37 W m^3 keV^-1/2, Freidberg 2007;
    impurity bremsstrahlung is already inside L_Z, so it is not double counted)
  * synchrotron loss (Albajar, Johner & Granata 2001 fit, Eqs. as implemented in TORAX)
  * density and temperature profiles  X(rho) = X0 (1 - rho^2)^alpha_X  in a cylinder (dV ~ 2 rho drho),
    peaking factor X0/<X> = 1 + alpha_X
  * prompt alpha-loss fraction f_aloss (fraction of alpha power not deposited)
  * optional D/T mix f_T = n_T/(n_D+n_T)
Reactivity: Bosch & Hale 1992 (same routine as sim/m2/model.py).

Definitions (stated because they change the number):
  Q = P_fus / P_aux ;  steady state:  P_aux + (1 - f_aloss) P_alpha = W/tau_E + P_br + P_line + P_syn
  W = 1.5 * integral (n_e + n_ion,total) T dV   (T_i = T_e = T)
  Reported triple products:
    "avg"  = <n_e> <T> tau_E          (volume averages; reduces to the paper's nT tau_E for flat profiles)
    "peak" = n_DT,0 T_0 tau_E         (Wurzel & Hsu 2022/2025 MCF convention n_i0 T_i0 tau_E*, used for the
                                       Lawson-plane overlay)
Everything here is our calculation; every input value is traced to a source in qledger_stress.md.
"""
import json, sys, os
import numpy as np
from dataclasses import dataclass, field, replace, asdict

KEV = 1.602176634e-16
E_ALPHA_KEV = 3.52e3
E_FUS_KEV = 17.59e3
C_B = 5.35e-37  # W m^3 keV^-1/2 (Freidberg 2007; same constant as the paper and sim/m2)

# ---------------------------------------------------------------- reactivity
def sigmav_dt(T):
    """Bosch & Hale (1992) D-T Maxwellian reactivity [m^3/s], T in keV (0.2-100 keV)."""
    T = np.clip(T, 0.2, 100.0)
    BG = 34.3827; mrc2 = 1124656.0
    C = [1.17302e-9, 1.51361e-2, 7.51886e-2, 4.60643e-3, 1.35e-2, -1.0675e-4, 1.366e-5]
    th = T / (1 - T * (C[1] + T * (C[3] + T * C[5])) / (1 + T * (C[2] + T * (C[4] + T * C[6]))))
    xi = (BG ** 2 / (4 * th)) ** (1 / 3)
    return C[0] * th * np.sqrt(xi / (mrc2 * T ** 3)) * np.exp(-3 * xi) * 1e-6

# ---------------------------------------------------------------- Mavrin 2018 coronal cooling rates
# Coefficients copied verbatim from torax/_src/physics/radiation/mavrin_coronal_cooling_rate.py
# (google-deepmind/torax commit c0d7936, 2026-10-08), which implements A.A. Mavrin (2018),
# Radiat. Eff. Defects Solids 173:5-6, 388-398. Columns = temperature intervals, rows = polynomial
# coefficients in X = log10(T_e/keV), highest power first; result is log10(L_Z / (W m^3)).
MAVRIN_L = {
    'He': np.array([[2.5020e-02], [-9.3730e-02], [1.0156e-01], [3.1469e-01], [-3.5551e01]]),
    'Be': np.array([[4.1690e-02], [-2.1384e-01], [3.8363e-01], [3.7270e-02], [-3.4765e01]]),
    'C':  np.array([[-7.2904e00, 4.4470e-02], [-1.6637e01, -2.9191e-01], [-1.2788e01, 6.8856e-01],
                    [-5.0085e00, -3.6687e-01], [-3.4738e01, -3.4174e01]]),
    'N':  np.array([[-6.9621e00, 5.8770e-02, 2.8350e-02], [-1.1570e01, -1.7160e-01, -2.2790e-01],
                    [-6.0605e00, 7.6272e-01, 7.0047e-01], [-2.3614e00, -5.9668e-01, -5.2628e-01],
                    [-3.4065e01, -3.3899e01, -3.3913e01]]),
    'O':  np.array([[0.0000e00, 1.4360e-02], [-5.3765e00, -2.0850e-01], [-1.7141e01, 7.9655e-01],
                    [-1.5635e01, -7.6211e-01], [-3.7257e01, -3.3640e01]]),
    'Ne': np.array([[1.5648e01, 1.7244e-01, -2.6930e-02], [2.8939e01, -3.9544e-01, 4.3960e-02],
                    [1.5230e01, 8.6842e-01, 2.9731e-01], [1.7309e00, -8.7750e-01, -4.5345e-01],
                    [-3.3132e01, -3.3290e01, -3.3410e01]]),
    'Ar': np.array([[1.5353e01, 4.9806e00, -8.2260e-02], [3.9161e01, -7.6887e00, 1.7480e-01],
                    [3.0769e01, 1.5389e00, 6.1339e-01], [6.5221e00, 5.4490e-01, -1.6674e00],
                    [-3.2155e01, -3.2530e01, -3.1853e01]]),
    'Kr': np.array([[-1.3564e01, -5.2704e00, 4.8356e-01], [-4.0133e01, -2.5865e00, -2.9674e00],
                    [-4.4723e01, 1.9148e00, 6.6831e00], [-2.1484e01, -5.0091e-01, -6.3683e00],
                    [-3.4512e01, -3.1399e01, -2.9954e01]]),
    'Xe': np.array([[2.5615e01, 1.0748e01, 1.0069e01, 1.0858e00], [5.9580e01, -1.1628e01, -3.6885e01, -7.5181e00],
                    [4.7081e01, 1.2808e00, 4.8614e01, 1.9619e01], [1.4351e01, 5.9339e-01, -2.7526e01, -2.2592e01],
                    [-2.9303e01, -3.1113e01, -2.5813e01, -2.2138e01]]),
    'W':  np.array([[-1.0103e-01, 5.1849e01, -3.6759e-01], [-1.0311e00, -6.3303e01, 2.6627e00],
                    [-9.5126e-01, 2.2824e01, -6.2740e00], [3.8304e-01, -2.9208e00, 5.2499e00],
                    [-3.0374e01, -3.0238e01, -3.2153e01]]),
}
MAVRIN_L_INT = {'C': [0.5], 'N': [0.5, 2.0], 'O': [0.3], 'Ne': [0.7, 5.0], 'Ar': [0.6, 3.0],
                'Kr': [0.447, 2.364], 'Xe': [0.5, 2.5, 10.0], 'W': [1.5, 4.0]}
# Mavrin 2018 average charge state fits (torax/_src/physics/charge_states.py, same commit).
MAVRIN_Z = {
    'Ne': np.array([[-2.5303e01, -6.4696e01, -5.3631e01, -1.3242e01, 8.9737e00],
                    [-7.0678e00, 3.6868e00, -8.0723e-01, 2.1413e-01, 9.9532e00],
                    [0.0, 0.0, 0.0, 0.0, 1.0e01]]),
    'Ar': np.array([[6.8717e00, -1.1595e01, -4.3776e01, -2.0781e01, 1.3171e01],
                    [-4.8830e-02, 1.8455e00, 2.5023e00, 1.1413e00, 1.5986e01],
                    [-5.9213e-01, 3.5667e00, -8.0048e00, 7.9986e00, 1.4948e01]]),
    'Kr': np.array([[1.3630e02, 4.6320e02, 5.6890e02, 3.0638e02, 7.7040e01],
                    [-1.0279e02, 6.8446e01, 1.5744e01, 1.5186e00, 2.4728e01],
                    [-2.4682e00, 1.3215e01, -2.5703e01, 2.3443e01, 2.5368e01]]),
    'Xe': np.array([[5.8178e02, 1.9967e03, 2.5189e03, 1.3973e03, 3.0532e02],
                    [8.6824e01, -2.9061e01, -4.8384e01, 1.6271e01, 3.2616e01],
                    [4.0756e02, -9.0008e02, 6.6739e02, -1.7259e02, 4.8066e01],
                    [-1.0019e01, 7.3261e01, -1.9931e02, 2.4056e02, -5.7527e01]]),
    'W':  np.array([[1.6823e01, 3.4582e01, 2.1027e01, 1.6518e01, 2.6703e01],
                    [-2.5887e02, -1.0577e01, 2.5532e02, -7.9611e01, 3.6902e01],
                    [1.5119e01, -8.4207e01, 1.5985e02, -1.0011e02, 6.3795e01]]),
}
MAVRIN_Z_INT = {'Ne': [0.5, 2.0], 'Ar': [0.6, 3.0], 'Kr': [0.447, 4.117], 'Xe': [0.3, 1.5, 8.0], 'W': [1.5, 4.0]}
Z_NUC = {'He': 2, 'Be': 4, 'C': 6, 'N': 7, 'O': 8, 'Ne': 10, 'Ar': 18, 'Kr': 36, 'Xe': 54, 'W': 74}


def L_Z(T, sp):
    """Coronal cooling rate [W m^3] (Mavrin 2018), T in keV, valid 0.1-100 keV (clipped)."""
    T = np.clip(np.asarray(T, float), 0.1, 100.0)
    X = np.log10(T)
    co = MAVRIN_L[sp]
    idx = np.searchsorted(MAVRIN_L_INT.get(sp, []), T) if sp in MAVRIN_L_INT else np.zeros_like(T, int)
    out = np.empty_like(T)
    for k in range(co.shape[1]):
        m = idx == k
        out[m] = 10 ** np.polyval(co[:, k], X[m])
    return out


def Z_avg(T, sp):
    """Average charge state (Mavrin 2018 fit for Ne, Ar, Kr, Xe, W; fully stripped otherwise)."""
    T = np.clip(np.asarray(T, float), 0.1, 100.0)
    if sp not in MAVRIN_Z:
        return np.full_like(T, Z_NUC[sp], dtype=float)
    X = np.log10(T)
    idx = np.searchsorted(MAVRIN_Z_INT[sp], T)
    out = np.empty_like(T)
    for k in range(MAVRIN_Z[sp].shape[0]):
        m = idx == k
        out[m] = np.polyval(MAVRIN_Z[sp][k], X[m])
    return np.minimum(out, Z_NUC[sp])

# ---------------------------------------------------------------- synchrotron (Albajar 2001)
def P_sync_W(R, a, kappa, B, ne0_20, Te0, alpha_n, alpha_T, beta_T=2.0, refl=0.6):
    """Albajar, Johner & Granata, Nucl. Fusion 41 (2001) 665, Eqs. 13-15, in the form implemented in
    TORAX cyclotron_radiation_heat_sink.py (prefactor 3.84e-2 W == 3.84e-8 MW). Returns watts."""
    if refl >= 1.0:
        return 0.0
    p_a0 = 6.04e3 * a * ne0_20 / B
    G = 0.93 * (1 + 0.85 * np.exp(-0.82 * R / a))
    K = ((alpha_n + 3.87 * alpha_T + 1.46) ** -0.79 * (1.98 + alpha_T) ** 1.36 * beta_T ** 2.14
         * (beta_T ** 1.53 + 1.87 * alpha_T - 0.16) ** -1.33)
    return (3.84e-2 * np.sqrt(1 - refl) * R * a ** 1.38 * kappa ** 0.79 * B ** 2.62 * ne0_20 ** 0.38
            * Te0 * (16 + Te0) ** 2.61 * (1 + 0.12 * Te0 / p_a0 ** 0.41) ** -1.51 * K * G)

# ---------------------------------------------------------------- case definition
@dataclass
class Case:
    name: str
    alpha_n: float = 0.0          # n_e(rho) = n0 (1-rho^2)^alpha_n
    alpha_T: float = 0.0          # T(rho)  = T0 (1-rho^2)^alpha_T
    ne_avg: float = 1.0e20        # <n_e> [m^-3]
    rho_star: float = 0.0         # tau_He*/tau_E ; 0 -> use c_He_fixed
    c_He_fixed: float = 0.0       # n_He/n_e if rho_star == 0
    imp: dict = field(default_factory=dict)   # {species: n_Z/n_e}
    f_aloss: float = 0.0          # fraction of alpha power promptly lost
    f_T: float = 0.5              # n_T/(n_D+n_T)
    brems: bool = True
    line: bool = True
    sync: bool = True
    refl: float = 0.6             # synchrotron wall reflectivity
    R: float = 6.2; a: float = 2.0; kappa: float = 1.7; B: float = 5.3; V: float = 837.0
    note: str = ''

NR = 400
_rho = (np.arange(NR) + 0.5) / NR
_w = 2 * _rho / NR                # cylinder volume weights, sum = 1


def profiles(c: Case, T_avg):
    sn = (1 - _rho ** 2) ** c.alpha_n; sT = (1 - _rho ** 2) ** c.alpha_T
    ne = c.ne_avg * sn / np.sum(_w * sn)
    T = np.maximum(T_avg * sT / np.sum(_w * sT), 0.05)
    return ne, T


def volume_terms(c: Case, T_avg, c_He):
    """Per-unit-volume (volume-averaged) powers [W m^-3] and stored energy density [J m^-3] for given c_He."""
    ne, T = profiles(c, T_avg)
    Zs = {sp: Z_avg(T, sp) for sp in c.imp}
    cDT = 1 - 2 * c_He - sum(Zs[sp] * f for sp, f in c.imp.items())   # quasi-neutrality, local
    if np.any(cDT <= 0):
        return None
    nDT = cDT * ne
    nD, nT_ = (1 - c.f_T) * nDT, c.f_T * nDT
    sv = sigmav_dt(T)
    S = nD * nT_ * sv                                   # reactions m^-3 s^-1
    Pa = S * E_ALPHA_KEV * KEV
    Pf = S * E_FUS_KEV * KEV
    nion = nDT + c_He * ne + sum(f * ne for f in c.imp.values())
    Wd = 1.5 * (ne + nion) * T * KEV
    Pbr = C_B * ne * nDT * np.sqrt(T) if c.brems else 0 * T     # hydrogenic brems only
    Pline = np.zeros_like(T)
    if c.line:
        Pline = Pline + ne * c_He * ne * L_Z(T, 'He')            # He: brems+recombination (Mavrin)
        for sp, f in c.imp.items():
            Pline = Pline + ne * f * ne * L_Z(T, sp)
    else:  # if line radiation is switched off, keep impurity/He bremsstrahlung only
        Pbr = Pbr + C_B * ne * ne * np.sqrt(T) * (4 * c_He + sum(Zs[sp] ** 2 * f for sp, f in c.imp.items())) if c.brems else Pbr
    avg = lambda x: float(np.sum(_w * x))
    out = dict(S=avg(S), Pa=avg(Pa), Pf=avg(Pf), W=avg(Wd), Pbr=avg(Pbr), Pline=avg(Pline),
               ne=avg(ne), T=avg(T), ne0=float(ne[0]), T0=float(T[0]), nDT0=float(nDT[0]),
               Zeff=avg(ne * (cDT + 4 * c_He + sum(Zs[sp] ** 2 * f for sp, f in c.imp.items()))) / avg(ne),
               cDT=avg(nDT) / avg(ne))
    Psy = 0.0
    if c.sync:
        Psy = P_sync_W(c.R, c.a, c.kappa, c.B, out['ne0'] / 1e20, out['T0'], c.alpha_n, c.alpha_T, 2.0, c.refl) / c.V
    out['Psyn'] = Psy
    return out


def tau_for(c: Case, T_avg, c_He, Q):
    v = volume_terms(c, T_avg, c_He)
    if v is None:
        return None, None
    heat = (1 - c.f_aloss) * v['Pa'] + (v['Pf'] / Q if np.isfinite(Q) else 0.0)
    net = heat - v['Pbr'] - v['Pline'] - v['Psyn']
    if net <= 0:
        return None, v
    return v['W'] / net, v


def solve_point(c: Case, T_avg, Q):
    """Return dict with tau_E and triple products, He self-consistent if rho_star > 0, else None if no burn."""
    if c.rho_star <= 0:
        tau, v = tau_for(c, T_avg, c.c_He_fixed, Q)
        if tau is None:
            return None
        cHe = c.c_He_fixed
    else:
        # g(cHe) = cHe - rho* tau_E(cHe) S(cHe)/<n_e>; take the smallest root (accessible branch)
        imp_Z = 0.0
        grid = np.linspace(0, 0.49, 99)
        prev = None; root = None
        for x in grid:
            tau, v = tau_for(c, T_avg, x, Q)
            g = (x - c.rho_star * tau * v['S'] / v['ne']) if tau is not None else np.nan
            if prev is not None and np.isfinite(prev[1]) and np.isfinite(g) and prev[1] < 0 <= g:
                lo, hi = prev[0], x
                for _ in range(50):
                    mid = 0.5 * (lo + hi)
                    tm, vm = tau_for(c, T_avg, mid, Q)
                    gm = mid - c.rho_star * tm * vm['S'] / vm['ne'] if tm is not None else 1.0
                    if gm < 0: lo = mid
                    else: hi = mid
                root = 0.5 * (lo + hi); break
            if not np.isfinite(g):
                break  # radiation/dilution collapse before a root: no steady burn on this branch
            prev = (x, g)
        if root is None:
            return None
        cHe = root
        tau, v = tau_for(c, T_avg, cHe, Q)
    return dict(T_avg=T_avg, T0=v['T0'], tauE=tau, cHe=cHe, Zeff=v['Zeff'], cDT=v['cDT'],
                nTt_avg=v['ne'] * T_avg * tau, nTt_peak=v['nDT0'] * v['T0'] * tau,
                Pfus_MW=v['Pf'] * c.V / 1e6, Pbr_MW=v['Pbr'] * c.V / 1e6, Pline_MW=v['Pline'] * c.V / 1e6,
                Psyn_MW=v['Psyn'] * c.V / 1e6, Paux_MW=(v['Pf'] / Q * c.V / 1e6 if np.isfinite(Q) else 0.0))


TGRID = np.round(np.concatenate([np.arange(3.0, 10, 0.25), np.arange(10, 40.01, 0.5)]), 3)


def scan(c: Case, Q, Tgrid=TGRID):
    return [solve_point(c, T, Q) for T in Tgrid]


def minimum(c: Case, Q, key='nTt_avg', Tgrid=TGRID):
    pts = [p for p in scan(c, Q, Tgrid) if p is not None]
    if not pts:
        return None
    p = min(pts, key=lambda d: d[key])
    # refine around the minimum
    T0 = p['T_avg']; fine = np.linspace(max(2.0, T0 - 1.0), T0 + 1.0, 41)
    pts2 = [q for q in scan(c, Q, fine) if q is not None]
    return min(pts2 + [p], key=lambda d: d[key])

# ---------------------------------------------------------------- cases (each value sourced in qledger_stress.md)
ITER_GEOM = dict(R=6.2, a=2.0, kappa=1.7, B=5.3, V=837.0)          # iter.org table (2004); GS22 Sec. 10
DEMO_GEOM = dict(R=9.1, a=9.1 / 3.1, kappa=1.59, B=5.7, V=2500.0)    # Wenninger 2017 Table I (V: our estimate, only
                                                                     # used for MW totals, not for nT tau)
ARC_GEOM = dict(R=3.3, a=1.13, kappa=1.84, B=9.2, V=141.0)           # Sorbom 2015 Table 1

PAPER = Case('paper (flat, clean, brems only)', sync=False, line=False, note='reproduces paper Eq. QQ5 + brems')
PAPER_NOBR = replace(PAPER, name='paper (no radiation)', brems=False)

BEST = Case('BEST', alpha_n=0.38, alpha_T=0.93, ne_avg=1.0e20, rho_star=4.0, imp={'W': 1.5e-5},
            f_aloss=0.0, refl=0.9, **ITER_GEOM,
            note='ARC peaking (n0/<n>=1.38, T0/<T>=1.93); rho*=4 (lowest observed, Bosch 1997 via Puetterich 2019); '
                 'W 1.5e-5 (SPARC, Creely 2020) and nothing else; no alpha loss; R_w=0.9 (TORAX default)')
NOMINAL = Case('NOMINAL', alpha_n=0.45, alpha_T=0.25, ne_avg=1.0e20, rho_star=5.0, imp={'Be': 0.02, 'Ar': 0.0012},
               f_aloss=0.005, refl=0.6, **ITER_GEOM,
               note='ITER inductive scenario as fitted in PROCESS (Kovari 2014 Table 5): alpha_n=0.45, alpha_T=0.25, '
                    'Be 2%, Ar 0.12%, tau_He/tau_E=5; alpha ripple loss <=0.5% (Kramer 2009); R_w=0.6 (PROCESS default)')
WORST = Case('WORST', alpha_n=0.0, alpha_T=0.0, ne_avg=1.0e20, rho_star=12.6, imp={'Xe': 3.9e-4, 'W': 1.0e-4},
             f_aloss=0.03, refl=0.6, **ITER_GEOM,
             note='rho*=12.6 (Wenninger 2017 sensitivity case); Xe 3.9e-4 (EU DEMO1 2015); W 1e-4 (COREDIV/DEMO2, '
                  'Wenninger 2017); alpha loss 3% (SPARC first-orbit 2.8% + ripple 0.25%, Scott 2020); flat profiles')
PESSIMISTIC = Case('PESSIMISTIC', alpha_n=0.0, alpha_T=0.0, ne_avg=1.0e20, rho_star=6.5, imp={'Xe': 3.9e-4, 'W': 5.0e-5},
                   f_aloss=0.03, refl=0.6, **ITER_GEOM,
                   note='a WORST that still burns: EU DEMO1 2015 impurity mix (Xe 3.9e-4, W 5e-5, c_He 10% <-> rho*=6.5, '
                        'Wenninger 2017) with flat profiles, 3% alpha loss, R_w=0.6')
ALL_CASES = [PAPER, BEST, NOMINAL, PESSIMISTIC, WORST]


def main(outdir='.'):
    res = {}
    # ---- 1. validation against the paper's own numbers
    v = {}
    for nm, c in [('noRad', PAPER_NOBR), ('brems', PAPER)]:
        for Q in [np.inf, 1000.0, 10.0]:
            m = minimum(c, Q)
            v[f'{nm}_Q{Q}'] = dict(nTt=m['nTt_avg'], T=m['T_avg'])
    res['validation_paper'] = v
    # ---- 2. validation against Puetterich 2019 0D model (flat, ignition, He only): burn exists only for rho* < 15.2
    def burns(rs, imp=None, Q=np.inf):
        c = replace(PAPER, name='p19', line=True, rho_star=rs, imp=imp or {})
        return minimum(c, Q) is not None
    lo, hi = 5.0, 30.0
    for _ in range(25):
        mid = 0.5 * (lo + hi)
        if burns(mid): lo = mid
        else: hi = mid
    res['validation_rho_crit_ignition_flat'] = lo
    # Xe at rho*=5 (Puetterich: max 4.6e-4 for ignition, 0D)
    lo, hi = 0.0, 2e-3
    for _ in range(25):
        mid = 0.5 * (lo + hi)
        if burns(5.0, {'Xe': mid}): lo = mid
        else: hi = mid
    res['validation_Xe_max_rho5_ignition_flat'] = lo
    # ---- 3. sanity: ITER Q=10 and EU DEMO1 2015
    iter_c = Case('ITER check', alpha_n=0.45, alpha_T=0.25, ne_avg=1.01e20, rho_star=0.0,
                  c_He_fixed=0.032 * 0.85, imp={'Be': 0.02, 'Ar': 0.0012}, f_aloss=0.0, refl=0.6, **ITER_GEOM)
    p = solve_point(iter_c, 8.0, 10.0)
    res['sanity_ITER_Q10_at_<T>=8keV'] = p
    demo_c = Case('DEMO1 2015 check', alpha_n=0.3, alpha_T=1.1, ne_avg=1.01e20 / 1.3, rho_star=0.0, c_He_fixed=0.10,
                  imp={'Xe': 3.9e-4, 'W': 5e-5}, f_aloss=0.0, refl=0.6, **DEMO_GEOM)
    p = solve_point(demo_c, 27.4 / 2.1, 2037 / 50)
    res['sanity_DEMO1_2015_Q41'] = p
    # Wenninger's tau_E subtracts only P_rad,core (rho<0.6), not all radiation: bracket it
    Pa = p['Pfus_MW'] / (1 + 14.06 / 3.52)
    Wth = p['tauE'] * (Pa + p['Paux_MW'] - p['Pbr_MW'] - p['Pline_MW'] - p['Psyn_MW'])
    res['sanity_DEMO1_2015_tauE_no_rad_subtraction'] = Wth / (Pa + p['Paux_MW'])
    res['sanity_DEMO1_2015_Wth_MJ'] = Wth
    # ---- 4. the bands
    bands = {}
    for c in ALL_CASES:
        for Q in [10.0, 50.0, 1000.0, np.inf]:
            m = minimum(c, Q)
            bands[f'{c.name}|Q={Q}'] = m
            mp = minimum(c, Q, key='nTt_peak')
            bands[f'{c.name}|Q={Q}|peakconv'] = mp
    res['bands'] = bands
    # ---- 5. one-at-a-time sensitivities on top of PAPER (Q=1000), ratio to paper value
    base = minimum(PAPER, 1000.0)['nTt_avg']
    sens = {}
    def add(label, c):
        m = minimum(c, 1000.0)
        sens[label] = None if m is None else dict(ratio=m['nTt_avg'] / base, nTt=m['nTt_avg'], T=m['T_avg'],
                                                   cHe=m['cHe'], Zeff=m['Zeff'])
    PL = replace(PAPER, line=True)
    for rs in [4, 5, 6.5, 8, 10, 12.6]:
        add(f'He ash rho*={rs}', replace(PL, rho_star=rs))
    for sp, vals in [('W', [1.5e-5, 5e-5, 1e-4, 2e-4]), ('Xe', [1e-4, 3.9e-4]), ('Ar', [1.2e-3, 5e-3]),
                     ('Be', [0.02]), ('Ne', [0.01])]:
        for x in vals:
            add(f'{sp} {x:g}', replace(PL, imp={sp: x}))
    for an, aT, lab in [(0.45, 0.25, 'ITER fit (Kovari)'), (0.38, 0.93, 'ARC'), (0.3, 1.1, 'DEMO1 2015')]:
        add(f'profiles {lab} an={an} aT={aT}', replace(PL, alpha_n=an, alpha_T=aT))
    for fa in [0.005, 0.03, 0.05]:
        add(f'alpha loss {fa}', replace(PL, f_aloss=fa))
    for rw in [0.9, 0.6, 0.0]:
        add(f'synchrotron ITER geom R_w={rw}', replace(PL, sync=True, refl=rw))
        add(f'synchrotron ARC geom R_w={rw}', replace(PL, sync=True, refl=rw, **ARC_GEOM, ne_avg=1.3e20))
    for fT in [0.45, 0.4]:
        add(f'D/T mix f_T={fT}', replace(PL, f_T=fT))
    res['sensitivity_Q1000_vs_paper'] = sens
    # ---- 6. divergence: critical rho*, W and Xe concentration for Q = 10, 1000, inf (flat, otherwise clean)
    crit = {}
    for Q in [10.0, 1000.0, np.inf]:
        lo, hi = 1.0, 40.0
        for _ in range(22):
            mid = 0.5 * (lo + hi)
            if minimum(replace(PL, rho_star=mid), Q) is not None: lo = mid
            else: hi = mid
        crit[f'rho*_crit|Q={Q}|flat'] = lo
        lo, hi = 1.0, 40.0
        for _ in range(22):
            mid = 0.5 * (lo + hi)
            if minimum(replace(NOMINAL, rho_star=mid), Q) is not None: lo = mid
            else: hi = mid
        crit[f'rho*_crit|Q={Q}|NOMINAL-other-params'] = lo
        for base_c, lab in [(PESSIMISTIC, 'PESSIMISTIC'), (WORST, 'WORST')]:
            lo, hi = 0.5, 40.0
            if minimum(replace(base_c, rho_star=lo), Q) is None:
                crit[f'rho*_crit|Q={Q}|{lab}-other-params'] = None
            else:
                for _ in range(18):
                    mid = 0.5 * (lo + hi)
                    if minimum(replace(base_c, rho_star=mid), Q) is not None: lo = mid
                    else: hi = mid
                crit[f'rho*_crit|Q={Q}|{lab}-other-params'] = lo
        for sp in ['W', 'Xe', 'Ar']:
            lo, hi = 0.0, 0.05
            for _ in range(30):
                mid = 0.5 * (lo + hi)
                if minimum(replace(PL, rho_star=5.0, imp={sp: mid}), Q) is not None: lo = mid
                else: hi = mid
            crit[f'c_{sp}_crit|Q={Q}|flat,rho*=5'] = lo
    res['critical'] = crit
    # ---- 7. curves for the figure
    curves = {}
    for c in ALL_CASES:
        for Q in [10.0, 1000.0]:
            pts = scan(c, Q)
            curves[f'{c.name}|{Q}'] = [(p['T_avg'], p['T0'], p['nTt_avg'], p['nTt_peak']) if p else None for p in pts]
    res['curves'] = curves
    res['cases'] = {c.name: asdict(c) for c in ALL_CASES}
    def clean(o):
        if isinstance(o, dict): return {k: clean(x) for k, x in o.items()}
        if isinstance(o, (list, tuple)): return [clean(x) for x in o]
        if isinstance(o, (np.floating, float)): return None if not np.isfinite(o) else float(o)
        if isinstance(o, np.integer): return int(o)
        return o
    with open(os.path.join(outdir, 'qledger_results.json'), 'w') as f:
        json.dump(clean(res), f, indent=1)
    return res


# ---------------------------------------------------------------- figure
LAWSON_REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src', 'lawson-criterion-paper', 'data',
                           'experimental_results.pkl')
# shots chosen from the Wurzel & Hsu dataset (repo commit 4ae563b); conventions follow that paper:
# MCF: n_i0 * T_i0 * tau_E*  (n_e0 substituted if n_i0 missing, T_e0 if T_i0 missing)
# ICF: nT tau = (p_stag tau_stag / 2) * 6.325e20 keV s m^-3 per (atm s)  [their conversion]
PICK = {'JET 42976 (1997 DTE1)': '42976', 'JET 99972 (2021 DTE2)': '99972', 'JET 104600 (2023 DTE3)': '104600',
        'JT-60U E26939 (1996)': 'E26939', 'JT-60U E31872 (1998)': 'E31872',
        'NIF N210808 (2021)': 'N210808', 'NIF N221204 (2022)': 'N221204'}


def experimental_points():
    import pandas as pd
    d = pd.read_pickle(LAWSON_REPO)
    pts = []
    for lab, shot in PICK.items():
        row = d[d['Shot'].astype(str).str.strip() == shot]
        if row.empty:
            continue
        r = row.iloc[0]
        f = lambda k: float(r[k]) if r[k] is not None and str(r[k]) not in ('nan', 'None', '') else np.nan
        if np.isfinite(f('p_stag')):
            T = f('T_i_avg') if np.isfinite(f('T_i_avg')) else f('T_e_avg')
            if not np.isfinite(T):
                T = f('T_i_max') if np.isfinite(f('T_i_max')) else f('T_e_max')
            pt = f('p_stag') * 1e9 / 1.01325 * f('tau_stag')          # Gbar -> atm, times s
            pts.append((lab, T, pt / 2 * 6.325e20, 'ICF'))
        else:
            T = f('T_i_max') if np.isfinite(f('T_i_max')) else f('T_e_max')
            n = f('n_i_max') if np.isfinite(f('n_i_max')) else f('n_e_max')
            pts.append((lab, T, n * T * f('tau_E_star'), 'MCF'))
    return pts


def plot(outdir='.'):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.ticker
    r = json.load(open(os.path.join(outdir, 'qledger_results.json')))
    cur = r['curves']
    fig, axs = plt.subplots(1, 2, figsize=(14, 6), sharey=False)
    sty = {'paper (flat, clean, brems only)': ('k', 'paper ledger (flat, brems only)'),
           'BEST': ('tab:green', 'BEST'), 'NOMINAL': ('tab:blue', 'NOMINAL'),
           'PESSIMISTIC': ('tab:red', 'PESSIMISTIC (WORST has no burn)')}
    for ax, conv in zip(axs, ['avg', 'peak']):
        for name, (col, lab) in sty.items():
            for Q, ls in [('10.0', '--'), ('1000.0', '-')]:
                pts = [p for p in cur[f'{name}|{Q}'] if p]
                if not pts:
                    continue
                T = [p[0] if conv == 'avg' else p[1] for p in pts]
                y = [p[2] if conv == 'avg' else p[3] for p in pts]
                ax.plot(T, y, ls, color=col, label=f'{lab}, Q={float(Q):g}')
        # shaded band between BEST and WORST at Q=1000 on a common T grid
        b = {nm: {round(p[0], 3): (p[1], p[2], p[3]) for p in cur[f'{nm}|1000.0'] if p} for nm in ['BEST', 'WORST']}
        ax.axhline(2.9e21, color='grey', lw=0.8, ls=':')
        ax.text(3.2, 3.1e21, 'paper headline 2.9e21', color='grey', fontsize=8)
        ax.set_xscale('log'); ax.set_yscale('log')
        ax.set_xlim(3, 60); ax.set_ylim(5e19, 1e23)
        ax.set_xticks([3, 5, 10, 20, 40, 60]); ax.set_xticklabels(['3', '5', '10', '20', '40', '60']); ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.grid(True, which='both', alpha=0.3)
    axs[0].set_xlabel(r'$\langle T\rangle$ (keV)')
    axs[0].set_ylabel(r'$\langle n_e\rangle\langle T\rangle\tau_E$ (keV s m$^{-3}$)')
    axs[0].set_title('(a) volume-average convention (= paper convention for flat profiles)')
    axs[1].set_xlabel(r'$T_{i0}$ (keV)')
    axs[1].set_ylabel(r'$n_{DT,0}T_{0}\tau_E$ (keV s m$^{-3}$)')
    axs[1].set_title('(b) peak convention (Wurzel & Hsu) + achieved points')
    for lab, T, y, kind in experimental_points():
        m = 'o' if kind == 'MCF' else '*'
        axs[1].plot(T, y, m, ms=9 if kind == 'ICF' else 7, mec='k',
                    color='orange' if 'JET' in lab else ('purple' if 'JT-60' in lab else 'gold'))
        off = {'NIF N210808 (2021)': (-60, 8), 'NIF N221204 (2022)': (6, -12)}.get(lab, (4, 4))
        axs[1].annotate(lab, (T, y), textcoords='offset points', xytext=off, fontsize=7)
    axs[0].legend(fontsize=7, loc='upper right', ncol=2)
    axs[1].legend(fontsize=7, loc='upper right', ncol=2)
    fig.suptitle('Q_sci ledger stress test: required triple product vs temperature (0-D, Bosch-Hale, self-consistent He, '
                 'Mavrin line rad., Albajar sync.)', fontsize=10)
    fig.text(0.5, 0.005, 'NIF (stars) uses the ICF Lawson parameter mapping of Wurzel & Hsu (p tau/2); its "Q" is target gain, '
             'not a steady-state Q - shown for orientation only.', ha='center', fontsize=7)
    fig.tight_layout(rect=(0, 0.02, 1, 0.96))
    os.makedirs(os.path.join(outdir, 'figures'), exist_ok=True)
    fig.savefig(os.path.join(outdir, 'figures', 'lawson_bands.png'), dpi=150)
    return experimental_points()


if __name__ == '__main__':
    import sys
    out = os.path.dirname(os.path.abspath(__file__))
    if '--plot' in sys.argv:
        for p in plot(out):
            print(p)
        sys.exit(0)
    r = main(out)
    plot(out)
    print(json.dumps({k: r[k] for k in ['validation_paper', 'validation_rho_crit_ignition_flat',
                                         'validation_Xe_max_rho5_ignition_flat', 'sanity_ITER_Q10_at_<T>=8keV',
                                         'sanity_DEMO1_2015_Q41']}, indent=1, default=float))
