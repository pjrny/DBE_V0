# Assumption Domain Packs and adjustable exploration gates — research proposal v0.1
Owner-approved research-only proposal, 2026-12-26. Linked to DBE-BENCH-SURPRISE-001 and MLE-002-ATTEMPT-005. Proposed for review by DDF/SDBES/DBE/Q=1000/Discovery Amplifier; not implemented or promoted.

## Principle
Plausibility is a prior or resource-allocation signal, not truth. Scientific validity requires the appropriate verification. Preserve two error types separately: false acceptance and false exclusion. A low prior is not a contradiction; an explicit contradiction under declared assumptions is not cured by raising an exploration quota. An unknown is not a falsehood. An axiom is stipulated within a formal system, not established empirical truth. A physical model assumption is provisional and requires domain validation.

## Drop-in assumption pack
Represent each research branch as a pinned base pack plus explicit add/remove/replace overlays; immutable IDs and versions; deterministic hash of normalized contents; graph dependencies with transitive closure and conflict checks. Baseline remains intact. Layers: (1) definitions, logic and mathematical axioms; (2) derived theorems and proof obligations; (3) theoretical physical postulates and models; (4) empirical conditions, measurement and uncertainty; (5) engineering feasibility, and (6) deployment, safety, governance and externalities. Every pack must provide pedigree/source revisions, rationale, dependency graph, known counterexamples/contradictions, scope, permitted operations, verification oracle, validity limitations, transfer mapping, resource budget and stop/reopen conditions. Missing evidence is recorded with explicit uncertainty. No globally changing axioms, silent assumption substitution, or unconditional reuse of a conditional theorem.

## Independent exploration dimensions
Do not average mandatory vetoes into a score. Store separate evidence-backed ordinal/interval assessments plus uncertainty and justification:
- Mathematical consistency and formal provability; distinguish unproved, inconsistent, conditional, verified.
- Theoretical compatibility with established models and physical laws; identify which postulate changes.
- Empirical evidence and testability, reproducibility, measurement uncertainty.
- Engineering implementability, scalability, manufacturability, materials, time and cost constraints.
- Practical/economic usefulness, societal consequences, reversibility, safety, governance.
- Novelty, consensus, prior plausibility and reviewer disagreement, independent of validity.
- Expected information gain, ability to resolve a bottleneck, and cost of obtaining discriminating evidence.

## Flexible versus invariant gates
Mathematical: wide exploration of alternative axioms and structures, with explicit consistency/proof obligations, scope and countermodels; no unsupported theorem promotion. Theoretical physics: permit alternative models and postulates in clearly marked sandbox; predictions, consistency, limiting-case recovery, and physical evidence required before physical claim. Experimental: allow cheap, reversible tests of low-prior hypotheses with pre-registered outcome/uncertainty and appropriate ethical/safety clearance; data integrity, controls and replication remain fixed. Engineering: broad conceptual simulation; narrow physical build permission based on verified safety, feasibility and resource limits. Practical/economic/social: use scenario testing and conditional forecasts; do not substitute scenario assumptions for observed outcomes. Deployment: strict risk, legal, safety, governance gates; no novelty bonus offsets a mandatory veto.

## State machine and transfer
REGISTERED -> SCOPED -> CONSISTENCY_CHECKED -> SANDBOX_TEST -> CONDITIONAL_RESULT -> INDEPENDENT_REVIEW -> TRANSFER_VALIDATED -> PROMOTION_REVIEW. Reject or quarantine scoped contradictions, retain counterexamples, incomplete work, and unsupported claims as records. Explicit states UNTESTED, REFUTED_WITHIN_SCOPE, CONDITIONAL_VERIFIED, EMPIRICALLY_SUPPORTED, ENGINEERING_VALIDATED; these are not synonyms. Run baseline and alternate packs at matched scope, budget, evidence and oracle. A theorem in one pack does not imply physical realizability; validate each layer transition, map assumptions and failure modes, and preserve original records for revisions. No production scoring, ledger, canonical axiom or policy changes without separate reviewed approval.

## Proposed benchmark and gate calibration
Freeze plausibility ratings, their domain and stage, prior confidence and review disagreement before outcomes. Select using base ranking plus protected quota/novelty/expected information gain; compare with native selection, random and uncertainty-aware schemes. Vary eligibility cutoff and quota independently by domain and stage. Record discovery diversity, recall of initially low-prior eventual verified hits (audit rejected cases), validated yield, cost, false admissions, evidence quality and missed alternatives. Retain outcome unknown separately. Hard gates are invariant. Use held-out actual cohorts, matched total cost, repeated trials, independent verification and Pareto tradeoffs. Do not tune on the held-out set. A decision to allocate zero resources now is not global rejection and must have a reopen trigger. Quotas are candidate tunable research parameters, not production settings.

## Pack example
See example-pack.json, a deliberately narrow mathematical branch for noncommutative multiplication; it does not imply that a physical law changes. Standard matrix algebra is already established, and this is an example of conditional scope, not novel mathematics.

## Routing
SDBES: provenance and versioned claim/assumption scope. DDF: isolated pack overlays and multi-objective candidate retention. DBE: theoretical transfer/measurement design and engineering constraints. Q=1000: physically valid quantum model scope; domain review. Amplifier: reusable assumption dependencies and decision cost; no auto-promotion. Next: obtain actual benchmark data and conduct preflight review of schema and contracts, then isolated development fixtures; no changes to deployed code.
