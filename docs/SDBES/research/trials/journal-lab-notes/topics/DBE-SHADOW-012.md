# DBE-SHADOW-012 — Typed-route portfolios and lineage

Foundational Amplifier Lab Notes · discovery · research review.

This page is a living journal of the existing source record. Original evidence remains authoritative. Initial journal entry: 2026-12-21; original record: 2026-12-19.

## Evidence and tested method

[Canonical source](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/DBE-SHADOW-012/README.md) · [weekly evidence log](../2026-12-21-weekly/README.md) · [feedback receipts](../2026-12-21-weekly/feedback.json).

**Method:** Recorded typed-route portfolio comparisons with complete winner-set checks.

**Comparator and scope:** Native HiGHS MILP with all-tie enumeration and independent direct route oracle.

**Recorded outcome:** 45 queries in two orders: 90/90 comparisons agreed; 132 strict exclusions and zero false exclusions reported.

**Negative results:** Non-strict negative control lost 274 winner incidences in 62/90 comparisons despite correct numerical optimum.

**Limits:** Synthetic costs/objectives/constraints; no real graph, width cap, persistent native solver or integrated validation.

## Validation and substrate consideration

- Source status: `reported_finite_fixture_checks`.
- Compilation verification: Pinned source record read; additional receipts identified as read or linked-only in evidence.json; no fresh execution, archive download or independent replication in this compilation.
- Recommendation: **CONSIDER_CONSUMER_CONTRACT; formal and applied gates open**.
- Scientific promotion: **false**. Journal projection status: **internal review**; journal inclusion grants no scientific or editorial approval.
- Existing [mechanism registry](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/MECHANISM_REGISTRY.json) IDs: `scoped-pruning`, `projected-enumeration`, `complementarity`.
- Existing [unresolved decision](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/UNRESOLVED_DECISIONS.json) IDs: `native-proof-logging`, `typed-dependency-crossover`.

## Supporting evidence

- [manifest-summary.json](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/DBE-SHADOW-012/manifest-summary.json)

Source revision: `d5b84df76f23763698cd308a5dd90cefc2c3998f`. Source file blob: `4f6a8a08fae60018dc5b123e9724d7f3f5a2ddd7`. SHA-256 of fetched source text: `ca75c8a77c25397a88a5898538c99580358b4104bf14ab5e98581eb7639df2fb`. These identifiers do not establish scientific validity or fresh archive reproduction.

## Review request and feedback history

Correlation ID: `DBE-EVIDENCE-2026-W51:DBE-SHADOW-012`.

**Question:** Does the journal preserve the distinction between the right numerical optimum and all usable winning routes?

| Date | State | Evidence / disposition |
| --- | --- | --- |
| 2026-12-21 | AWAITING_REVIEW | Initial source-backed journal entry. No returned reviewer decision has been received for this item. |
| 2026-12-21 | REQUEST_POSTED | [Editorial review request](https://github.com/pjrny/DBE_V0/pull/61#issuecomment-7923161402) posted and read back. Recipient ACK and substantive RETURN pending; weekly reconciliation will append received feedback. |

Append returned reviews with reviewer/actor, immutable source link, timestamp, claim affected, evidence links, disposition (accepted correction / rejected with reason / unresolved), and the writeback commit. Acknowledgment confirms receipt only. Do not overwrite the original result or count the review as a new experiment.
