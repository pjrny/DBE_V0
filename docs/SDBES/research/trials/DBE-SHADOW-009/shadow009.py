"""Small finite development benchmark. No network or repository writes."""
import json, sys, time, itertools, hashlib, resource, platform
from pathlib import Path
import numpy as np
import scipy
from scipy.optimize import milp, Bounds, LinearConstraint

def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'))
def key(c): return hashlib.sha256(canon({k:c[k] for k in ('n','gates','requires','blocked')}).encode()).hexdigest()
def compile_structure(c):
    n=c['n']; ids=np.arange(2**n,dtype=np.int64); x=(ids[:,None]>>np.arange(n))&1
    ok=np.ones(len(x),dtype=bool)
    for i,j in c['requires']: ok &= x[:,i]<=x[:,j]
    for i in c['blocked']: ok &= x[:,i]==0
    x=x[ok]; ids=ids[ok]
    g=np.column_stack([(np.all if gate['kind']=='AND' else np.any)(x[:,gate['members']],axis=1) for gate in c['gates']]).astype(np.int64)
    return x,ids,g

def vector(c,structure):
    x,ids,g=structure; mask=x@np.array(c['costs'])<=c['budget']; v=g[mask]@np.array(c['weights']); b=int(v.max()); return b,ids[mask][v==b].tolist()

def oracle(c):
    n=c['n']; best=-1; winners=[]
    for bits in itertools.product((0,1),repeat=n):
        if any(bits[i] and not bits[j] for i,j in c['requires']) or any(bits[i] for i in c['blocked']): continue
        if sum(a*b for a,b in zip(bits,c['costs']))>c['budget']: continue
        val=sum(w for w,g in zip(c['weights'],c['gates']) if (all if g['kind']=='AND' else any)(bits[i] for i in g['members']))
        ident=sum(b*(2**i) for i,b in enumerate(bits))
        if val>best: best=val; winners=[]
        if val==best: winners.append(ident)
    return best,sorted(winners)

def native(c):
    n=c['n']; m=len(c['gates']); d=n+m; rows=[]; lo=[]; hi=[]
    def add(coeff,l=-np.inf,h=np.inf):
        a=np.zeros(d); 
        for i,v in coeff.items(): a[i]=v
        rows.append(a);lo.append(l);hi.append(h)
    add(dict(enumerate(c['costs'])),h=c['budget'])
    for i,j in c['requires']: add({i:1,j:-1},h=0)
    for i in c['blocked']: add({i:1},h=0)
    for j,g in enumerate(c['gates']):
        y=n+j; members=g['members']; k=len(members)
        if g['kind']=='AND':
            for i in members: add({y:1,i:-1},h=0)
            add({y:1,**{i:-1 for i in members}},l=1-k)
        else:
            for i in members: add({y:1,i:-1},l=0)
            add({y:1,**{i:-1 for i in members}},h=0)
    obj=np.r_[np.zeros(n),-np.array(c['weights'])]; bounds=Bounds(np.zeros(d),np.ones(d)); integrality=np.ones(d)
    calls=0
    def solve(cost):
        nonlocal calls
        calls+=1
        return milp(cost,integrality=integrality,bounds=bounds,constraints=LinearConstraint(np.array(rows),lo,hi),options={'mip_rel_gap':0.0,'time_limit':3.0})
    r=solve(obj); assert r.status==0,r.message
    best=round(-r.fun); add({n+j:w for j,w in enumerate(c['weights'])},l=best,h=best)
    winners=[]
    while r.status==0:
        b=np.rint(r.x[:n]).astype(int); winners.append(sum(int(z)<<i for i,z in enumerate(b)))
        add({i:1 if z else -1 for i,z in enumerate(b)},h=int(b.sum())-1)
        r=solve(np.zeros(d))
        assert calls<2000
    assert r.status==2,r.message
    return (best,sorted(winners)),calls

def run():
    inputs=json.loads(Path('inputs.json').read_text()); records=[]; totals={}
    for family in inputs['families']:
        cache={}; total={k:0 for k in ('cached_cpu','fresh_cpu','milp_cpu','oracle_cpu','cache_builds','fresh_builds','milp_calls','queries','optimal_portfolios','cache_hits','max_cache_bytes')}; stale=[]
        for i,c in enumerate(family['cases']):
            t=time.process_time(); h=key(c); hit=h in cache
            if not hit: cache[h]=compile_structure(c)
            a=vector(c,cache[h]); ca=time.process_time()-t
            t=time.process_time(); b=vector(c,compile_structure(c)); cb=time.process_time()-t
            t=time.process_time(); d,calls=native(c); cm=time.process_time()-t
            t=time.process_time(); e=oracle(c); co=time.process_time()-t
            assert a==b==d==e,(family['label'],i,a,b,d,e)
            # Negative control: reuse initial structural state regardless of revisions.
            if i==0: base=cache[h]
            wrong=vector(c,base)!=e
            if wrong: stale.append(i)
            vals=dict(cached_cpu=ca,fresh_cpu=cb,milp_cpu=cm,oracle_cpu=co,cache_builds=int(not hit),fresh_builds=1,milp_calls=calls,queries=1,optimal_portfolios=len(e[1]),cache_hits=int(hit))
            for k,v in vals.items(): total[k]+=v
            total['max_cache_bytes']=max(total['max_cache_bytes'],sum(z.nbytes for s in cache.values() for z in s))
            records.append(dict(family=family['label'],revision=i,structural_key=h,cache_hit=hit,optimum=e[0],optimal_ids=e[1],milp_calls=calls,stale_control_wrong=wrong,times=vals))
        totals[family['label']]=dict(total,stale_revisions=stale)
    return dict(environment={'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__},input_sha256=hashlib.sha256(Path('inputs.json').read_bytes()).hexdigest(),families=totals,records=records,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__': Path(sys.argv[1]).write_text(json.dumps(run(),indent=2)+'\n')
