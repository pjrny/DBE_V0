# Observatory lab page

`lab.html` is a static page. It loads `lab-explorer.js` (the Papers explorer) and then `lab.js`
(data loading, freeze bar, Mission / Daily / Engine / Q ledger tabs). No build step, no backend,
no third-party scripts or fonts. Serve the folder and open it:

```
cd research && python3 -m http.server 8000   # http://localhost:8000/lab.html#papers
```

The page only reads `catalog.json`, `claims.json`, `versions.json`, `reviews.json`, `ledger.json`.
It never writes them. Every field below that is not a raw catalog key is derived in the browser.

## Papers tab

- **Scope presets** (top row): Latest run, 30 days, 90 days, Year, All, Foundational.
  Windows end at the latest observatory run date (newest `catalog.runs[].startedAt` with papers),
  and a paper is in a window if it was scored in a run, got a review card, or was published inside it.
- **Search** across title, authors, idea, why, limitation, arXiv id, DOI, venue, tags, claims and card text
  (all words must match).
- **Range slider** on confidence, importance or popularity (harvest gauges, 0–100; never C).
- **Topic chips** (any of; counts are whole-catalog counts per `fields`).
- **Filters** opens the condition builder: conditions on any field below, joined by ALL (AND) or
  ANY (OR), with nested groups (two levels) that have their own AND/OR.
- **Group** by up to three fields (multi-value fields such as topic or claim put a paper in every
  matching group; numbers bucket by tens; publication dates by month).
- **Sort** by up to four keys, each ascending or descending; missing values sort last.
- **Saved views**, **Copy link** (the view is encoded in `#papers?v=…`), **Reset**.
  The current view and saved views live in the visitor's `localStorage`
  (`dbe-lab-explorer-v1`, `dbe-lab-views-v1`). Reset clears the current view and keeps saved views.

## Fields

| Field | Source |
|---|---|
| Topic (field) | `papers[].fields` (ids from `catalog.fields`) |
| Claim / lane | `papers[].claimIds` (E-QEC, E-RL, S-L3, …) |
| Manuscript line | derived: `E-*` → DBE, `S-*` → DBE-S |
| Bound claim status | `claims.json` status of each bound claim (KEEP / HOLD / WATCH / CUT) |
| Decision (latest card) | `reviews.json` newest card `action` for the paper; else `papers[].bindAction`; else "unscored" |
| Bind action (catalog) | `papers[].bindAction` |
| Card route | newest card `route` (QUEUE / REJECT / AUTO-MERGED) |
| Catalog role, On path | `papers[].role`; on path = role ≠ `off-path` |
| Foundational | `foundational`, or role `pillar` / `internal` |
| Confidence, Importance, Popularity | harvest gauges on the paper |
| Published, Year | `papers[].date`, `year` |
| Observatory run, Run date (latest / first), Run PR | runs whose `paperIds` (or the paper's `runIds`) include it; PR from `runs[].pr` (recorded from 2026-10 onward) |
| Review card date | newest card `date` |
| Gate misses, Gate miss count, Auto-Gate pass | newest card: `autoGate` ("miss A3, A4…"), else "A# miss" in `whyQueued`; plus any `gates.G1–G6` not "pass" |
| Has review card | derived |
| Open-access status | `oaStatus` (recorded on ~285 papers; others show "not recorded") |
| Source tier, Ingest source | `sourceTier`, `source` |
| Pillar, Suggests new pillar, Pillar effect | `pillarId`, `suggestedPillar`, `pillarEffect` |
| Tags | `tags` |

Not in the data: there is no separate "module" field (claim / lane is the closest), no WATCH paper
decision (WATCH only exists as a claim status, E-MZM), and no per-paper confidence other than the
harvest gauge (C levels live on claims, and in the card `score` text).

## Date bug fixed

The old "This week" tab kept papers whose arXiv date was within 7 days of `catalog.generatedAt`
or whose `role` was `week`. Runs since late October score carry-overs tagged `lookback` with older
arXiv dates, so the tab froze on 2026-10-26, and "Month" was hard-coded to 2026-08 / 2026-09.
Windows now come from the run log (see Scope presets), and the Daily tab and the "Latest run"
stat use the latest run's papers.

## Checks

Smoke test used for the redesign (Playwright, Chromium): default view equals
`catalog.runs[0].paperIds`; All reaches all papers; topic chip and topic filter counts equal the
catalog; AND/OR groups, multi-key sort, two-level grouping, the slider, saved state across reload,
the share link, the paper overlay and the other four tabs work with no console errors.
