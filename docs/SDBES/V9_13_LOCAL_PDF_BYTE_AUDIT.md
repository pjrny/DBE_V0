# V9 — Local PDF byte audit

**Date:** December 6, 2026, America/Chicago.

**Status:** Byte inventory complete; paper identity and scientific review remain separate gates.
**Source:** The user-provided Research Papers folder at C:\Users\oscar\OneDrive\Desktop\Projects\DBE\Research Papers. The source PDFs were read without modification.

## Provenance and method

This audit follows the [filename-only reconciliation](V9_12_LOCAL_CORPUS_RECONCILIATION.md) at commit 0f2920790059b2eedcd9466f99ae690dab978be0. Its [action queue](data/v9_local_paper_intake/2026-12-06/action-queues.csv) has SHA-256 8f238142c45e6685c141463362870661d22e1da3394a5c667b8d1ccbf81c3511. That queue was produced before the PDF bytes were available.

For each local PDF, the audit read the full file, recorded its byte length and SHA-256, and checked its first five bytes for the PDF signature. It joined results to the saved queue by exact filename and compared byte lengths. The [manifest](data/v9_local_paper_intake/2026-12-06/pdf-sha256-manifest.csv) retains every filename; the [duplicate list](data/v9_local_paper_intake/2026-12-06/exact-duplicate-files.csv) retains both paths in each group.

The OneDrive files have Windows reparse-point attributes. The existing inventory script intentionally skips such entries, so this was a direct read of the explicitly supplied folder. The result is a point-in-time inventory, not an atomic snapshot. A later use of a PDF should check its hash against the manifest.

## Results

| Check | Observed |
| --- | ---: |
| PDF files read | 286 |
| Total bytes read | 926,209,283 |
| Exact filename matches to prior queue | 286 of 286 |
| Byte-length matches to prior queue | 286 of 286 |
| Files beginning with the PDF signature | 286 of 286 |
| Distinct SHA-256 byte streams | 281 |
| Exact duplicate groups | 5 pairs |

An independent manifest-to-queue check found zero filename, length, hash-format or signature-field mismatches. A separate SHA-256 recheck of PhysRevC.110.034614.pdf agreed with the manifest. The signature check does not establish that every page is readable or that a filename identifies the scholarly work.

## Duplicate and version handling

Three pairs with a numbered copy suffix are byte-identical: 2609.20537v1, s41560-026-02151-1, and s41598-026-79996-9_reference. Two further equal-size leads are also confirmed as byte-identical: the laser-assisted deuterium-tritium title file with PhysRevC.110.034614.pdf, and paper_028c9915903f5cb38abfae6cebb01a1b.pdf with s41586-024-07024-9.pdf. The duplicate list supplies both exact filenames and their common hashes.

The three local v1/v2 pairs 2609.20780, 2609.31541 and 2610.00845 have different hashes. The regular and reference files for s41586-023-06927-3 also differ. Keep these as separate artifacts pending content and role review. The six newer local v2 files in the [version queue](data/v9_local_paper_intake/2026-12-06/version-updates.csv) have hashes in the manifest; their scientific changes still require revision comparison.

Exact byte duplicates should count once when selecting source texts. All original file observations remain in the intake record. Neither deduplication nor a PDF signature changes the Observatory catalog, scientific confidence, evaluation split, or claim status.

## Next gate

Confirm titles, authors, complete identifiers and version lineage from the PDFs and primary records. Review the six newer revisions and a bounded selection of unmatched files. For each selected work, separate the paper's measured or proved result from any proposed DBE transfer and record assumptions, falsifiers and development exposure before binding claims.
