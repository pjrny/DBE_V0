"""Bounded low-rank update vs native refactor, exact integer residual certificate.
All fixtures development-exposed; no DBE runtime imports or network.
"""
import json, sys, time, resource, platform, hashlib
from fractions import Fraction as F
import numpy as np
import scipy
from scipy import sparse, linalg
from scipy.sparse.linalg import splu
S=2**32; D=7
METHODS=['woodbury','sparse_lu','dense_cholesky']
def tick(): return time.process_time_ns()
def base(n):
    a=np.eye(n,dtype=np.int64)*3
    # Sparse ring with extra deterministic nonlocal edges. Strict DD margin 3.
    for i in range(n):
        for j,w in [((i+1)%n,3),((i+17)%n,1)]:
            a[i,i]+=w; a[j,j]+=w; a[i,j]-=w; a[j,i]-=w
    return a

def fixture(n,rank,nrhs):
    rng=np.random.default_rng(880000+n*100+rank*10+nrhs)
    a=base(n); revisions=[]
    for rev in range(5):
        # Disjoint revision endpoints, rank-one edge changes; remove at most existing weight.
        ids=rng.choice(n,size=rank,replace=False); u=np.zeros((n,rank),dtype=np.int64); v=u.copy();
        for k,i in enumerate(ids):
            j=(i+1)%n; u[i,k]=1;u[j,k]=-1;v[:,k]=u[:,k]*(-2 if rev%2 else 2)
        bmat=a+u@v.T
        truth=rng.integers(-20,21,size=(n,nrhs),dtype=np.int64)
        rhs=bmat@truth # actual x=truth/7, exact independently manufactured oracle
        coords=rng.choice(n,size=8,replace=False)
        revisions.append((u,v,bmat,rhs,truth,coords))
    return a,revisions

def certificate(mat,rhs,x):
    # Exact integer residual of dyadic candidate; no floating error estimate.
    # Guard before integer operations: maximum row sum times max abs candidate.
    m=int(np.max(np.sum(np.abs(mat),axis=1))); bmax=int(np.max(np.abs(rhs)))
    margin=int(np.min(2*np.diag(mat)-np.sum(np.abs(mat),axis=1)))
    if margin<=0 or not np.all(np.isfinite(x)) or np.max(np.abs(x))>1000: return None
    q=np.rint(x*S).astype(np.int64)
    if D*m*int(np.max(np.abs(q)))+S*bmax>=2**62: return None
    residual=S*rhs-D*(sparse.csr_matrix(mat)@q)
    rad=np.max(np.abs(residual),axis=0)
    # |x-q/S| <= rad/(D*S*margin), from strict row diagonal dominance.
    return q,rad,margin

def decisions(cert,truth,coords):
    # Thresholds (2*truth + delta)/(2*D), delta=-1,0,+1.
    # All methods receive identical predeclared thresholds; candidate does not see oracle x.
    q,rad,margin=cert; out=[]; worst=0
    for j in range(truth.shape[1]):
        # Independent exact oracle check for entire state, integer arithmetic.
        for i in range(truth.shape[0]):
            assert abs(D*int(q[i,j])-S*int(truth[i,j]))*margin<=int(rad[j])
        for i in coords:
            for delta in [-1,0,1]:
                threshold=2*int(truth[i,j])+delta
                diff=(2*D*int(q[i,j])-S*threshold)*margin
                bound=2*int(rad[j]); actual=-delta
                pred=1 if diff>bound else -1 if diff < -bound else 0
                assert pred==0 or pred==actual
                out.append(pred)
    return out

def evaluate(a,revs,method):
    start=tick(); setup=0; solve=0; cert_time=0; oracle=0; decisions_all=[]; factors=0; solved=0; small=0; radii=[]
    t=tick()
    if method=='woodbury': fac=splu(sparse.csc_matrix(a,dtype=float)); factors+=1
    setup+=tick()-t
    for u,v,m,b,truth,coords in revs:
        t=tick(); bf=b.astype(float)/D
        if method=='woodbury':
            W=fac.solve(u.astype(float)); Y=fac.solve(bf); solved+=u.shape[1]+b.shape[1]
            K=np.eye(u.shape[1])+v.T@W; x=Y-W@linalg.solve(K,v.T@Y); small+=1
        elif method=='sparse_lu':
            f=splu(sparse.csc_matrix(m,dtype=float)); factors+=1; x=f.solve(bf); solved+=b.shape[1]
        else:
            f=linalg.cho_factor(m.astype(float)); factors+=1; x=linalg.cho_solve(f,bf); solved+=b.shape[1]
        solve+=tick()-t
        t=tick(); c=certificate(m,b,x); cert_time+=tick()-t
        assert c is not None
        t=tick(); decisions_all+=decisions(c,truth,coords); oracle+=tick()-t
        radii.append(int(np.max(c[1])))
    total=tick()-start
    return dict(factors=factors,solved_vectors=solved,small_systems=small,queries=len(decisions_all),certified=sum(x!=0 for x in decisions_all),ties=decisions_all.count(0),decisions_sha256=hashlib.sha256(bytes(x+1 for x in decisions_all)).hexdigest(),max_residual_numerator=max(radii),setup_cpu_ns=setup,solve_cpu_ns=solve,certificate_cpu_ns=cert_time,oracle_cpu_ns=oracle,total_cpu_ns=total)

def stress():
    # Exact rational certificate for a cancellation stress case. A=diag(1,2^54),
    # B=diag(1+2^54,2^54), b=(2^54,2^54). Float update may cancel.
    k=2**54; a=np.diag([1.,float(k)]); u=np.array([float(k),0]); v=np.array([1.,0]); b=np.array([float(k),float(k)])
    y=np.linalg.solve(a,b); w=np.linalg.solve(a,u); sm=y-w*((v@y)/(1+v@w)); native=np.linalg.solve(a+np.outer(u,v),b)
    truth=[F(k,k+1),F(1)]; margin=k
    def check(x):
        z=[F(float(t)) for t in x]; r=max(abs(F(k)-(k+1)*z[0]),abs(F(k)-k*z[1])); rad=r/margin
        assert all(abs(t-p)<=rad for t,p in zip(truth,z))
        return {'x':[float(t) for t in z],'radius':str(rad),'decision_x0_above_half':str(z[0]-rad>F(1,2)), 'strictly_certified':bool(z[0]-rad>F(1,2))}
    # Singular revision and SPD not diagonally dominant: must not issue DD certificate.
    singular=np.diag([0,1]); nond=np.array([[1,2],[2,5]])
    return dict(naive=check(sm),native=check(native),truth=[str(t) for t in truth],singular_guard=certificate(singular,np.ones((2,1),dtype=np.int64),np.ones((2,1))) is None,non_dd_guard=certificate(nond,np.ones((2,1),dtype=np.int64),np.ones((2,1))) is None,non_dd_determinant=1)

def main(path):
    t=tick(); rows=[]; seed_specs=[]
    for n in [48,192,384]:
        for rank in [1,8]:
            for nrhs in [1,16]:
                start=tick(); a,revs=fixture(n,rank,nrhs); gen=tick()-start
                record={'n':n,'rank':rank,'rhs':nrhs,'revisions':5,'fixture_cpu_ns':gen,'methods':{}}
                for method in METHODS: record['methods'][method]=evaluate(a,revs,method)
                assert len({x['decisions_sha256'] for x in record['methods'].values()})==1
                assert all(x['certified']==5*nrhs*8*2 for x in record['methods'].values())
                rows.append(record)
    st=stress(); assert not st['naive']['strictly_certified'] and st['native']['strictly_certified'] and st['singular_guard'] and st['non_dd_guard']
    data={'rows':rows,'stress':st,'cpu_s':(tick()-t)/1e9,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'environment':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__},'scope':'deterministic synthetic development; fixed base, five independent rank updates per workload; no cumulative revisions; exact oracle and certificate, no proof assistant'}
    with open(path,'w') as f: json.dump(data,f,indent=2)
if __name__=='__main__':main(sys.argv[1])
