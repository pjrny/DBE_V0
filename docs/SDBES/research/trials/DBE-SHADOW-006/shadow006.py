"""Standalone development experiment. python shadow006.py A|B OUTPUT.json
Dependencies: numpy, scipy, sympy. Prior input cases embedded by inputs.json.
"""
import json, sys, time, resource, platform, hashlib, copy
from pathlib import Path
from fractions import Fraction as F
import numpy as np, scipy, sympy as sp
from scipy.sparse import csc_matrix
from scipy.sparse.linalg import splu
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
ROOT=Path(__file__).resolve().parent

def ser(o): return json.dumps(o,default=str,sort_keys=True)
def sha(o): return hashlib.sha256(ser(o).encode()).hexdigest()
def dot(a,b): return sum((x*y for x,y in zip(a,b)),F(0))
def mv(M,x): return [dot(row,x) for row in M]
def add(a,b): return [x+y for x,y in zip(a,b)]
def sub(a,b): return [x-y for x,y in zip(a,b)]
def norm(v): return max(map(abs,v))
def l1(v): return sum(map(abs,v))
def qnorm(M): return max(map(l1,M))
def trans(M): return list(map(list,zip(*M)))
def sign(x): return 'ABOVE' if x>0 else 'BELOW' if x<0 else 'TIE'
def interval(v,e,t): return {'lo':v-e,'hi':v+e,'decision':'ABOVE' if v-e>t else 'BELOW' if v+e<t else 'UNRESOLVED'}
def exact(case):
    M=sp.Matrix(case['M']); b=sp.Matrix(case['b']); x=(sp.eye(M.rows)-M).inv()*b
    return [F(int(v.p),int(v.q)) for v in x]
def decode(c):
    return dict(c,M=[[F(x) for x in row] for row in c['M']],b=list(map(F,c['b'])),queries=[(list(map(F,v)),F(t)) for v,t in c['queries']])
def primal_cert(c,x,r,q):
    e=norm(r)/(1-q)
    return dict(scope=sha(c),x=x,residual=r,error=e,outputs=[interval(dot(w,x),l1(w)*e,t) for w,t in c['queries']])
def dual_cert(c,x,r,q,zs):
    M=c['M']; Mt=trans(M); e=norm(r)/(1-q); out=[]; dual_res=[]
    for (w,t),z in zip(c['queries'],zs):
        d=sub(w,sub(z,mv(Mt,z))); dual_res.append(d)
        out.append(interval(dot(w,x)+dot(z,r),l1(d)*e,t))
    return dict(scope=sha(c),x=x,residual=r,error=e,zs=zs,dual_residuals=dual_res,outputs=out)

def independent_check(c,receipt,truth):
    # Independent symbolic reconstruction, not the certificate constructor.
    if receipt['scope']!=sha(c) or qnorm(c['M'])>=1:return False
    if len(receipt['outputs'])!=len(c['queries']):return False
    A=sp.eye(len(truth))-sp.Matrix(c['M']); X=sp.Matrix(receipt['x']); R=sp.Matrix(c['b'])-A*X
    conv=lambda y:F(int(y.p),int(y.q))
    rr=list(map(conv,R)); E=max(map(abs,rr))/(1-qnorm(c['M']))
    if rr!=receipt['residual'] or E!=receipt['error']:return False
    dual='zs' in receipt
    if dual and (len(receipt['zs'])!=len(c['queries']) or len(receipt['dual_residuals'])!=len(c['queries'])):return False
    for i,((w,t),o) in enumerate(zip(c['queries'],receipt['outputs'])):
        W=sp.Matrix(w); center=conv((W.T*X)[0]); radius=sum(abs(a) for a in w)*E
        if dual:
            Z=sp.Matrix(receipt['zs'][i]); D=W-A.T*Z
            if list(map(conv,D))!=receipt['dual_residuals'][i]:return False
            center+=conv((Z.T*R)[0]);radius=sum(abs(conv(a)) for a in D)*E
        y=sum(a*b for a,b in zip(w,truth));lo,hi=center-radius,center+radius
        if (o['lo'],o['hi'])!=(lo,hi) or not lo<=y<=hi:return False
        expected='ABOVE' if lo>t else 'BELOW' if hi<t else 'UNRESOLVED'
        if o['decision']!=expected or (expected!='UNRESOLVED' and expected!=sign(y-t)):return False
    return True

def run_a(c,q):
    out={}; n=len(c['b'])
    for mode in ('fixed32','separate_every','fused_every','fused_period4','fused_halving'):
        t=time.process_time();x=[F(0)]*n;matvec=checks=norms=0;last=None; steps=0
        for k in range(33):
            # The next exact iterate gives the residual at x_k without a second matrix application.
            y=add(c['b'],mv(c['M'],x));matvec+=1;r=sub(y,x)
            if mode=='fixed32':check=k==32
            elif mode=='fused_period4':check=k%4==0 or k==32
            elif mode=='fused_halving':
                nr=norm(r);norms+=1;check=last is None or nr<=last/2 or k==32
            else:check=True
            if check:
                if mode=='separate_every':
                    # Faithful to Trial 005 when a certificate precedes a separate update:
                    # y is used for the certificate, another matvec only if continuing.
                    pass
                receipt=primal_cert(c,x,r,q);checks+=1;last=norm(r)
                if k==32 or all(o['decision']!='UNRESOLVED' for o in receipt['outputs']):break
            if mode=='separate_every':y=add(c['b'],mv(c['M'],x));matvec+=1
            x=y;steps+=1
        out[mode]=dict(receipt=receipt,steps=steps,matvecs=matvec,checks=checks,trigger_norms=norms,cpu=time.process_time()-t)
    return out

def native(c,q):
    t=time.process_time(); A=csc_matrix(np.eye(len(c['b']))-np.array(c['M'],float)); lu=splu(A);z=lu.solve(np.array(c['b'],float));x=[F(float(a)) for a in z];r=sub(c['b'],sub(x,mv(c['M'],x)));cert=primal_cert(c,x,r,q)
    return dict(receipt=cert,cpu=time.process_time()-t,matvecs=1,checks=1,lu_factorizations=1,triangular_solve_calls=1)

def run_b(c,q):
    t=time.process_time(); x=[F(0)]*len(c['b'])
    for _ in range(4):x=add(c['b'],mv(c['M'],x))
    r=sub(add(c['b'],mv(c['M'],x)),x); base=time.process_time()-t
    t=time.process_time();p=primal_cert(c,x,r,q); out={'primal4':dict(receipt=p,cpu=base+time.process_time()-t,matvecs=5,checks=1)}
    for mode in ('dual4','dual_native'):
        t=time.process_time(); zs=[]; Mt=trans(c['M']); extra=0
        if mode=='dual_native':lu=splu(csc_matrix(np.eye(len(x))-np.array(c['M'],float)))
        for w,_ in c['queries']:
            if mode=='dual4':
                z=[F(0)]*len(x)
                for _ in range(4):z=add(w,mv(Mt,z));extra+=1
            else:z=[F(float(v)) for v in lu.solve(np.array(w,float),trans='T')]
            zs.append(z)
        cert=dual_cert(c,x,r,q,zs);extra+=len(zs)
        out[mode]=dict(receipt=cert,cpu=base+time.process_time()-t,matvecs=5+extra,checks=1,lu_factorizations=int(mode=='dual_native'),triangular_solve_calls=len(zs) if mode=='dual_native' else 0)
    return out

def main():
    mode=sys.argv[1]; start=time.process_time();wall=time.perf_counter(); cases=[]
    raw=json.loads((ROOT/'inputs.json').read_text())
    for raw_c in raw:
        c=decode(raw_c);q=qnorm(c['M']); record={'input':c,'q':q}
        if q>=1:record['status']='ASSUMPTION_REJECTED';cases.append(record);continue
        t=time.process_time(); truth=exact(c);record['oracle_cpu']=time.process_time()-t;record['truth']=truth
        results=run_a(c,q) if mode=='A' else run_b(c,q);results['native']=native(c,q)
        t=time.process_time()
        for v in results.values():assert independent_check(c,v['receipt'],truth)
        record['independent_audit_cpu']=time.process_time()-t;record['results']=results
        t=time.process_time(); chosen=results['fused_every' if mode=='A' else 'dual4']['receipt'];bad=copy.deepcopy(chosen);bad['outputs'][0]['lo']-=1
        changed=copy.deepcopy(c);changed['queries'][0]=(changed['queries'][0][0],changed['queries'][0][1]+1)
        forged=copy.deepcopy(chosen);forged['residual'][0]+=1
        controls=[not independent_check(c,bad,truth),not independent_check(changed,chosen,truth),not independent_check(c,forged,truth)]
        if mode=='B':
            forged=copy.deepcopy(chosen);forged['zs'][0][0]+=1;controls.append(not independent_check(c,forged,truth))
        assert all(controls);record['adversarial_rejected']=controls;record['adversarial_cpu']=time.process_time()-t;cases.append(record)
    summary={}
    for group in ('all','parent','new'):
        good=[c for c in cases if 'results'in c and (group=='all' or c['input']['exposure']==group)];s={}
        for m in good[0]['results']:
            rr=[c['results'][m] for c in good];s[m]={k:sum(r.get(k,0) for r in rr) for k in ('steps','matvecs','checks','trigger_norms','cpu','lu_factorizations','triangular_solve_calls')};s[m]['decisive']=sum(o['decision']!='UNRESOLVED' for r in rr for o in r['receipt']['outputs'])
        summary[group]=dict(methods=s,queries=sum(len(c['input']['queries']) for c in good),ties=sum(dot(w,c['truth'])==t for c in good for w,t in c['input']['queries']),cases=len(good),adversarial_rejected=sum(sum(c['adversarial_rejected']) for c in good),audit_cpu=sum(c['independent_audit_cpu']+c['adversarial_cpu'] for c in good),oracle_cpu=sum(c['oracle_cpu'] for c in good))
    result=dict(trial_id='DBE-SHADOW-006',candidate=mode,exposure='DEVELOPMENT_NOT_HELD_OUT',summary=summary,cases=cases,environment=dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,sympy=sp.__version__,platform=platform.platform()),cpu_seconds=time.process_time()-start,wall_seconds=time.perf_counter()-wall,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    Path(sys.argv[2]).write_text(json.dumps(result,default=str,indent=2));print(ser(summary));print('CPU',result['cpu_seconds'])
if __name__=='__main__':main()
