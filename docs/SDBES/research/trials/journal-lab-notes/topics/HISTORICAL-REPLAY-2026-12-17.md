# HISTORICAL-REPLAY-2026-12-17 — Historical archive recovery and replay

Foundational Amplifier Lab Notes · discovery · research review.

This page is a living journal of the existing source record. Original evidence remains authoritative. Initial journal entry: 2026-12-21; original record: 2026-12-17.

## Evidence and tested method

[Canonical source](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/HISTORICAL_REPLAY_2026-12-17.json) · [weekly evidence log](../2026-12-21-weekly/README.md) · [feedback receipts](../2026-12-21-weekly/feedback.json).

**Method:** Historical recovery and exact-command replay reported by the archival task.

**Comparator and scope:** Original packages and separately stored replay outputs for Trials 004–010.

**Recorded outcome:** 106 original manifest-listed artifact hashes, 14 remote ZIP blob identities and 11 matched semantic comparisons reported.

**Negative results:** Original 002/003 packages remain missing; four replacement fixtures are reconstructions. Trial 008 review was not regenerated.

**Limits:** 41.31 successful-batch CPU seconds excludes initial wrapper failures and is not end-to-end cost. This compilation did not reverify ZIP bytes or replay commands. No discovery-count or review-window increment.

## Validation and substrate consideration

- Source status: `reported_archival_replay`.
- Compilation verification: Pinned source record read; additional receipts identified as read or linked-only in evidence.json; no fresh execution, archive download or independent replication in this compilation.
- Recommendation: **ARCHIVAL_PROVENANCE_ONLY**.
- Scientific promotion: **false**. Journal projection status: **internal review**; journal inclusion grants no scientific or editorial approval.
- Existing [mechanism registry](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/MECHANISM_REGISTRY.json) IDs: None; archive provenance record..
- Existing [unresolved decision](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/UNRESOLVED_DECISIONS.json) IDs: `recover-002-003`.

## Supporting evidence

- The source receipt above is authoritative.

Source revision: `d5b84df76f23763698cd308a5dd90cefc2c3998f`. Source file blob: `203659a48a11b1013ed1e8db3fbfca2ff83a7cda`. SHA-256 of fetched source text: `df3b3c6d84935c073e7421348fd18cac2ea0269c27c2658427643002fa3e5e48`. These identifiers do not establish scientific validity or fresh archive reproduction.

## Review request and feedback history

Correlation ID: `DBE-EVIDENCE-2026-W51:HISTORICAL-REPLAY-2026-12-17`.

**Question:** Are recovered originals, fresh replays, missing originals and reconstructions distinguished without double-counting evidence?

| Date | State | Evidence / disposition |
| --- | --- | --- |
| 2026-12-21 | AWAITING_REVIEW | Initial source-backed journal entry. No returned reviewer decision has been received for this item. |
| 2026-12-21 | REQUEST_POSTED | [Editorial review request](https://github.com/pjrny/DBE_V0/pull/61#issuecomment-7923161402) posted and read back. Recipient ACK and substantive RETURN pending; weekly reconciliation will append received feedback. |

Append returned reviews with reviewer/actor, immutable source link, timestamp, claim affected, evidence links, disposition (accepted correction / rejected with reason / unresolved), and the writeback commit. Acknowledgment confirms receipt only. Do not overwrite the original result or count the review as a new experiment.
