"""Deterministic exact replay. Python 3.10+, standard library only."""
import itertools
import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).parent

def matrices(m, n):
    # Normalize a[0]=+1 to remove the global sign redundancy.
    for tail in itertools.product((0, 1), repeat=m-1):
        a = (0,) + tail
        for b in itertools.product((0, 1), repeat=n):
            yield sum((a[i]^b[j]) << (i*n+j) for i in range(m) for j in range(n))

def graph(mask, m, n):
    adj = [set() for _ in range(m+n)]
    for i in range(m):
        for j in range(n):
            if mask >> (i*n+j) & 1:
                adj[i].add(m+j)
                adj[m+j].add(i)
    seen = set()
    c = 0
    for v in range(m+n):
        if v in seen:
            continue
        c += 1
        todo = [v]
        while todo:
            w = todo.pop()
            if w not in seen:
                seen.add(w)
                todo.extend(adj[w] - seen)
    return c, all(adj)

def mask_of(edges, n):
    return sum(1 << (i*n+j) for i,j in edges)

def exhaustive(m,n,k):
    ms = list(matrices(m,n))
    covered = nonunique = all_masks = mismatches = 0
    histogram = Counter()
    for edges in itertools.combinations(range(m*n),k):
        mask = sum(1 << e for e in edges)
        all_masks += 1
        c, cover = graph(mask,m,n)
        # For any consistent observed assignment the completion count equals
        # the kernel size, by pointwise multiplication with one completion.
        exact = sum((x & mask)==0 for x in ms)
        predicted = 2**(c-1)
        if exact != predicted:
            mismatches += 1
        if cover:
            covered += 1
            nonunique += exact != 1
            histogram[str(exact)] += 1
    assert mismatches == 0
    return dict(m=m,n=n,observations=k,all_masks=all_masks,
                covering_masks=covered,nonunique_covering=nonunique,
                completion_histogram_covering=dict(sorted(histogram.items())),mismatches=mismatches)

def case(edges):
    mask=mask_of(edges,3)
    c,cover=graph(mask,3,3)
    comps=[[[1-2*((x>>(i*3+j))&1) for j in range(3)] for i in range(3)]
           for x in matrices(3,3) if not x&mask]
    assert len(comps)==2**(c-1) and cover
    return dict(edges_zero_indexed=edges,components=c,completions=comps)

def det3(a):
    return (
        a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1])
        -a[0][1]*(a[1][0]*a[2][2]-a[1][2]*a[2][0])
        +a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0]))

def rank2_counterexample(edges):
    # All-ones matrix plus a nonzero entry at the unobserved (0,2).
    # Exact rank two: determinant zero, and a nonzero 2x2 minor.
    matrices = [[[1,1,1+t],[1,1,1],[1,1,1]] for t in (1,2)]
    assert (0,2) not in edges
    for a in matrices:
        assert all(a[i][j]==1 for i,j in edges)
        assert det3(a)==0
        assert a[0][0]*a[1][2]-a[0][2]*a[1][0]!=0
    assert matrices[0]!=matrices[1]
    return dict(status='PASS', domain='real rank exactly two',
                observation_edges_zero_indexed=edges, matrices=matrices)

def main():
    connected=case([(0,0),(0,1),(1,1),(1,2),(2,2)])
    disconnected=case([(0,0),(0,1),(1,0),(1,1),(2,2)])
    assert len(connected['completions'])==1
    assert len(disconnected['completions'])==2
    rows=[exhaustive(3,3,k) for k in (4,5,6)]+[exhaustive(4,4,7)]
    assert (rows[-1]['covering_masks'],rows[-1]['nonunique_covering'])==(5776,1680)
    result=dict(attempt_id='MLE-006-20261226-RANK1-MASK-v1-replay',status='PASS',
                connected_example=connected,disconnected_example=disconnected,exhaustive=rows, rank2_extension=rank2_counterexample(connected['edges_zero_indexed']))
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=='__main__':
    main()
