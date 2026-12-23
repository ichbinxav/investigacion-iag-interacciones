"""Verificar composición disjunta de tareas de identificación."""
import sys,json,time,random,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'interacciones_cero_viii'))
from dependencias import compile_policy
rng=random.Random(921)
t=time.perf_counter()
def sample(n,m):
    return rng.sample(list(itertools.product(range(2),repeat=n)),m),[rng.randrange(3) for _ in range(m)]
for _ in range(50):
    a,b=sample(3,4);c,d=sample(3,4)
    joint=[x+y for x in a for y in c]
    labels=[(x,y) for x in b for y in d]
    assert compile_policy(joint,labels)[0]==compile_policy(a,b)[0]+compile_policy(c,d)[0]
bank=[]
for j in range(64):
    x,y=sample(8,24)
    val,p=compile_policy(x,y)
    bank.append((x,y,val,p))
compiled=time.perf_counter()-t
t=time.perf_counter();count=bound=0
for j in range(131072):
    x,y,val,p=bank[j%len(bank)]
    i=rng.randrange(len(x))
    z,c=p(x[i].__getitem__)
    assert z==y[i]
    count+=c;bound+=val
r=dict(factors=j+1,variables=8*(j+1),queries=count,worst_excess=bound,seconds=time.perf_counter()-t,compile=compiled)
print(r);Path('factors.json').write_text(json.dumps(r,indent=2))
