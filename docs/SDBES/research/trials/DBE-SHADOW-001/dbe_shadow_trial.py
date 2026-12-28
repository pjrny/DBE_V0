"""DBE shadow development fixtures, no repository imports or network.
Python stdlib only. Run: python /mnt/data/dbe_shadow_trial.py
"""
import itertools, json, platform, time, resource
from collections import Counter

# M002: fixed integer objective, all binary assignments feasible.
# DFS uses a certified suffix sum of positive remaining coefficients.
def prune_case(w):
    n=len(w)
    # Independent oracle: full enumeration using direct dot product.
    oracle={x:sum(a*b for a,b in zip(w,x)) for x in itertools.product((0,1), repeat=n)}
    best=max(oracle.values()); winners={x for x,v in oracle.items() if v==best}
    suffix=[0]*(n+1)
    for i in range(n-1,-1,-1): suffix[i]=suffix[i+1]+max(0,w[i])
    incumbent=0 # verified feasible all-zero assignment
    found=set(); receipts=[]; stats=Counter()
    def visit(x,v):
        nonlocal incumbent,found
        stats['nodes']+=1
        i=len(x); U=v+suffix[i]
        stats['bound_checks']+=1
        if U<incumbent:
            receipts.append((x,U,incumbent)); return
        if i==n:
            stats['leaf_evaluations']+=1
            if v>incumbent: incumbent=v; found=set()
            if v==incumbent: found.add(x)
            return
        for bit in (1,0):
            stats['child_value_updates']+=1
            visit(x+(bit,), v+w[i]*bit)
    visit((),0)
    violations=0; audited_descendants=0
    for prefix,U,L in receipts:
        # Independent from DFS bound implementation: direct oracle coverage.
        vals=[v for x,v in oracle.items() if x[:len(prefix)]==prefix]
        audited_descendants+=len(vals)
        violations+=int(max(vals)>U or not U<L or max(vals)>=best)
    assert incumbent==best and found==winners and not violations
    return dict(weights=w,oracle_leaves=len(oracle),oracle_dot_product_terms=n*len(oracle),optimum=best,optimal_ties=len(winners),suffix_setup_steps=n,**stats,prune_receipts=len(receipts),audited_descendants=audited_descendants,false_prunes=violations,retained_all_optima=True)

# M001: CNOT-only basis-state permutations, no phase, fixed wire order.
# Basis images are sufficient because each gate is GF(2)-linear.
def apply(circuit,x):
    for c,t in circuit:
        if x&(1<<c): x^=1<<t
    return x

def equivalence_fixture(n=3,depth=3):
    gates=tuple((c,t) for c in range(n) for t in range(n) if c!=t)
    basis_to_truth={}; truth_to_basis={}; circuits=0; ops_basis=0; ops_truth=0
    for d in range(depth+1):
        for c in itertools.product(gates,repeat=d):
            basis=tuple(apply(c,1<<i) for i in range(n))
            truth=tuple(apply(c,x) for x in range(1<<n))
            # Independent representation reconstruction: XOR basis images.
            reconstructed=[]
            for x in range(1<<n):
                y=0
                for i,b in enumerate(basis):
                    if x&(1<<i): y^=b
                reconstructed.append(y)
            assert tuple(reconstructed)==truth
            assert basis_to_truth.setdefault(basis,truth)==truth
            assert truth_to_basis.setdefault(truth,basis)==basis
            circuits+=1; ops_basis+=n*d; ops_truth+=(1<<n)*d
    return dict(wires=n,max_gate_count=depth,circuits=circuits,distinct_transformations=len(basis_to_truth),redundant_representations=circuits-len(basis_to_truth),false_merges=0,false_splits=0,basis_gate_applications=ops_basis,truth_gate_applications=ops_truth,verification_inputs=circuits*(1<<n),scope='CNOT-only, fixed ordered wires, no phases or measurement')

def main():
    t=time.perf_counter(); cpu=time.process_time()
    cases=[(9,8,7,6,5,4,3,2),(9,-8,7,-6,5,-4,3,-2),(0,)*8,(3,0,-2,0,5,0,-1,0)]
    pruning=[prune_case(w) for w in cases]
    # Invalid bound: prefix 0 has score 0, but descendant can score 10.
    # Incumbent 5 (assignment (1,0)) is feasible for weights (5,10).
    # The invalid prefix prune removes (0,1), not the global optimum here;
    # use mutually exclusive feasible choices to demonstrate losing optimum.
    feasible={(0,0):0,(1,0):5,(0,1):10}
    assert 0<5 and max(v for x,v in feasible.items() if x[0]==0)>5
    # Equality prune would lose ties: all-zero objective, every leaf maximizes.
    assert pruning[2]['optimal_ties']==256 and pruning[2]['prune_receipts']==0
    # Same classical bit mapping does not imply same quantum unitary: Z and I.
    phase_counterexample={'basis_label_permutation_equal':True,'I_on_plus':[1,1],'Z_on_plus':[1,-1],'equal_up_to_global_phase':False}
    eq=equivalence_fixture()
    out={'label':'SHADOW_TRIAL_DEVELOPMENT_FIXTURES','pinned_reference':'8ba1f0a3b0db05a82698568e754c59cac1715837','python':platform.python_version(),'pruning':pruning,'invalid_bound_counterexample':{'feasible_scores':{'00':0,'10':5,'01':10},'prefix':'0','current_value':0,'incumbent':5,'descendant_maximum':10,'current_node_bound_is_unsafe':True},'equivalence':eq,'phase_counterexample':phase_counterexample,'wall_seconds':time.perf_counter()-t,'process_cpu_seconds':time.process_time()-cpu,'peak_rss_kib_linux':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'limitations':['Development fixtures selected after reading source; no held-out evaluation.','Oracle audit is included in runtime; operation counts exclude overhead and are not speedups.','No actual DBE implementation, physical model, Golay circuit or external theorem executed.','Same author wrote candidate and oracle; independent reviewer pending.']}
    print(json.dumps(out,indent=2))
if __name__=='__main__': main()
