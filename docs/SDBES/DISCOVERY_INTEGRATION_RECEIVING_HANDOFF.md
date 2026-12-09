# Discovery receiving handoff — December 8, 2026

Development only. No merge, deployment, new scheduler, automatic assessment or claim promotion.

## Pinned base and overlap

The owner accepted the clarification at d276e1fb8f203de6654e09f7075d89fd35edfbc8. The maintainer's cumulative PR #36 explicitly publishes the supported stable descendant bc671606e0a17813ece994c2a8fc39f0c9ad1abd; this is the isolated branch's base, 27 commits ahead with zero divergence. The original PR #25, #26, #27 and final #34 pins are ancestors. No re-import of the open-problem trial, no changes to prior receipts. The stable framework CI passed; the separate unchanged legacy simulator diagnostic reported 9 failures, 156 passed and 40 subtests passed. This is not a claim of full legacy compatibility.

- V0 = upstream acquisition, V0.1 = central staging/admission. Existing V9.0–V9.2 implement these responsibilities; V1–V4 retain frozen scientific ownership. No new release numbers or evidence database.
- Existing V9.1 execution, V9.2 retention, V9.3 bottlenecks, V9.4 procedural learning, V9.5 experimental mathematics, V9.6 validation remain the owners. The stable Discovery Runs index already links ten investigations including Trial 001–003; retain their original inputs and negative results. Do not pool historical C/X labels across incompatible definitions or claim adaptive speedup.
- Preserve anomalies, alternative representations, counterexamples, regime-specific amplification/damping, pillar challenges and protected exploration as investigation purposes, not as scientific grades. The existing retention and assessment contracts are unchanged. Outgoing request linkage and explicit purpose/relationship extensions are later scoped work; no parallel request, candidate, admission or pillar schema is introduced by this slice.
- The stable Navigator already has Read and Discovery entry points; do not rebuild it here. The remaining shared live intake adapter is downstream of tested incoming staging.

## Catalog handoff verification (metadata, not recataloging)

The preserved reconciliation and verification receipts refer to the December 2 physics snapshot at 40b54df6b00febdcbb399b17d7564c15514cac11, catalog blob 1a514511d8b860c3d65b1fcbe1c327bf8d156b17, review blob 5bf90b009f0525bace587692fc64f6f30d572c31. 607 catalog records; 286 local inventory entries, 133 matched metadata rows covering 129 distinct catalog records, 97 of those with review cards. 127 unmatched rows, 18 DOI-suffix candidates, 3 partial identifier hints, 5 title-only candidates; 222 unknown versions, 6 local-newer. The subsequent foundation byte audit reports 286 verified PDFs and 281 unique byte streams, not 286 scientific admissions. Bibliography: 48 distinct matches, two unresolved out of 50; 15 development replay cases, nine method records, seven adverse controls, 32 locally verified primary artifacts. These are different populations and evidence scopes. The receiving run does not possess the owner-held PDF bytes or independently redo the paper review. Retain the unresolved queue; no inferred identities or scientific credit.

## Incoming updates — first implementation slice

Use one versioned envelope SDBES.ObservatoryIncoming.1 around the existing ObservatoryLocalStage.1 and ObservatoryDelta.1 receipts. The existing registered-source resolver checks official branch ancestry and exact Git blob bytes; the stage uses the same SQLite tables and replays the candidate delta from stored raw bytes. The outer receipt records the verified revision, artifact SHA-256, blob, coverage and previous pin; the inner staging binding label is deliberately unchanged. Catalog coverage is not completeness of science or upstream collection. A missing prior, bad blob or unsupported adapter raises before staging; cap failure preserves the prior staged inventory. Missing IDs are discrepancy signals, not deletion or refutation. Same work from different feeds remains separate observations, not independent evidence. No cursor acknowledgement or primary-artifact admission occurs.

Manual command (from this branch, local SQLite outside Git):
```sh
python -m sdbes.v9_incoming --db ../incoming.sqlite --source-id authentic-human --commit 10ceefa3aeffa0edde8d7e31f1472c13f360708c --previous-commit 10ceefa3aeffa0edde8d7e31f1472c13f360708c
python -m pytest -q tests/test_sdbes_v9_observatory.py tests/test_sdbes_v9_admission.py tests/test_sdbes_v9_polisim.py
```
The first command is a pinned real-source no-change replay recipe, not a claimed execution by this receiving run. The same source pin and catalog blob 420db30bc9f0efe611f1fdd0e3304d9cd02b822f were verified through repository metadata on December 8. The wrapper handles DBE Physics and Authentic Human. PoliSim continues to use its existing companion-aware manual reader; do not bypass quality gates. Left to Solve remains a staged lead, not a live source. Partial or unavailable snapshots do not advance cursors; the runner reports errors, not durable partial batches. Persist returned receipts alongside local run outputs if needed; the existing SQLite staging contract persists the raw bytes and inner receipt only. No production queue, generalized multi-format admission, request/response linkage, or continuous watcher is claimed. The weekly DBE Discovery Scan remains unchanged.

## Validation boundary

New fixture cases exercise pinned revision change, missing rows, same-pin replay, cross-feed identity candidates without admission, invalid prior/blob, unsupported source and cap exhaustion using the existing stage and restore path. Existing framework CI includes this test file. Live remote resolver replay and full affected framework validation must be confirmed on the new branch; prior stable CI cannot substitute. Independent source and scientific review, broader exploration acceptance cases, held-out benchmarks, actual costs, legacy simulator failures and final publication remain separate gates.
