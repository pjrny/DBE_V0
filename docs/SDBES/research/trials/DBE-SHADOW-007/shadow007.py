"""Deterministic development tests; no DBE imports or writes. Run with OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python shadow007.py A A.json (or B B.json)."""
import os,sys,json,time,hashlib,platform,resource,copy
from fractions import Fraction as F
import numpy as np
import scipy
from scipy.sparse import csr_matrix, diags
from scipy.sparse.linalg import splu,cg,LinearOperator
Q=int(os.environ.get("DBE_Q",str(2**44))); DEN=97; T=10**8; OFFSETS=[-100000,-100,-1,0,1,100,100000]; LIM=2**63-1

def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def jwrite(p,x):
    with open(p,'w') as f: json.dump(x,f,indent=2,sort_keys=True)
def cpu(): return time.process_time()
def maxabs(a): return int(np.max(np.abs(a))) if a.size else 0
def safe(*factors):
    v=1
    for x in factors: v*=int(x)
    assert v<=LIM, ('int64 overflow risk',v)
def decision(center,rad,den,tnum):
    # integer endpoints of interval; threshold tnum/(DEN*T)
    d=den; td=DEN*T
    return 1 if (int(center)-int(rad))*td>int(tnum)*d else -1 if (int(center)+int(rad))*td<int(tnum)*d else 0

def gen():
    rng=np.random.default_rng(712026)
    data=[]
    for family,side in [('grid_diffusion',12),('network_flow',24)]:
        n=side**2; edges=[]
        for i in range(n):
            if family=='grid_diffusion':
                if i%side<side-1: edges.append([i,i+1,int(rng.integers(1,4))])
                if i//side<side-1: edges.append([i,i+side,int(rng.integers(1,4))])
            else:
                edges.append([i,(i+1)%n,int(rng.integers(1,4))]); edges.append([i,(i+side)%n,int(rng.integers(1,4))])
        anchor=rng.integers(1,4,size=n,dtype=np.int64); p=rng.integers(-388,389,size=(n,64),dtype=np.int64)
        w=np.zeros((n,32),dtype=np.int64)
        for k in range(32):
            ix=rng.choice(n,8,replace=False); w[ix,k]=rng.choice([-2,-1,1,2],8)
        data.append(dict(family=family,n=n,edges=edges,anchor=anchor.tolist(),p=p.tolist(),w=w.tolist()))
    return data

def setup(inp):
    n=inp['n']; edges=inp['edges']; anchor=np.array(inp['anchor'],dtype=np.int64); P=np.array(inp['p'],dtype=np.int64); W=np.array(inp['w'],dtype=np.int64)
    ii=[];jj=[];vv=[];diag=anchor.copy()
    for i,j,c in edges:
        diag[i]+=c;diag[j]+=c;ii.extend([i,j]);jj.extend([j,i]);vv.extend([-c,-c])
    A=csr_matrix((vv+diag.tolist(),(ii+list(range(n)),jj+list(range(n)))),shape=(n,n),dtype=np.int64)
    # Independent manufactured oracle uses edge fluxes rather than CSR multiplication.
    B=anchor[:,None]*P
    for i,j,c in edges:
        flux=c*(P[i]-P[j]);B[i]+=flux;B[j]-=flux
    assert np.array_equal(A@P,B)
    alpha=int(min(anchor)); assert alpha>0
    rowsum=int(np.max(np.asarray(abs(A).sum(axis=1))))
    return A,B,W,P,alpha,rowsum

def certify(A,B,W,P,alpha,rowsum,method,X):
    n,k=B.shape; m=W.shape[1]
    maxX=maxabs(X); safe(rowsum,maxX,DEN); safe(Q,maxabs(B)); assert rowsum*maxX*DEN+Q*maxabs(B)<=LIM
    # Bound each dot product by max other operand times the vector 1-norm.
    safe(n,maxX)
    if method=='adjoint_lu': safe(int(np.max(np.sum(abs(X),axis=0))),maxabs(B))
    else: safe(int(np.max(np.sum(abs(W),axis=0))),maxX)
    if method=='adjoint_lu':
        safe(Q,maxabs(W)); assert rowsum*maxX+Q*maxabs(W)<=LIM
        D=Q*W-A.T@X; safe(n,maxabs(D)); dnorm=np.sum(abs(D),axis=0)
        c=X.T@B
        # radius denominator 97 Q alpha, center scaled by alpha
        norms=np.max(abs(B),axis=0); r=[[int(dnorm[i])*int(norms[j]) for j in range(k)] for i in range(m)]
        centers=[[int(c[i,j])*alpha for j in range(k)] for i in range(m)]
    else:
        R=Q*B-DEN*(A@X); rnorm=np.max(abs(R),axis=0); wnorm=np.sum(abs(W),axis=0); c=W.T@X
        r=[[int(wnorm[i])*int(rnorm[j]) for j in range(k)] for i in range(m)]
        centers=[[int(c[i,j])*DEN*alpha for j in range(k)] for i in range(m)]
    den=DEN*Q*alpha
    truth=W.T@P; out=[]; wrong=0; intervals_ok=0
    for i in range(m):
        for j in range(k):
            c0=centers[i][j];r0=r[i][j]; v=int(truth[i,j]);
            # Independently check the interval contains exact manufactured rational value.
            assert (c0-r0)*DEN<=v*den<=(c0+r0)*DEN
            intervals_ok+=1
            for offset in OFFSETS:
                t=v*T+offset; s=decision(c0,r0,den,t); expected=(offset<0)-(offset>0)
                wrong+=bool(s and s!=expected);out.append(s)
    assert wrong==0
    return dict(decisions=out,certified=sum(x!=0 for x in out),queries=len(out),intervals_checked=intervals_ok,wrong=wrong,offsets=OFFSETS,certified_by_offset={str(o):sum(x!=0 for x in out[i::len(OFFSETS)]) for i,o in enumerate(OFFSETS)},interval_hash=digest([centers,r,den]),max_radius=max(max(x) for x in r),radius_den=den)

def bench_A():
    inputs=gen(); jwrite('inputs.json',inputs); rows=[]; start=cpu()
    for inp in inputs:
        A,Ball,Wall,Pall,alpha,rs=setup(inp); Af=A.astype(float).tocsc(); n=A.shape[0]
        for k,m in [(1,1),(8,1),(64,1),(64,8),(64,32),(1,32)]:
            B=Ball[:,:k].copy();W=Wall[:,:m].copy();P=Pall[:,:k].copy()
            for method in ['primal_lu','adjoint_lu','primal_cg']:
                times=[]; result=None; info=[]
                for rep in range(3):
                    t=cpu(); tw=time.perf_counter(); counts=[]
                    if method=='primal_lu':
                        lu=splu(Af); Xf=lu.solve(B.astype(float)/DEN); solves=k; fact=1
                    elif method=='adjoint_lu':
                        lu=splu(Af); Xf=lu.solve(W.astype(float),trans='T'); solves=m;fact=1
                    else:
                        D=Af.diagonal(); pre=LinearOperator(Af.shape,matvec=lambda x:x/D); cols=[];fact=0;solves=k
                        for j in range(k):
                            ct=[0]
                            def cb(x):ct[0]+=1
                            x,flag=cg(Af,B[:,j].astype(float)/DEN,M=pre,rtol=1e-12,atol=0,maxiter=4*n,callback=cb); cols.append(x);counts.append(ct[0]); assert flag==0
                        Xf=np.column_stack(cols)
                    setupsolve=cpu()-t; setupwall=time.perf_counter()-tw; X=np.rint(Xf*Q).astype(np.int64); t2=cpu(); tw2=time.perf_counter(); rr=certify(A,B,W,P,alpha,rs,method,X); cert=cpu()-t2
                    # Includes factor/preconditioner setup, solve, quantization, exact residual and oracle check.
                    times.append(dict(setup_solve_cpu=setupsolve,certificate_and_oracle_cpu=cert,total_cpu=cpu()-t,setup_solve_wall=setupwall,certificate_and_oracle_wall=time.perf_counter()-tw2,total_wall=time.perf_counter()-tw));
                    if result is None: result=rr
                    else: assert result==rr
                rows.append(dict(family=inp['family'],n=n,nnz=A.nnz,alpha=alpha,rhs=k,consumers=m,method=method,factorizations=fact,solved_vectors=solves,cg_iterations=sum(counts),**result,timings=times,median_total_cpu=float(np.median([x['total_cpu'] for x in times])),median_total_wall=float(np.median([x['total_wall'] for x in times]))))
    return dict(rows=rows,inner_cpu=cpu()-start,quantization_denominator=Q,coverage='12 workload shapes, 3 methods, 3 timing repetitions; thresholds include exact ties and offsets; synthetic manufactured oracle; no held-out cases')

# B: independent exact 3x3 consumer scope checker. No reliance on a hash alone.
def matvec(A,x):return [sum(F(a)*b for a,b in zip(row,x)) for row in A]
def dot(x,y):return sum((F(a)*F(b) for a,b in zip(x,y)),F(0))
def solve(A,b):
    M=[[F(a) for a in row]+[F(v)] for row,v in zip(A,b)];n=len(b)
    for i in range(n):
        j=next(j for j in range(i,n) if M[j][i]);M[i],M[j]=M[j],M[i];p=M[i][i];M[i]=[v/p for v in M[i]]
        for j in range(n):
            if j!=i:
                p=M[j][i];M[j]=[u-p*v for u,v in zip(M[j],M[i])]
    return [r[-1] for r in M]
def bounds(scope,z):
    A=scope['A'];w=scope['w'];b=scope['b']; n=len(b); assert len(z)==len(w)==len(A)==n and all(len(r)==n for r in A)
    alpha=min(abs(row[i])-sum(abs(a) for j,a in enumerate(row) if j!=i) for i,row in enumerate(A));assert alpha>0
    d=[F(w[i])-sum(F(A[j][i])*z[j] for j in range(n)) for i in range(n)]
    c=dot(z,b); r=sum(abs(x) for x in d)*max(map(abs,b))/alpha
    return c,r,alpha

def make(scope,z):
    c,r,a=bounds(scope,z);t=F(scope['threshold']);sign=1 if c-r>t else -1 if c+r<t else 0
    return dict(scope_hash=digest(scope),z=[str(x) for x in z],center=str(c),radius=str(r),alpha=a,sign=sign)
def check(scope,rec):
    try:
        if rec['scope_hash']!=digest(scope) or scope['objective']!='strict_above':return False
        return make(scope,[F(x) for x in rec['z']])==rec
    except (ValueError,AssertionError,ZeroDivisionError,KeyError,TypeError):return False

def bench_B():
    base=dict(A=[[4,-1,0],[-1,4,-1],[0,-1,3]],w=[1,0,0],b=[4,2,-1],threshold='1',units='dimensionless',phase='development',objective='strict_above',consumer_revision='v1')
    z=solve(list(map(list,zip(*base['A']))),base['w']);receipt=make(base,z); assert check(base,receipt)
    cases=[]
    def record(label,s,r,expect):
        valid=check(s,r);assert valid==expect; truth=dot(s['w'],solve(s['A'],s['b'])) if s['A']!=[[0,0,0],[0,0,0],[0,0,0]] else None
        if valid and truth is not None:
            c=F(r['center']);rad=F(r['radius']);assert c-rad<=truth<=c+rad
            t=F(s['threshold']); actual=(truth>t)-(truth<t);assert not r['sign'] or r['sign']==actual
        cases.append(dict(label=label,scope=s,receipt=r,accepted=valid,expected=expect,oracle=str(truth)))
    record('original',base,receipt,True)
    for field,value in [('A',[[8,-1,0],[-1,4,-1],[0,-1,3]]),('w',[-1,0,0]),('b',[-4,-2,1]),('threshold','2'),('units','different'),('phase','applied'),('objective','strict_below'),('consumer_revision','v2')]:
        s=copy.deepcopy(base);s[field]=value
        record('stale_'+field,s,receipt,False)
        # Rehash is not sufficient when numerical claims changed. Metadata-only
        # changes need authorization outside this arithmetic checker, so do not claim hash authenticates identity.
        if field in ['A','w','b','threshold']:
            r=copy.deepcopy(receipt);r['scope_hash']=digest(s);record('rehash_'+field,s,r,False)
        if field in ['A','w','b','threshold']:
            record('recertified_'+field,s,make(s,z),True)
    for field,value in [('center','999'),('radius','-1'),('alpha',99),('sign',-receipt['sign'] if receipt['sign'] else 1),('z',['0','0','0']),('z',['0'])]:
        r=copy.deepcopy(receipt);r[field]=value;record('tamper_'+field,base,r,False)
    # Scope hash authenticates no external approval: intentionally demonstrate limitation.
    s=copy.deepcopy(base);s['phase']='applied';r=copy.deepcopy(receipt);r['scope_hash']=digest(s);record('self_asserted_phase_mathematically_valid_not_authorized',s,r,True)
    return dict(cases=cases,invalid_rejected=sum(not x['accepted'] for x in cases),valid_accepted=sum(x['accepted'] for x in cases),base_truth=str(dot(base['w'],solve(base['A'],base['b']))),limitation='Arithmetic checker does not establish provenance authenticity, physical units or phase authorization; external trusted scope required.')
if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CPU,(55,56));start=cpu();wall=time.perf_counter(); part=sys.argv[1]; result=bench_A() if part=='A' else bench_B();result.update(part=part,python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,platform=platform.platform(),process_cpu_before_serialization=cpu()-start,wall_before_serialization=time.perf_counter()-wall,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss);jwrite(sys.argv[2],result)
