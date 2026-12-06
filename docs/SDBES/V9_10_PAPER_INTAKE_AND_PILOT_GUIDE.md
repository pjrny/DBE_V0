# SDBES V9 — Paper intake and workbench guide

## Open the workbench

From a checkout of `sdbes/v9-discovery-workbench`:

```bash
cd navigator
npm ci
npm run dev
```

Open the URL printed by Vite, then select **Discovery workbench**, or append `?surface=discovery`. The original Knowledge Universe and Evidence Record Table remain available. The new surface is a **planning preview**. Its research sources are real; costs, waiting ages and audit-family counts are labeled illustrative inputs. It does not execute investigations or change scientific evidence.

Choose an objective, budget, exploration reserve, audit requirement and recovery setting. Inspect the proposed action for each route and its next test. Explore the separate derivation sandbox and formula lab. Export the plan as JSON to retain the inputs and decisions; no upload or remote persistence occurs. URL parameters preserve the main policy and selected route for refresh or sharing.

## When the paper ZIP is too large

A complete archive is not required to begin organizing the corpus. A small filename index is enough to select relevant batches and identify likely versions; it is not enough to verify paper contents or exact duplicates.

Run the following in Windows PowerShell, changing the input directory if needed:

```powershell
$researchFolder = 'C:\Users\oscar\OneDrive\Desktop\Projects\DBE\Research Papers'
Get-ChildItem -LiteralPath $researchFolder -Recurse -File -Filter '*.pdf' |
  Select-Object Name, Length, @{Name='RelativePath'; Expression={$_.FullName.Substring($researchFolder.Length).TrimStart('\')}} |
  Export-Csv "$env:USERPROFILE\Downloads\DBE-paper-index.csv" -NoTypeInformation -Encoding UTF8
```

Share that CSV first, then upload selected PDFs in manageable batches. A OneDrive sharing link with suitable access is another possible route. A local `C:\...` path is not access to the computer from a remote workspace. Do not report a folder as read until its bytes or inventory have actually been received.

The CSV contains filenames, relative paths and file sizes only. Name matches are tentative identities. The next step checks the primary paper and version; hashing actual bytes is needed for exact-content duplicate groups.

## Compare the index with an existing Observatory catalog

The [December 6 reconciliation](V9_12_LOCAL_CORPUS_RECONCILIATION.md) records the first 286-file comparison. The reusable command reads only the index and a supplied catalog JSON; it does not read the PDF paths listed in the CSV. Preserve the catalog commit and input hashes when comparing another batch.

```bash
python scripts/reconcile_paper_index.py paper-index.csv observatory-catalog.json --output new-reconciliation.json --csv-output new-reconciliation.csv --catalog-repository pjrny/DBE_V0 --catalog-commit 40b54df6b00febdcbb399b17d7564c15514cac11 --catalog-path research/catalog.json --catalog-blob 1a514511d8b860c3d65b1fcbe1c327bf8d156b17
```

Use a newly named output file. The example pins identify the catalog used for the December 6 comparison; the offline command records supplied pins but does not independently resolve Git references. Complete identifiers, publisher suffixes, incomplete legacy identifiers and title-only candidates have separate statuses. Missing version information stays unknown. A match reuses a canonical record; it neither authenticates local PDF bytes nor establishes scientific acceptance.

## Read-only directory or ZIP inventory

The Python command uses only the standard library and reads PDF bytes to compute SHA-256 hashes. It works with a locally accessible ordinary directory or a ZIP without extracting it. It creates a new JSON manifest, preserving original paths relative to the input root and all duplicate copies. It does not move, delete, modify or upload the source files.

```powershell
python scripts/inventory_research_papers.py `
  'C:\Users\oscar\Downloads\Research Papers' `
  --output 'C:\Users\oscar\Downloads\DBE-paper-inventory.json'
```

For an archive, pass its actual `.zip` path instead. The output directory must exist and the output file must be new. The command refuses to overwrite an existing manifest. A partial result has an explicit status and reasons, and returns exit code 1. Invalid input or output returns exit code 2.

Limits cover inspected entries, attempted PDFs, per-file payload bytes, total PDF payload bytes and a cooperative time deadline. ZIP container size is separately capped by the total-byte setting, and central-directory parsing has a 16 MiB preflight metadata cap. These are admitted-content limits, not a strict bound on every physical filesystem read. ZIP64 directories, multipart ZIPs and unsupported directory layouts are explicitly rejected; inventory the ordinary source folder when a large archive uses those formats. Inspect `--help` for defaults and options. A partial inventory is an operational limit, not a representative sample or a scientific conclusion. A blocked filesystem read requires external cancellation; this command is not a process-isolation service.

Links and Windows reparse points are skipped rather than followed. OneDrive may retain reparse attributes even after a file is hydrated; if that happens, use a ZIP or copy the relevant PDFs into an ordinary local folder and inventory that copy. Use a trusted, stable folder: the inventory is not an atomic filesystem snapshot and does not defend against hostile concurrent replacement of ancestor directories. ZIP members are streamed without extraction and unsafe names are reported.

## What the manifest establishes

| Field | Meaning |
| --- | --- |
| SHA-256 and byte count | Identity of the bytes successfully read |
| Exact duplicate group | Files with identical bytes; every path is retained |
| PDF header detected | A basic file-signature check; no assurance of valid or complete full text |
| arXiv candidate from filename | Unverified identity hint; never silently promoted |
| Full-text status | Not parsed by this inventory step |
| Scientific status | Not assessed |
| Evaluation split | Unassigned |

A revised preprint, published version, duplicate export and same-family follow-up require different handling. Exact byte identity alone does not solve paper-family clustering, scientific equivalence or leakage. DOI and base arXiv crosswalks, title/authors, version lineage and content review remain later gates.

## Small-corpus operating order

1. Inventory the received files and report failures explicitly.
2. Confirm paper identities against primary records and preserve version links.
3. Keep development papers separate from evaluator-held tasks.
4. Extract a small set of scoped claims, mechanisms, assumptions and candidate capability bridges.
5. Use the workbench to review the proposed tests and missing gates.
6. Compare a simple policy with candidate improvements on a bounded pilot.
7. Freeze task families, metrics and budgets before any comparative evaluation.

The 150-paper target is a corpus organization target, not a sample-size justification. Do not fill reserved user slots from public sources without an explicit recorded allocation decision. See [small-data policy](V9_09_DISCOVERY_METHODS_AND_SMALL_DATA.md) for the difference between an exact witness and empirical evidence used to defer a route.
