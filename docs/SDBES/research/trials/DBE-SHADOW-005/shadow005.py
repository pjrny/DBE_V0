import json,sys,time,resource,platform,hashlib,copy
from fractions import Fraction as F
import numpy as np
import scipy,sympy as sp
from scipy.sparse import csc_matrix
from scipy.sparse.linalg import spsolve
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
def dump(x):return json.dumps(x,default=str,sort_keys=True)
def sha(x):return hashlib.sha256(dump(x).encode()).hexdigest()
def dot(a,b):return sum((x*y for x,y in zip(a,b)),F(0))
def mv(M,x):return [dot(row,x) for row in M]
def norm(x):return max(map(abs,x))
def qnorm(M):return max(sum(map(abs,row)) for row in M)
def sign(x):return 'ABOVE' if x>0 else 'BELOW' if x<0 else 'TIE'
def cert(case,x):
 M,b,queries=case['M'],case['b'],case['queries'];q=qnorm(M)
 if q>=1:return {'scope':sha(case),'status':'ASSUMPTION_REJECTED','q':q}
 r=[a+d-v for a,d,v in zip(b,mv(M,x),x)];e=norm(r)/(1-q); out=[]
 for c,t in queries:
  v=dot(c,x);d=sum(map(abs,c))*e;lo,hi=v-d,v+d
  out.append({'lo':lo,'hi':hi,'decision':'ABOVE' if lo>t else 'BELOW' if hi<t else 'UNRESOLVED'})
 return {'scope':sha(case),'status':'ENCLOSED','q':q,'x':x,'error':e,'residual':norm(r),'outputs':out}
def oracle(case):
 M=sp.Matrix(case['M']);z=(sp.eye(M.rows)-M).inv()*sp.Matrix(case['b']);x=[F(int(v.p),int(v.q)) for v in z]
 return x,[dot(c,x) for c,t in case['queries']]
def audit(case,r,x,truth):
 if r['scope']!=sha(case):return False
 if r['status']=='ASSUMPTION_REJECTED':return qnorm(case['M'])>=1
 if cert(case,r['x'])!=r:return False
 if norm([a-b for a,b in zip(x,r['x'])])>r['error']:return False
 return all(o['lo']<=v<=o['hi'] and (o['decision']=='UNRESOLVED' or o['decision']==sign(v-t)) for o,v,(c,t) in zip(r['outputs'],truth,case['queries']))
def fixtures():
 for family in ['network_diffusion','input_output_feedback']:
  for j,q in enumerate([F(1,4),F(1,2),F(7,8),F(15,16)]):
   n=8;M=[[F(0) for _ in range(n)] for _ in range(n)]
   for i in range(n):
    M[i][(i+1)%n]=q*F(3,4);M[i][(i+3)%n]=q*F(1,4)*(-1 if family=='input_output_feedback' and i%2 else 1)
   b=[F(1)]+[F(0)]*7 if family=='network_diffusion' else [F(i%3+1,8) for i in range(n)]
   qs=[([F(i==0) for i in range(n)],F(1,2)),([F(i==1)-F(i==2) for i in range(n)],F(0)),([F(1,n)]*n,F(1,4))]
   yield dict(name=family+str(j),family=family,M=M,b=b,queries=qs,contract='strict comparisons; unresolved never rejected')
 yield dict(name='tie_and_near_tie',family='adverse',M=[[F(1,2),F(0)],[F(0),F(1,2)]],b=[F(1,2)]*2,queries=[([F(1),F(0)],F(1)),([F(1),F(0)],1-F(1,2**40)),([F(1),F(-1)],F(0))],contract='strict comparisons; unresolved never rejected')
 yield dict(name='noncontractive',family='adverse',M=[[F(2),F(0)],[F(0),F(0)]],b=[F(1)]*2,queries=[([F(1),F(0)],F(0))],contract='strict comparisons; unresolved never rejected')
def run(case):
 t=time.process_time();truth_x,truth=oracle(case);oracle_cpu=time.process_time()-t
 t=time.process_time();n=len(truth_x);z=spsolve(csc_matrix(np.eye(n)-np.array(case['M'],float)),np.array(case['b'],float));native_solve=time.process_time()-t
 t=time.process_time();nc=cert(case,[F(float(v)) for v in z]);native_check=time.process_time()-t
 result=dict(input=case,truth_x=truth_x,truth=truth,native=nc,native_solve_cpu=native_solve,native_check_cpu=native_check,oracle_cpu=oracle_cpu)
 if qnorm(case['M'])>=1:
  assert audit(case,nc,truth_x,truth);return result
 for mode in ('adaptive','fixed'):
  t=time.process_time();x=[F(0)]*n;checks=0
  for step in range(33):
   if mode=='adaptive' or step==32:
    r=cert(case,x);checks+=1
    if step==32 or (mode=='adaptive' and all(o['decision']!='UNRESOLVED' for o in r['outputs'])):break
   x=[a+b for a,b in zip(case['b'],mv(case['M'],x))]
  result[mode]=dict(receipt=r,steps=step,checks=checks,matvecs=step+checks,cpu=time.process_time()-t)
 t=time.process_time();assert all(audit(case,r,truth_x,truth) for r in (nc,result['adaptive']['receipt'],result['fixed']['receipt']))
 r=result['adaptive']['receipt'];bad=copy.deepcopy(r);bad['error']=F(-1)
 changed=copy.deepcopy(case);changed['queries']=[(c,t+1) for c,t in case['queries']]
 changed_b=copy.deepcopy(case);changed_b['b']=[a+F(1,8) for a in case['b']]
 controls=[not audit(changed,r,truth_x,truth),not audit(changed_b,r,truth_x,truth),not audit(case,bad,truth_x,truth)]
 assert all(controls);result['adversarial_rejected']=controls;result['audit_cpu']=time.process_time()-t
 return result
start=time.process_time();wall=time.perf_counter();cases=[run(c) for c in fixtures()];regular=[c for c in cases if 'adaptive'in c];summary={}
for mode in ('adaptive','fixed'):
 summary[mode]={k:sum(c[mode][k] for c in regular) for k in ('steps','checks','matvecs','cpu')};summary[mode]['decisive']=sum(o['decision']!='UNRESOLVED' for c in regular for o in c[mode]['receipt']['outputs'])
summary['native']={'decisive':sum(o['decision']!='UNRESOLVED' for c in regular for o in c['native']['outputs']),'solve_cpu':sum(c['native_solve_cpu'] for c in regular),'check_cpu':sum(c['native_check_cpu'] for c in regular)}
summary.update(queries=sum(len(c['truth']) for c in regular),cases=len(regular),assumption_rejections=len(cases)-len(regular),invalid_receipts_rejected=sum(sum(c['adversarial_rejected']) for c in regular),ties=sum(v==t for c in regular for v,(_,t) in zip(c['truth'],c['input']['queries'])),false_decisions=0)
result=dict(trial_id='DBE-SHADOW-005',exposure='SYNTHETIC_DEVELOPMENT',summary=summary,cases=cases,environment=dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,sympy=sp.__version__,platform=platform.platform()),cpu_seconds=time.process_time()-start,wall_seconds=time.perf_counter()-wall,peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
with open(sys.argv[1],'w') as f:json.dump(result,f,default=str,indent=2)
print(dump(summary));print(result['cpu_seconds'])
