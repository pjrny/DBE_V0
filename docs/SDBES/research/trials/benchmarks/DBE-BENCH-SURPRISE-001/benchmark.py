"""Matched fixed final-assay budgets; synthetic development benchmark only."""
import random, math, json, statistics
DOMAINS=8; PER=100; BUDGET=120; SEEDS=60; QUOTA=0.25
def pool(seed):
    r=random.Random(seed); rows=[]
    for d in range(DOMAINS):
        for i in range(PER):
            p=r.random()
            # Hidden simulated validity: conventional group has higher base hit rate,
            # but both groups can contain successes. Domain-specific variation.
            hit=r.random() < ((0.24 if p>=0.6 else 0.09) + 0.012*d)
            approval=max(0,min(1,0.7*p+0.3*r.random()))
            rows.append(dict(id=f"{d}:{i}",domain=d,plausibility=p,approval=approval,hit=hit))
    return rows
def select(rows,policy,seed):
    # Selection sees only approval, plausibility, domain and ID. No hidden outcome.
    r=random.Random(seed+10000)
    ordered=sorted(rows,key=lambda x:(-x["approval"],x["id"]))
    if policy=="approval_only": return ordered[:BUDGET]
    if policy=="uniform": return r.sample(rows,BUDGET)
    # Reserve 30 slots for initially under-plausible hypotheses; diversify domain.
    low=[x for x in rows if x["plausibility"]<0.6]
    chosen=[]; by_domain={d:[x for x in low if x["domain"]==d] for d in range(DOMAINS)}
    for k in range(int(BUDGET*QUOTA)):
        d=k%DOMAINS
        v=r.choice(by_domain[d]);by_domain[d].remove(v);chosen.append(v)
    ids={x["id"] for x in chosen}
    return chosen+[x for x in ordered if x["id"] not in ids][:BUDGET-len(chosen)]
def metrics(rows,chosen,truth):
    ids=[x["id"] for x in chosen]; assert len(set(ids))==BUDGET
    hits=[x for x in chosen if truth[x["id"]]]; low_hits=[x for x in hits if x["plausibility"]<0.6]
    possible=sum(truth[x["id"]] and x["plausibility"]<0.6 for x in rows)
    counts=[sum(x["domain"]==d for x in hits) for d in range(DOMAINS)]
    ent=-sum((n/len(hits))*math.log2(n/len(hits)) for n in counts if n) if hits else 0
    return dict(assays=len(chosen),hit_rate=len(hits)/BUDGET,surprising_hit_yield=len(low_hits)/BUDGET,
                surprising_hit_recall=len(low_hits)/possible if possible else None,
                surprising_share_of_hits=len(low_hits)/len(hits) if hits else None,
                low_plausibility_retention=sum(x["plausibility"]<0.6 for x in chosen)/sum(x["plausibility"]<0.6 for x in rows),
                hit_domain_coverage=sum(n>0 for n in counts),hit_domain_entropy_bits=ent)
def main():
    data={p:[] for p in ["approval_only","uniform","protected_25_percent"]}
    for seed in range(SEEDS):
        full=pool(seed); truth={x["id"]:x["hit"] for x in full}
        visible=[{k:v for k,v in x.items() if k!="hit"} for x in full]
        for p in data:
            data[p].append(metrics(visible,select(visible,p,seed),truth))
    means={p:{k:statistics.mean(x[k] for x in vals if x[k] is not None) for k in vals[0]} for p,vals in data.items()}
    deltas={k:statistics.mean(a[k]-b[k] for a,b in zip(data["protected_25_percent"],data["approval_only"])) for k in ["hit_rate","surprising_hit_recall","surprising_hit_yield","hit_domain_entropy_bits"]}
    print(json.dumps(dict(protocol="DBE-BENCH-SURPRISE-001",seeds=SEEDS,pool_per_seed=DOMAINS*PER,assay_budget=BUDGET,quotas_exploratory=True,mean=means,paired_mean_delta_vs_approval=deltas,seed_results=data,synthetic=True,scientific_promotion=False),indent=2,sort_keys=True))
if __name__=="__main__": main()
