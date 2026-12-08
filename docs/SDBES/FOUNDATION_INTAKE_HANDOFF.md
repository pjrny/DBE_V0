# Foundation intake and checked-decision handoff

This manual development run starts at PR #31, commit `7034fbf5bd04da2453a79f9d24fb74e9006b2f04`. Its acceptance case is Authentic Human W23 and the second arXiv revision of Lahiri and Marquardt. Use a local SQLite path outside Git. The upstream links to the unversioned paper and lists it as pending review. The central reviewer selected v2. [Upstream snapshot](https://github.com/pjrny/authentichuman/blob/10ceefa3aeffa0edde8d7e31f1472c13f360708c/data/observatory.tsv) · [Primary paper](https://arxiv.org/html/2611.18504v2)

## Repeat the decision

Run from the repository root with Git and Python 3.10 or newer. Use the same database for the three commands. The first command resolves the registered feed over HTTPS and verifies the catalog blob against the Git tree. The next two can run offline.

```sh
python -m sdbes.v9_admission --db ../w23.sqlite admit --source authentic-human --commit 10ceefa3aeffa0edde8d7e31f1472c13f360708c --record W23 --version 2
python -m sdbes.v9_admission --db ../w23.sqlite restore eadb1f789b3af23390aebfd9e71201dd2ff0a50211a08a3b4c798157d7a5b2b8
python -m sdbes.v9_w23 --db ../w23.sqlite eadb1f789b3af23390aebfd9e71201dd2ff0a50211a08a3b4c798157d7a5b2b8
```

The saved [decision and provenance](data/V9_W23_CHECKED_DECISION.json) identify the feed row, snapshot, paper version, primary bytes, appendix listing and checker. The source contains 61 observations. One paper version received detailed admission. The source cursor records the durably staged inventory. Run the last command twice to verify the stored assessment against a fresh computation. Both the evidence-record and discovery views in the Navigator expose the resulting decision and source link.

**Result.** Retain W23 for method development. The ideal native distance-3 branch prepares logical zero with 27 CNOTs. Four initial Hadamards create 16 equal positive basis terms. All eight ancillas finish at zero. Independent enumeration of the nine-bit data register selects the same 16 terms under the four Z checks and logical Z. The terminal four Z-basis measurements therefore have deterministic zero outcomes under the stated all-zero, noiseless initialization. Hardware efficacy, fault enumeration, larger distances and search efficiency require their own checks.

**Circuit provenance.** We compared the locally recorded trace with the authors’ exact D.4.1 listing using the declared native square-lattice layout. With row-major data indices 0–8, the X-check supports were (0,1,3,4), (4,5,7,8), (1,2) and (6,7). The Z-check supports were (1,2,4,5), (3,4,6,7), (0,3) and (5,8). Four Hadamards, all five CNOT layers and four final measurements matched, for 35 operations. A second reviewer reconstructed the schedule and propagated the four generators independently. A same-length circuit with one reversed CNOT fails the state check. The normal checker verifies the exact listing digest and executes the locally reviewed trace.

**Recovery.** In a fresh store the real process was terminated after the complete catalog had been staged and before the admission transaction. It left one staged batch, zero acknowledged cursors and zero admitted papers. Restart produced one batch, one cursor, one paper version, one observation and one checked decision identical to the uninterrupted run. Separate regression cases exercise cancellation during the cursor transaction, delayed admission from historical snapshots, cross-feed identity reuse and corrupted inputs.

## Foundation verification

- **R1.** The PR #25 and #26 commits are ancestors of the starting tree. The archived polynomial fixture again gave two verified targets to every policy. Fixed, adaptive and exhaustive used 6, 9 and 15 work units respectively. Their runtime checker counts were 5, 6 and 7. Preserve the finite-route and general benchmark outcome definitions when comparing runs.
- **R2.** The registry supports manual DBE physics and Authentic Human snapshots. Work identity, source observation and checked decision have distinct keys. The nine reviewed method records carry assumptions and a scoped test for any proposed DBE transfer. Each use of source-reported evidence retains its limits. [Registry](data/OBSERVATORY_SOURCES.json) · [Method records](data/V9_FOUNDATION_LEADS.json)
- **R3.** The fresh source review covered 15 cases, nine methods and seven adverse controls, with a separate review of all cases and methods. The primary-source cache can be supplied to the verifier. The owner-held manuscript stays in the owner's custody. Verify it by passing its path via `--owner-pdf`. The two reviews and original regression fixtures remain separately inspectable. [Replay](data/V9_FOUNDATION_REPLAY_2026-12-07.json) · [Second review](data/V9_REPLAY_SECOND_REVIEW.json)
- **R4.** An exact rational projection and a finite subset search used eight routes over five input revisions. Full and incremental evaluation agreed on all 40 route–revision results. The incremental pass used 19 fresh checks and reused 21. The runner records budgets, interruptions, storage, restoration and measured resource use. The results apply to these development families. [Executed benchmark](data/v9_operational_demo/reconstruction_receipt.json)

The foundation work uses manual intake. DBE Physics, Authentic Human and the PoliSim Evidence Observatory are registered. PoliSim's [first manual read and rerun instructions](V9_POLISIM_FIRST_READ.md) cover its published paper feed, dataset listings and quality gates. Daily operation, publication to the stable Navigator, and changes to physics claim grades each require their own release decision.

The local R1 replay also re-read the 286 PDFs named in the pinned manifest. All sizes and SHA-256 values matched, with 281 unique byte sequences. R2 reconciled 50 bibliographic candidates to 48 distinct works and two unresolved references. The underspecified Hoerl–Kennard reference and the Jolliffe attribution have explicit holds. They contribute zero scientific admissions. R3 verified exact bytes and lengths for all 32 pinned artifacts in local custody. [Bibliographic decisions](data/V9_FOUNDATION_BIBLIOGRAPHY.json)

## Intake-layer boundary and integration pin

The [canonical roadmap's intake definitions and integration baseline](ROADMAP.md#intake-layer-definitions-and-integration-baseline) map V0/V0.1 to the existing upstream acquisition and central staging/admission contracts, separate from V1–V4 scientific assessment. The owner has authorized proceeding from the CI-passing clarification at d276e1fb8f203de6654e09f7075d89fd35edfbc8 as the isolated development pin. Original receipts retain their earlier pins; stable-release acceptance remains separate. No new scientific ledger or release numbering is introduced. This clarification leaves the open-problem pilot outside the foundation handoff.

## Public build and release status

The December 7 preflight checked the live Navigator HTML and both referenced JavaScript and CSS files against the exact bytes at physics commit `d012c0b6af180e72d7691c80250bd7070203d52d`. All three matched. The known-good Navigator subtree is `99f4b322312238ae3982156f0bd3aa3fec0f8a2d`. The stable SDBES source is `6f721bdef3cd2e24d9db4c2049352ed62c98282d`. The foundation branch still requires a human release review. At release, verify the published candidate and rehearse restoration of the scoped Navigator subtree. The live comparison here verifies the existing rollback target. [Current deployment](https://github.com/pjrny/DBE_V0/actions/runs/47851946535) · [Known-good files](https://github.com/pjrny/DBE_V0/tree/d012c0b6af180e72d7691c80250bd7070203d52d/navigator)
