# Observatory run index

All scored observatory runs live on `feature/research-grade-physics`. This file is the map.
GitHub Pages serves that same branch.

## Where things live

| What | Path |
| --- | --- |
| Paper library (tags, harvest gauges, plain-language notes) | [`research/catalog.json`](../catalog.json) |
| Scored review cards (machine-readable) | [`research/reviews.json`](../reviews.json) |
| One review card per paper, grouped by run date | [`research/reviews/<date>/`](../reviews/) |
| Per-run harvest and decision log | [`research/runs/<date>.json`](./) |
| Deleted per-run branch SHAs (restore with `git push origin <sha>:refs/heads/<name>`) | [`BRANCH_ARCHIVE.md`](BRANCH_ARCHIVE.md) |
| Public lab page | [https://pjrny.github.io/DBE_V0/research/lab.html](https://pjrny.github.io/DBE_V0/research/lab.html) |

The claims freeze (`research/claims.json`, `research/versions.json`) is not updated by a run. Do not edit those files, or `research/OBSERVATORY_PROMPT.md`, as part of ordinary indexing work.

## Runs

Holds, rejects, and carry-overs for 2026-10-04 onward come from each run log's `counts` (`hold`, `reject`, `unscored`).
Earlier days used a harvest-only run file; holds and rejects for those dates are counted from `ACTION` lines in `research/reviews/<date>/`.
Carry-over queues in the current protocol start on 2026-10-04.
PR links are taken from the run log when present, otherwise from GitHub.
Runs from 2026-09-23 through 2026-10-03 were committed directly to `feature/research-grade-physics` (no PR).

| Date | PR | Holds | Rejects | Carry-overs queued | Run file | Review cards |
| --- | --- | ---: | ---: | ---: | --- | --- |
| 2027-01-01 | PR opened by this run (left open for Oscar) | 1 | 14 | 72 | [`research/runs/2027-01-01.json`](2027-01-01.json) | [`research/reviews/2027-01-01/`](../reviews/2027-01-01/) (15) |
| 2026-12-31 | PR opened by this run (left open for Oscar) | 0 | 15 | 61 | [`research/runs/2026-12-31.json`](2026-12-31.json) | [`research/reviews/2026-12-31/`](../reviews/2026-12-31/) (15) |
| 2026-12-30 | PR opened by this run (left open for Oscar) | 0 | 15 | 52 | [`research/runs/2026-12-30.json`](2026-12-30.json) | [`research/reviews/2026-12-30/`](../reviews/2026-12-30/) (15) |
| 2026-12-29 | PR opened by this run (left open for Oscar) | 5 | 10 | 46 | [`research/runs/2026-12-29.json`](2026-12-29.json) | [`research/reviews/2026-12-29/`](../reviews/2026-12-29/) (15) |
| 2026-12-28 | PR opened by this run (left open for Oscar) | 4 | 11 | 17 | [`research/runs/2026-12-28.json`](2026-12-28.json) | [`research/reviews/2026-12-28/`](../reviews/2026-12-28/) (15) |
| 2026-12-27 | [#74](https://github.com/pjrny/DBE_V0/pull/74) | 0 | 15 | 31 | [`research/runs/2026-12-27.json`](2026-12-27.json) | [`research/reviews/2026-12-27/`](../reviews/2026-12-27/) (15) |
| 2026-12-26 | [#73](https://github.com/pjrny/DBE_V0/pull/73) | 0 | 15 | 29 | [`research/runs/2026-12-26.json`](2026-12-26.json) | [`research/reviews/2026-12-26/`](../reviews/2026-12-26/) (15) |
| 2026-12-25 | [#71](https://github.com/pjrny/DBE_V0/pull/71) | 1 | 14 | 21 | [`research/runs/2026-12-25.json`](2026-12-25.json) | [`research/reviews/2026-12-25/`](../reviews/2026-12-25/) (15) |
| 2026-12-24 | [#70](https://github.com/pjrny/DBE_V0/pull/70) | 2 | 13 | 7 | [`research/runs/2026-12-24.json`](2026-12-24.json) | [`research/reviews/2026-12-24/`](../reviews/2026-12-24/) (15) |
| 2026-12-23 | [#68](https://github.com/pjrny/DBE_V0/pull/68) | 3 | 9 | 5 | [`research/runs/2026-12-23.json`](2026-12-23.json) | [`research/reviews/2026-12-23/`](../reviews/2026-12-23/) (12) |
| 2026-12-22 | [#66](https://github.com/pjrny/DBE_V0/pull/66) | 3 | 9 | 5 | [`research/runs/2026-12-22.json`](2026-12-22.json) | [`research/reviews/2026-12-22/`](../reviews/2026-12-22/) (12) |
| 2026-12-21 | [#64](https://github.com/pjrny/DBE_V0/pull/64) | 4 | 11 | 7 | [`research/runs/2026-12-21.json`](2026-12-21.json) | [`research/reviews/2026-12-21/`](../reviews/2026-12-21/) (15) |
| 2026-12-17 | [#56](https://github.com/pjrny/DBE_V0/pull/56) | 3 | 12 | 14 | [`research/runs/2026-12-17.json`](2026-12-17.json) | [`research/reviews/2026-12-17/`](../reviews/2026-12-17/) (15) |
| 2026-12-16 (rerun) | [#54](https://github.com/pjrny/DBE_V0/pull/54) | 2 | 6 | 3 | [`research/runs/2026-12-16-rerun.json`](2026-12-16-rerun.json) | [`research/reviews/2026-12-16/`](../reviews/2026-12-16/) (23) shared with morning run |
| 2026-12-16 | [#53](https://github.com/pjrny/DBE_V0/pull/53) | 8 | 7 | 5 | [`research/runs/2026-12-16.json`](2026-12-16.json) | [`research/reviews/2026-12-16/`](../reviews/2026-12-16/) (15) |
| 2026-12-15 | [#50](https://github.com/pjrny/DBE_V0/pull/50) | 12 | 3 | 8 | [`research/runs/2026-12-15.json`](2026-12-15.json) | [`research/reviews/2026-12-15/`](../reviews/2026-12-15/) (15) |
| 2026-12-14 | [#48](https://github.com/pjrny/DBE_V0/pull/48) | 13 | 1 | 0 | [`research/runs/2026-12-14.json`](2026-12-14.json) | [`research/reviews/2026-12-14/`](../reviews/2026-12-14/) (14) |
| 2026-12-11 | [#46](https://github.com/pjrny/DBE_V0/pull/46) | 12 | 3 | 14 | [`research/runs/2026-12-11.json`](2026-12-11.json) | [`research/reviews/2026-12-11/`](../reviews/2026-12-11/) (15) |
| 2026-12-10 | [#44](https://github.com/pjrny/DBE_V0/pull/44) | 6 | 9 | 21 | [`research/runs/2026-12-10.json`](2026-12-10.json) | [`research/reviews/2026-12-10/`](../reviews/2026-12-10/) (15) |
| 2026-12-09 | [#41](https://github.com/pjrny/DBE_V0/pull/41) | 10 | 5 | 34 | [`research/runs/2026-12-09.json`](2026-12-09.json) | [`research/reviews/2026-12-09/`](../reviews/2026-12-09/) (15) |
| 2026-12-02 | [#24](https://github.com/pjrny/DBE_V0/pull/24) | 14 | 1 | 24 | [`research/runs/2026-12-02.json`](2026-12-02.json) | [`research/reviews/2026-12-02/`](../reviews/2026-12-02/) (15) |
| 2026-11-25 | [#23](https://github.com/pjrny/DBE_V0/pull/23) | 13 | 2 | 15 | [`research/runs/2026-11-25.json`](2026-11-25.json) | [`research/reviews/2026-11-25/`](../reviews/2026-11-25/) (15) |
| 2026-11-18 | [#22](https://github.com/pjrny/DBE_V0/pull/22) | 13 | 2 | 15 | [`research/runs/2026-11-18.json`](2026-11-18.json) | [`research/reviews/2026-11-18/`](../reviews/2026-11-18/) (15) |
| 2026-11-11 | [#21](https://github.com/pjrny/DBE_V0/pull/21) | 12 | 3 | 15 | [`research/runs/2026-11-11.json`](2026-11-11.json) | [`research/reviews/2026-11-11/`](../reviews/2026-11-11/) (15) |
| 2026-11-04 | [#20](https://github.com/pjrny/DBE_V0/pull/20) | 6 | 9 | 15 | [`research/runs/2026-11-04.json`](2026-11-04.json) | [`research/reviews/2026-11-04/`](../reviews/2026-11-04/) (15) |
| 2026-10-28 | [#19](https://github.com/pjrny/DBE_V0/pull/19) | 9 | 6 | 15 | [`research/runs/2026-10-28.json`](2026-10-28.json) | [`research/reviews/2026-10-28/`](../reviews/2026-10-28/) (15) |
| 2026-10-21 | [#18](https://github.com/pjrny/DBE_V0/pull/18) | 12 | 3 | 12 | [`research/runs/2026-10-21.json`](2026-10-21.json) | [`research/reviews/2026-10-21/`](../reviews/2026-10-21/) (15) |
| 2026-10-20 | [#17](https://github.com/pjrny/DBE_V0/pull/17) | 9 | 6 | 14 | [`research/runs/2026-10-20.json`](2026-10-20.json) | [`research/reviews/2026-10-20/`](../reviews/2026-10-20/) (15) |
| 2026-10-15 | [#16](https://github.com/pjrny/DBE_V0/pull/16) | 7 | 8 | 7 | [`research/runs/2026-10-15.json`](2026-10-15.json) | [`research/reviews/2026-10-15/`](../reviews/2026-10-15/) (15) |
| 2026-10-13 | [#15](https://github.com/pjrny/DBE_V0/pull/15) | 5 | 10 | 8 | [`research/runs/2026-10-13.json`](2026-10-13.json) | [`research/reviews/2026-10-13/`](../reviews/2026-10-13/) (15) |
| 2026-10-12 | [#14](https://github.com/pjrny/DBE_V0/pull/14) | 12 | 3 | 8 | [`research/runs/2026-10-12.json`](2026-10-12.json) | [`research/reviews/2026-10-12/`](../reviews/2026-10-12/) (15) |
| 2026-10-11 | [#13](https://github.com/pjrny/DBE_V0/pull/13) | 12 | 3 | 6 | [`research/runs/2026-10-11.json`](2026-10-11.json) | [`research/reviews/2026-10-11/`](../reviews/2026-10-11/) (15) |
| 2026-10-10 | [#12](https://github.com/pjrny/DBE_V0/pull/12) | 5 | 2 | 0 | [`research/runs/2026-10-10.json`](2026-10-10.json) | [`research/reviews/2026-10-10/`](../reviews/2026-10-10/) (7) |
| 2026-10-09 | [#11](https://github.com/pjrny/DBE_V0/pull/11) | 10 | 5 | 6 | [`research/runs/2026-10-09.json`](2026-10-09.json) | [`research/reviews/2026-10-09/`](../reviews/2026-10-09/) (15) |
| 2026-10-08 | [#9](https://github.com/pjrny/DBE_V0/pull/9) | 12 | 3 | 9 | [`research/runs/2026-10-08.json`](2026-10-08.json) | [`research/reviews/2026-10-08/`](../reviews/2026-10-08/) (15) |
| 2026-10-07 | [#8](https://github.com/pjrny/DBE_V0/pull/8) | 14 | 1 | 11 | [`research/runs/2026-10-07.json`](2026-10-07.json) | [`research/reviews/2026-10-07/`](../reviews/2026-10-07/) (15) |
| 2026-10-06 | [#6](https://github.com/pjrny/DBE_V0/pull/6) | 13[^1] | 2 | 20 | [`research/runs/2026-10-06.json`](2026-10-06.json) | [`research/reviews/2026-10-06/`](../reviews/2026-10-06/) (23) |
| 2026-10-05 | [#5](https://github.com/pjrny/DBE_V0/pull/5) | 2 | 13 | 18 | [`research/runs/2026-10-05.json`](2026-10-05.json) | [`research/reviews/2026-10-05/`](../reviews/2026-10-05/) (15) |
| 2026-10-04 | [#4](https://github.com/pjrny/DBE_V0/pull/4) | 14 | 1 | 17 | [`research/runs/2026-10-04.json`](2026-10-04.json) | [`research/reviews/2026-10-04/`](../reviews/2026-10-04/) (15) |
| 2026-10-03 | — | 6 | 2 | — | [`research/runs/2026-10-03.json`](2026-10-03.json) | [`research/reviews/2026-10-03/`](../reviews/2026-10-03/) (8) |
| 2026-10-02 | — | 6 | 3 | — | [`research/runs/2026-10-02.json`](2026-10-02.json) | [`research/reviews/2026-10-02/`](../reviews/2026-10-02/) (9) |
| 2026-10-01 | — | 5 | 3 | — | [`research/runs/2026-10-01.json`](2026-10-01.json) | [`research/reviews/2026-10-01/`](../reviews/2026-10-01/) (8) |
| 2026-09-30 | — | 5 | 2 | — | [`research/runs/2026-09-30.json`](2026-09-30.json) | [`research/reviews/2026-09-30/`](../reviews/2026-09-30/) (7) |
| 2026-09-29 | — | 12 | 4 | — | [`research/runs/2026-09-29.json`](2026-09-29.json) | [`research/reviews/2026-09-29/`](../reviews/2026-09-29/) (16) |
| 2026-09-28 | — | 5 | 4 | — | [`research/runs/2026-09-28.json`](2026-09-28.json) | [`research/reviews/2026-09-28/`](../reviews/2026-09-28/) (9) |
| 2026-09-27 | — | 5 | 2 | — | [`research/runs/2026-09-27.json`](2026-09-27.json) | [`research/reviews/2026-09-27/`](../reviews/2026-09-27/) (7) |
| 2026-09-26 | — | 5 | 13 | — | [`research/runs/2026-09-26.json`](2026-09-26.json) | [`research/reviews/2026-09-26/`](../reviews/2026-09-26/) (18) |
| 2026-09-25 | — | 6 | 18 | — | [`research/runs/2026-09-25.json`](2026-09-25.json) | [`research/reviews/2026-09-25/`](../reviews/2026-09-25/) (24) |
| 2026-09-24 | — | 9 | 29 | — | [`research/runs/2026-09-24.json`](2026-09-24.json) | [`research/reviews/2026-09-24/`](../reviews/2026-09-24/) (38) |
| 2026-09-23 | — | 12 | 12 | — | [`research/runs/2026-09-23.json`](2026-09-23.json) | [`research/reviews/2026-09-23/`](../reviews/2026-09-23/) (24) |

[^1]: Official run log is 13 holds and 2 rejects. The same review folder later gained eight ledger-source cards from [PR #7](https://github.com/pjrny/DBE_V0/pull/7), so the folder itself now has 23 cards.

## December 16 and December 27 reconciliation

The morning 2026-12-16 log (PR #53) remains unchanged at [`2026-12-16.json`](2026-12-16.json), with an identical preserved copy at [`2026-12-16-daily.json`](2026-12-16-daily.json). The afternoon rerun (PR #54) is stored separately at [`2026-12-16-rerun.json`](2026-12-16-rerun.json).

See [`reconciliation-2026-12-27.md`](reconciliation-2026-12-27.md) for the consolidated decisions from PRs #54, #56, #64, #66, #68, #70, #71, #73 and #74.

## Review folders with no run log

These dates have scored cards under `research/reviews/` but no `research/runs/<date>.json`. Counts are from `ACTION` lines in those folders.

| Date | Holds | Rejects | Other actions | Review cards |
| --- | ---: | ---: | --- | --- |
| 2026-09-20 | 0 | 1 | 6 INCLUDE, 1 NEW PILLAR | [`research/reviews/2026-09-20/`](../reviews/2026-09-20/) (8) |
| 2026-09-21 | 4 | 0 | 10 INCLUDE, 1 FREEZE, 1 NEW PILLAR | [`research/reviews/2026-09-21/`](../reviews/2026-09-21/) (16) |
| 2026-09-22 | 0 | 3 | 11 INCLUDE | [`research/reviews/2026-09-22/`](../reviews/2026-09-22/) (14) |

A later weekly-freeze pass also recorded additional 2026-09-20 rows in `reviews.json` that are not separate files in that folder. The folder counts above are the on-disk cards.
