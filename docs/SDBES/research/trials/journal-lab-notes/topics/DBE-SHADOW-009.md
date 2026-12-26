# DBE-SHADOW-009 — Scoped structural compilation

Foundational Amplifier Lab Notes · discovery · research review.

This page is a living journal of the existing source record. Original evidence remains authoritative. Initial journal entry: 2026-12-21; original record: 2026-12-15.

## Evidence and tested method

[Canonical source](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/DBE-SHADOW-009/README.md) · [weekly evidence log](../2026-12-21-weekly/README.md) · [feedback receipts](../2026-12-21-weekly/feedback.json).

**Method:** Reuse compiled structure while evaluating changed objectives and budgets.

**Comparator and scope:** Fresh NumPy enumeration, HiGHS and a direct oracle. Three synthetic development families; 24 queries; no held-out evaluation.

**Recorded outcome:** 24/24 queries and 520 optimal portfolio incidences agreed; cache rebuilt 12 rather than 24 times.

**Negative results:** A deliberately stale structural cache was wrong on 5/24 revisions. Timing ordering reversed between original run and replay.

**Limits:** Exponential storage, no eviction benchmark, no stable timing benefit or production cache recommendation.

## Validation and substrate consideration

- Source status: `reported_finite_fixture_checks`.
- Compilation verification: Pinned source record read; additional receipts identified as read or linked-only in evidence.json; no fresh execution, archive download or independent replication in this compilation.
- Recommendation: **CONSIDER_SCOPED_METHOD; crossover unverified**.
- Scientific promotion: **false**. Journal projection status: **internal review**; journal inclusion grants no scientific or editorial approval.
- Existing [mechanism registry](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/MECHANISM_REGISTRY.json) IDs: `structural-compilation`.
- Existing [unresolved decision](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/UNRESOLVED_DECISIONS.json) IDs: `typed-dependency-crossover`, `representation-crossover`.

## Supporting evidence

- [manifest.json](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/DBE-SHADOW-009/manifest.json)

Source revision: `d5b84df76f23763698cd308a5dd90cefc2c3998f`. Source file blob: `151c2e88c2a2590dc802681e54e56dd782dffb87`. SHA-256 of fetched source text: `bfbe18e613bfa37489931dc23898b8e69ad3765efc738a01ad003fccb3278345`. These identifiers do not establish scientific validity or fresh archive reproduction.

## Review request and feedback history

Correlation ID: `DBE-EVIDENCE-2026-W51:DBE-SHADOW-009`.

**Question:** Are the structural invalidation conditions and adverse outcomes stated completely, without turning fewer rebuilds into a speedup claim?

| Date | State | Evidence / disposition |
| --- | --- | --- |
| 2026-12-21 | AWAITING_REVIEW | Initial source-backed journal entry. No returned reviewer decision has been received for this item. |
| 2026-12-21 | REQUEST_POSTED | [Editorial review request](https://github.com/pjrny/DBE_V0/pull/61#issuecomment-7923161402) posted and read back. Recipient ACK and substantive RETURN pending; weekly reconciliation will append received feedback. |

Append returned reviews with reviewer/actor, immutable source link, timestamp, claim affected, evidence links, disposition (accepted correction / rejected with reason / unresolved), and the writeback commit. Acknowledgment confirms receipt only. Do not overwrite the original result or count the review as a new experiment.
