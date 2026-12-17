# DBE-SHADOW-008 — Certified model-revision reuse and first seven-cycle review

Date: 2026-12-14. Parent: DBE-SHADOW-007. Baseline: DBE-SHADOW-001. Shadow development only; no claim bindings, scientific promotions, repository changes or scheduling changes.

## Decision and result

One priority investigation was selected (rather than two) to close the previous low-rank revision lead and leave resources for the seven-cycle review. The second slot was not used; native VeriPB/CakePB/RoundingSat remain unavailable. The protected new lead is spectral sparsification. All ten internal families and five physics probes were checked against the pinned catalogue for selection; unchanged external problem statements and the Left to Solve index were not re-read. No external problem solution is claimed.

A: For B=A+UV^T, reuse a sparse LU of A and solve W=A^{-1}U, Y=A^{-1}b, x=Y-W(I+V^TW)^{-1}V^TY. This is exact algebra for nonsingular A and correction matrix. Numerical accuracy is not implied by the identity. For a real matrix B with positive strict row diagonal dominance margin m, |B e|_infinity >= m |e|_infinity (choose a maximum-magnitude coordinate and use the triangle inequality). Thus a dyadic candidate q/S has a sound residual bound ||x-q/S||_infinity <= ||b-Bq/S||_infinity/m. The integer fixture b is stored as numerator divided by 7. The checker bounds intermediate int64 arithmetic before computing the exact residual; out-of-scope or non-finite candidates fail closed. This is an informal derivation, not a proof-assistant certificate.

Twelve workloads, 60 independent revisions of a fixed base (not cumulative), sizes 48/192/384, ranks 1/8, RHS counts 1/16. Synthetic grounded weighted graph matrices, fixed seed formula in source. Manufactured exact rational solution x=t/7 gives an oracle independent of solver algorithms, with thresholds at and around its coordinates. This choice intentionally produces 1/3 exact ties; it is not representative of real decision distributions. All methods certify 8,160 of 12,240 queries and leave 4,080 strict ties unresolved; zero wrong certified decisions. All state intervals enclose exact rational solutions; all decisions match across methods and both runs. The methods share the same certificate and exact oracle. No raw interval vectors are persisted; regenerate them with the script. Results include decision digests, counts, maximum residual numerators and timings. No independent reviewer, no held-out test, no DBE integration.

| Method | Factors | Base/full solved vectors | Small systems | Mean setup+solve+certificate CPU ms | Mean total including oracle CPU ms |
|---|---:|---:|---:|---:|---:|
| Woodbury reuse | 12 | 780 | 60 | 59.69 | 109.61 |
| Sparse SuperLU refactor | 60 | 510 | 0 | 80.81 | 131.20 |
| Dense Cholesky refactor | 60 | 510 | 0 | 88.14 | 158.62 |

At n=48, dense Cholesky was faster than reuse (5.43 vs 8.23 ms aggregate); at n=384 reuse was faster than both tested refactors (35.83 vs 53.45 and 67.55 ms). These are means of two fixed-order, local synthetic runs, not a stable crossover estimate or end-to-end discovery gain. Native sparse Cholesky rank-update and symbolic factorization reuse were not executed. Compare them before adopting the method. The current producer and certificate timing excludes independently executed classification/oracle checks; the total includes them. Both methods' inputs are generated once per workload, with generation time recorded separately. Full process CPU (GNU time, including imports and output) was 1.74 + 1.91 = 3.65 s; local body timers and component timers are separate, not additive to those totals. Human review, source retrieval, authoring, durable storage and token cost unmeasured.

Adverse stress case: A=diag(1,2^54), u=(2^54,0), v=(1,0), b=(2^54,2^54). True first component 2^54/(2^54+1). Naive floating update returned 0 due to cancellation, whereas direct solve returned 1 with exact rational certificate radius 1/2^54. The update is not certified above 1/2; direct is. Singular and positive-definite but non-DD examples correctly refused the DD certificate. This is not a fault in DBE's live checker. Decision: require new-model residual revalidation, a guarded native fallback, and explicit invalidation on revisions. Falsifier: a wrong certified decision, a failed scope check, or no benefit under equal coverage and all costs. Reopen for frozen larger varied/singular/ill-conditioned workloads, native sparse factor updates, improved stability methods, and real route receipts; do not infer that physical models are DD.

A maps DBE-M003/M004/M008/M010; GATES, AIRBD, REUSE, BENCHMARK; V3, V4 R2, V9.1, V9.2, V9.4, V9.6. Target: repeated model revision in discovery, e.g. grounded linear electrical networks or steady-state heat diffusion; same SPD/DD class here, not two validated domains. F informal exact derivation; E synthetic test; A none. Clarity high, confidence high within checked arithmetic scope, creativity moderate. This is an extension of 007's protected low-rank lead, not a new independent discovery of reuse.

## Protected lead: spectral sparsification

Spielman and Srivastava, Graph Sparsification by Effective Resistances (arXiv:0803.0929; published DOI 10.1137/080734029), establish quadratic-form approximation by reweighted subgraphs of weighted undirected graphs. Potential DBE transfer: certified coarse model of linear graph Laplacian energy, then recheck consumers on the full model, rather than treating graph connectivity or importance as scientific evidence. Proposed test: sample a connected weighted graph, compare with full sparse solver and naive edge sampling; independently check generalized eigenvalue bounds on the non-null subspace and decision intervals. Falsifier: spectral contract violation, loss of consumer semantics or overhead exceeding benefit. Stop at proposed lead; reopen when a target quadratic-form consumer is specified. No transfer to AND/OR gates, hypergraphs, quantum Hamiltonians or thermal models established. M004/M006/M009, AIRBD/TRANSFER/SUBSTRATE, V4 R2/V9.3/V9.5/V9.6. F source-reported; E/A none; clarity moderate, confidence low for DBE transfer, creativity moderate-high.

## Seven-cycle review (Dec 8–14)

Six previous daily runs are recorded completed. The seventh local package is delivered here; current run was still in progress at history read. Trial 001 is not counted as a daily cycle. All 83 prior manifest-listed artifact hashes verified against the six ZIPs; loose copies where available matched. This does not authenticate prior authorship or independently rerun prior science. 21 declared primary selection events across the seven cycles; at least two deliberate re-reads (CP2025 and CP2026 proof-logging papers) plus two library index revisits excluded from primary counts. No reliable complete unique-mechanism denominator; 12 executed priority investigations, one deferred and one unused slot out of 14, seven protected leads, no independent human reviews or held-out/integrated campaigns evidenced. Do not count candidate slots as novel discoveries.

| Trial | Decision retained | Limitation / negative result |
|---|---|---|
| 002 | Reversible scoped pruning, phase-aware equivalence | Native DP wins small cases; reconstruction consumes benefit |
| 003 | Joint prerequisites, certificate coverage and ties | Bundle greedy misses optimum; formal native checker not run |
| 004 | Project alternatives, preserve lineage in incremental rebuild | Projection slower on fixtures; full rebuild wins broad changes |
| 005 | Certify decision rather than maximum fidelity | Frequent verification increases operations; proof tools deferred |
| 006 | Fuse residual computation, goal-directed bounds | More adjoint work for limited coverage; direct solver stronger |
| 007 | Reusable witness separate from current certificate and authorization | Adjoint coverage inferior at tested precision |
| 008 | Guard low-rank updates with exact residual and native fallback | Cancellation failure; small native solve wins; no robust crossover |

Propose for review, not implement: consolidate into existing method owners, freeze held-out benchmark families and coverage targets, compare guarded fallback and native solver/ablation with matched total resource vectors, separate reviewer time and persistence/recovery from local CPU, and do not repeat toolchain availability or source scans until relevant changes. Protect exploratory slot. No overall efficiency gain, unique verified discovery rate, or reviewer workload reduction measurable yet. Historical costs differ in timer scope and cannot support a trend; review.json preserves each recorded resource vector, source log and continuity hashes. Prior results are not pooled as independent verification.

## Reproduction

From this folder: `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python shadow008.py A.new.json`. Requires Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0 (actual environment); seed formula `880000+n*100+rank*10+nrhs`. Compare semantic fields ignoring timing and RSS. `python review.py` requires prior six ZIPs and manifest copies in sibling folders, and validates current archived replay and prior artifact hashes. It writes review.json (use a copy to preserve original archive). Actual commands and full resource vectors in manifest. No repository upload: proposed path `docs/SDBES/research/trials/DBE-SHADOW-008/`.
