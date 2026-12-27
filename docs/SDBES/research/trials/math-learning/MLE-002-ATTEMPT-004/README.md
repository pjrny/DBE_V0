# MLE-002-ATTEMPT-004 — Future-observable sufficiency and operation-scoped equality

Date: 2026-12-26. Parent: MLE-002-ATTEMPT-003, source branch pin 31ba9c4c207b62dbdaea90501defe16389a7d614. Research only; no scientific promotion or production changes. This is a new experiment, not a rerun of the earlier rank-one or rank-two trials. The separate proposed rank-two mask/Jacobian comparison remains open.

## Larger question
What is the minimum information that preserves current *and specified future* calculations, observations, decisions and alternatives? The exact result below covers unrestricted vectors and known linear operators over a field. Noise, nonlinear operators, changing unknown objectives, evidence provenance and physical observability are not solved.

## Exact statement and proof
Let x in F^n, H a linear observation map, and a finite set T of n-by-n linear update matrices. All finite words in T, including the empty word, are permitted. Let W = span of the rows of H T_k ... T_1 over all words. Construct W by W_0 = row(H), W_(k+1)=W_k+sum_{T in T} W_k T until the rank stops increasing. The increasing chain stabilizes in at most n-rank(H) strict increases because each space lies in F^n; equality at an iteration implies all further spaces equal. W contains every word row by induction and is contained in their span. For a matrix S whose rows form a basis of W, Sx=Sy iff all future observations agree, since every future row belongs to W and every basis row is a linear combination of word rows. In particular ker(S) is invariant under each declared operator. Since ST has rows in W, there is a matrix L_T with ST=L_T S, so updates are well-defined on summaries. If another linear summary R is sufficient for all designated observations, ker(R) is contained in ker(S), hence row(S) is contained in row(R) and rank(R)>=rank(S). Thus rank(S) is the minimum number of independent linear scalar summaries; it is NOT a bound on arbitrary real-number encodings, storage overhead, or nonlinear/restricted state models. Over F2 this also counts the minimum bits to distinguish the 2^rank(S) future-observation classes.

## Rule-breaking hypothesis, repaired
Replacing full equality by current observable equality is NOT generally compatible with future operations (attempt 003). Replace that unrestricted rule with x ~_T y iff Sx=Sy for an explicitly versioned operator/observable scope. This is an equivalence of observable behavior under those operators, not full identity, generic multiplication, permission to merge evidence sources, or a change to field axioms. A changed observation or operator list requires a fresh certificate and can expose a distinction discarded before; retain original lineage and recoverable records. If the family is arbitrary all linear maps and H is nonzero, any nonzero difference can be moved to an observed direction, so full state is necessary in this unrestricted model. That does not extend automatically to physical constraints.

## Exact experimental design
Python 3.12.16 reference execution; stdlib only, deterministic. Over F2, all 16 vectors, 15 nonempty coordinate masks, seven declared operation families (identity, swap, cycle, sum, shear, sum+swap, cycle+shear). Compare row-span closure against independent exhaustive BFS of paired states under all reachable words; 136 unordered pairs including self per context. Verify summary transition is well-defined for every state and operation. Compare with conservative coordinate-support closure. No timing or matched resource crossover measured.

Results: 105 contexts; 14,280 pair comparisons; zero disagreements; 2,160 summary transition checks passed. Current observation alone is unsafe in 58 contexts; seven contexts use fewer independent linear summaries than conservative coordinate closure. All contexts have exactly 2^rank(S) observable behavior classes. No held-out, independent human, proof-assistant or deployment validation.

For H=e1, an operation replacing x1 by x2+x3+x4 and leaving the remaining coordinates unchanged needs only the two scalars x1 and x2+x3+x4 (versus four raw coordinates). Adding a swap of coordinates 1 and 2 increases rank to three; a cyclic coordinate shift reaches four. Under the cycle, zero and (0,0,1,0) agree at both time 0 and one step, but differ after two steps: one-step verification is insufficient.

## Candidate application tests (synthetic project analogues, not production)
- SDBES: distinguish observable equivalence from exact evidence identity. Synthetic records a=(1,0,0,0), b=(1,1,0,0) match current observation but a declared future sum separates them; closure detects distinction. Never merge provenance or authority solely from equal signature. Next test on approved held-out typed evidence DAG with actual downstream consumers, revisions, counterexamples and matched native baseline.
- DDF: retain distinct equal-scoring candidates A=(1,0,0,0), B=(1,0,1,0). Both win current binary toy score; after two cyclic updates B wins uniquely. Naive keep-first destroys the future winner. Next test on frozen nonblind Flywheel candidate records with independent objective revisions, compare tie-preserving baseline, cost and loss; no admission or score change.
- DBE measurement placement: proposed, untested applied transfer; require a physically defined map and feasible observation costs.
- Q=1000: proposed/exploratory analogy to quantum observables/tomography; no claim about quantum measurements, observability, or fusion outcomes.
- Discovery Amplifier: proposed scoped reconstruction/retention criterion; require actual consumer, held-out fixture and resource comparison.

## Related established work
University at Buffalo, Luis Herrera, EE519 lecture 7, observability matrix and largest invariant unobservable subspace: https://www.eng.buffalo.edu/~lcherrer/EE519_LN7.pdf.
M. Petreczky, L. Bako, J. H. van Schuppen, Realization theory of discrete-time linear switched systems, Automatica 49 (2013), 3337–3344, https://doi.org/10.1016/j.automatica.2013.07.022 ; preprint https://arxiv.org/abs/1103.1343. Source abstracts/lecture excerpts checked; full switched-system paper not audited. Known observability/minimal realization foundations; no mathematical novelty claimed. The project-specific retention/decision contract is a candidate application only.

## Reproduce
    python3 future_observables.py > replay.json
    cmp results.json replay.json
    sha256sum -c SHA256SUMS

Next falsifier: unknown or revised operator, restricted nonlinear manifold, noisy observations, or consumer/cost changes; test whether a versioned retention certificate plus recoverable archive prevents false merges at matched cost. Keep the earlier rank-two mask/Jacobian question separate.
