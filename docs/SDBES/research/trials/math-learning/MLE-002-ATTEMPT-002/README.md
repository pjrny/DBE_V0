# MLE-006-20261226-RANK1-MASK-v1 — independent replay
Status: mathematically proved under stated assumptions and computationally replayed; research-only review artifact, not scientific-substrate promotion or novel literature claim. The original session reported these results on 2026-12-26; original package bytes and exact edge choices were not available, so this is a fresh implementation reproducing the numerical totals with equivalent explicit witnesses. The rank-two result is a new scoped follow-up, not a recovered original result.

## Exact statement and proof
Let M[i,j]=a[i] b[j], with each factor in {-1,+1}. Given a consistent set of observed entries, build the undirected bipartite graph of all m row and n column vertices with observed positions as edges. Let c count components including isolates. Fix any valid completion. The ratios between candidate and fixed factors are signs; an observed edge forces both endpoint ratios to agree. Thus one independent sign per graph component describes all 2^c factor-pair alternatives. Two factorizations describe the same full matrix iff their ratios are a single common global sign, so quotienting by that twofold redundancy yields exactly 2^(c-1) distinct matrix completions. In particular connectivity is necessary and sufficient for uniqueness. Inconsistent observations have zero completions and are outside the formula.

All-observed values +1 suffice to test the count for any consistent labels, since multiplying by a fixed completion is a bijection to the all-+1 case. Enumeration uses integer bit masks and no floating point.

## Exact witnesses (zero-based edges)
Connected: (0,0), (0,1), (1,1), (1,2), (2,2). All five entries +1; every row/column covered; one completion (all +1).
Disconnected: (0,0), (0,1), (1,0), (1,1), (2,2). Both distinct completions are the all-+1 matrix and [[1,1,-1],[1,1,-1],[-1,-1,1]]. Every row/column is covered but two components remain.

## Reproduction
Run with Python 3.10+; no external dependencies:
    python3 rank1_mask_test.py > replay.json
    cmp results.json replay.json
    sha256sum -c SHA256SUMS

The 3x3 masks with 4/5/6 observations and 4x4 masks with 7 observations total 11,776; zero count discrepancies. Among 5,776 covering 4x4 masks, 1,680 have two completions and 4,096 have one. See results.json for the exact enumeration receipt.

## Next research: rank-two boundary
The same connected five-edge mask admits rank-two real matrices A(t)=[[1,1,1+t],[1,1,1],[1,1,1]] for every nonzero real t. Determinant is zero (rows 2,3 coincide) and a 2x2 minor equals -t. t=1 and t=2 are distinct exact rank-two examples agreeing on every observation. Hence connectivity alone is insufficient for exact rank two. This is not a claim about rank-two sign matrices or generic rank-two identifiability. Next: characterize the additional algebraic constraints, with explicit generic/non-generic distinctions.

No journal-article release, external-data intake, Flywheel admission, or mathematical substrate promotion is authorized by this receipt.
