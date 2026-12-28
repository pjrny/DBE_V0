# V9 — Local paper index and Observatory reconciliation

**Date:** December 6, 2026, America/Chicago.  
**Scope:** filename and catalog metadata; no local PDF bytes received.  
**Decision:** reuse existing canonical records, inspect version differences, and resolve the remaining identities before adding papers or counting independent evidence.

## Result

The uploaded index lists **286 PDF files** with a total reported size of **926,209,283 bytes**. It is a 16,582-byte CSV, so the large archive is unnecessary for this reconciliation step. These are file observations, not a count of unique scholarly works or verified PDF contents.

| Association class | File rows | Meaning |
| --- | ---: | --- |
| Complete modern arXiv identifier | 133 | Filename identifier matches a catalog identifier or its typed alias |
| Distinctive publisher DOI suffix | 18 | One catalog candidate; the filename omits the complete DOI namespace |
| Legacy arXiv number without archive prefix | 3 | One candidate, with the missing subject/archive still unresolved |
| Normalized complete title | 5 | Candidate only; no fuzzy-title acceptance |
| No supported association in this snapshot | 127 | Requires further identification or source lookup; not automatically a new paper |
| **Total** | **286** | Every input row is retained |

The 133 complete-identifier rows associate with **129 canonical catalog records**. Including the 18 publisher-suffix candidates gives **151 rows associated with 145 records**. Including all weaker candidates gives **159 rows associated with 152 records**. These counts overlap at the catalog-record level because one paper can have several local artifacts or versions.

Matching only the catalog's `id` field would find 85 modern-arXiv rows. Checking `arxiv`, explicit aliases, and typed arXiv URLs recovers **48 additional rows** stored under named keys such as `nayak-2008` and `gay-qltc-2026`. The canonical keys are preserved.

## Authoritative source

The current publishing/source branch is `feature/research-grade-physics` at `40b54df6b00febdcbb399b17d7564c15514cac11`. Its entire `research/` tree is byte-identical to the latest dated Observatory branch, `observatory/2026-12-02`, at `dd3c21d7a04af3fbe3f5278b205f9610e2af9ba0`.

| Source | Pinned identity |
| --- | --- |
| Catalog | [research/catalog.json](https://github.com/pjrny/DBE_V0/blob/40b54df6b00febdcbb399b17d7564c15514cac11/research/catalog.json), 607 unique canonical IDs |
| Catalog generated time | `2026-12-02T09:50:50-06:00` |
| Catalog Git blob | `1a514511d8b860c3d65b1fcbe1c327bf8d156b17` |
| Structured reviews | [research/reviews.json](https://github.com/pjrny/DBE_V0/blob/40b54df6b00febdcbb399b17d7564c15514cac11/research/reviews.json), 493 cards covering 492 canonical records |
| Reviews Git blob | `5bf90b009f0525bace587692fc64f6f30d572c31` |
| Shared research tree | `e981db62b6b1a7daa2504d6d10e2f94af011f7b0` |

The older 405-record V7 snapshot is a subset of the current catalog by canonical ID. It remains unchanged. No newer dated Observatory branch was present in the remote listing at this review.

## Existing coverage and deeper review

All five recently discussed LLBP papers already have canonical records and HOLD review cards: TEMPO-BP (`2611.21086`), Pathfinder-BP (`2610.16375`), DAWG (`2610.35735`), Streaming BP-SF (`2610.13879`), and Bucket RL-S (`2610.15857`). All five are recorded as v1. The V9 source audit adds analysis of existing cataloged work; it does not create five new unique papers.

The complete-identifier matches cover **97 records with 97 review cards**. Including publisher-suffix candidates gives **100 records with 101 cards**. The difference between card and record counts reflects two cards for `seo-2024`. The review `paperId` value `2609.20985` resolves through the explicit alias for `gattu-jain-2026`; a raw-key-only join would miss that review.

A card is an existing workflow assessment. It is not proof that a particular local revision was read or that its claims are verified. The review `version` field is a DBE program version and must not be used as the paper's arXiv version.

The pinned Git tree contains review markdown and metadata, but no PDFs or fulltext-cache files. Recorded retrieval links do not establish current PDF availability. Neither that absence nor the existence of a card determines exactly what text was read in earlier sessions.

## Version-update queue

Within the 133 complete-identifier rows, **58 have the same explicit version label**, **69 have an unspecified catalog version**, and **six have a higher filename version**. An unspecified version remains unknown; it does not default to v1.

| Local filename | Existing catalog title | Recorded version |
| --- | --- | --- |
| `2610.13880v2.pdf` | Bicycle Race: small two-block codes on the Pareto frontier | v1 |
| `2610.22315v2.pdf` | Magna: simulating magic state factories as cheaply as Clifford circuits | v1 |
| `2610.23844v2.pdf` | ModeCast: One-Shot Prediction of Linear MHD Eigenmodes and Growth Rates in Tokamaks | v1 |
| `2610.32347v2.pdf` | Entangled logical qubits on a superconducting quantum processor | v1 |
| `2611.12236v2.pdf` | Commuting-check gauging for fault-tolerant logical measurements | v1 |
| `2611.15293v2.pdf` | Cross-channel amplification of frequency-distinct scattered waves in multibeam stimulated Brillouin scattering | v1 |

These six files total **13,056,864 reported bytes**. The queue calls for comparing revisions and documenting changes to claims, assumptions, experiments or corrections. The filename alone does not establish its contents, and a higher version number is not an automatic stronger scientific result.

## Retained copy, version and reference artifacts

Three filename pairs have a `(1)` copy suffix and equal listed sizes: `2609.20537v1`, `s41560-026-02151-1`, and `s41598-026-79996-9_reference`. They remain possible copies until their bytes are hashed.

There are also three local v1/v2 pairs: `2609.20780`, `2609.31541`, and `2610.00845`. They remain separate revisions. The regular and `_reference` files for `s41586-023-06927-3` differ substantially in listed size and remain separate artifacts with unresolved roles.

Two other equal-size leads are retained: the laser-assisted deuterium-tritium title file and `PhysRevC.110.034614.pdf`; and `paper_028c9915903f5cb38abfae6cebb01a1b.pdf` and `s41586-024-07024-9.pdf`. Size equality is a lead, never a duplicate certificate. A hexadecimal-looking filename is not assumed to be a content hash.

## A useful development-review cluster

Five small numeric filenames have public primary-source metadata consistent with a cluster of equality-saturation and lemma-discovery papers. None of their confirmed publication DOIs or normalized complete titles appears in the pinned catalog. Their local file identities remain candidates because a bare number does not establish a publisher namespace.

| Filename | Candidate publication | Primary metadata |
| --- | --- | --- |
| `3434304.pdf` | egg: Fast and Extensible Equality Saturation | [Author page](https://www.mwillsey.com/papers/egg), DOI `10.1145/3434304` |
| `3622834.pdf` | Equality Saturation Theory Exploration à la Carte | [Author page](https://www.mwillsey.com/papers/ruler-enumo), DOI `10.1145/3622834` |
| `3632900.pdf` | Guided Equality Saturation | [Author page](https://goens.org/publications/koehler_popl24/), DOI `10.1145/3632900` |
| `3674653.pdf` | CCLemma: E-Graph Guided Lemma Discovery for Inductive Equational Proofs | [Conference page](https://icfp24.sigplan.org/details/icfp-2024-papers/29/CCLemma-E-Graph-Guided-Lemma-Discovery-for-Inductive-Equational-Proofs), DOI `10.1145/3674653` |
| `3729326.pdf` | Slotted E-Graphs: First-Class Support for (Bound) Variables in E-Graphs | [Author page](https://goens.org/publications/schneider_pldi25/), DOI `10.1145/3729326` |

Their listed sizes total **3,356,439 bytes**, about 3.36 MB. Public metadata and abstracts suggest a useful next review: retaining equivalent formulations, controlling rewrite exploration, and proving useful intermediate lemmas before admitting them as rules. These are proposed applications to DBE, with no imported correctness or speedup guarantee.

Version caution also applies here. The Enumo author page links to a [2026 extended manuscript](https://arxiv.org/pdf/2609.14527), whose text explicitly describes extensions of the 2023 conference version. The 2023 DOI and that later manuscript must retain their own artifact/version records. Full local-file verification and detailed method review remain pending.

These public metadata/abstract readings are development exposure. They do not create independent holdout eligibility, and the existing evaluation manifest is unchanged.

## Saved crosswalk and action queues

All artifacts are in [the dated intake directory](data/v9_local_paper_intake/2026-12-06/):

- [Original filename index](data/v9_local_paper_intake/2026-12-06/paper-index.csv), preserved byte-for-byte.
- [Full reconciliation JSON](data/v9_local_paper_intake/2026-12-06/reconciliation.json), including exact evidence fields and input hashes.
- [Tabular reconciliation](data/v9_local_paper_intake/2026-12-06/reconciliation.csv), one row per input file.
- [Action queues](data/v9_local_paper_intake/2026-12-06/action-queues.csv), with canonical IDs, titles, existing review-card references and the next metadata task.
- [Version-update queue](data/v9_local_paper_intake/2026-12-06/version-updates.csv), six files.
- [Unmatched queue](data/v9_local_paper_intake/2026-12-06/unmatched.csv), 127 unresolved rows.
- [Public identity hints](data/v9_local_paper_intake/2026-12-06/identity-hints.json), keeping local-file identity unverified.
- [Independent crosswalk](data/v9_local_paper_intake/2026-12-06/independent-audit.json) and [verification receipt](data/v9_local_paper_intake/2026-12-06/verification.json).

The new offline reconciler reads only the CSV and catalog. It does not open any path named inside the CSV, follow paper links, edit the Observatory, delete files, assign an evaluation split or promote scientific evidence. Excessive association expansion, ambiguous identifiers and invalid inputs are handled explicitly.

## Verification

**38 reconciliation tests passed**, and **64 tests passed** in the combined Python suite including the existing intake and selected framework gates. An independent implementation agreed with every one of the **286 rows** on filename, canonical IDs, association class and version status; there were **zero mismatches**. The source input hashes also agree.

Tests cover named canonical aliases, version preservation, missing versions, DOI namespace separation, conflicting or unresolved complete identifiers, partial legacy identifiers, title-only candidates, duplicate catalog records, nonfinite JSON, resource caps and output non-overwrite. This is software and metadata validation, not scientific validation of the papers.

The next ingestion step should reuse matched records, resolve revision differences, and examine selected unresolved documents. The entire archive does not need to be uploaded to continue.

Follow-up: the [local PDF byte audit](V9_13_LOCAL_PDF_BYTE_AUDIT.md) reads the collection and records hashes and exact duplicate groups. This reconciliation remains the filename-and-catalog snapshot described above.
