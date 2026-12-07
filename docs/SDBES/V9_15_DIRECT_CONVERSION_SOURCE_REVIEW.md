# V9 — Electrostatic direct-conversion source review

**Date:** December 6, 2026, America/Chicago.

**Status:** Development source review; candidate catalog intake with no scientific promotion.
**Local artifact:** Row 205 of the [December 6 action queue](data/v9_local_paper_intake/2026-12-06/action-queues.csv), 3,349,884 bytes, SHA-256 4f5a4c5ebe8a9191bedece47c1212ff8a20821066a970544befc1ce979ddad8e.

## Source identity

The local PDF identifies itself as Haozhe Kong et al., “Experimental study on electrostatic direct conversion of kinetic energy of charged energetic particles to electric energy,” *Plasma Science and Technology* 28 (2026), 054001, DOI [10.1088/2058-6272/ae445a](https://doi.org/10.1088/2058-6272/ae445a). The [publisher record](https://pst.hfcas.ac.cn/article/doi/10.1088/2058-6272/ae445a) confirms the title, authors, venue and DOI. The local file's byte hash has not been compared with a publisher-hosted PDF.

The pinned 607-record Observatory catalog used by [V9_12](V9_12_LOCAL_CORPUS_RECONCILIATION.md) has no record matching this DOI, full title or first author. The earlier filename-only queue therefore lists row 205 as unmatched. Internal PDF metadata and the publisher record now support a source-identity candidate. They do not establish scientific correctness.

## Scoped evidence

| Question | Source-reported result and boundary |
| --- | --- |
| What was measured? | Electrostatic recovery from a low-parameter **argon-ion beam**, with collected electrical power compared with incident ion-beam kinetic power (local PDF p. 4, section 3.1). |
| What was reported? | Maximum efficiency about **82%** at roughly 390 eV and an 85 mm collector distance; about **65%** at roughly 393 eV and 185 mm (p. 4, section 3.1, Figure 4). The publisher abstract summarizes the result as exceeding 80%. |
| What remains unmeasured here? | Conversion of fusion alpha particles, the broad MeV alpha spectrum from proton–boron fusion, inverse-cyclotron conversion, reactor-integrated recovery, and net plant electricity. The paper's EHL-3B alpha discussion is a model extrapolation (p. 5), not an alpha-conversion experiment. |
| What limits transfer? | The paper says secondary-electron effects were outside this experiment's analysis (p. 5, section 3.2), and discusses sputtering, insulation and heat loading as engineering issues (p. 6, section 4). Quantifying these under reactor conditions requires separate work. |

This is a source-reported laboratory measurement. No independent replication or reactor demonstration was performed in this review.

## Relation to the existing tracker and Observatory

The October 4 literature tracker says direct-conversion efficiency was “Not in source” among the sources checked for that row, indexed as references 3–23. Keep that finding scoped to those references. Add the Kong measurement as a new, qualified source row instead of rewriting those historical rows or treating it as evidence for all direct-conversion methods.

The pinned Observatory already includes a 1977 low-density hydrogen-beam recovery result (86.5 ± 1.5%) and a 1983 TMX direct-conversion result (48% net recovery), both held as references for S-L4. The new 82% argon result is an additional regime, not a new maximum or a p–11B reactor result. The appropriate candidate binding is a reference with **HOLD** status for S-L4; no claim-version or confidence change follows from this review.

## Next review actions

1. Confirm the exact efficiency denominator, uncertainty treatment and all plotted operating points against the local PDF and any publisher supplement.
2. Create a catalog candidate keyed by DOI and a review card that states the argon-beam scope and the unmeasured alpha/reactor conditions. Link it to intake row 205 and this artifact hash.
3. Record a falsifiable transfer question: whether a device under the relevant alpha energy distribution, particle flux and engineering loads can reproduce useful recovery after all electrical and thermal costs. Define the experiment and accounting boundary before evaluating that question.
4. Keep this source in the development set. Any later held-out test must use an independent paper family or experimental dataset, with version lineage recorded.

This review leaves the authoritative Observatory catalog and the original CSV unchanged. It is the first scoped source packet toward the V9 evidence-to-investigation pilot.
