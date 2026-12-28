"""Exact finite replay for future-observable sufficiency. Python 3.10+, stdlib."""
import itertools, json

N = 4
E = tuple(tuple(int(i==j) for j in range(N)) for i in range(N))
I = E
SWAP = (E[1],E[0],E[2],E[3])
CYCLE = (E[1],E[2],E[3],E[0])
SUM = ((0,1,1,1),E[1],E[2],E[3])
SHEAR = ((1,1,0,0),E[1],E[2],E[3])
# Finite field F_2 experiment; inputs are all sixteen states.
STATES = tuple(itertools.product((0,1),repeat=N))
FAMILIES = {"identity":(I,), "swap":(SWAP,), "cycle":(CYCLE,),
            "sum":(SUM,), "shear":(SHEAR,), "sum_swap":(SUM,SWAP),
            "cycle_shear":(CYCLE,SHEAR)}

def dot(a,b): return sum(x*y for x,y in zip(a,b)) % 2
def rowmul(r,T): return tuple(dot(r,c) for c in zip(*T))
def apply(T,x): return tuple(dot(r,x) for r in T)
def xor(a,b): return tuple(x^y for x,y in zip(a,b))
def signature(rows,x): return tuple(dot(r,x) for r in rows)

def basis(rows):
    pivots={}
    for r in rows:
        for j in range(N):
            if r[j]:
                if j in pivots: r=xor(r,pivots[j])
                else:
                    pivots[j]=r
                    break
    return tuple(pivots[j] for j in sorted(pivots))

def closure(H, Ts):
    W=basis(H); ranks=[len(W)]
    while True:
        Wnew=basis(W+tuple(rowmul(r,T) for r in W for T in Ts))
        ranks.append(len(Wnew))
        if len(Wnew)==len(W): return Wnew,ranks
        W=Wnew

def coordinate_closure(H,Ts):
    # Coordinates individually retained; supports of full coordinate rows.
    S={i for h in H for i,z in enumerate(h) if z}
    while True:
        new=S|{j for i in S for T in Ts for j,z in enumerate(T[i]) if z}
        if new==S: return sorted(S)
        S=new

def future_equiv(x,y,H,Ts):
    # Independent oracle: BFS over paired states, not row-span computation.
    todo=[(x,y)]; seen=set()
    while todo:
        p,q=todo.pop()
        if (p,q) in seen: continue
        seen.add((p,q))
        if signature(H,p)!=signature(H,q): return False
        todo.extend((apply(T,p),apply(T,q)) for T in Ts)
    return True

def first_delay(H,Ts,x,y):
    for d in range(N+1):
        if any(not future_equiv_finite(x,y,H,word) for word in itertools.product(Ts,repeat=d)):
            return d
    return None

def future_equiv_finite(x,y,H,word):
    for T in word: x,y=apply(T,x),apply(T,y)
    return signature(H,x)==signature(H,y)

def main():
    rows=[]; comparisons=mismatch=raw_unsafe=strict_savings=transition_checks=0
    # 15 nonempty coordinate masks and 7 declared families; 136 unordered pairs incl self.
    pairs=tuple(itertools.combinations_with_replacement(STATES,2))
    for k in range(1,16):
        H=tuple(E[i] for i in range(N) if k>>i&1)
        for name,Ts in FAMILIES.items():
            W,ranks=closure(H,Ts)
            coord=coordinate_closure(H,Ts)
            raw_bad=0; certified_bad=0; classes=set(); minimal_bad=0
            for x,y in pairs:
                oracle=future_equiv(x,y,H,Ts)
                exact=signature(W,x)==signature(W,y)
                comparisons+=1
                mismatch+=oracle!=exact
                raw_bad+=signature(H,x)==signature(H,y) and not oracle
                certified_bad+=exact and not oracle
                classes.add(signature(W,x));classes.add(signature(W,y))
            # In this finite field a linear summary of k<rank bits cannot
            # distinguish 2^rank future-observation classes, by pigeonhole.
            assert len(classes)==2**len(W) and certified_bad==0
            # Check update is well-defined on summaries, not just pair equivalence.
            for T in Ts:
                updates={}
                for x in STATES:
                    key=signature(W,x); value=signature(W,apply(T,x))
                    assert key not in updates or updates[key]==value
                    updates[key]=value; transition_checks+=1
            raw_unsafe+=raw_bad>0
            strict_savings+=len(W)<len(coord)
            rows.append(dict(mask=k, family=name,current_rank=len(H),closure_rank=len(W),
                             coordinate_count=len(coord),ranks_by_iteration=ranks,
                             raw_unsafe_pairs=raw_bad,oracle_classes=len(classes),
                             certified_unsafe_pairs=certified_bad))
    assert mismatch==0
    H=(E[0],)
    examples={}
    # Same current and one-step output, different two-step output.
    x=(0,0,0,0); y=(0,0,1,0)
    assert first_delay(H,(CYCLE,),x,y)==2
    examples["composition_trap"]={"x":x,"y":y,"first_distinguishing_step":2}
    W,_=closure(H,(SUM,))
    x=(0,0,0,0); y=(0,1,1,0)
    assert len(W)==2 and len(coordinate_closure(H,(SUM,)))==4
    assert future_equiv(x,y,H,(SUM,)) and not future_equiv(x,y,H,(SUM,SWAP))
    examples["compressed_sum"]={"x":x,"y":y,"basis":W,"coordinate_count":4,
        "safe_with_sum_only":True,"unsafe_after_swap_added":True}
    # Candidate applications: toy fixtures only, not actual project ingestion/scoring.
    a=(1,0,0,0); b=(1,1,0,0)
    W,_=closure(H,(SUM,))
    assert signature(H,a)==signature(H,b) and signature(W,a)!=signature(W,b)
    assert signature(H,apply(SUM,a))!=signature(H,apply(SUM,b))
    sdbes={"current_observable_equal":True,"future_observable_differs":True,
           "closure_detects_distinction":True,"identity_merge_authorized":False}
    candidates={"A":(1,0,0,0),"B":(1,0,1,0)}
    winners=lambda xs: sorted(k for k,v in xs.items() if v[0]==max(z[0] for z in xs.values()))
    initial=winners(candidates)
    future={k:apply(CYCLE,apply(CYCLE,v)) for k,v in candidates.items()}
    final=winners(future)
    collapsed=winners({"A":future["A"]})
    assert initial==["A","B"] and final==["B"] and collapsed==["A"]
    ddf={"initial_ties":initial,"future_winners":final,"naive_keep_first_winners":collapsed,
         "naive_merge_loses_true_future_winner":True,"production_score_changed":False}
    result=dict(candidate_application_fixtures={"SDBES":sdbes,"DDF":ddf},attempt="MLE-002-ATTEMPT-004",field="F2",contexts=len(rows),
        unordered_state_pairs_per_context=len(pairs),oracle_comparisons=comparisons,
        disagreements=mismatch,summary_transition_checks=transition_checks,unsafe_raw_observation_contexts=raw_unsafe,
        strict_linear_vs_coordinate_savings_contexts=strict_savings,examples=examples,contexts_detail=rows)
    print(json.dumps(result,indent=2,sort_keys=True))

if __name__=="__main__": main()
