"""Exact synthetic transfer controls, stdlib only; no project ingestion."""
from fractions import Fraction as F
from itertools import combinations, product
import json

def dot(a,b): return sum(x*y for x,y in zip(a,b))
def rank(rows):
    rows=[list(map(F,r)) for r in rows]; k=0
    if not rows: return 0
    for j in range(len(rows[0])):
        pivot=next((i for i in range(k,len(rows)) if rows[i][j]),None)
        if pivot is None: continue
        rows[k],rows[pivot]=rows[pivot],rows[k]
        d=rows[k][j]; rows[k]=[v/d for v in rows[k]]
        for i in range(len(rows)):
            if i!=k:
                d=rows[i][j]; rows[i]=[v-d*w for v,w in zip(rows[i],rows[k])]
        k+=1
    return k
def closure(H,T):
    W=list(H)
    while True:
        nxt=W+[tuple(dot(r,c) for c in zip(*A)) for r in W for A in T]
        basis=[]
        for r in nxt:
            if rank(basis+[r])>len(basis): basis.append(r)
        if len(basis)==rank(W): return basis
        W=basis
def sig(H,x): return tuple(dot(r,x) for r in H)
def winners(rows,h):
    scores={k:dot(h,v) for k,v in rows.items()}; return sorted(k for k,v in scores.items() if v==max(scores.values()))
def check():
    e=[tuple(int(i==j) for j in range(4)) for i in range(4)]
    # SDBES: typed synthetic dependency DAG, numeric consumers and nonnumeric identity.
    # raw source -> total -> downstream decision; revision introduces source-specific read.
    records={"evidence-A":{"payload":(2,4,0,0),"provenance":"source-a","authority":"reviewed"},
             "evidence-B":{"payload":(3,3,0,0),"provenance":"source-b","authority":"unreviewed"},
             "evidence-C":{"payload":(2,4,0,0),"provenance":"source-c","authority":"reviewed"}}
    h=(1,1,0,0); revised=(1,0,0,0)
    pairs=list(combinations(records,2))
    raw_collisions=sum(sig([h],records[a]["payload"])==sig([h],records[b]["payload"]) for a,b in pairs)
    revised_bad=sum(sig([h],records[a]["payload"])==sig([h],records[b]["payload"]) and sig([revised],records[a]["payload"])!=sig([revised],records[b]["payload"]) for a,b in pairs)
    assert raw_collisions==3 and revised_bad==2 and records["evidence-A"]["payload"]==records["evidence-C"]["payload"]
    sdbes={"pair_checks":3,"current_equal_pairs":raw_collisions,"revision_distinguishes_pairs":revised_bad,"equal_payload_distinct_provenance_pair":["evidence-A","evidence-C"],"identity_merge_authorized":False}
    # DDF: fixed candidate features; two objectives independently distinguished; all-tie native baseline.
    rows={"A":(5,0,2,0),"B":(5,4,0,0),"C":(5,1,5,0),"D":(4,8,8,0)}
    current=e[0]; top=winners(rows,current); retained={k:rows[k] for k in top}
    checks=[]
    for objective in [e[1],e[2],(1,1,1,0)]:
        full=winners(rows,objective); old=winners({"A":rows["A"]},objective); tied=winners(retained,objective)
        checks.append({"objective":objective,"full":full,"all_current_ties":tied,"keep_first":old,"all_ties_preserves_full":full==tied})
    assert top==["A","B","C"] and all(not x["all_ties_preserves_full"] for x in checks)
    # This adverse case demonstrates current all-ties alone is insufficient for unconstrained revision.
    tied_winners=[winners(retained,h) for h in [e[1],e[2]]]
    assert tied_winners==[["B"],["C"]]
    ddf={"initial_ties":top,"revision_checks":checks,"tied_only_future_winners":tied_winners,"full_archive_required_for_unconstrained_revisions":True,"matched_runtime_cost_measured":False}
    # DBE: two coupled thermal deviations with symmetric conservative mixing, plus unrelated auxiliary.
    # Exact discrete map illustrative (not plant calibrated). Observe mean, or difference for gradient.
    T=((F(3,4),F(1,4),0,0),(F(1,4),F(3,4),0,0),e[2],e[3])
    mean=(1,1,0,0); grad=(1,-1,0,0)
    options=[("mean",mean,1),("node1",e[0],2),("node2",e[1],2),("difference",grad,2)]
    def select(target):
        required=closure(target,[T]); choices=[]
        for k in range(1,len(options)+1):
            for subset in combinations(options,k):
                W=closure([x[1] for x in subset],[T])
                if rank(W+required)==len(W): choices.append((sum(x[2] for x in subset),[x[0] for x in subset],len(W)))
        return sorted(choices,key=lambda x:(x[0],x[1]))[0]
    a,b=select([mean]),select([mean,grad]); assert a[0]==1 and b[0]==2 and b[2]==2
    dbe={"sensor_subsets_per_target":15,"mean_only_minimum_cost":a,"mean_and_gradient_minimum_cost":b,"cost_units":"synthetic relative units","calibrated_physical_validation":False}
    # Q=1000: physical qubit density states rho=(I+r.sigma)/2, |r|<=1.
    # X-axis pi/2 rotation maps (x,y,z) -> (x,-z,y); Z probability (1+z)/2.
    states=list(product([F(-1,2),F(0),F(1,2)],repeat=3))
    assert all(dot(r,r)<=1 for r in states)
    rot=((1,0,0),(0,0,-1),(0,1,0)); H=[(0,0,1)]; W=closure(H,[rot])
    def trace(r):
        out=[]
        for _ in range(4):
            out.append((1+r[2])/2); r=sig(rot,r)
        return tuple(out)
    pairs=list(combinations(states,2))
    bad=sum((sig(W,a)==sig(W,b))!=(trace(a)==trace(b)) for a,b in pairs)
    raw_bad=sum(sig(H,a)==sig(H,b) and trace(a)!=trace(b) for a,b in pairs)
    assert len(W)==2 and bad==0 and raw_bad>0
    # Add Y-axis pi/2 rotation; needs all 3 Bloch coords.
    rot2=((0,0,1),(0,1,0),(-1,0,0)); assert len(closure(H,[rot,rot2]))==3
    quantum={"valid_density_states":len(states),"state_pair_checks":len(pairs),"oracle_disagreements":bad,"raw_z_false_equivalences":raw_bad,"rank_under_x_rotation":2,"rank_after_y_rotation_added":3,"scope":"ideal qubit; exact probabilities, not finite shots or fusion"}
    # Amplifier: declared consumer requires total and one independently varying feature.
    H=[(1,1,0,0),e[2]]; S=closure(H,[])
    grid=list(product(range(3),repeat=4)); summary={sig(S,x) for x in grid}
    bad=sum(sig(S,a)==sig(S,b) and sig(H,a)!=sig(H,b) for a,b in combinations(grid,2))
    revision_bad=sum(sig(S,a)==sig(S,b) and dot(e[0],a)!=dot(e[0],b) for a,b in combinations(grid,2))
    assert len(S)==2 and bad==0 and revision_bad>0
    amp={"state_count":len(grid),"pair_checks":len(list(combinations(grid,2))),"summary_classes":len(summary),"independent_scalars":len(S),"raw_scalars":4,"declared_consumer_disagreements":bad,"revision_false_equivalences":revision_bad,"metadata_archive_recovery_overhead_unmeasured":True}
    return {"attempt":"MLE-002-ATTEMPT-005","exposure":"new designed synthetic development fixtures; not held out","SDBES":sdbes,"DDF":ddf,"DBE":dbe,"Q=1000":quantum,"Discovery Amplifier":amp,"production_change":False,"promotion":False}
if __name__=="__main__":
    print(json.dumps(check(),indent=2,sort_keys=True))
