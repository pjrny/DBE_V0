# OI-046 · Blinded review of G4-E-QEC 1.0

**Decision.** The proposed rule passed the development pilot. Submit it for prospective human review. The existing Observatory prompt runs from a separate physics branch. Its [two-file draft PR](https://github.com/pjrny/DBE_V0/pull/33) wires the same rule into new E-QEC cards. Adoption and any case-specific historical correction are separate decisions.

The [versioned rule](../../research/rules/G4-E-QEC-1.0.md) asks two different questions. First, does the studied operation actually use a surface-code or qLDPC error layer? A simulator or a decoder design can answer that. Second, did a quantum device measure comparable logical-memory error or lifetime at two or more stated code distances? Either a positive or an adverse physical comparison can qualify. A matching platform alone supplies no distance-scaling measurement.

## Frozen pilot

The [rule and protocol](V9_G4_BLIND_PROTOCOL.md) were committed at `76259a6`. A curator then froze ten [masked cases](data/V9_G4_BLIND_PACKET.json) and a separate [key](data/V9_G4_SAMPLE_KEY.json) at `bb3eda0`. Nine works came from the 162 E-QEC-only reviews and one external work provided a second positive hardware control. The sample excluded the motivating papers and all seven works selected by the prior routing policies. The two agent reviewers had separate fresh sessions and received only the rule and masked summaries. Both [reader A](data/V9_G4_READER_A.json) and [reader B](data/V9_G4_READER_B.json) were locked at `56e5b6f` before the coordinator opened the key.

| Decision | Exact agreement | Frozen requirement |
| --- | ---: | ---: |
| Platform match | 10/10 | 10/10 |
| Eligible hardware distance comparison | 10/10 | 10/10 |
| Evidence origin | 9/10 | At least 8/10 |
| Reported quantity | 9/10 | At least 8/10 |
| Predeclared hardware controls | 5/5 correct for each reader | All correct |

Both readers found six platform matches, two mismatches and two cases with insufficient evidence of code-family membership. Two cases qualified for a hardware comparison. Eight cases agreed on every field. The two hardware positives showed improvement and the sample did not exercise an unresolved, null or adverse hardware comparison. Shared model lineage and purposive selection limit generalization. Historical disagreement prevalence and human reviewer performance remain unknown. [Machine-readable result](data/V9_G4_PILOT_RESULT.json)

## Source completeness and disagreements

- **FPGA timing, C01.** One reader interpreted the routed implementation as a physical timing result. The other marked the origin unspecified. The primary methods derive throughput from a placed-and-routed design. A physical board timing trace would support a different classification. [Implementation methods](https://arxiv.org/html/2611.26447v1#Sx5)
- **Simulated decoder failures, C03.** The frozen packet omitted the paper's memory-Z task and number of rounds. One reader marked the endpoint unspecified and one selected other. The paper compares logical failures per shot, with each shot lasting as many rounds as the code distance. Converting that to a per-cycle rate requires an additional assumption. [Methods and Figure 1](https://arxiv.org/html/2610.01683v1#S2.SS1)
- **Positive controls.** The rectangular-patch experiment reports statistical uncertainty conditional on the chosen qubit placements, and its advantage weakened on long runs. The distance-five versus distance-three experiment compares average failure rates over the same 25 cycles. Both observations qualify in their respective device regimes. [Rectangular patches](https://arxiv.org/html/2610.23840v1#Sx2.SS5) · [Equal-cycle comparison](https://arxiv.org/pdf/2207.06431v1#page=4)

Two additional fresh blinded readers received the same rule and the [two source-complete packets](data/V9_G4_SOURCE_FOLLOWUP.json). They agreed on all eight field comparisons. Both classified the FPGA timing as a design estimate and the simulated endpoint as failure per complete shot, outside the rule's per-round or per-time memory endpoint. Both papers matched the platform and neither supplied device-memory scaling evidence. The follow-up reused two works, so its scores are reported separately. [Locked follow-up responses](data/V9_G4_FOLLOWUP_RESPONSES.json)

An HTTP recheck reproduced nine original whole-document hashes directly. Two responses for C03 used different arXiv headers and footers. The complete article element was identical in both (510,052 bytes, SHA-256 `64be1a9b467c8c22fee61cb6425a92a4a1fff91a8671f94edbacc482c6e47228`). The curator's saved original also matched the sealed C03 whole-document hash. For future packets, preserve the task, unit of exposure and how a reported timing was obtained.

Run `python scripts/verify_g4_blind_pilot.py` to check the frozen rule, cases, key, original responses, controls and initial pilot receipt. The supplementary reader responses are available above. No reviewed grades were changed in either branch.
