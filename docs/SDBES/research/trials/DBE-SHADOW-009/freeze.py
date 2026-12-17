import json, random, copy
from pathlib import Path
rng=random.Random(9121509)
fs=[]
for n,label in [(10,'industrial-process'),(12,'materials-screening'),(14,'infrastructure-planning')]:
    costs=[rng.randint(1,5) for _ in range(n)]
    gates=[{'kind': 'AND' if j%2==0 else 'OR','members':sorted(rng.sample(range(n),3))} for j in range(6)]
    req=[[j,j-3] for j in range(5,n,3)]
    base=dict(n=n,gates=gates,requires=req,blocked=[],costs=costs,budget=sum(costs)//2,weights=[rng.randint(2,10) for _ in gates])
    cases=[]
    for k in range(8):
        c=copy.deepcopy(base)
        c['weights']=[rng.randint(0,12) for _ in gates]
        c['budget']+=k%3-1
        if k==3: c['gates'][0]['kind']='OR'
        if k==4: c['blocked']=[1]
        if k==5: c['requires'].append([n-1,0])
        if k==6: c['costs'][0]+=3
        if k==7: c['budget']=0
        cases.append(c)
    fs.append({'label':label,'cases':cases})
Path('inputs.json').write_text(json.dumps({'seed':9121509,'families':fs},indent=2)+'\n')
