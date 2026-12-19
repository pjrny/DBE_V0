# Consolidated changes to `paper/main.tex` (Phases 2–7): APPROVED 2026-12-09, synced with Phase 8

**Status:** approved by Oscar on 2026-12-09 and synced with the Phase 8 source corrections (see `changes/SYNC_LOG_2026-12-09.md`).
- 39 edits are **apply** and 1 is **skipped** (C-40, underspecified). The 5 edits in the Bus A/B/C part of the paper (C-16, C-18, C-19, C-26, C-33) were held at first; Oscar released them on 2026-12-09 and they are applied. This concerns the paper text only; the Observatory site's Engine section is not touched.
- Nothing is applied by this file. The edits are applied in the paper PR, and Oscar merges it.
- This file replaces `phase2/MAIN_TEX_CHANGES.md` plus the change proposals in `phase3/PHASE4_6_INPUTS.md`, `phase5/PHASE6_INPUTS.md`, `phase6/PHASE7_INPUTS.md` (P7-6) and Phase 7.
- Generated from `changes_data.py` by `build_changes.py` and `render_md.py`. The machine-readable copy is `changes.json`.

**How to read an entry:**
- **status:** `apply`, `held` or `skipped`, with the reason for the last two. A **synced** line says what changed from the 8 Dec version.
- **kind:** `replace` swaps OLD for NEW. `insert_after` and `insert_before` place NEW next to the OLD anchor.
- **Anchor check:** every OLD text was checked automatically. Each appears **verbatim and exactly once** in the baseline `main.tex` (40 of 40). The apply script re-checks it on the evolving text before each edit.
- NEW is LaTeX. The eight bracketed placeholders of the 8 Dec list were written out as LaTeX during the sync (logged).

## Read first: what changed since the Phase 2 list

1. **The Q_eng cap is withdrawn as a universal number (Helios reconciliation, Phase 7).**
   - Phase 2, Phase 4 and main.tex define f_pump the same way: electric coolant-pumping power divided by **total thermal power**. Kembleton 2022 gives "~10% of total thermal power … if helium is the coolant, less for water" (`sources/kembleton.txt`, l. 519–521).
   - The ceiling η_th/f_pump = 3.75–4.6 is therefore specific to helium-cooled pebble-bed (HCPB) pumping.
   - Thea Energy's Helios design (Swanson et al., *Fusion Eng. Des.* 232 (2026) 115999; arXiv 2512.08027) is a preconceptual company design with a published ledger: 22 MWe of pumping on 1094 MW thermal, so f_pump = 2.0%. With η of 0.40–0.42, the ceiling is about 20.
   - Its own ledger, in our convention (P_e,gross before pumping, over all recirculating power): 460/(22+48) gives **Q_eng = 6.6**. Its own convention (438/48) gives **9.1**. **Q_wall = 958/70 = 13.7.**
   - Theorem F-09 stands; only its numerical inputs change. C-10 restates the range as design-dependent.
   - Q_eng = 1000 is still excluded: it needs f_pump < 0.05% and Q_sci ≥ 4,272.
2. **Knife edge.** Phase 2 T10 (a 1% loss gives Q≈330) is kept, but only as a fixed-operating-point identity. The Phase 5 and Phase 6 dynamic results are added in C-15, with the condition α_P ≥ 0.42, gated by E1.
3. **New items from Phase 7:**
   - the Oscar-approved ledger line Q_sci = 5f/(1−f), f = Q/(Q+5) (C-13, C-14, C-03);
   - the Q_wall definition and table (C-11, C-12);
   - the architecture section (C-37);
   - the Moonshot appendix and the ARC paragraph (C-39);
   - an evidence label and tier column in the scorecard (C-40).
4. **Discarded, never to be cited:** the B⁴ ratios 19.8× and 53.6× from the 8 Dec discovery entry. They compared on-axis field with peak coil field. None of the changes below uses them.

## Mapping from earlier IDs

| Earlier | Now |
|---|---|
| P2 T1 | C-01 |
| P2 T2 | C-02 |
| P2 T3 | C-04 |
| P2 T4 | C-05 |
| P2 T5 | C-08, C-09 |
| P2 T6 | C-10 (restated) |
| P2 T7 | C-21 |
| P2 T8 | C-22 |
| P2 T9 | C-18 |
| P2 T10 | C-15 |
| P2 D1 | C-03, C-06, C-08 |
| P2 D2 | C-24 |
| P2 D3 | C-25 |
| P2 D4 | C-26 |
| P2 D5 | C-27 |
| P2 D6 | C-28 |
| P2 D7 | C-29 |
| P2 D8 | C-30 |
| P2 D9 | C-31 |
| P2 D10 | C-32 |
| P2 D11 | C-19 |
| P2 D12 | C-33 |
| P2 D13 | C-34 |
| Phase 3 (margins, sensitivities, A-008 band) | C-01, C-09, C-23 |
| Phase 4 F-03..05 | C-15 |
| Phase 4 F-06 | C-17, C-32 |
| Phase 4 F-08 | C-35 |
| Phase 4 F-09/F-10 | C-10 |
| Phase 4 disproofs | C-38 |
| Phase 4 Lean | C-34 |
| Phase 5 P6-1 | C-15 |
| Phase 5 P6-2 | C-16 |
| Phase 5 P6-4/P6-5 | C-20 |
| Phase 5 P6-6 | C-34 |
| Phase 5 P6-7 | C-33 |
| Phase 6 TORAX | C-15, C-16, C-17, C-08 |
| Phase 6 roadmap | C-36 |
| Phase 7 | C-03, C-08, C-10–C-14, C-37, C-39, C-40 |

## New bibliography entries

The 17 entries are in `changes/bib_additions.bib` (every key was checked absent from `references.bib`). They carry the Phase 8 corrections:
- `Wade1995PRL`: Wade et al., PRL 74, 2702 (1995), read. Helium removal time about 10–20 τ_E, limited by the exhaust (pump) efficiency; not 8–15.
- `Gruber2009AUGW`: Gruber et al., Nucl. Fusion 49, 115014 (2009). AUG tungsten concentration below 3×10⁻⁵ (not Neu, not 5×10⁻⁵).
- `Hogeweij2015ITERW`: ITER tungsten tolerance, about 2–3×10⁻⁵ (hybrid, steady state) to 7×10⁻⁵ (inductive).
- `Solano2023JETLH`: JET isotope L–H threshold. P_sep = 4.3 (D), 3.0 (DT), 1.75 (T) MW. The "20% lower in DT" claim is dropped.
- `SteinLubrano2025PoP`: Stein-Lubrano, Phys. Plasmas 32, 042510 (2025). Source of the SPI radiated fractions 0.84 and 0.92 (not Sheikh 2021).
- `Sheikh2021JETSPI`, `Kiptily2023PRL`, `Harrison2024MASTU`, `Frassinetti2021JETped`, `Verdoolaege2021DB5`: cited only for what the Phase 8 text reports from them.
- `Swanson2026Helios`: Swanson et al., Fusion Eng. Des. 232 (2026) 115999 (preconceptual company design).
- `PlasmaLean`, `Tajmar2022CEAS` (key was `Tajmar2022`), `Hulet1985PRL`, `CEA2025WEST`, `HFIPS2025EAST`, `JLab2026SPF`.

`Putvinski2019pB`, `Kulsrud1982` and `TORAXcode` already exist in `references.bib`.

**Dropped (not in any NEW text as a claim):** JET DT L–H "20% lower"; EAST bootstrap fraction ≈50% and H98 1.3; the JET-ILW pedestal trend; the CENTAUR numbers; SPARC W 1.5×10⁻⁵; the Wade "search level" flag.

## Outside main.tex

- **MASTER_PROMPT.md and the profile:** done by Oscar separately. Not in this change set.
- **Observatory catalog:** Helios and the third magnet paper should be entered as journal papers. Drop the 19.8× and 53.6× B⁴ ratios from the discovery entry. These are append-only edits for the discovery routine, not done here. (No CENTAUR numbers are carried over.)

## Changes

### C-01 (P2 T1 + P3 + P7): Abstract, minimum-machine sentence

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-29/A-30/A-32 (PC-01, PC-05, OI-039); Phase 3 A-015 margins; F-13. Label PLAUSIBLE / CONDITIONAL (0-D chain, +-20%).

OLD:
```latex
$\Qsci=1000$ needs a major radius of about 2.9--3.3\,m and about 1--1.6\,GW of fusion power with 23\,T REBCO coils, and 4.8--6.0\,m with 11.8\,T Nb$_3$Sn coils.
```
NEW:
```latex
with the EU-DEMO divertor limit and an H-mode power floor enforced, $\Qsci=1000$ needs a major radius of about 6.7\,m at $A=3$ (about 5.4\,m at $A=2.5$) at zero operating margin, and 6.25--7.85\,m with a 5\% margin, with either 11.8\,T or 23\,T coils, and about 0.7\,GW of fusion power; about 4.2--4.4\,m if divertor capability doubles. Ignoring exhaust, the floor would be 2.9--3.3\,m with 23\,T coils.
```

### C-02 (P2 T2): Abstract, Q=10 vs 1000 radius

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-31.

OLD:
```latex
Because $Q=1000$ is nearly ignition, it costs only about 10--25\% more radius than $Q=10$;
```
NEW:
```latex
Because $Q=1000$ is nearly ignition, it costs only 10--25\% more radius than $Q=10$ when exhaust is ignored, but about 70\% more once helium ash, radiation and the exhaust limits are included;
```

### C-03 (P2 D1 + P7): Abstract, 'within 1% of ignition'

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-05 (precision); Phase 7 approved ledger line (definitional arithmetic, Lean Q_of_frac). VERIFIED / PROVED.

OLD:
```latex
so $\Qsci=1000$ lies within 1\% of ignition.
```
NEW:
```latex
so $\Qsci=1000$ needs 99.5\% of the ignition triple product; equivalently, alpha particles must supply $f=Q/(Q+5)=99.50\%$ of the plasma heating.
```

### C-04 (P2 T3): Plain-language box, 'How big would it be?'

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-29, A-32.

OLD:
```latex
Under standard assumptions, at least about 3\,m in major radius with the best superconducting magnets demonstrated, producing more than a gigawatt of fusion power.
```
NEW:
```latex
About 5--7\,m in major radius once the heat-exhaust limit is respected (about 3\,m only if exhaust could be handled several times better than planned for EU-DEMO), producing roughly 0.7\,GW of fusion power.
```

### C-05 (P2 T4): Sec. minmachine, item 'Field buys size'

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-30 (PC-05, PC-13). Also: move item 4 ('Exhaust binds before size') to position 1 and add Table minmachine-X (6.7 / 5.4 / 4.2-4.4 / 5.0 at H98=1.2 / 12.1 at H98=0.85 with the 6.0 limit; 5%-margin radii 6.25-7.85), citing optimal_size.py and prune_check.json.

OLD:
```latex
\item \textbf{Field buys size.} With 23\,T REBCO coils, $\Qsci=1000$ needs $R\approx2.9$--3.3\,m, ARC-sized; with 11.8\,T Nb$_3$Sn coils it needs 4.8--6.0\,m, ITER-sized.
```
NEW:
```latex
\item \textbf{Field buys size only when exhaust is not binding.} With the EU-DEMO divertor rule the minimum is 6.7\,m for both 11.8\,T and 23\,T coils, because the optimum runs at $B_0\approx6.3$\,T (Table~\ref{tab:minmachineX}). Without the exhaust limit, 23\,T REBCO coils give $R\approx2.9$--3.3\,m and 11.8\,T Nb$_3$Sn coils 4.8--6.0\,m.
```

### C-06 (P2 D1): Sec. minmachine item 1, 'within 1% of ignition'

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-05.

OLD:
```latex
Because $Q=1000$ is within 1\% of ignition and the triple product saturates as $Q/(Q+5)$,
```
NEW:
```latex
Because $Q=1000$ needs 99.5\% of the ignition triple product and the requirement saturates as $Q/(Q+5)$,
```

### C-07 (P2 A-32): Sec. minmachine item 3, minimum fusion power

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-32.

OLD:
```latex
Every $\Qsci=1000$ machine in Table~\ref{tab:minmachine} produces about 0.9--1.6\,GW of fusion power,
```
NEW:
```latex
Every $\Qsci=1000$ machine in Table~\ref{tab:minmachine} produces about 0.9--1.6\,GW of fusion power (about 0.7\,GW at the exhaust-constrained optimum, Table~\ref{tab:minmachineX}),
```

### C-08 (P2 T5 + D1 + P6/P7): Conclusion, first sentences

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-05; Phase 5 P6-1/P6-2; Phase 6 TORAX prereg 46cc6bcd (H1-H3 PASS); Phase 7 U-11 (conditional, gate E1).

OLD:
```latex
For the scientific gain, there is no hard ceiling: $\Qsci=1000$ is within 1\% of ignition, and an ignited plasma can in principle run at any $\Qsci$ if its burn is held stable with almost no external heating.
```
NEW:
```latex
For the scientific gain, there is no hard ceiling: $\Qsci=1000$ needs 99.5\% of the ignition triple product ($f=99.50\%$ alpha heating), and an ignited plasma can in principle run at any $\Qsci$ if its burn is held stable with almost no external heating. In our 0-D and 1.5-D (TORAX) runs, power-degraded confinement holds the point open-loop, but only if confinement degrades with power at least as fast as $\tau_E\propto P^{-0.42}$; whether a real pedestal allows that is the first experimental gate.
```

### C-09 (P2 T5): Conclusion, minimum machine

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-29/A-30; Phase 3 margins.

OLD:
```latex
set a minimum machine of roughly ARC size with 23\,T magnets and ITER size with 11.8\,T magnets, producing about a gigawatt of fusion power;
```
NEW:
```latex
set a minimum machine of roughly ITER size (about 5.4--6.7\,m at zero margin, 6.25--7.85\,m with a 5\% margin) once heat exhaust is respected, with little benefit from higher-field magnets unless divertor capability improves, producing about 0.7\,GW of fusion power; ARC size is reachable only without the exhaust limit;
```

### C-10 (P2 T6 + P4 F-09 + P7 (Helios)): Sec. qeng, after the pumping cap

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **supersedes:** P2 T6 text 'We therefore quote Q_eng ~ 2.4-4.6'
- **justification:** Phase 2 A-17/A-18/A-19 (PC-12, OI-018/019); Phase 4 F-09/F-10 (Lean); Phase 7 Helios reconciliation (plant_qwall.json). The earlier 'Q_eng ~ 2.4-4.6 for any Q_sci >= 1000' is WITHDRAWN as a universal cap: it holds only for f_pump ~10%.

OLD:
```latex
for such a plant pumping alone caps $\Qeng\lesssim\eta_{\mathrm{th}}/0.1\approx3$--4.
```
NEW:
```latex
for such a plant pumping alone caps $\Qeng\lesssim\eta_{\mathrm{th}}/0.1\approx3$--4. In general $\Qeng\to\eta_{\mathrm{th}}/f_{\mathrm{pump}}$ as $\Qsci\to\infty$ and all other loads vanish, where $f_{\mathrm{pump}}$ is the electric pumping power per unit total thermal power. The value of $f_{\mathrm{pump}}$ is a design choice, not a constant: about 10\% for a helium-cooled pebble-bed blanket (``less for water'') \citep{Kembleton2022DEMO}, giving a ceiling of 3.75--4.6, but 2.0\% (22\,MW$_e$ on 1094\,MW thermal) in the preconceptual Helios stellarator design \citep{Swanson2026Helios}, giving about 20. At our $\Qsci=1000$ point (0.675\,GW) the plant ledger gives $\Qeng\approx1.9$--2.8 with EU-DEMO-like loads, 4.5 at the helium-pumping ceiling and 5.0--6.4 with Helios-like plant values (Table~\ref{tab:qengwall}). $\Qeng=1000$ would need $f_{\mathrm{pump}}<0.05\%$ and $\Qsci\ge4{,}300$--5{,}500 even with no other load.
```

### C-11 (P7): Sec. ledger Definitions, add Q_wall

- **status:** `apply`
- **kind:** `insert_after`. The anchor occurs 1× in the baseline main.tex.
- **justification:** MASTER_PROMPT requires Q_wall next to Q_sci; definition ours; bound: same algebra as F-09. Label VERIFIED / PROVED (definitional).

OLD (anchor):
```latex
and the recirculating fraction is $f_{\mathrm{recirc}} = 1/\Qeng$.
```
NEW:
```latex
 We also report the whole-plant gain $Q_{\mathrm{wall}} = P_{\mathrm{fus}}/P_{\mathrm{recirc}}$, fusion power over every electrical load the plant draws (heating wall-plug, coolant pumping, magnets, cryogenics, tritium plant, controls and hotel loads), next to $\Qsci$ and $\Qeng$. With pumping linear in thermal power, $Q_{\mathrm{wall}}\le1/[f_{\mathrm{pump}}(\tfrac45M+\tfrac15)]$ whatever $\Qsci$ is.
```

### C-12 (P7): Sec. qeng, new table tab:qengwall

- **status:** `apply`
- **synced (placeholder -> LaTeX):** Bracketed table spec written out as a table environment (numbers from phase7/arch/plant_qwall.json, rounded as in the spec).
- **kind:** `insert_before`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 7 plant_qwall.py.

OLD (anchor):
```latex
\begin{figure}[t]
\centering
\includegraphics[width=0.55\linewidth]{figures/fig_qeng.pdf}
```
NEW:
```latex
\begin{table}[t]
\centering\small
\caption{$\Qeng$ and $Q_{\mathrm{wall}}=P_{\mathrm{fus}}/P_{\mathrm{recirc}}$ next to $\Qsci$ at $P_{\mathrm{fus}}=675$\,MW, for five plant-load cases. EU-DEMO-like: loads calibrated to \citet{Kembleton2022DEMO} (fixed, or scaled with $P_{\mathrm{fus}}$). Ceiling: $\eta_{\mathrm{th}}=0.46$, 10\% pumping, no other loads. Helios-like: 2.0\% pumping, $\eta_{\mathrm{th}}=0.42$ and 48\,MW of other loads, fixed or scaled, from the preconceptual Helios design \citep{Swanson2026Helios}, not a measured plant. (Our calculation, \texttt{plant\_qwall.py}.)}
\label{tab:qengwall}
\begin{tabular}{@{}lcccccc@{}}
\toprule
 & \multicolumn{3}{c}{$\Qeng$} & \multicolumn{3}{c}{$Q_{\mathrm{wall}}$}\\
\cmidrule(lr){2-4}\cmidrule(l){5-7}
$\Qsci$ & 10 & 100 & 1000 & 10 & 100 & 1000 \\
\midrule
EU-DEMO-like, fixed loads & 1.00 & 1.76 & 1.92 & 2.02 & 3.83 & 4.20 \\
EU-DEMO-like, scaled loads & 1.17 & 2.47 & 2.81 & 2.38 & 5.38 & 6.15 \\
Helium-pumping ceiling & 1.63 & 3.85 & 4.51 & 2.58 & 6.51 & 7.69 \\
Helios-like, fixed loads & 1.51 & 4.06 & 4.98 & 2.89 & 8.38 & 10.35 \\
Helios-like, scaled loads & 1.61 & 4.93 & 6.36 & 3.08 & 10.18 & 13.23 \\
\bottomrule
\end{tabular}
\end{table}


```

### C-13 (P7 (approved by Oscar)): Table tab:fraction, add the f row

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Oscar-approved ledger line; definitional arithmetic (0-D DT, P_alpha = P_fus/5, no radiation); Lean Q_of_frac / ignFrac_1000. VERIFIED / PROVED.

OLD:
```latex
$Q/(Q+5)$ & 0.167 & 0.667 & 0.952 & 0.995 & 1 \\
```
NEW:
```latex
$Q/(Q+5)$ & 0.167 & 0.667 & 0.952 & 0.995 & 1 \\
alpha-heating share $f=P_\alpha/(P_\alpha+P_{\mathrm{aux}})$ & 16.7\% & 66.7\% & 95.24\% & 99.50\% & 100\% \\
```

### C-14 (P7 (approved by Oscar)): Sec. band, sentence after Table fraction reference

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Oscar-approved ledger line. The '5' is P_fus/P_alpha = 17.6/3.5 MeV, about 5.03; main.tex already uses P_alpha = P_fus/5.

OLD:
```latex
Table~\ref{tab:fraction} shows the fraction of ignition needed for a given $Q$.
```
NEW:
```latex
Table~\ref{tab:fraction} shows the fraction of ignition needed for a given $Q$. The same number is the share of plasma heating that alpha particles must supply: with $f=P_\alpha/(P_\alpha+P_{\mathrm{aux}})$ and $P_\alpha=P_{\mathrm{fus}}/5$, $\Qsci=5f/(1-f)$ and $f=Q/(Q+5)$, so $\Qsci=10$, 100 and 1000 need $f=66.7\%$, 95.24\% and 99.50\% (definitional arithmetic).
```

### C-15 (P2 T10 + P5 P6-1 + P6 TORAX): Sec. band, new knife-edge paragraph after '1000x confinement' paragraph

- **status:** `apply`
- **kind:** `insert_after`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-07 (PC-02); Phase 4 F-03/04/05; Phase 5 P6-1; Phase 6 TORAX (prereg sha256 46cc6bcd, H1-H3 PASS) and exploratory pedestal run; Phase 7 U-09..U-11.

OLD (anchor):
```latex
Sec.~\ref{sec:minmachine} treats it self-consistently.
```
NEW:
```latex
\paragraph{Knife edge: static and dynamic.} \ours\ At a fixed operating point ($n$, $T$ fixed), $d\ln Q/d\ln x=(Q+5)/5=201$ at $Q=1000$: a 1\% loss of confinement gives $Q\approx330$ (431 with the ledger's radiation), and a 0.5\% gain ignites (Lean-checked). A free plasma at fixed $P_{\mathrm{aux}}$ re-settles instead: with IPB98(y,2) power degradation, $-1/-2/-5\%$ in confinement gives $Q=982/963/909$ in 0-D, and in 1.5-D TORAX/QLKNN with a fixed pedestal, pedestal temperature steps of $-1/-2/-5\%$ give $Q=989/978/943$ (pre-registered; all three hypotheses passed). With fixed $\tau_E$ the point is unstable ($+0.205$\,s$^{-1}$). The point is self-stabilising only if $\tau_E$ degrades at least as $P^{-0.42}$; an exploratory run in which the pedestal temperature rises as $P^{\beta}$ gives effective exponents 0.67, 0.51 and $\le0.17$ for $\beta=0.25$, 0.5 and 1, so self-stabilisation needs a weak pedestal power response ($\beta\lesssim0.6$).
```

### C-16 (P5 P6-2 + P6 + P7): Sec. busA, opening paragraph

- **status:** `apply` (Held earlier (Bus A/B/C paper text); released by Oscar on 2026-12-09 and applied: sec:busA opening paragraph)
- **kind:** `insert_after`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 5 P6-2 (v1 kill disclosed, v2 post-hoc); Phase 6; Phase 7 U-11/U-12.

OLD (anchor):
```latex
This section reports a first simulation test of learned burn control (``M2-sim v1'') and pre-registers a second one (``M2-sim v2'').
```
NEW:
```latex
 A separate, pre-registered 0-D study (unified Phase 5) found that with IPB98 power degradation the $\Qsci=1000$ point is open-loop stable and self-regulating, a constant $P_{\mathrm{aux}}\approx P_{\mathrm{fus}}/2000$ with slow fuelling holding $\Qsci\ge1000$ for $\pm5\%$ confinement changes; without power degradation no controller tested held it, and its first pre-registered controller test failed its kill criterion. At $\Qsci=1000$, $P_{\mathrm{aux}}$ ($\approx0.5\%$ of heating) is not a burn-control actuator. A 1.5-D TORAX check (Sec.~\ref{sec:band}) confirms the self-stabilisation for a fixed pedestal; it is conditional on the pedestal's power response, which is the first experimental gate (Sec.~\ref{sec:roadmap}).
```

### C-17 (P4 F-06 + P7): Sec. blockers item 2, thermal stability

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 4 F-06 (Lean + interval arithmetic); Phase 6 alpha_crit.json, torax_results.json.

OLD:
```latex
so a point below about 25\,keV is thermally unstable unless confinement degrades with power or an actuator intervenes (App.~\ref{app:pb}).
```
NEW:
```latex
so a point below about 26\,keV (25.7\,keV, interval-certified) is thermally unstable unless confinement degrades with power or an actuator intervenes (App.~\ref{app:pb}). In our 0-D model the degradation must be at least $\tau_E\propto P^{-0.42}$ to stabilise the $\Qsci=1000$ point; IPB98 (0.69) and our TORAX/QLKNN runs (0.83 with a fixed pedestal) exceed it.
```

### C-18 (P2 T9): Sec. m2results, estimability caveat

- **status:** `apply` (Held earlier (Bus A/B/C paper text); released by Oscar on 2026-12-09 and applied: sec:m2results (M2-sim v1))
- **synced (placeholder -> LaTeX):** Bracket written as one sentence pair. 'Pre-register M2 v3/B1' kept as a follow-up statement. HELD (inside the Bus A part).
- **kind:** `insert_after`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-42 (PC-07, OI-014).

OLD (anchor):
```latex
\subsection{M2-sim v1: results}\label{sec:m2results}
```
NEW:
```latex

Success counts here are 0--10 of 200 episodes, so success rates cannot be estimated; only the direction of the paired (McNemar) comparison is supportable. A pre-registered follow-up (M2 v3, B1) is needed before any rate is quoted.

```

### C-19 (P2 D11): Sec. busA evidence base

- **status:** `apply` (Held earlier (Bus A/B/C paper text); released by Oscar on 2026-12-09 and applied: sec:busA evidence base)
- **kind:** `insert_after`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-43 (PC-10, OI-050); MASTER_PROMPT AGI rule.

OLD (anchor):
```latex
The baseline for burn control is model-based nonlinear Lyapunov control with adaptive actuator allocation \citep{GraberSchuster2022,GraberSchuster2024}.
```
NEW:
```latex
 This evidence is for magnetic, tearing and detachment control, not burn control: burn control at $P_{\mathrm{aux}}/P_\alpha\le1/200$ has not been demonstrated on hardware. Learned control and AI are tools here; they receive no energy credit.
```

### C-20 (P5 P6-4/P6-5): Sec. blockers item 1

- **status:** `apply`
- **synced (source correction):** Wade et al. PRL 74 2702 read: the abstract gives a helium removal time constant of about 10-20 energy-confinement times, limited by the pump exhaust efficiency (~5%), not 8-15. Reworded; 'search level' flag removed.
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 5 impurity results (P6-4, P6-5); Phase 6 E3/E4; Wade et al., PRL 74, 2702 (1995), abstract read 8 Dec 2026 (10-20 energy-confinement times; the earlier '8-15' is dropped). Labels SPECULATIVE / OPEN.

OLD:
```latex
\item \textbf{Helium exhaust and impurities} (Tables~\ref{tab:breakpoints}--\ref{tab:top5}).
```
NEW:
```latex
\item \textbf{Helium exhaust and impurities} (Tables~\ref{tab:breakpoints}--\ref{tab:top5}). At the 5\%-margin machine (7.85\,m) the core tungsten fraction must stay at or below about $10^{-5}$; at the zero-margin 6.7\,m point there is no tungsten and no extra seeding headroom, so detachment cannot be bought with more seeding. Helium needs $\rho^*\le5$; DIII-D measured a helium removal time constant of about 10--20 energy-confinement times, limited by the pump's exhaust efficiency (about 5\%) rather than by helium transport \citep{Wade1995PRL}. That is above our requirement and is not a reactor-scale measurement.
```

### C-21 (P2 T7): Sec. blockers item 4, current drive

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-44 (PC-04, OI-021).

OLD:
```latex
\item \textbf{Current drive.} A steady-state tokamak must drive the current that the bootstrap effect does not supply, and that power caps $\Qsci$.
```
NEW:
```latex
\item \textbf{Current drive.} A steady-state tokamak must drive the current that the bootstrap effect does not supply, and that power caps $\Qsci$. At the exhaust-constrained $\Qsci=1000$ point ($I_p=23.7$\,MA, $P_{\mathrm{aux}}=0.67$\,MW), current drive supplies at most 0.14\,MA per unit $\gamma_{20}$, so at least 99.4\% of the current must be bootstrap or inductive: a $\Qsci=1000$ tokamak is pulsed or fully bootstrapped.
```

### C-22 (P2 T8): Sec. breakpoints, restored overheads (before 'Where experiments stand')

- **status:** `apply`
- **synced (placeholder -> LaTeX):** Bracket written as a paragraph with the same four numbers.
- **kind:** `insert_before`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-25 (PC-04).

OLD (anchor):
```latex
\subsection{Where experiments stand}
```
NEW:
```latex
\paragraph{Restored overheads at the optimum.} \ours\ At the exhaust-constrained optimum the helium fraction is $c_{\mathrm{He}}=8.3\%$ (4.5\% at $\Qsci=10$), $Z_{\mathrm{eff}}=1.77$, the core radiated fraction is $f_{\mathrm{rad,core}}=0.35$ and $P_{\mathrm{sep}}=1.11\,P_{\mathrm{LH}}$.


```

### C-23 (P3): Sec. minmachine, new 'Margins and sensitivities' paragraph

- **status:** `apply`
- **synced (expanded (Table minmachine-X added)):** C-05 and C-07 refer to Table~\ref{tab:minmachineX}, which the list described only in prose (C-05 'Also: ...'). Added here, built from phase2/rerun/study/phase8_industrial/prune_check.json (6 cases, exhaustive and optimiser radii).
- **kind:** `insert_before`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 3 sens_results.json.

OLD (anchor):
```latex
\paragraph{Compact and modular machines.}
```
NEW:
```latex
\begin{table}[t]
\centering\small
\caption{Exhaust-constrained minimum major radius for $\Qsci=1000$ (zero margin), from an exhaustive scan and from the optimiser (\texttt{prune\_check.json}). The EU-DEMO divertor rule is 9.2\,MW\,T/m unless stated. (Our calculation; 0-D chain, $\pm20\%$.)}
\label{tab:minmachineX}
\begin{tabular}{@{}cccccc@{}}
\toprule
$A$ & $B_{\mathrm{peak}}$ [T] & $H_{98}$ & divertor limit [MW\,T/m] & $R$, exhaustive [m] & $R$, optimiser [m] \\
\midrule
3.0 & 23 & 1.0 & 9.2 & 6.7 & 6.7 \\
3.0 & 11.8 & 1.0 & 9.2 & 6.7 & 6.7 \\
2.5 & 23 & 1.0 & 9.2 & 5.4 & 5.6 \\
3.0 & 23 & 1.0 & 18.4 ($\times2$) & 4.2 & 4.4 \\
3.0 & 23 & 1.2 & 9.2 & 5.0 & 5.0 \\
3.0 & 23 & 0.85 & 6.0 (re-attachment) & 12.1 & 12.1 \\
\bottomrule
\end{tabular}
\end{table}

\paragraph{Margins and sensitivities.} \ours\ Radii at zero/5\%/10\% margin: baseline 6.7/7.85/9.1\,m; $H_{98}=0.9$: 7.85/9.35/10.65; $\rho^*=6.5$: 7.7/9.15/10.45; $f_{\mathrm{LH}}=1.3$: 7.75/9.1/10.75; re-attachment limit 6.0: 9.25/10.75/11.95; $\alpha$ loss 3\%: 6.95/8.15/9.5; $\rho^*=3$: 5.85/6.85/7.6. With core W at $10^{-4}$ or Ar at $3\times10^{-3}$ there is no $\Qsci=1000$ solution.


```

### C-24 (P2 D2): Sec. 'Where experiments stand'

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-12 (PC-03).

OLD:
```latex
about 11--12 below BEST and NOMINAL in the convention it is measured in.
```
NEW:
```latex
10.6--11.9 below BEST and NOMINAL in the convention it is measured in; JET's 2021 result is 27--30 below.
```

### C-25 (P2 D3): Sec. qeng, ARC caveat

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-15.

OLD:
```latex
$Q_e = 3.0$ \citep{Sorbom2015ARC}, so
```
NEW:
```latex
$Q_e = 3.0$ \citep{Sorbom2015ARC} (for the fusion power core only; the whole plant's value is lower), so
```

### C-26 (P2 D4): Table timescales, helium build-up

- **status:** `apply` (Held earlier (Bus A/B/C paper text); released by Oscar on 2026-12-09 and applied: Table timescales inside sec:busA)
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-24.

OLD:
```latex
about 15--60\,s ($\rho^*=4$--15)
```
NEW:
```latex
about 15--55\,s ($\rho^*=4$--15)
```

### C-27 (P2 D5): Table fuels, D-D row

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-48.

OLD:
```latex
more neutrons per unit fusion power than DT
```
NEW:
```latex
about $0.8\times$ the neutrons per unit fusion power of DT; 38\% of energy in neutrons (half from the D--T side reaction)
```

### C-28 (P2 D6): p-11B paragraph

- **status:** `apply`
- **synced (placeholder -> LaTeX):** Bracket written as text. The instruction to mark the p-11B table row 'contested' is applied in text only (the table row itself is not edited).
- **kind:** `insert_after`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-47.

OLD (anchor):
```latex
\paragraph{p--$^{11}$B in more detail.}
```
NEW:
```latex
 \citet{Putvinski2019pB} find marginal ignition near $T_i\approx300$\,keV at $n_B/n_i\approx15\%$; this is contested, and we treat the p--$^{11}$B balance as contested. D--T is the reference fuel in this paper; p--$^{11}$B and D--$^3$He are comparison branches only.
```

### C-29 (P2 D7): Fuels paragraph, cross-section peaks

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-49.

OLD:
```latex
its cross-section peaks at 5.07\,b at 65\,keV, against 0.819\,b at 262\,keV for D--$^3$He and 1.2\,b at 600\,keV for p--$^{11}$B,
```
NEW:
```latex
its cross-section peaks at 5.07\,b at 65\,keV, against 0.819\,b at 262\,keV for D--$^3$He and 1.2\,b at 600\,keV for p--$^{11}$B (centre-of-mass energies),
```

### C-30 (P2 D8): Sec. minmachine assumptions

- **status:** `apply`
- **kind:** `insert_after`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-35.

OLD (anchor):
```latex
The ledger cases were computed in ITER geometry, which affects only synchrotron radiation.
```
NEW:
```latex
 $\kappa$ and $\delta$ are 95\%-surface values chosen ARC-like; with ITER's 1.70/0.33 the same geometry carries about 14\% less current.
```

### C-31 (P2 D9): Fusion power density

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-36 (<sigma v>/T^2 varies <=12% over 10-20 keV).

OLD:
```latex
\paragraph{Fusion power density.} At fixed $\beta$, the volumetric
```
NEW:
```latex
\paragraph{Fusion power density.} At fixed $\beta$ and temperature, the volumetric
```

### C-32 (P2 D10 + P4 F-06): App. pb, stability threshold

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-09; Phase 4 F-06.

OLD:
```latex
This condition holds only above about 25\,keV.
```
NEW:
```latex
This condition holds only above about 26\,keV (25.7\,keV, interval-certified on the Bosch--Hale fit). With bremsstrahlung the condition is $k<1-P_{\mathrm{br}}/(2P_\alpha)$.
```

### C-33 (P2 D12 + P5 P6-7): Sec. busB end

- **status:** `apply` (Held earlier (Bus A/B/C paper text); released by Oscar on 2026-12-09 and applied: sec:busB end)
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 A-45; Phase 5 P6-7.

OLD:
```latex
\textbf{This line has no causal path to $Q$} and is kept as a side project.
```
NEW:
```latex
\textbf{This line has no causal path to $Q$} and is kept as a side project. A quantum digital twin gets no gain credit: our 0-D twin workload runs classically in 0.046\,s per $1024\times40$ rollouts on one core, so any advantage must be shown on a harder (1-D) benchmark first (unified Phase 5, QT spec).
```

### C-34 (P2 D13 + P4 + P5 P6-6): Methods, reproducibility

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 2 D13 (OI-038); Phase 4; Phase 5 P6-6 (PlasmaLean overlap); Phase 6 prereg.

OLD:
```latex
and \texttt{sim/m2/run\_all.sh} (M2-sim v1).
```
NEW:
```latex
and \texttt{sim/m2/run\_all.sh} (M2-sim v1). The 0-D identity Eq.~(\ref{eq:QQ5}), the knife edge, the network (mediant) bound, the plant ceiling and the helium factor are formalised in Lean 4/Mathlib (59 theorems, no \texttt{sorry}, standard axioms only), with a semantic note stating the physics premises; the 0-D power balance and Lawson setting overlap PlasmaLean \citep{PlasmaLean}, which we cite. The 1.5-D checks use TORAX 2.0.0 \citep{TORAXcode} with pre-registrations frozen by SHA-256 hash before any run.
```

### C-35 (P4 F-08): Sec. qeng end, network bound

- **status:** `apply`
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 4 F-08. VERIFIED / PROVED.

OLD:
```latex
We know of no study that approaches $f_{\mathrm{recirc}}\sim10^{-3}$ (Fig.~\ref{fig:qeng}).
```
NEW:
```latex
We know of no study that approaches $f_{\mathrm{recirc}}\sim10^{-3}$ (Fig.~\ref{fig:qeng}). Linking plants does not help: the gain of any network or cascade of plants lies between its worst and best member (a mediant bound, Lean-checked), so a fleet cannot beat its best node.
```

### C-36 (P6): New Sec. 'Experimental roadmap' before Methods

- **status:** `apply`
- **synced (placeholder -> LaTeX; Phase 8 source corrections embedded):** Section written from phase6/roadmap.json and the Phase 8 manuscript. All six formerly search-level sources are cited as read, with the corrected values (Wade 10-20; AUG W < 3e-5 from Gruber et al.; ITER W 7e-5 / 2-3x lower; MAST-U; Solano P_sep 4.3/3.0/1.75 MW; SPI fractions 0.84/0.92 attributed to Stein-Lubrano 2025). Dropped claims are listed in the text as not used.
- **kind:** `insert_before`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 6 deliverables; sources re-pinned in Phase 7 (sources/REPIN.md).

OLD (anchor):
```latex
\section{Methods, reproducibility and milestones}\label{sec:milestones}
```
NEW:
```latex
\section{Experimental roadmap}\label{sec:roadmap}
Each assumption that needs data has a smallest experiment or dataset, a measurable outcome, a hypothesis, a null and a kill criterion (Table~\ref{tab:roadmap}, Fig.~\ref{fig:roadmap}). The cost classes are ours: C0 is desk or open-data work (weeks to months); C1 is run time or a data-access agreement on an existing device (about a year); C2 is new hardware or a dedicated campaign (multi-year); C3 is a next-step facility on its own published schedule. All thresholds are ours unless a source is cited. The gates are: G1, desk gate (power-degradation and pedestal exponents from open data against $\alpha_{\mathrm{crit}}=0.42$); G2, JET DT archive; G3, exhaust and impurities on existing tungsten-wall devices; G4, integrated scenario (bootstrap, disruptions); G5, $\Qsci>1$ and $\Qsci\sim10$ on SPARC and ITER; G6, branches that carry no gain credit until passed.

\begin{longtable}{@{}p{0.9cm}p{7.6cm}p{5.8cm}@{}}
\caption{Experimental roadmap. ID, cost class and gate; the smallest experiment or dataset; the kill criterion. (Source: \texttt{phase6/roadmap.json}.)}\label{tab:roadmap}\\
\toprule
ID & Experiment or dataset (cost, gate) & Kill criterion \\
\midrule\endfirsthead
\toprule
ID & Experiment or dataset (cost, gate) & Kill criterion \\
\midrule\endhead
E1 & Power-degradation exponent $\alpha_P$ and pedestal power exponent $\beta$ from the ITPA DB5.2.3 confinement database \citep{Verdoolaege2021DB5} and the JET-ILW pedestal database \citep{Frassinetti2021JETped}, at high separatrix density (C0, G1) & $\alpha_{\mathrm{eff}}<0.42$ at high $n_{\mathrm{sep}}$: the self-stabilisation claim is dropped and fast active control is required \\
E2 & Alpha-heating dynamics in the JET DT archive (DTE2/DTE3), using the afterglow method of \citet{Kiptily2023PRL} (C1, G2) & Confinement improves with alpha power on a timescale below $\tau_E$ (effectively $\alpha_{\mathrm{eff}}<0.42$): as E1 \\
E3 & Core tungsten fraction held over more than $10\,\tau_E$ with ELM control at reactor-like $n_{\mathrm{sep}}$ (AUG, WEST, EAST, JET-ILW) (C1, G3) & No regime holds $c_W\le10^{-4}$ at high power: no design solution \\
E4 & Helium $\rho^*=\tau_{\mathrm{He}}^*/\tau_E$ against pumping speed and detachment state (pumped-divertor tokamaks) (C1, G3) & $\rho^*\ge8$ at best pumping \\
E5 & Core argon and pedestal pressure at detachment onset against $P_{\mathrm{sep}}/R$ (MAST-U \citep{Harrison2024MASTU}, TCV) (C1, G3) & Detachment only with $c_{\mathrm{Ar}}\ge3\times10^{-3}$, or the pedestal collapses \\
E6 & L--H threshold in DT with helium, building on the JET-ILW isotope data \citep{Solano2023JETLH} (C0, G3) & Threshold above $1.3\times$ our value \\
E7 & Maximum fully non-inductive bootstrap fraction at $q_{95}\sim3$ (C1, G4) & Not reachable: pulsed only, and $\Qeng$ carries a duty-cycle penalty \\
E8 & Radiated fraction and toroidal peaking at the stored-energy scale of a reactor (re-analysis of JET SPI data; ITER disruption mitigation) (C1, G4) & Radiated fraction falls with stored energy: no first-wall lifetime credit \\
E9 & Control-model validation on open data and RL-control precedents (TCV, DIII-D) (C0, G1) & Sign-wrong $\mathrm{d}W/\mathrm{d}t$ response after power steps: Phase~5 controller conclusions void \\
E10 & Burning plasma at $\Qsci>1$ and $\Qsci\sim10$ (SPARC, ITER) (C3, G5) & Thermal excursion at $\Qsci>5$ without active control: self-stabilisation claim false \\
E11 & Spin-polarised fuel: polarisation lifetime in plasma (DIII-D) (C2, G6) & Depolarisation faster than $\tau_E$: zero credit \\
E12 & Field-assisted tunnelling at real XFEL fields (C2, G6) & Null at fields of $10^{15}$\,V/m or more: branch closed \\
E13 & Tritium breeding and extraction in the ITER test blanket systems (DT-1, from 2039; installation date unknown) (C3, G6) & Breeding path below 1: the D--T plant is not self-sufficient \\
E14 & Quantum-twin benchmark against classical model-predictive control at equal latency (C0, G6) & Worse than classical: no claim \\
\bottomrule
\end{longtable}

\begin{figure}[t]
\centering
\includegraphics[width=0.95\linewidth]{figures/roadmap_decision_flow.png}
\caption{Staged roadmap and decision gates G1--G6. Branches in G6 carry no gain credit until their gate passes.}
\label{fig:roadmap}
\end{figure}

\paragraph{What existing data say.} We read the following sources before relying on them.
\begin{itemize}
\item \emph{Helium.} In DIII-D H-mode, helium was removed with a time constant of about 10--20 energy-confinement times, limited by the argon-frosted cryopump's exhaust efficiency (about 5\%) rather than by helium transport \citep{Wade1995PRL}. This is the most important unfavourable datum for our $\rho^*\le5$ requirement.
\item \emph{Tungsten.} ASDEX Upgrade ran stationary ITER-baseline H-modes with a full tungsten wall at $c_W<3\times10^{-5}$, routinely up to 1.2\,MA \citep{Gruber2009AUGW}. For ITER, tungsten disturbs the discharge significantly as $c_W$ approaches about $10^{-4}$ \citep{Hogeweij2015ITERW}; the conference abstract of the same work gives a critical $c_W$ of about $7\times10^{-5}$ for the inductive scenario and a factor 2--3 lower for hybrid and steady-state scenarios.
\item \emph{Detachment.} On MAST-U the Super-X outer divertors detach naturally in H-mode with no discernible impact on core or pedestal, at $P_{\mathrm{SOL}}\approx1.3$--2.0\,MW and $I_p=750$\,kA \citep{Harrison2024MASTU}. The authors state that higher heating power and pumping must still be studied.
\item \emph{L--H threshold.} In JET-ILW at 3.0\,T and 2.5\,MA (horizontal target) the minimum $P_{\mathrm{sep}}$ for the L--H transition is 4.3\,MW in D, 3.0\,MW in DT and 1.75\,MW in T \citep{Solano2023JETLH}.
\item \emph{Disruption mitigation.} Single neon pellets on JET saturate the radiated energy, up to stored thermal energies of about 7\,MJ \citep{Sheikh2021JETSPI}. A later Emis3D analysis that accounts for toroidal radiation peaking finds lower bounds on the radiated thermal fraction of 0.84 and 0.92 for two neon--deuterium SPI sets, with a fraction near 1 possible \citep{SteinLubrano2025PoP}. Our 0.53--0.56\,GJ is about 75 times the JET stored energy, so this is an extrapolation.
\item \emph{Long pulses.} WEST ran a 1337\,s pulse at 2\,MW of lower-hybrid power and 215\,kA \citep{CEA2025WEST}, far below our design point in current and power. EAST ran a 1066\,s H-mode \citep{HFIPS2025EAST}; the source gives no current or power, and we use it only as a duration precedent.
\item \emph{Schedules.} ITER D--T operation is planned from 2039 \citep{ITER_baseline_2024}. SPARC operations are targeted for 2027 \citep{CFS_SPARC_2026}; its design projection is $Q\approx11$ at about 140\,MW of fusion power with $H_{98}=1$ \citep{Creely2020SPARC}. The final phase of the DIII-D spin-polarised-fuel project is slated to begin in 2027 \citep{JLab2026SPF}.
\end{itemize}
We do not use any bootstrap fraction or $H_{98}$ value reported for EAST, any JET-ILW pedestal power trend, or any value from the CENTAUR design study, because we have not read their sources.


```

### C-37 (P7): New Sec. 'The strongest plausible path to Q~1000' before Conclusion

- **status:** `apply`
- **synced (placeholder -> LaTeX; Phase 8 source corrections embedded):** Section written from phase7/PHASE7_ARCHITECTURE.md. Claims U-08, U-13, U-14, U-15 and U-10 use the corrected source values (EAST bootstrap fraction removed; Wade 10-20; AUG W < 3e-5; MAST-U and SPI as read). Helios is called a preconceptual design throughout.
- **kind:** `insert_before`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 7.

OLD (anchor):
```latex
\section{Conclusion}\label{sec:conclusion}
```
NEW:
```latex
\section{The strongest plausible path to $\Qsci\approx1000$}\label{sec:architecture}
\textbf{Status.} This section assembles the preceding results into one architecture. Every claim carries an evidence label (VERIFIED, PLAUSIBLE, SPECULATIVE or UNKNOWN) and a repository tier (PROVED, CONDITIONAL, OPEN or SEMANTICALLY UNVERIFIED). Thresholds are ours unless cited. $\Qeng$ and $Q_{\mathrm{wall}}$ are reported next to every $\Qsci$.

\paragraph{The architecture.}
\begin{enumerate}
\item \emph{Fuel and ledger.} D--T. $\Qsci=1000$ means alpha particles supply 99.50\% of the plasma heating (Eq.~\eqref{eq:QQ5}). D--$^3$He and p--$^{11}$B are comparison branches.
\item \emph{Machine.} A conventional-aspect H-mode tokamak with $R$ of about 6.25--7.85\,m (5\% margin), $B_0\approx6.3$\,T and $P_{\mathrm{fus}}\approx0.7$\,GW. The 5\%-margin machine is the architecture point because the zero-margin 6.7\,m point has no tungsten or seeding headroom. Coil field is secondary while exhaust binds. Operation is pulsed. A quasi-axisymmetric stellarator is the branch that removes current drive and disruptions \citep{Lion2025Stellaris,Swanson2026Helios}.
\item \emph{Burn.} $\Qsci=1000$ is a held set-point, and $P_{\mathrm{aux}}\approx0.7$\,MW is not an actuator. The primary stabiliser is power-degraded confinement ($\alpha_P\ge0.42$, conditional on the pedestal). Actuators are fuelling, D/T ratio, seeding and pumping. The controller is model-based; learned components are validated tools only.
\item \emph{Exhaust.} A detached tungsten divertor under the EU-DEMO rule (at most 9.2\,MW\,T/m), core $c_W\le10^{-5}$ and helium $\rho^*\le5$ through high pumping speed.
\item \emph{Disruptions.} Shattered-pellet mitigation of a stored energy of about 0.53--0.56\,GJ, which is an extrapolation from JET (Sec.~\ref{sec:roadmap}).
\item \emph{Plant.} Choose a low-pumping blanket and cycle: once $\Qsci\gg10$ this is the largest $\Qeng$ lever. Breeding needs TBR above 1.
\item \emph{Tools, with no energy credit.} AI and reinforcement-learning control, differentiable transport (TORAX-class) and Lean-checked ledger algebra. Quantum computing is offline only and must first beat a classical benchmark.
\item \emph{Branches held at zero credit until their gate passes.} Spin-polarised fuel, field-assisted (XFEL) tunnelling and the quantum twin.
\end{enumerate}

\paragraph{Plant gain restated: design-dependent, 1.9--6.4.} The earlier statement that $\Qeng$ is capped at about 2.4--4.6 is withdrawn as a universal number. It assumed coolant pumping of 10\% of thermal power, which is a helium-cooled-blanket figure (``less for water'') \citep{Kembleton2022DEMO}. The preconceptual Helios stellarator design publishes 2.0\% (22\,MW$_e$ on 1094\,MW thermal) \citep{Swanson2026Helios}, which raises the ceiling $\eta_{\mathrm{th}}/f_{\mathrm{pump}}$ to about 20. The theorem behind the ceiling stands; only its design inputs change. At our 0.675\,GW point $\Qeng\approx1.9$--2.8 with EU-DEMO-like loads, 4.5 at the helium-pumping ceiling and 5.0--6.4 with Helios-like plant values (Table~\ref{tab:qengwall}); $Q_{\mathrm{wall}}$ is 4.2--13.2. Helios is a company design, not a measured plant. $\Qeng=1000$ remains excluded: it needs $f_{\mathrm{pump}}<0.05\%$ and $\Qsci\ge4{,}272$.

\paragraph{Cross-check.} The Helios stellarator ($R=8$\,m, $B_0=6$\,T, 958\,MW, ignited with under 1\,MW of ECRH, $H_{\mathrm{ISS04}}=1.4$ in its design) sits at the same size, field and power scale as our exhaust-limited tokamak \citep{Swanson2026Helios}. It is a different concept with a different confinement scaling, so this is consistency, not validation.

\begin{table}[t]
\centering\small
\caption{The stated limits, confronted with the architecture.}
\label{tab:limits}
\begin{tabular}{@{}p{3.3cm}p{2.6cm}p{8.6cm}@{}}
\toprule
Limit & Beaten? & How, and status \\
\midrule
$\Qeng$ of 2.4--4.6 & Restated, not beaten & Design-dependent: 1.9--6.4 at our point; ceiling about 20 at 2\% pumping; $\Qeng=1000$ needs $f_{\mathrm{pump}}<0.05\%$ \\
Exhaust-limited $R\approx5.4$--6.7\,m & Accepted & Architecture at the 5\%-margin point, 6.25--7.85\,m; higher field helps only if the divertor capability doubles (4.2--4.4\,m) \\
Network bound & Accepted & A fleet cannot beat its best node (Lean-checked); the architecture is one plant \\
Knife edge 201 & Softened, conditionally & Holds at a fixed point; a free plasma re-settles if $\alpha_P\ge0.42$ ($Q=989/978/943$ in TORAX, $982/963/909$ in 0-D); fails if $\alpha_{\mathrm{eff}}<0.42$; gate E1 \\
Tungsten $\sim10^{-5}$ & Not beaten; required & $c_W\le10^{-5}$ at 7.85\,m, no tungsten headroom at 6.7\,m; ITER tolerance is about $2$--$3\times10^{-5}$ (hybrid, steady state) to $7\times10^{-5}$ (inductive) \citep{Hogeweij2015ITERW}; gate E3 \\
Helium $\tau^*_{\mathrm{He}}/\tau_E$ & Not beaten; top risk & $\rho^*\le5$ needed; no burn above about 8 (ITER-like mix) or 4 (EU-DEMO mix); DIII-D removal time was about 10--20 $\tau_E$ \citep{Wade1995PRL}; gate E4 \\
AI and AGI & No energy credit & Tools only \\
New physics (class 5) & None & The Moonshot appendix is empty \\
\bottomrule
\end{tabular}
\end{table}

\paragraph{Biggest kill risks, in order.}
\begin{enumerate}
\item \emph{Helium-ash exhaust:} $\rho^*\ge8$ at best pumping leaves no $\Qsci=1000$ burn with ITER-like impurities (E4; SPECULATIVE, OPEN).
\item \emph{Pedestal power response:} $\alpha_{\mathrm{eff}}<0.42$ ($\beta\gtrsim0.6$) at high separatrix density brings back the knife edge of 201 (E1, E2; PLAUSIBLE, CONDITIONAL).
\item \emph{Tungsten:} sustained $c_W>10^{-5}$ at reactor $P_{\mathrm{sep}}$ grows $R$; at $10^{-4}$ there is no solution (E3; SPECULATIVE, OPEN).
\item \emph{Detachment with no seeding headroom:} needing $c_{\mathrm{Ar}}\ge3\times10^{-3}$ removes the solution; the re-attachment rule 6.0 gives $R=9.25$\,m (E5; PLAUSIBLE, CONDITIONAL).
\item \emph{Current:} at least 99.4\% of $I_p$ must be bootstrap or inductive, so the reference tokamak is pulsed (E7; VERIFIED constraint, CONDITIONAL).
\item \emph{Plant loads:} fixed loads that do not shrink, with 10\% pumping, give $\Qeng\approx1.9$ (open desk study).
\end{enumerate}

{\small\begin{longtable}{@{}p{0.9cm}p{7.2cm}p{2.9cm}p{2.9cm}@{}}
\caption{Claims of the architecture, with evidence label and tier. (Source: \texttt{phase7/architecture.json}, with the Phase~8 source corrections.)}\label{tab:claims}\\
\toprule
ID & Claim & Label & Tier \\
\midrule\endfirsthead
\toprule
ID & Claim & Label & Tier \\
\midrule\endhead
U-01 & $\Qsci=5f/(1-f)$ with $f=Q/(Q+5)$: $Q=10,100,1000$ give $f=66.67,95.24,99.50\%$ (definitional arithmetic) & VERIFIED & PROVED \\
U-02 & $\Qsci=1000$ needs 99.5\% of the ignition triple product; the band is 2.5--$5\times10^{21}$\,keV\,s\,m$^{-3}$ & VERIFIED & CONDITIONAL \\
U-03 & $\Qeng$ is design-dependent, 1.9--6.4 at 675\,MW and $\Qsci=1000$ (Table~\ref{tab:qengwall}) & VERIFIED & CONDITIONAL \\
U-04 & Plant ceilings: $\Qeng\le\eta_{\mathrm{th}}/f_{\mathrm{pump}}$ and $Q_{\mathrm{wall}}\le1/[f_{\mathrm{pump}}(\tfrac45M+\tfrac15)]$; the numbers depend on the design & VERIFIED & PROVED \\
U-05 & A network or cascade of plants cannot exceed its best node & VERIFIED & PROVED \\
U-06 & Reference machine: $R=6.7$\,m at zero margin and 6.25--7.85\,m at 5\% margin, $B_0\approx6.3$\,T, $P_{\mathrm{fus}}\approx0.7$\,GW & PLAUSIBLE & CONDITIONAL \\
U-06b & Helios (a preconceptual design) sits at a similar size, field and power: consistency, not validation & PLAUSIBLE & CONDITIONAL \\
U-07 & The architecture point is the 5\%-margin machine & PLAUSIBLE & CONDITIONAL \\
U-08 & At least 99.4\% of $I_p$ (23.7\,MA) must be bootstrap or inductive, so the reference tokamak is pulsed & VERIFIED & CONDITIONAL \\
U-09 & Knife edge at a fixed point: $\mathrm{d}\ln Q/\mathrm{d}\ln x=(Q+5)/5=201$; $-1\%$ gives $Q=330$ (431 with radiation) & VERIFIED & PROVED \\
U-10 & With power-degraded confinement the free plasma re-settles: $Q=982/963/909$ (0-D) and $989/978/943$ (TORAX, fixed pedestal) & VERIFIED & CONDITIONAL \\
U-11 & Self-stabilisation holds only if $\alpha_P\ge0.42$ (pedestal $\beta\lesssim0.6$); gate E1 & PLAUSIBLE & CONDITIONAL \\
U-12 & Without power degradation the point is unstable ($+0.205$\,s$^{-1}$) and $P_{\mathrm{aux}}$ is not a burn actuator & VERIFIED & CONDITIONAL \\
U-13 & Helium needs $\rho^*\le5$; DIII-D removal time was about 10--20 $\tau_E$ and pump-limited \citep{Wade1995PRL} & SPECULATIVE & OPEN \\
U-14 & Core $c_W\le10^{-5}$ sustained; AUG ran below $3\times10^{-5}$ \citep{Gruber2009AUGW}; ITER tolerance about $2$--$3\times10^{-5}$ to $7\times10^{-5}$ \citep{Hogeweij2015ITERW} & SPECULATIVE & OPEN \\
U-15 & Detached divertor at $P_{\mathrm{sep}}\approx88$\,MW with no seeding headroom at 6.7\,m; MAST-U Super-X detaches in H-mode at low power \citep{Harrison2024MASTU} & PLAUSIBLE & CONDITIONAL \\
U-16 & AI and RL control is a tool (shape, tearing), not demonstrated for burn control; no energy credit & VERIFIED & PROVED \\
U-17 & Quantum computing has no place in the control loop; the 0-D workload is classically trivial; no gain credit & VERIFIED & CONDITIONAL \\
U-18 & Spin-polarised D--T (about $+50\%$ cross-section) has an unmeasured polarisation lifetime; no gain credit & SPECULATIVE & OPEN \\
U-19 & Stellarator branch: no net current, a published ignited design point, not re-derived here & PLAUSIBLE & CONDITIONAL \\
U-20 & p--$^{11}$B and D--$^3$He are comparison branches only & VERIFIED & CONDITIONAL \\
U-21 & Field-assisted tunnelling needs $10^{15}$--$10^{16}$\,V/m; XFELs reach about $2.7\times10^{13}$\,V/m (our conversion); no gain credit & SPECULATIVE & OPEN \\
U-22 & Cavity suppression of bremsstrahlung, quantum effects as free energy and plasma-hosted anyons are contradicted by known physics & VERIFIED & PROVED \\
U-23 & ARC thrust: no thrust by momentum conservation; the v3 null numbers are unverified and not cited & VERIFIED & PROVED \\
U-24 & Class 5 (new physics) is empty & VERIFIED & PROVED \\
\bottomrule
\end{longtable}}


```

### C-38 (P1 + P4 + P7): History subsection: DBE historical evolution and disproofs

- **status:** `apply`
- **synced (anchor changed; placeholder -> LaTeX):** Anchor moved from the \subsection heading to the last sentence of the existing history paragraph, so the new text follows the narrative. Placeholder written from phase1/historical_evolution_draft.tex (cut to what main.tex does not already say) plus the Phase 4 disproofs.
- **kind:** `insert_after`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 1 synthesis; Phase 4 disproofs. Class 4 items keep no maths outside history.

OLD (anchor):
```latex
``DBE'' is kept as the project name; ``Dimensional'' and ``Braid'' have no technical meaning here.
```
NEW:
```latex


\paragraph{Second generation and formal disproofs.} A working brief and versioning protocol (19 September 2026) \citep{DBEworkingbrief} froze the first scored claim set and the rule that coupling two modules is a new claim. The second generation (DBE-S and the DMQFA notes) replaced topology with field-assisted microphysics: Floquet- or laser-assisted tunnelling \citep{QueisserSchutzhold2019,Ryndyk2024PRR,Zheltikov2025PRA}, spin-polarised fuel \citep{Kulsrud1982}, kinetic hole burning \citep{Rider1997} and cavity suppression of bremsstrahlung. The first three survive as tested hypotheses with zero gain credit. Cavity suppression does not: Purcell inhibition, demonstrated for microwave Rydberg transitions \citep{Hulet1985PRL}, would need mirror gaps of $hc/2kT\approx0.06$\,nm at 10\,keV, and no wall reflects keV X-rays; the only real radiation lever is reflection in the cyclotron band \citep{Albajar2001}. An audit of the DMQFA notes found the following, each checked by arithmetic or in Lean:
\begin{itemize}
\item the cryogenic loads violate the second law: 15\,MW at 20\,K needs at least 210\,MW of work, not 150\,MW, and 2\,kW at 15\,mK needs about 40\,MW, not 2\,MW, so the plant ratio is 0.93, not 2.08;
\item the p--$^{11}$B power density of 125{,}215\,MW\,m$^{-3}$ exceeds the kinematic ceiling of about 50{,}000\,MW\,m$^{-3}$, which would need pairs moving at 2.5 times the speed of light;
\item ``8.7\,MeV per alpha'' exceeds the 5.79\,MeV momentum cap on a single alpha;
\item the braid relation $\sigma^2=\sigma$ is false in the braid group;
\item a closed-cavity thrust of 1\,mN/kW exceeds the photon-rocket limit by about 300 times;
\item ``$3.2\times10^{15}$\,V/m already achieved'' needs more than 12 times the record laser intensity.
\end{itemize}
The DMQFA and ARC notes were written by the author working with AI tools, and the ``research group'' names on them do not refer to any separate team.
```

### C-39 (P7): New appendix: Moonshot (empty) and ARC side line

- **status:** `apply`
- **synced (placeholder -> LaTeX; bib key fixed):** Bracket written as an appendix with one ARC paragraph. Citation key Tajmar2022 -> Tajmar2022CEAS.
- **kind:** `insert_before`. The anchor occurs 1× in the baseline main.tex.
- **justification:** Phase 1 (class 5 = 0; C-062, C-063, C-065). MASTER_PROMPT: class 5 only in the Moonshot appendix; ARC one paragraph.

OLD (anchor):
```latex
\section{Glossary}\label{app:glossary}
```
NEW:
```latex
\section{Moonshot appendix}\label{app:moonshot}
No idea in the DBE history requires new physics: class 5 is empty. The ideas that fail do so against known physics (class 4). Any future entry must state its new-physics assumption and the observation that would falsify it, and none contributes to any $Q$ in this paper.

\paragraph{Side line: asymmetric resonant cavities (ARC v3.0).} ARC retracted its earlier propellantless-thrust claims: a closed cavity has no net electromagnetic force by momentum conservation, consistent with the best published null test \citep{Tajmar2022CEAS}. The torsion-balance numbers in v3.0 were AI-generated, no raw data are available, and they are not cited as an experiment. ARC has no role in the fusion architecture.


```

### C-40 (P7): App. scorecard: add evidence label and tier

- **status:** `skipped` (underspecified: the Label / tier column has no per-row values in the change list, and a header-only edit would break the table (column spec and 13 rows))
- **kind:** `replace`. The anchor occurs 1× in the baseline main.tex.
- **justification:** MASTER_PROMPT: evidence label and repo tier on every claim. Fill per architecture.json / Phase 3 labels (column spec must gain one column).

OLD:
```latex
ID & C T D A & Status & Bus & Note \\
```
NEW:
```latex
ID & C T D A & Status & Bus & Label / tier & Note \\
```

## Not changed

The following are untouched (the 5 Bus A/B/C edits C-16, C-18, C-19, C-26, C-33 change only the wording listed in their own entries):
- the Observatory site's Engine section (site files);
- the M2 v2 pre-registration;
- the records table;
- the cut list.

Nothing in this list gives gain credit to AI/AGI, quantum computing, spin-polarised fuel or field-assisted tunnelling.
