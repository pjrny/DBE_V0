# MLE-004-ATTEMPT-001 — Exact retained Taylor coefficients

Foundational Amplifier Lab Notes · discovery · research review.

This page is a living journal of the existing source record. Original evidence remains authoritative. Initial journal entry: 2026-12-21; original record: 2026-12-20.

## Evidence and tested method

[Canonical source](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/math-learning/MLE-004-ATTEMPT-001.json) · [weekly evidence log](../2026-12-21-weekly/README.md) · [feedback receipts](../2026-12-21-weekly/feedback.json).

**Method:** Exact rational truncated Taylor-jet checks.

**Comparator and scope:** Three synthetic cases against exact oracle, SymPy and native automatic differentiation.

**Recorded outcome:** 96/96 retained coefficients matched; 3/3 unit inverse checks and 3/3 nonunit rejections.

**Negative results:** Higher-degree terms are discarded; global division fails.

**Limits:** No novel algebra, warm native-AD speedup, independent dataset or validated derivative consumer; linked to Trial 013.

## Validation and substrate consideration

- Source status: `reported_finite_fixture_checks`.
- Compilation verification: Pinned source record read; additional receipts identified as read or linked-only in evidence.json; no fresh execution, archive download or independent replication in this compilation.
- Recommendation: **CONSIDER_ESTABLISHED_REPRESENTATION; not new foundation**.
- Scientific promotion: **false**. Journal projection status: **internal review**; journal inclusion grants no scientific or editorial approval.
- Existing [mechanism registry](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/MECHANISM_REGISTRY.json) IDs: `bounded-diagrams`.
- Existing [unresolved decision](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/UNRESOLVED_DECISIONS.json) IDs: `mle004-jet-scope`.

## Supporting evidence

- The source receipt above is authoritative.

Source revision: `d5b84df76f23763698cd308a5dd90cefc2c3998f`. Source file blob: `6aaec7eed26c0b77dc0f405bc6ab761116be9523`. SHA-256 of fetched source text: `aadbdc32658ccc57309ed54f4eb1a7ff4d49eb79eca130963592e08e44c332a1`. These identifiers do not establish scientific validity or fresh archive reproduction.

## Review request and feedback history

Correlation ID: `DBE-EVIDENCE-2026-W51:MLE-004-ATTEMPT-001`.

**Question:** Can established Taylor-jet references be reused while keeping the DBE derivative application and performance claims unverified?

| Date | State | Evidence / disposition |
| --- | --- | --- |
| 2026-12-21 | AWAITING_REVIEW | Initial source-backed journal entry. No returned reviewer decision has been received for this item. |
| 2026-12-21 | REQUEST_POSTED | [Editorial review request](https://github.com/pjrny/DBE_V0/pull/61#issuecomment-7923161402) posted and read back. Recipient ACK and substantive RETURN pending; weekly reconciliation will append received feedback. |

Append returned reviews with reviewer/actor, immutable source link, timestamp, claim affected, evidence links, disposition (accepted correction / rejected with reason / unresolved), and the writeback commit. Acknowledgment confirms receipt only. Do not overwrite the original result or count the review as a new experiment.
