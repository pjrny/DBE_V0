# DBE-SHADOW-004 — Projected certification and lineage-complete reconstruction

Date: 2026-12-10 | Parent: DBE-SHADOW-003 | Shadow development only

## Result and decisions

A. Six finite portfolio cases matched independent high-level exhaustive optima and both native HiGHS enumeration variants. 10 distinct task selections versus 11 full optimal assignments: an extra route witness is not an extra task portfolio. Projected blocking used 22 calls vs 23 for full blocking; no runtime benefit established. Exact independent OPB parser checked 57,696 assignments across 18 exported files, matching the optimal projected sets and rejecting all strictly-better and post-blocking assignments. 30 invalid/stale receipts rejected. This is exhaustive finite checking, **not** VeriPB/CakePB proof logging. All relevant native proof executables absent. Exported opt, strictly_better, and exhausted OPB instances are inputs for a future native proof run; no proof logs generated. Hidden route identity may matter to a downstream consumer; in that case projection is not valid for that consumer. A development pilot initially had no actual multiplicity, corrected before final runs and accounted in CPU.

B. All 16 sequential updates matched full compiled-order and independent recursive recomputation of boolean values plus lineage. 1,222/5,394 node evaluations, not a matched-budget discovery yield metric. Truth-only cutoff left 386 stale node-update outputs across 7 updates. Four invalid graph revisions rejected. Full rebuild faster for all-source updates in recorded runs; don't make unconditional incremental speed claims. Graph diff, reindex and cache copying are included in incremental call; full baseline reuses compiled order on fixed topology. Both include output hash computation. Neither tests real DBE dependency semantics or durable receipt replay. Assumptions include explicit pure DAG, correct old snapshot and collision-resistant lineage hashes. A native incremental engine was not run.

C. Protected P005 lead: outer relaxations with scope-qualified constraints from renormalization-group work. If the projection of the true feasible set lies in the relaxed set, minimization over the latter is a lower bound under objective preservation. This suggests a cross-domain certified fidelity ladder, not a solution of the thermodynamic-limit Heisenberg problem. Proposed exact rational dual checker and target-specific mapping; no test or transfer asserted.

## Reproduce

Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0. Run from this directory:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python shadow004.py A A.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python shadow004.py A A.replay.json
python check_opb.py A.json opb_audit.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python shadow004.py B B.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python shadow004.py B B.replay.json
```

Semantic replay matched A and B after excluding timings and peak RSS. A total measured process CPU 1.816s including initial development runs and OPB audit; B 0.449s including earlier runs. Both below 60s. Source search/retrieval, authoring, human review, persistence overhead and end-to-end discovery yield not measured. A final export checker is independent in implementation, not author. All cases are development-exposed, not held out. No real DBE execution, formal proof-assistant verification, new claim binding or scientific promotion.

## Provenance

Archive pin 91d1a0f8af6ac3c758c050fbe443ac826657e135; PR #32 head 24b4ff20bda19360053bae9d22ca508d297c0f70. Both current PR heads unchanged, open drafts. Handoff comment verified present. CI not rerun. Original Trial 001 remains immutable; prior 002 and 003 archives verified against their manifests (4 and 6 artifacts). Two recorded prior completed daily runs; this is third local cycle, no seven-cycle review yet. Source coverage, query log, candidate contracts and hashes in manifest.json. Five selected external artifacts, including two reused with new purpose. Source bytes unavailable, no fabricated hashes. Corrected catalogue path after 404. No repository write or schedule change.

Proposed archive: docs/SDBES/research/trials/DBE-SHADOW-004/. Next: version-pinned actual native proof logging and full-versus-incremental comparison on real route-revision receipts.
