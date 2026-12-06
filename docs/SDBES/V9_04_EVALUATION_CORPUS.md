# SDBES V9 — 04 Evaluation corpus

Target: 150 distinct paper families, plus 5 non-paper engineering/simulation regressions. [Machine-readable candidate manifest](data/V9_CORPUS_CANDIDATES.json) records 10 original fixture papers, 5 engineering regressions and 90 real Observatory metadata-selected candidates. The manifest is not a frozen evaluation split or a claim that full text has been reviewed.

## Verified source snapshots
October 8 pinned source catalog: 405 IDs, 291 review cards as V7 records. December 2 branch commit dd3c21d7a04af3fbe3f5278b205f9610e2af9ba0: 607 unique IDs, 493 cards (282 HOLD, 180 REJECT, 29 INCLUDE, 2 NEW PILLAR). Exact overlap 405, additions 202, removals 0. Catalog blob 1a514511d8b860c3d65b1fcbe1c327bf8d156b17; reviews blob 5bf90b009f0525bace587692fc64f6f30d572c31. Older catalog blob e2104515a1d8e10493ae1f7b9cf2448645ce7dce. Review-card actions are not paper-level truths. This corrects the Deep Research report's temporary withdrawal of the December counts.

| Bucket | Target | Status |
|---|---:|---|
| Original regression papers | 10 | Fixture IDs and titles pinned; primary source crosswalk pending |
| Observatory | 90 | Metadata-selected now: 60 old, 30 later |
| Discussion methodology | 15 | Candidate leads below; verify final identities |
| Independent methods | 20 | Candidate leads below; verify exact source artifacts |
| User additions | 15 | Reserved, not received/assigned |
| Non-paper regressions | +5 | Exact fixture records, not paper count |

Selected 90 latest review states: 31 HOLD, 36 REJECT, 10 INCLUDE, 2 NEW PILLAR, 11 unreviewed. All 10 Observatory field tags represented as primary fields. 44 missing source tiers explicitly retained. Selection is deterministic coverage sampling, not representative prevalence estimation. Algorithm and seed in manifest; duplicate and paper-family audit still required.

## Discussion candidates (15)
1. Euclidean geometry in the asymptotic spectrum of tensors — OpenAI Math family 379.
2. NeurELA — OpenReview EEI5R89Cmv.
3. Adaptive decoding of quantum LDPC codes through decoder disagreement — arXiv:2609.37629.
4. Distilling Knowledge from Search: Decoder Model Factory — arXiv:2610.41398.
5. Decoder- and Noise-Aware Optimization Framework (EBBI) — arXiv:2610.13589.
6. Bicycle Race — arXiv:2610.13880.
7. A proof of the Aaronson–Ambainis conjecture — arXiv:2611.09773.
8. An end-to-end quantum algorithm for nonlinear fluid dynamics — arXiv:2512.03758.
9. Evolving Decoding Algorithms for Quantum Error Correction — arXiv:2611.25880.
10. egg — DOI 10.1145/3434304.
11. Ruler — DOI 10.1145/3485496.
12. Guided Equality Saturation — DOI 10.1145/3632900.
13. CCLemma — DOI 10.1145/3674653.
14. Slotted E-Graphs: First-Class Support for (Bound) Variables in E-Graphs — identified paper lead.
15. Semantic Foundations of Equality Saturation — arXiv:2501.02413.
These are candidate allocations, not completed reviews. Chain Theory and OpenAI Euler/Navier–Stokes are supplementary artifacts unless a unique paper slot is assigned.

## Independent method candidates (20; bibliographic leads, not verified full-text selections)
1. de Kleer, An assumption-based TMS (1986).
2. Alchourrón, Gärdenfors, Makinson, On the logic of theory change: partial meet contraction and revision functions (1985).
3. Colton, Automated Theory Formation in Pure Mathematics (book/method lead; replace with eligible primary paper before counting).
4. Swanson, Fish oil, Raynaud's syndrome, and undiscovered public knowledge (1986).
5. Tshitoyan et al., Unsupervised word embeddings capture latent knowledge from materials science literature (2019), DOI 10.1038/s41586-019-1335-8.
6. Mouret and Clune, Illuminating search spaces by mapping elites (arXiv:1504.04909).
7. Lehman and Stanley, Abandoning objectives: evolution through the search for novelty alone (2011).
8. Chen et al., Computing budget allocation for efficient simulation of stochastic systems (OCBA primary paper lead).
9. Frazier, Powell and Dayanik, A knowledge-gradient policy for sequential information collection (2008).
10. Udrescu and Tegmark, AI Feynman: a physics-inspired method for symbolic regression (2020), DOI 10.1126/sciadv.aay2631.
11. Cranmer et al., Discovering symbolic models from deep learning with inductive biases (2020), arXiv:2006.11287.
12. Polu and Sutskever, Generative Language Modeling for Automated Theorem Proving (arXiv:2009.03393).
13. de Moura and Bjørner, Z3: an efficient SMT solver (2008).
14. Solar-Lezama et al., Combinatorial sketching for finite programs (2006).
15. Cousot and Cousot, Abstract interpretation: a unified lattice model for static analysis (1977).
16. Hart, Nilsson and Raphael, A formal basis for the heuristic determination of minimum cost paths (1968).
17. Knuth and Bendix, Simple word problems in universal algebras (1970).
18. Nandi et al., Equality Saturation Theory Exploration à la Carte (2023; verify author list).
19. Hong et al., Rewrite System Showdown: Stochastic Search vs. EqSat (arXiv:2605.19005; verify primary result).
20. Rossel et al., Towards Pen-and-Paper-Style Equational Reasoning in Interactive Theorem Provers by Equality Saturation (2026).
Freeze exact DOI/arXiv/version/hash and replace non-paper/duplicate or unavailable leads with same-function candidates. Include contrary evidence; don't fill by guessing.

## Locking and leakage
Dedupe all buckets by DOI and base arXiv jointly, normalized title/authors, version links and content hash; cluster related task families manually or reproducibly. Retain all provenance and original regression fixture. Prioritize regression, discussion, independent and user-provided identities over overlapping Observatory slots; deterministically refill from same cohort/stratum and record changes. The initial sampler excludes known discussion arXiv IDs and exact normalized regression titles but is not a full crosswalk. All selected full texts, verifier eligibility, task extraction, family grouping and leakage risks remain open. Do not use any candidate inspected for architecture development as independent hidden novelty evidence without an appropriate held-out task design. Use separate development/pilot/validation/evaluation families; regression is never primary novelty test. Historical cutoff restricts retrieval but not model pretraining. Create new evaluator-held synthetic/real problems to test invention. Freeze manifest/split/seed/analysis hashes before evaluation. Paper count is not independent experimental unit.
