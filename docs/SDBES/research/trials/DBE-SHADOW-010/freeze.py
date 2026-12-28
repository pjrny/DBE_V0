import json,random
from pathlib import Path
r=random.Random(121610)
families=[]
for m,kind in [(6,'paired'),(8,'paired'),(8,'coupled')]:
 n=2*m; clauses=[]
 for i in range(m):
  a=2*i+1;b=a+1
  clauses.append([-b,a]) # second task requires first
  if i and kind=='coupled': clauses.extend([[-a,2*i,2*i-1],[-b,-(2*i)]])
 if kind=='coupled':
  for i in range(m//2): clauses.append([-(2*i+1),-(2*(i+m//2)+1)])
 queries=[]
 for j in range(4):
  costs=[r.randint(1,4) for _ in range(n)] if j!=3 else [1]*n
  weights=[r.randint(-3,9) for _ in range(n)] if j!=3 else [1]*n
  budget= sum(costs)//3 if j!=3 else 2
  queries.append(dict(costs=costs,weights=weights,budget=budget))
 families.append(dict(id=f'{kind}-{n}',n=n,clauses=clauses,orders={'local':list(range(n)),'split':list(range(0,n,2))+list(range(1,n,2))},queries=queries))
Path('inputs.json').write_text(json.dumps({'seed':121610,'families':families,'scope':'synthetic development, frozen before execution; not held out'},indent=2)+'\n')
