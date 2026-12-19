import sys, json, time, resource, platform, functools, itertools, hashlib
from pathlib import Path
import numpy as np
import scipy
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import csc_matrix
resource.setrlimit(resource.RLIMIT_CPU,(25,26))
clock=time.process_time

def compile_dd(f,order):
 # Frontier consists of already assigned variables in clauses with an unassigned variable.
 pos={v:i for i,v in enumerate(order)}; n=f['n']; cs=f['clauses']; ends=[max(pos[abs(l)-1] for l in c) for c in cs]
 masks=[sum(1<<v for v in order[:i] if any(v in [abs(l)-1 for l in c] and end>=i for c,end in zip(cs,ends))) for i in range(n+1)]
 layers=[{0:None}]; edges=[]
 for i,v in enumerate(order):
  step={}; nxt=set(); closing=[c for c,e in zip(cs,ends) if e==i]
  for state in layers[-1]:
   arcs=[]
   for bit in (0,1):
    full=state|(bit<<v)
    if all(any(bool(full & (1<<(abs(l)-1))) == (l>0) for l in c) for c in closing):
     dest=full&masks[i+1]; arcs.append((bit,dest)); nxt.add(dest)
   step[state]=arcs
  edges.append(step); layers.append(dict.fromkeys(nxt))
 return edges, {'nodes':sum(map(len,layers)), 'width':max(map(len,layers)), 'arcs':sum(len(a) for step in edges for a in step.values()), 'frontier_max':max(m.bit_count() for m in masks), 'serialized_bytes':len(json.dumps(edges,separators=(',',':')).encode())}

def dd_query(f,order,edges,q):
 n=f['n']; w=q['weights']; c=q['costs']
 @functools.lru_cache(None)
 def opt(i,state,b):
  if i==n:return 0,1,1
  best=None; ties=0; count=0;v=order[i]
  for bit,dest in edges[i][state]:
   if c[v]*bit>b:continue
   tail,k,total=opt(i+1,dest,b-c[v]*bit);count+=total
   if tail is None:continue
   val=tail+w[v]*bit
   if best is None or val>best:best,ties=val,k
   elif val==best:ties+=k
  return best,ties,count
 best,k,count=opt(0,0,q['budget']); winners=[]
 def walk(i,state,b,mask):
  if i==n:winners.append(mask);return
  v=order[i]; target=opt(i,state,b)[0]
  for bit,dest in edges[i][state]:
   if c[v]*bit>b:continue
   tail=opt(i+1,dest,b-c[v]*bit)[0]
   if tail is not None and tail+bit*w[v]==target:walk(i+1,dest,b-c[v]*bit,mask|(bit<<v))
 walk(0,0,q['budget'],0);assert len(winners)==k
 return dict(optimum=best,winners=sorted(winners),feasible_count=count,dp_states=opt.cache_info().currsize)

def numpy_compile(f):
 n=f['n']; ids=np.arange(1<<n,dtype=np.int64); x=((ids[:,None]>>np.arange(n))&1).astype(np.int8)
 keep=np.ones(len(ids),bool)
 for clause in f['clauses']:
  ok=np.zeros(len(ids),bool)
  for lit in clause:ok|=(x[:,abs(lit)-1]==int(lit>0))
  keep &= ok
 return ids[keep],x[keep]

def numpy_query(table,q):
 ids,x=table; eligible=x@np.array(q['costs'])<=q['budget']; vals=x[eligible]@np.array(q['weights']); best=int(vals.max()); return dict(optimum=best,winners=ids[eligible][vals==best].tolist(),feasible_count=int(eligible.sum()))

def oracle(f,q):
 # Independent direct literal evaluator on tuples, not graph, bit masks, or MILP matrix.
 best=None; winners=[]; count=0
 for bits in itertools.product((0,1),repeat=f['n']):
  if sum(a*b for a,b in zip(bits,q['costs']))>q['budget']:continue
  if not all(any(bits[abs(l)-1] == (l>0) for l in clause) for clause in f['clauses']):continue
  count+=1;val=sum(a*b for a,b in zip(bits,q['weights']))
  mask=sum(b*2**i for i,b in enumerate(bits))
  if best is None or val>best:best=val;winners=[mask]
  elif val==best:winners.append(mask)
 return dict(optimum=best,winners=sorted(winners),feasible_count=count)

def native(f,q):
 n=f['n']; rows=[]; lo=[]; hi=[]
 for cl in f['clauses']:
  row=[0]*n
  for l in cl:row[abs(l)-1]+=1 if l>0 else -1
  rows.append(row);lo.append(1-sum(l<0 for l in cl));hi.append(np.inf)
 rows.append(q['costs']);lo.append(-np.inf);hi.append(q['budget'])
 w=np.array(q['weights']); opts={'mip_rel_gap':0.0,'time_limit':2.0}
 def solve(obj):return milp(obj,integrality=np.ones(n),bounds=Bounds(0,1),constraints=LinearConstraint(csc_matrix(rows,dtype=float),lo,hi),options=opts)
 res=solve(-w); assert res.status==0,(res.status,res.message)
 x=np.rint(res.x).astype(int);best=int(w@x);rows.append(w.tolist());lo.append(best);hi.append(best)
 winners=[];calls=1
 while True:
  winners.append(sum(int(b)<<i for i,b in enumerate(x)))
  rows.append([1 if b else -1 for b in x]);lo.append(-np.inf);hi.append(int(x.sum())-1)
  res=solve(np.zeros(n));calls+=1
  if res.status==2:break
  assert res.status==0,(res.status,res.message)
  x=np.rint(res.x).astype(int)
  assert len(winners)<1000
 return dict(optimum=best,winners=sorted(winners),calls=calls)

def main():
 start=clock(); data=json.loads(Path('inputs.json').read_text()); out=[]
 for f in data['families']:
  rec={'id':f['id'],'n':f['n'],'diagrams':{},'queries':[]}; diagrams={}
  for name,order in f['orders'].items():
   t=clock(); dd,stats=compile_dd(f,order);stats['compile_cpu']=clock()-t;rec['diagrams'][name]=stats;diagrams[name]=dd
  t=clock(); table=numpy_compile(f);rec['numpy_compile_cpu']=clock()-t;rec['numpy_table_bytes']=sum(a.nbytes for a in table);rec['structural_assignments']=len(table[0])
  for q in f['queries']:
   result={}; timing={}
   for name,order in f['orders'].items():
    t=clock();result[name]=dd_query(f,order,diagrams[name],q);timing[name]=clock()-t
   t=clock();result['numpy']=numpy_query(table,q);timing['numpy']=clock()-t
   t=clock();result['fresh_numpy']=numpy_query(numpy_compile(f),q);timing['fresh_numpy']=clock()-t
   t=clock();result['native']=native(f,q);timing['native']=clock()-t
   t=clock();result['oracle']=oracle(f,q);timing['oracle']=clock()-t
   for name,r in result.items():
    for key in ('optimum','winners'):assert r[key]==result['oracle'][key],(f['id'],name,key)
    if 'feasible_count'in r:assert r['feasible_count']==result['oracle']['feasible_count']
   rec['queries'].append({'results':result,'cpu':timing})
  out.append(rec)
 result={'families':out,'environment':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__},'process_cpu_excluding_imports_and_final_write':clock()-start,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'input_sha256':hashlib.sha256(Path('inputs.json').read_bytes()).hexdigest()}
 Path(sys.argv[1]).write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
