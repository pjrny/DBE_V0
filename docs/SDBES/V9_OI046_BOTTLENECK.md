# OI-046 · What does a platform match establish?

**December 7 follow-up.** G4-E-QEC 1.0 passed the predeclared blinded development pilot. The live-rule proposal is in [physics PR #33](https://github.com/pjrny/DBE_V0/pull/33). The upstream issue awaits the owner's prospective adoption decision. [Locked reviews, source checks and limits](V9_G4_PILOT.md)

## First run on the historical cards

**Decision.** Keep OI-046 open for a versioned rubric clarification. The audit found two comparable surface-code simulation studies whose cards applied different tests to G4. Both cards retained HOLD and the existing C4 confidence grade. The finding concerns consistency of the gate and the routing that depends on it. It supplies no measurement of hardware performance.

The run began after foundation commit `88693b9f8710dec10dd12bca7755d840637581e9` passed all three framework jobs and the Navigator job. The register and review inventory came from the independent physics branch at `d012c0b6af180e72d7691c80250bd7070203d52d`. The case, Shutty and Garner were already known to the reviewers. This is a development investigation. [Foundation checks](https://github.com/pjrny/DBE_V0/actions/runs/47917242209) · [Issue register](https://github.com/pjrny/DBE_V0/blob/d012c0b6af180e72d7691c80250bd7070203d52d/research/OPEN_ISSUES.md)

## Matched test

The decision under review was whether a paper satisfied the platform criterion of the E-QEC claim. We checked two explanations for the reported conflict. The written rule might have changed, or the cards might have used different meanings for platform match. We compared studies with the same claimed code family, evidence type and simulation tool, then read the dated cards and primary methods.

| Card | Shared setting and distinct endpoint | Recorded outcome |
| --- | --- | --- |
| October 7 · Koul | Stim simulation of rotated surface-code circuits, with XZZX as a comparator. The paper estimates decoder thresholds under correlated noise. | G4 failed. The review required a hardware measurement to satisfy the platform test. HOLD at C4. [Dated review](https://github.com/pjrny/DBE_V0/blob/3d4fcbc833e52d6d88edf9ce4370ebb9b9aaaa16/research/reviews/2026-10-07/2610.06059.md) · [Primary methods](https://arxiv.org/html/2610.06059v1) |
| October 20 · de la Fuente and colleagues | Stim simulation of rotated surface-code circuits. The paper studies decoder failure on fault sets and recovery of distance scaling under a revised weighting rule. | G4 passed because the modeled surface-code decoder matched the platform. The review recognized that the simulation supplied no new hardware bound. HOLD at C4. [Dated review](https://github.com/pjrny/DBE_V0/blob/5c5c5673579eebde90aef0ca50084dac1f6b63f9/research/reviews/2026-10-20/2610.26785.md) · [Primary methods](https://arxiv.org/html/2610.26785v1) |

The two review commits resolve to the same Git blobs for the full observatory prompt (`226375bdc29fa23856dc38714f84b2fca90c5f1d`) and claims registry (`625ecdc139a2fe5902a0f555b2a076cd835a4808`). The studies have different noise models, decoders and endpoints. The numerical results therefore cannot serve as a replication. The written rationale for one G4 decision tests device evidence, while the other tests code-family relevance. Applying either interpretation consistently in this pair gives two matches to the modeled family and zero new device measurements. [Contemporaneous G4 rule](https://github.com/pjrny/DBE_V0/blob/3d4fcbc833e52d6d88edf9ce4370ebb9b9aaaa16/research/OBSERVATORY_PROMPT.md#L121-L125)

## Checks on alternative explanations

- **September compared with November.** Shutty studied layout and circuit-level costs. The September card passed G4 and identified its hardware limit. Its September 22 repeat is an alias of the same paper. Garner’s November experiment used superconducting hardware and measured post-selected logical-state quantities. Its card failed G4 on the project’s interpretation of color-code membership. Their endpoints differ, and the November prompt was added to the repository in October. This pair motivated the investigation. [September review](https://github.com/pjrny/DBE_V0/blob/b9e3ca051fd873ce09fb21a8c3a6a5eb38197f2a/research/reviews/2026-09-21/shutty-2026.md) · [November review](https://github.com/pjrny/DBE_V0/blob/fa4814f5aa8fc5fa3552221ad1b7d6a1d6d25050/research/reviews/2026-11-11/2611.00404.md)
- **Color-code membership under the same rule.** On November 4, the review of triangular color-code schedules explicitly treated the code family as a match. On November 11, the Garner review explicitly used color-code membership to fail G4. The same prompt and claims blobs governed both. This supports clarifying which code families, operations and hardware implementations the project accepts. [November 4 rationale](https://github.com/pjrny/DBE_V0/blob/fa4814f5aa8fc5fa3552221ad1b7d6a1d6d25050/research/reviews.json#L876) · [November 11 rationale](https://github.com/pjrny/DBE_V0/blob/fa4814f5aa8fc5fa3552221ad1b7d6a1d6d25050/research/reviews.json#L170)
- **Hardware with a different measured quantity.** The October 7 timed-circuit benchmark ran on actual processors and passed G4. Its measured approximation ratio answers a different question from logical-memory lifetime. A device run alone therefore cannot settle eligibility for a particular empirical grade. [Dated review](https://github.com/pjrny/DBE_V0/blob/3d4fcbc833e52d6d88edf9ce4370ebb9b9aaaa16/research/reviews/2026-10-07/2610.05928.md) · [Primary benchmark](https://arxiv.org/abs/2610.05928v1)

## Routing results

The routing comparison allowed each policy four distinct papers. Chronological selection returned one paper with a color-code term. Directed selection used the known term and recorded G4 outcomes and returned four such papers. The policies shared one paper. The October surface-code pair came from a separate investigation outside both selections. This run measures retrieval on the exposed catalog and leaves discovery efficiency untested. [Screen and historical comparison](data/V9_OI046_SCREEN.json)

## Action and reopening condition

Record **code family and operation**, **evidence type** (design, simulation, processor measurement), and **measured quantity versus the target claim** separately. State explicitly which combination satisfies G4 and which combination could change the confidence grade. The recommended interpretation is that G4 records applicability to the named platform and operation. Eligibility to increase a hardware grade additionally requires a relevant measurement and the existing evidence criteria.

The run stops at a documented counterexample. Resume when there is a versioned rule with examples for simulation-only studies, physical studies with a different endpoint, and mixed-code experiments. Have two reviewers apply it independently to a blinded sample before proposing changes to old cards. The full population contains 162 cards bound only to E-QEC, including 84 passes and 78 failures at G4. Those totals are a sampling frame. They do not estimate the number of wrong decisions. The upstream grades, historical cards and claim register retain their recorded values.

## Reproduce the screen

Run these commands in a checkout of this branch. The first command retrieves the frozen index and both dated reviews. The verifier compares the inputs, selected works, rule files and recorded decisions with the saved result. Elapsed time can vary.

```sh
git fetch --no-tags --depth=1 origin d012c0b6af180e72d7691c80250bd7070203d52d 3d4fcbc833e52d6d88edf9ce4370ebb9b9aaaa16 5c5c5673579eebde90aef0ca50084dac1f6b63f9
python scripts/run_oi046.py --verify docs/SDBES/data/V9_OI046_SCREEN.json
```
