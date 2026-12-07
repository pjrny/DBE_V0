# Q = 1000 studies, 6 Dec 2026

Two linked studies of "how high can Q go, and what limits it", run with the Industrial Dynamic Discovery protocol (8 phases). They are **research notes with scripts, not Observatory claims**: nothing here changes `claims.json`, `catalog.json`, `reviews.json` or any version.

Page (both parts, with charts): https://cursor.com/canvas/store-f90ab3ff-777d-4783-809d-79bc1994c56f/507aaccf-4262-44ec-8877-81a05e3cca29

Open issues and limitations from both studies are tracked in [`research/OPEN_ISSUES.md`](../../OPEN_ISSUES.md) (machine-readable: [`research/open_issues.json`](../../open_issues.json)).

## What is here

| file | what it is |
|---|---|
| `dossier.md` | **Part I, Industrial Deep-Research Dossier.** Phases 0-7 on 289 corpus files, the repo, paper v2 and phases 4-7. Verdict: Q_sci = 1000 is CONDITIONAL (reachable in the 0-D model only at ITER-class radius, zero margin); Q_eng = 1000 is out of reach. |
| `pillar.md` | **Part II, the Q = 1000 pillar and its beams.** 36 methods ("beams") inventoried with evidence tiers, 256-combination stack analysis, the Q_eng ceiling, and a test of node networks (they cannot beat the best node; Q_eng is capped near 3.75-4.6). Glossary in plain words included. |
| `phase8_industrial/` | Part I scripts and outputs (corpus coding, ledger, value-of-information Monte Carlo, dark-region scan, pruning check, M2 forensics, power calc, gap ranking). |
| `phase8_industrial/pillar/` | Part II scripts and outputs (beam stack, Shapley and interaction analysis, floor diagnosis, Q_eng ledger, network tests, inventory). |
| `phase6/qledger_stress.py`, `phase7/optimal_size.py` | Our solver code that both parts import (0-D Q ledger; exhaust-constrained minimum machine). Mavrin radiation coefficients are copied from DeepMind TORAX (Apache-2.0), commit c0d7936, as stated in the file. |
| `phase8_industrial/corpus_index.csv` | Metadata for the 286 PDFs: id, arXiv id, DOI, venue tier, keyword cluster, our manual Q-path coding, and the matching catalog id where one exists. **Metadata only.** `title_auto_extracted` and `year` are text heuristics and can be wrong. |
| `register_seed.py` | One-time script that seeded `research/open_issues.json` from these studies. |

## What is deliberately not here

- No third-party PDFs and no extracted full text. The 289 papers stay on the user's machine. Rerunning `build_index.py`, `relevance.py`, `abstr.py` and `pgrep.py` needs those PDFs converted with `pdftotext -layout` into a `txt/` folder next to them.
- `m2_forensics.py` imports `sim/m2` (the M2 burn-control simulator), which is **not** in this repo. Its outputs (`m2_forensics.json/.log`) are included.
- Solver ledger caches (`*.npz`) are rebuilt on first run.
- Parisi arXiv 2610.11080 was read from a public preprint copy for page numbers; it is not committed.

## How to rerun

Python 3.10+ with `numpy`, `scipy`, `pandas`, `pyyaml`, `matplotlib`. From this folder:

```sh
cd phase8_industrial
python ledger_restored.py          # ~15 s, Q ledger, Q_eng table, knife-edge numbers
python prune_check.py              # exhaustive-R check of the phase-7 optimiser
python prune_detail.py
python dark_region.py              # ~minutes, uses 7 processes
python voi_mc.py && python voi_analysis.py   # Monte Carlo (n=320, seed 20261206)
python power_calc.py
python gap_rank.py
cd pillar
python beams_stack.py              # ~5 min on 8 cores; writes beams_stack.json (256 stacks)
python analyze_beams.py            # Shapley shares, pair interactions, minimal sets
python floor_diag.py && python gradient_beam.py
python qeng.py && python network.py && python inventory.py
```

I reran `ledger_restored.py`, `qeng.py`, `network.py` and `analyze_beams.py` from this folder and the JSON outputs matched byte for byte.

## Rules these studies followed

Every number traces to a file and page of a corpus paper, or to a script here. Thresholds in blueprints are proposals (ours), not sourced. DBE-S is unpublished and not a source of truth. Lean compiling alone is not confidence. `paper/main.tex` was not edited. The **16 proposed paper and repo changes** are listed in `research/open_issues.json` under `proposed_changes` with status "proposed, awaiting approval".

## Updating the register (future Observatory or discovery runs)

1. Edit `research/open_issues.json` only. Append a new issue with the next `OI-nnn` id. Never reuse or renumber ids.
2. To change an issue, update its fields, set `updated` to the run date, and append `{date, run, change, evidence}` to `history`. To close one, set `status` to `closed` or `superseded` and put the evidence in `history`. Do not delete.
3. Keep `gap.quantified` and `gap.source` filled: a file and page, or a script in a study folder. A tier change needs its evidence in `history`.
4. Proposed changes stay "proposed, awaiting approval" until the user decides; record the decision on the change item.
5. Run `python research/validate_open_issues.py` then `python research/render_open_issues.py`. CI runs `tests/test_open_issues.py`, which checks the schema and that `OPEN_ISSUES.md` matches the JSON.
6. New studies go in `research/studies/<date>-<name>/` with their own README. The daily Observatory run does not read or write the register unless a run explicitly appends to it; it never needs to.
