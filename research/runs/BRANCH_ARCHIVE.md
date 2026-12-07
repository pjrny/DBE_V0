# Observatory branch archive

Recorded 2026-12-07 8:36 AM America/Chicago, before deleting the remote `observatory/*` branches.

Every branch listed here had already been squash-merged into `feature/research-grade-physics`.
Each run's `research/runs/<date>.json` file and `research/reviews/<date>/` cards are on that base branch, with the same decision content (or a later, base-side correction — see notes).

To restore a branch:

```sh
git push origin <sha>:refs/heads/<name>
```

| Branch | Head SHA | PR | Squash merge commit |
| --- | --- | --- | --- |
| `observatory/2026-10-05` | `6aed0a69cb3dd62877c3db1babd304f5cbd7e616` | [#5](https://github.com/pjrny/DBE_V0/pull/5) | `270fa419ce1beba72d09e5f48deeea645d82d9c0` |
| `observatory/2026-10-06` | `fea4db0701ae07cea8fee8229e240f5f0def17f2` | [#6](https://github.com/pjrny/DBE_V0/pull/6) | `fd5c878f4d14d54623b39dcc648454d37f278596` |
| `observatory/2026-10-07` | `b8bbb2014846ff7b3a1e7a3e388dcb0fff8920ea` | [#8](https://github.com/pjrny/DBE_V0/pull/8) | `3d4fcbc833e52d6d88edf9ce4370ebb9b9aaaa16` |
| `observatory/2026-10-08` | `9665178ca906a20af25ad23f7cea6ff838d43d57` | [#9](https://github.com/pjrny/DBE_V0/pull/9) | `a1903d7f1e4baab3d35f4b0bb2f1ba35796bfbbb` |
| `observatory/2026-10-09` | `30f85bc41e0a3f03cb92bc0dccfa2adf8e75b43a` | [#11](https://github.com/pjrny/DBE_V0/pull/11) | `13a27b89babe82714b98f8bfa8ebd476c597a634` |
| `observatory/2026-10-10` | `20ac280a3f3c78869b0c8d1404bbb4d811aafaaf` | [#12](https://github.com/pjrny/DBE_V0/pull/12) | `cea129bc6ef1cdf608b2b9bda4775a202598dd85` |
| `observatory/2026-10-11` | `384f71bc4ae0d973dbfec448e20cd0263c29d5ca` | [#13](https://github.com/pjrny/DBE_V0/pull/13) | `0155a27ad39974dcfcd8e4e6016ba61d46667fb7` |
| `observatory/2026-10-12` | `aca52c75aa04e4bc47d7b4ee76ee8fa0fb4088cf` | [#14](https://github.com/pjrny/DBE_V0/pull/14) | `4cbf04020ea384527d348880ab4a34dc5d1eac74` |
| `observatory/2026-10-13` | `755e9c8c48cbe927922be0fa8b4a91fe5e4878e6` | [#15](https://github.com/pjrny/DBE_V0/pull/15) | `48bdcea3ef53ff9e7d21bc9a8968b8a8d50d866d` |
| `observatory/2026-10-15` | `e66cd70f36b3023ed2e3e08c78b98282fc3a0fae` | [#16](https://github.com/pjrny/DBE_V0/pull/16) | `a780dba1c37a4869656ef793ee98595e39a06594` |
| `observatory/2026-10-20` | `c7b36b43099faa6b4c49e697f2310560ae3a2d8f` | [#17](https://github.com/pjrny/DBE_V0/pull/17) | `5c5c5673579eebde90aef0ca50084dac1f6b63f9` |
| `observatory/2026-10-21` | `db15460e8454c3e9ebc374174e354ea66134b342` | [#18](https://github.com/pjrny/DBE_V0/pull/18) | `a1caa9312b01854e47a4b38b92040937efef7130` |
| `observatory/2026-10-28` | `b04f7c98ed956e9f00b26c2759578e02e8783953` | [#19](https://github.com/pjrny/DBE_V0/pull/19) | `2f9a877c1a3c03bfd530b0f08dc4f435b39718ba` |
| `observatory/2026-11-04` | `e482f53f6d0080f924b0e4ba0d696ec68bbc6a33` | [#20](https://github.com/pjrny/DBE_V0/pull/20) | `b0b3820b4067b8c539a9b5b838a2debd8163e195` |
| `observatory/2026-11-11` | `29e6600ed35dedc07456580af1e60a048221bbae` | [#21](https://github.com/pjrny/DBE_V0/pull/21) | `fa4814f5aa8fc5fa3552221ad1b7d6a1d6d25050` |
| `observatory/2026-11-18` | `272199135b4649268cbdd929ee3c0d57ceed9018` | [#22](https://github.com/pjrny/DBE_V0/pull/22) | `ee81068d702fe06f27da6aa16b6980e0b2c416a4` |
| `observatory/2026-11-25` | `9da04c05e611285bdbaeb5f7ca2ec32901bdd7ce` | [#23](https://github.com/pjrny/DBE_V0/pull/23) | `7d7be4c96ece936b6e1f8b144b8fc109026df7fb` |
| `observatory/2026-12-02` | `dd3c21d7a04af3fbe3f5278b205f9610e2af9ba0` | [#24](https://github.com/pjrny/DBE_V0/pull/24) | `40b54df6b00febdcbb399b17d7564c15514cac11` |

## Verification

All 18 remote `observatory/*` branches were checked against `feature/research-grade-physics` on this date:

- Each corresponding PR is **MERGED** (squash, so `git merge-base --is-ancestor` is false, as expected).
- For 16 of 18 branches, `research/runs/<date>.json` and every review card in `research/reviews/<date>/` are byte-identical on the base.
- `observatory/2026-10-06`: the base run log later corrected the notes (E-QEC hold subtotal "ten" → "eight"; total holds stayed 13). PR #7 also added eight ledger-source cards to `research/reviews/2026-10-06/` on the base only. The branch tip is an older snapshot; nothing on the branch is missing from the base.
- `observatory/2026-10-08`: the base run log later gained the Oscar-approved openai/math #362 carry-over (PR #10), bumping `counts.unscored` 8 → 9. The branch tip is the pre-addendum snapshot; nothing on the branch is missing from the base.

No unmerged observatory branch was found. `observatory/2026-10-04` was already deleted after PR #4; its run files are on the base.
This archive does not cover `main`, `feature/research-grade-physics`, or other non-observatory branches.
