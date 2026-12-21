# DBE-SHADOW-010 — Frontier-aware representation comparison

Foundational Amplifier Lab Notes · discovery · research review.

This page is a living journal of the existing source record. Original evidence remains authoritative. Initial journal entry: 2026-12-21; original record: 2026-12-16.

## Evidence and tested method

[Canonical source](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/DBE-SHADOW-010/README.md) · [weekly evidence log](../2026-12-21-weekly/README.md) · [feedback receipts](../2026-12-21-weekly/feedback.json).

**Method:** Compare existing frontier-aware representations and variable orders.

**Comparator and scope:** Explicit enumeration and native optimum/tie baselines. Three synthetic development families; 12 queries; the order contrast was deliberately designed; no held-out evaluation.

**Recorded outcome:** 12/12 optimum/tie queries agreed; 70 optimal portfolio incidences retained.

**Negative results:** Paired-16 width varied 128-fold with order and serialized representation size 41.2-fold; explicit enumeration was smaller on the coupled family.

**Limits:** Serialized size and state counts are not end-to-end time or total-memory measurements.

## Validation and substrate consideration

- Source status: `reported_finite_fixture_checks`.
- Compilation verification: Pinned source record read; additional receipts identified as read or linked-only in evidence.json; no fresh execution, archive download or independent replication in this compilation.
- Recommendation: **WATCHLIST; representation selection needs matched costs**.
- Scientific promotion: **false**. Journal projection status: **internal review**; journal inclusion grants no scientific or editorial approval.
- Existing [mechanism registry](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/MECHANISM_REGISTRY.json) IDs: `frontier-ordering`, `bounded-diagrams`.
- Existing [unresolved decision](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/UNRESOLVED_DECISIONS.json) IDs: `representation-crossover`.

## Supporting evidence

- [manifest.json](https://github.com/pjrny/DBE_V0/blob/d5b84df76f23763698cd308a5dd90cefc2c3998f/docs/SDBES/research/trials/DBE-SHADOW-010/manifest.json)

Source revision: `d5b84df76f23763698cd308a5dd90cefc2c3998f`. Source file blob: `3372db9a2add5d799f80969c51aaf817b919f70f`. SHA-256 of fetched source text: `d2f722d28edf5a80a178e9aca08fad80016e75507741a242888a35f867022bd2`. These identifiers do not establish scientific validity or fresh archive reproduction.

## Review request and feedback history

Correlation ID: `DBE-EVIDENCE-2026-W51:DBE-SHADOW-010`.

**Question:** Does the comparison retain the family/order dependence and distinguish serialized bytes from measured memory?

| Date | State | Evidence / disposition |
| --- | --- | --- |
| 2026-12-21 | AWAITING_REVIEW | Initial source-backed journal entry. No returned reviewer decision has been received for this item. |
| 2026-12-21 | REQUEST_POSTED | [Editorial review request](https://github.com/pjrny/DBE_V0/pull/61#issuecomment-7923161402) posted and read back. Recipient ACK and substantive RETURN pending; weekly reconciliation will append received feedback. |

Append returned reviews with reviewer/actor, immutable source link, timestamp, claim affected, evidence links, disposition (accepted correction / rejected with reason / unresolved), and the writeback commit. Acknowledgment confirms receipt only. Do not overwrite the original result or count the review as a new experiment.
