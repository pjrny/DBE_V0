"""Matched-budget sensitivity of exploration threshold and quota, synthetic only."""
import sys, pathlib, random, statistics, json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent))
from benchmark import pool, metrics, DOMAINS, BUDGET, SEEDS
CUTOFFS=(0.2,0.4,0.6,0.8)
QUOTAS=(0,0.1,0.25,0.5)
def choose(rows,cutoff,q,seed):
    r=random.Random(seed+10000)
    by={d:[x for x in rows if x["domain"]==d and x["plausibility"]<cutoff] for d in range(DOMAINS)}
    chosen=[]
    for k in range(round(BUDGET*q)):
        d=k%DOMAINS
        eligible=by[d]
        if not eligible:
            eligible=[x for a in by.values() for x in a]
            if not eligible: break
            v=r.choice(eligible);by[v["domain"]].remove(v)
        else:
            v=r.choice(eligible);eligible.remove(v)
        chosen.append(v)
    ids={x["id"] for x in chosen}
    ranked=sorted(rows,key=lambda x:(-x["approval"],x["id"]))
    return chosen+[x for x in ranked if x["id"] not in ids][:BUDGET-len(chosen)]
def main():
    out=[]
    for cutoff in CUTOFFS:
        for q in QUOTAS:
            measurements=[]
            for seed in range(SEEDS):
                full=pool(seed); truth={x["id"]:x["hit"] for x in full}
                visible=[{k:v for k,v in x.items() if k!="hit"} for x in full]
                selected=choose(visible,cutoff,q,seed)
                measurements.append(metrics(visible,selected,truth))
            out.append(dict(eligibility_cutoff=cutoff,protected_quota=q,mean={k:statistics.mean(m[k] for m in measurements if m[k] is not None) for k in measurements[0]}))
    print(json.dumps({"protocol":"SURPRISE-001-SENSITIVITY-001","seeds":SEEDS,"budget":BUDGET,"fixed_evaluation_low_plausibility_threshold":0.6,"cells":out,"synthetic":True,"production_policy":False},indent=2,sort_keys=True))
if __name__=="__main__":main()
