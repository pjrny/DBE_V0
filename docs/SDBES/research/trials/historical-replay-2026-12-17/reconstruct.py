"""New minimal fixtures, NOT original trials. Source: 004 manifest and 008 review plus prior reports."""
import itertools as it,json,sys,time,resource
start=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(60,60))
mode=sys.argv[1]
def enum(n):return list(it.product((0,1),repeat=n))
def optimum(rows):
 v=max(s for _,s in rows);return v,sorted(x for x,s in rows if s==v)
if mode=='002A':
 cases=[]
 for values in [(4,4,7,2),(4,5,7,2),(2,2,3,8)]:
  costs=(2,2,3,1);cap=4; oracle=optimum([(x,sum(a*b for a,b in zip(x,values))) for x in enum(4) if sum(a*b for a,b in zip(x,costs))<=cap]);best=-1;wins=[];prunes=[]
  def visit(x,c,s):
   global best,wins
   if c>cap:return
   upper=s+sum(max(0,v) for v in values[len(x):])
   if upper<best:prunes.append((x,upper,best));return
   if len(x)==4:
    if s>best:best=s;wins=[]
    if s==best:wins.append(x)
    return
   k=len(x);visit(x+(1,),c+costs[k],s+values[k]);visit(x+(0,),c,s)
  visit((),0,0);assert (best,sorted(wins))==oracle
  # Independent capacity DP retaining ties.
  dp={0:(0,[()])}
  for cost,val in zip(costs,values):
   nxt={}
   for c,(s,xx) in dp.items():
    for b in (0,1):
     cc,ss=c+b*cost,s+b*val
     if cc>cap:continue
     if cc not in nxt or ss>nxt[cc][0]:nxt[cc]=(ss,[])
     if ss==nxt[cc][0]:nxt[cc][1].extend(x+(b,) for x in xx)
   dp=nxt
  assert optimum([(x,s) for s,xx in dp.values() for x in xx])==oracle
  cases.append(dict(values=values,optimum=best,winners=sorted(wins),prunes=prunes))
 result=dict(cases=cases,stale_objective_counterexample=cases[0]['winners']!=cases[1]['winners'])
elif mode=='002B':
 # On 3 bits, monomial actions y=A x+b mod 2 and phase i^q(x), q mod 4.
 # Direct basis enumeration versus finite differences of degree-2 polynomial.
 rows=enum(3);fs=[lambda x:0,lambda x:2*x[0],lambda x:(x[0]+x[1]+2*x[0]*x[1])%4,lambda x:(x[0]+x[1]+2*x[0]*x[1]+1)%4]
 def sig(f):
  z=(0,0,0);base=f(z);units=[tuple(int(k==j) for k in range(3)) for j in range(3)];lin=[(f(u)-base)%4 for u in units];pair=[(a,b,(f(tuple(u|v for u,v in zip(units[a],units[b])))-base-lin[a]-lin[b])%4) for a,b in it.combinations(range(3),2)];return base,lin,pair
 for f in fs:
  base,lin,pair=sig(f)
  for x in rows:assert f(x)%4==(base+sum(a*b for a,b in zip(lin,x))+sum(c*x[a]*x[b] for a,b,c in pair))%4
 result=dict(basis_checks=len(fs)*len(rows),same_affine_map_different_relative_phase=sig(fs[0])[1:]!=sig(fs[1])[1:],global_phase_only=sig(fs[2])[1:]==sig(fs[3])[1:],absolute_phase_differs=sig(fs[2])!=sig(fs[3]))
elif mode in ('003A','003B'):
 from scipy.optimize import milp,Bounds,LinearConstraint
 import numpy as np
 # tasks 0,1 jointly unlock reward 10, task 2 alone reward 6; cap 2.
 rows=[(x,10*(x[0]&x[1])+6*x[2]) for x in enum(3) if sum(x)<=2];v,w=optimum(rows)
 if mode=='003A':
  # native MILP z=AND(x0,x1)
  a=np.array([[1,1,1,0],[-1,0,0,1],[0,-1,0,1],[1,1,0,-1]])
  r=milp([0,0,-6,-10],integrality=np.ones(4),bounds=Bounds(0,1),constraints=LinearConstraint(a,[-np.inf]*4,[2,0,0,1]));assert r.success and round(-r.fun)==v
  greedy=(0,0,1);result=dict(exact=v,winners=w,native_value=round(-r.fun),single_greedy_value=6,bundle_value=v,negative_finding='single-task gain misses joint prerequisite')
 else:
  # Independent verifier recomputes declared full domain, feasibility, optimum, ties.
  def verify(rec):
   if rec['domain']!='joint-cap2-v1':return False
   truth=optimum([(x,10*(x[0]*x[1])+6*x[2]) for x in enum(3) if sum(x)<=2]);return rec['upper']==truth[0] and rec['winners']==truth[1]
  valid=dict(domain='joint-cap2-v1',upper=v,winners=w);bad=[dict(valid,domain='stale'),dict(valid,upper=v-1),dict(valid,upper=v+1),dict(valid,winners=[]),dict(valid,winners=[(1,1,1)]),dict(valid,winners=[(0,0,1)])];assert verify(valid) and not any(map(verify,bad));result=dict(valid_accepted=1,invalid_rejected=len(bad),assignments_checked=8,scope='finite enumeration, not native proof logging')
else:raise ValueError(mode)
print(json.dumps(dict(mode=mode,kind='reconstructed_new_fixture_not_original_reproduction',result=result,cpu_s=time.process_time()-start),indent=2))
