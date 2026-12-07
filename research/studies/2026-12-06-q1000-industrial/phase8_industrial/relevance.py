import os,re,csv
T=['lawson','triple product','fusion gain','q_sci','scientific gain','ignition','tokamak','divertor','confinement time','alpha heating','alpha particle','bremsstrahlung','deuterium','tritium','d-t ','helium ash','p_sep','scrape-off','q95','greenwald','h-mode','tf coil','rebco','plasma-facing','fusion power','burn','self-heating','wall-plug','recirculat','net electric','proton-boron','p-11b','sparc','iter','demo ']
rows=list(csv.DictReader(open('corpus_index.csv')))
for r in rows:
    t=open('txt/'+r['id']+'.txt',errors='ignore').read().lower()
    n=max(1,len(t.split())/1000)
    hits={w:t.count(w) for w in T}
    r['fusion_rel']=round(sum(hits.values())/n,1)
    r['fusion_terms']=sum(1 for v in hits.values() if v>0)
rows.sort(key=lambda r:-float(r['fusion_rel']))
with open('corpus_index.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
for r in rows[:90]: print(r['fusion_rel'],r['fusion_terms'],r['words'],r['id'][:34],'::',r['title_guess'][:90])
