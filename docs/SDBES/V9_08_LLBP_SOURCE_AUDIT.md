# SDBES V9 — 08 LLBP source audit and transfer decisions

**Audit date:** December 5, 2026, America/Chicago. **Status:** primary-text review; independent reproduction has not been performed.

The five newly supplied papers are recorded in the [structured source audit](data/V9_LLBP_SOURCE_AUDIT.json), with exact versions, primary URLs, section locators, evidence types, corrected claims, and proposed failure tests. They are **development-only intake** because they are informing this design. They do not automatically fill the 150-paper quota or qualify as an independent evaluation holdout. Preserve the existing candidate manifest until the corpus reconciliation process explicitly assigns, deduplicates, and records any change.

## Research finding

The notebook's combined narrative is useful as a design hypothesis, but it joins distinct evidence types. Local algebra, a scoped theorem, a finite execution cap, simulation accuracy, and a hardware latency estimate establish different things. Their combination does not itself prove an entire discovery system correct or efficient. The new audit must remain separate from a verifier receipt or a reproduction result.

| Primary source | Design lead | Implementation decision |
|---|---|---|
| [TEMPO-BP, v1](https://arxiv.org/html/2611.21086v1) | Local feedback with explicit assumptions | Explore a formula inspector and bounded allocation experiment; require domain-specific response models. |
| [Pathfinder-BP, v1](https://arxiv.org/abs/2610.16375v1) | Capped exploration width and depth | Budget elapsed time, parallel resources, and total work separately. |
| [DAWG, v1](https://arxiv.org/html/2610.35735v1) | Transfer between working representations | Preserve source graphs and check invariants and information losses before reuse. |
| [Windowed/streaming BP-SF, v1](https://arxiv.org/html/2610.13879v1) | Bounded active windows | Keep a dependency index and resumable state outside the active window. |
| [Bucket RL-S, v1](https://arxiv.org/abs/2610.15857v1) | Coarse, inexpensive scheduling | Test simple FIFO priority buckets before adopting learned orchestration. |

These SDBES transfers are hypotheses. None transfers a decoder theorem to research prioritization merely because both systems use graphs.

## Recorded numerical discrepancy

The DAWG audit retains the original Table 5 input values and the explicit division used to compare complete decoders. The resulting range is approximately 3.76–15.02, while the adjacent prose gives 7–40. Keep this discrepancy open until its intended denominator or a source correction is established. Do not rewrite the paper's values or silently substitute its headline for a measured result. The structured audit labels the ratios as arithmetic on reported estimates, not an experiment. See [DAWG Section IV-C, Table 5](https://arxiv.org/html/2610.35735v1).

## Small-corpus operating policy

The present dataset does not justify learning a confident universal elimination rule. Use the following separation:

1. **Checked contradiction or bound:** a certificate can justify a disposition only for the stated context, objective, and descendant coverage.
2. **Identity or representation sharing:** reduce repeated work while preserving every source and distinct interpretation needed downstream.
3. **Heuristic low priority:** delay or suspend with a reason, a checkpoint, and a reopen condition. Preserve rare routes and low-priority candidates.
4. **Budget limit:** report incomplete work, preserve obligations, and show the resources that constrained the run.

Evaluate a policy using task families and externally checked outcomes. Repeated runs of one paper are not independent scientific evidence. Reserve exploration, inspect suspended routes, and compare recovery quality against a bounded full-retention reference. Any empirical threshold remains a pilot choice until calibrated and frozen for evaluation.

## Human explanation requirements

Every proposed transition—expand, simplify, suspend, or recover—should expose its inputs, affected dependencies, evidence class, resource cost, uncertainty, and reversal conditions. Sliders change an explicit policy or scenario; they do not change the truth status of a claim. Show the current formula, substituted values, resulting decision, and the reason an alternative decision was not selected.

A mathematical demonstration must state its domain. A local optimum does not imply a global optimum, and a bounded run can terminate unsuccessfully. Keep a visible distinction between a demonstration, an observed result, a source-reported theorem, and an independently checked artifact.

## Required next tests

Before scientific promotion or comparative performance claims, reproduce eligible source artifacts, freeze evaluation families, and run the specific falsification tests in the structured audit. Check total retrieval, indexing, scheduling, verification, compression, and restore costs. A mechanism that adds complexity without an end-to-end benefit should be simplified or retired; its adverse result remains recorded.
