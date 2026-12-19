"""Standalone development fixtures. python shadow004.py A|B output.json
No repository access. Linux CPU limit 25s per invocation, two invocations per candidate.
"""
import sys, json, time, resource, platform, hashlib, itertools, random, copy, shutil
from pathlib import Path
from graphlib import TopologicalSorter, CycleError
from functools import lru_cache
resource.setrlimit(resource.RLIMIT_CPU,(25,26))
start=time.process_time(); wall=time.perf_counter()
def digest(obj): return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def timed(fn,*args):
    t=time.process_time(); w=time.perf_counter(); out=fn(*args); return out,{'cpu_s':time.process_time()-t,'wall_s':time.perf_counter()-w}

def candidate_a(outdir,write_opb):
    import numpy as np
    import scipy
    from scipy.optimize import milp, Bounds, LinearConstraint
    cases=[
      dict(name='overlapping_witnesses', costs=[1,1,1,1], budget=4, protected=[3], gates=[(5,[[0],[1]]),(3,[[2]])]),
      dict(name='equal_portfolios', costs=[1,1,1,1], budget=2, protected=[3], gates=[(5,[[0],[1],[2]])]),
      dict(name='joint_alternatives', costs=[2,1,1,1,1],budget=4,protected=[4],gates=[(9,[[0],[1,2]]),(4,[[2,3]])]),
      dict(name='revised_objective', costs=[2,1,1,1,1],budget=4,protected=[4],gates=[(2,[[0],[1,2]]),(11,[[2,3]])]),
      dict(name='no_feasible_gate',costs=[2,2,1],budget=1,protected=[2],gates=[(7,[[0,1]])]),
      dict(name='shared_prereqs',costs=[1,1,1,1,1,1],budget=4,protected=[5],gates=[(5,[[0,1],[2]]),(5,[[0,3],[2,4]]),(3,[[1,3]])]),
    ]
    def oracle(c):
        # High-level semantics; no use of solver rows or auxiliary variables.
        feas=[]
        for x in itertools.product((0,1),repeat=len(c['costs'])):
            if sum(a*b for a,b in zip(x,c['costs']))>c['budget'] or any(not x[i] for i in c['protected']):continue
            route_counts=[sum(all(x[i] for i in route) for route in routes) for _,routes in c['gates']]
            val=sum(v for (v,_),r in zip(c['gates'],route_counts) if r)
            mult=1
            for r in route_counts:mult*=max(1,r)
            feas.append((val,x,mult))
        best=max(z[0] for z in feas); winners=sorted(x for v,x,_ in feas if v==best)
        return best,winners,sum(m for v,_,m in feas if v==best),len(feas)
    def encoding(c):
        n=len(c['costs']); ng=len(c['gates']); N=n+ng+sum(len(r) for _,r in c['gates']); rows=[]; obj=[0]*N
        def add(d,lo):
            a=[0]*N
            for k,v in d.items():a[k]=v
            rows.append((a,lo))
        add({i:-v for i,v in enumerate(c['costs'])},-c['budget'])
        for i in c['protected']:add({i:1},1)
        p=n+ng
        for j,(val,routes) in enumerate(c['gates']):
            y=n+j;obj[y]=val; ids=[]
            for route in routes:
                w=p;p+=1;ids.append(w)
                for i in route:add({i:1,w:-1},0)
            # Exactly one route witness if the gate is selected; positive utilities force all enabled gates at optimum.
            add({**{w:1 for w in ids},y:-1},0);add({**{w:-1 for w in ids},y:1},0)
        return obj,rows
    def write(path,obj,rows):
        def expr(a):return ' '.join(f'{v:+d} x{i+1}' for i,v in enumerate(a) if v) or '0'
        lines=[f'* #variable= {len(obj)} #constraint= {len(rows)}']
        if any(obj):lines.append('min: '+expr([-v for v in obj])+' ;')
        lines += [expr(a)+f' >= {b} ;' for a,b in rows]
        path.write_text('\n'.join(lines)+'\n')
    def native(c,project=True):
        obj,rows=encoding(c); N=len(obj);n=len(c['costs']);calls=0
        def solve(rows,objective):
            nonlocal calls
            calls+=1
            return milp(c=np.array(objective,float),integrality=np.ones(N),bounds=Bounds(0,1),constraints=LinearConstraint(np.array([a for a,b in rows],float),np.array([b for a,b in rows],float),np.inf),options={'time_limit':2.0,'mip_rel_gap':0.0})
        r=solve(rows,[-v for v in obj]); assert r.status==0,r.message
        optimum=round(-r.fun); assert abs(r.fun+optimum)<1e-6
        enum_rows=rows+[(obj,optimum),([-v for v in obj],-optimum)]; projected=[];witnesses=[]
        while True:
            r=solve(enum_rows,[0]*N)
            if r.status==2:break
            assert r.status==0 and len(projected)<256,r.message
            bits=tuple(int(round(v)) for v in r.x); assert all(abs(a-b)<1e-6 for a,b in zip(bits,r.x))
            assert all(sum(a*b for a,b in zip(row,bits))>=lo for row,lo in enum_rows)
            x=bits[:n] if project else bits;assert x not in projected
            projected.append(x);witnesses.append(bits)
            # Blocking row excludes the visible task selection only.
            cut=[-1 if i<len(x) and x[i] else 1 if i<len(x) else 0 for i in range(N)]
            enum_rows.append((cut,1-sum(x)))
        if write_opb and project:
            write(outdir/(c['name']+'_opt.opb'),obj,rows)
            write(outdir/(c['name']+'_exhausted.opb'),[0]*N,enum_rows)
            write(outdir/(c['name']+'_strictly_better.opb'),[0]*N,rows+[(obj,optimum+1)])
        return {'best':optimum,'projected':sorted(projected),'witnesses':sorted(witnesses),'calls':calls,'final_status':int(r.status),'encoding_rows':len(rows),'variables':N,'exhausted_rows':len(enum_rows)}
    rows=[]
    for c in cases:
        expected,t0=timed(oracle,c); got,t1=timed(native,c); all_aux,t2=timed(native,c,False)
        best,winners,multiplicity,feasible=expected
        assert all_aux['best']==best and len(all_aux['projected'])==multiplicity and sorted(set(x[:len(c['costs'])] for x in all_aux['projected']))==winners
        def verify(receipt,context=c):
            b,win,_,_=oracle(context)
            return receipt['scope']==digest(context) and receipt['best']==b and len(receipt['projected'])==len(set(map(tuple,receipt['projected']))) and sorted(map(tuple,receipt['projected']))==win
        receipt={'scope':digest(c),'best':got['best'],'projected':got['projected']};assert verify(receipt)
        muts={}
        for name,patch in [('omitted',{'projected':got['projected'][:-1]}),('duplicate',{'projected':got['projected']+[got['projected'][0]]}),('wrong_value',{'best':best+1}),('wrong_scope',{'scope':'0'*64})]:muts[name]=verify({**receipt,**patch})
        assert not any(muts.values())
        changed=copy.deepcopy(c);changed['gates'][0]=(changed['gates'][0][0]+1,changed['gates'][0][1]);assert not verify(receipt,changed)
        rows.append({'input':c,'scope':digest(c),'oracle_best':best,'oracle_projected':winners,'optimal_auxiliary_assignments':multiplicity,'feasible_portfolios':feasible,'native':got,'native_full_assignment':all_aux,'full_assignment_time':t2,'mutations_accepted':muts,'changed_scope_rejected':True,'oracle_time':t0,'native_time':t1})
    assert any(r['optimal_auxiliary_assignments']>len(r['oracle_projected']) for r in rows)
    return {'cases':rows,'scipy':scipy.__version__,'numpy':np.__version__,'native_proof_tools':{k:shutil.which(k) for k in ['veripb','cake_pb','cakepb','roundingsat','cadical']},'proof_logging_executed':False}

def candidate_b():
    # Node spec: (operation, dependencies, source_value, evidence_revision).
    # Contract exposes both boolean result and lineage hash. Pure deterministic functions only.
    def eval_node(k,spec,values):
        op,ds,x,rev=spec
        if op=='src':v=bool(x)
        elif op=='and':v=all(values[d][0] for d in ds)
        elif op=='or':v=any(values[d][0] for d in ds)
        else:raise ValueError(op)
        return v,digest([k,op,rev,x,[(d,values[d][1]) for d in ds]])
    def compile_graph(g):
        if any(d not in g for s in g.values() for d in s[1]):raise ValueError('dangling')
        order=list(TopologicalSorter({k:s[1] for k,s in g.items()}).static_order()); children={k:[] for k in g}
        for k,s in g.items():
            for d in s[1]:children[d].append(k)
        return order,children
    def full(g,order):
        v={}
        for k in order:v[k]=eval_node(k,g[k],v)
        return v
    def oracle(g):
        # Independent recursive calculation, not dependent on cached values or topo sort.
        @lru_cache(None)
        def node(k):
            op,ds,x,rev=g[k]; sub=[node(d) for d in ds]
            b=bool(x) if op=='src' else (False not in [a[0] for a in sub] if op=='and' else True in [a[0] for a in sub])
            raw=json.dumps([k,op,rev,x,list(zip(ds,[a[1] for a in sub]))],sort_keys=True,separators=(',',':')).encode()
            return b,hashlib.sha256(raw).hexdigest()
        return {k:node(k) for k in g}
    def update(old,new,cache,compiled,truth_only=False):
        # Detect all changed specs, incl changed dependency list, new nodes, revision.
        # For topology changes validate and rebuild graph index. Deleted keys removed.
        topology=old.keys()!=new.keys() or any(old[k][1]!=new[k][1] for k in old.keys()&new.keys())
        order,children=compile_graph(new) if topology else compiled
        dirty={k for k,s in new.items() if old.get(k)!=s}; seeds=len(dirty)
        v={k:a for k,a in cache.items() if k in new}; count=0
        for k in order:
            if k not in dirty:continue
            before=v.get(k);after=eval_node(k,new[k],v);v[k]=after;count+=1
            if before is None or (before[0]!=after[0] if truth_only else before!=after):dirty.update(children[k])
        return v,(order,children),count,seeds,topology
    def graph(kind):
        g={f's{i}':('src',(),int(i%2==0),'r0') for i in range(16)}
        for j in range(16):
            prev=f's{j}'
            for i in range(20):
                k=f'n{j}_{i}';deps=(prev,) if kind=='sparse' else (prev,f's{(j+i+1)%16}')
                g[k]=('and' if i%2 else 'or',deps,None,'r0');prev=k
        g['sink']=('or',tuple(f'n{j}_19' for j in range(16)),None,'r0')
        return g
    records=[]; rejects={}
    for kind in ['sparse','dense']:
        old=graph(kind); compiled=compile_graph(old); cache=full(old,compiled[0]);assert cache==oracle(old)
        variants=[]
        g=copy.deepcopy(old); variants.append(('no_change',g))
        g=copy.deepcopy(g);g['s0']=('src',(),1,'r1');variants.append(('lineage_only',g))
        g=copy.deepcopy(g);g['s0']=('src',(),0,'r2');variants.append(('truth_change',g))
        g=copy.deepcopy(g);g['n0_5']=('or',('n0_4','s3'),None,'r0');variants.append(('edge_add',g))
        g=copy.deepcopy(g);g['n0_5']=('or',('n0_4',),None,'r0');variants.append(('edge_remove',g))
        g=copy.deepcopy(g);g['extra']=('and',('s0','s1'),None,'r0');g['sink']=('or',g['sink'][1]+('extra',),None,'r0');variants.append(('node_add',g))
        g=copy.deepcopy(g);del g['extra'];g['sink']=('or',tuple(d for d in g['sink'][1] if d!='extra'),None,'r0');variants.append(('node_delete',g))
        g=copy.deepcopy(g)
        for k,s in list(g.items()):
            if s[0]=='src':g[k]=(s[0],s[1],1-s[2],'r_all')
        variants.append(('all_sources',g))
        for name,new in variants:
            result,tinc=timed(update,old,new,cache,compiled);v,nextcompiled,count,seeds,topo=result
            # Strong full baseline: reuse compiled order on unchanged topology, rebuild if needed.
            def baseline():
                order=compile_graph(new)[0] if topo else compiled[0];return full(new,order)
            f,tf=timed(baseline);o,to=timed(oracle,new);assert v==f==o
            weak=update(old,new,cache,compiled,True)[0]
            records.append({'family':kind,'case':name,'nodes':len(new),'seeds':seeds,'evaluations':count,'topology_rebuilt':topo,'mismatch_truth_only':sum(weak[k]!=o[k] for k in o),'output_digest':digest(o),'incremental_time':tinc,'full_time':tf,'oracle_time':to})
            old,cache,compiled=new,v,nextcompiled
        for label in ['cycle','dangling']:
            bad=copy.deepcopy(old);bad['n0_0']=('or',('sink' if label=='cycle' else 'missing',),None,'r0')
            try:update(old,bad,cache,compiled);rejects[kind+'_'+label]=False
            except (CycleError,ValueError):rejects[kind+'_'+label]=True
    assert all(rejects.values())
    return {'cases':records,'invalid_graphs_rejected':rejects,'native_baseline':'graphlib.TopologicalSorter + full compiled-order pure evaluator; not native incremental build engine'}

if __name__=='__main__':
    mode=sys.argv[1];path=Path(sys.argv[2]);path.parent.mkdir(parents=True,exist_ok=True)
    data=candidate_a(path.parent,not 'replay' in path.name) if mode=='A' else candidate_b()
    data.update(candidate=mode,python=platform.python_version(),platform=platform.platform(),cpu_s=time.process_time()-start,wall_s=time.perf_counter()-wall,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    print(mode,'cases',len(data['cases']),'CPU',data['cpu_s'],'wall',data['wall_s'])
