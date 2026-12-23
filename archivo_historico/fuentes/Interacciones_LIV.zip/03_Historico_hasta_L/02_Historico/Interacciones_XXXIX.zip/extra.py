from engine import trial
from itertools import product
from core import train
from random import Random
import math
rng=Random(39)
# Instrument with finite levels, consecutive weighted channels, bounded error
def plan(n,levels,eps):
    step=math.floor(2*eps)+1
    bits=((levels-1)//step+1).bit_length()-1
    if bits<1:raise ValueError()
    return [(i,[step*2**j for j in range(min(n-i,bits))]) for i in range(0,n,bits)]
tests=0
for levels in [2,4,8,16,32]:
 for eps in [0,.49,.5,1.1]:
    try: actions=plan(8,levels,eps)
    except ValueError:continue
    for x in product((0,1),repeat=8):
     for sign in [-1,1]:
        out=[]
        for i,w in actions:
            v=sum(a*b for a,b in zip(w,x[i:]))
            assert v<levels
            z=round((v+eps*sign)/w[0]);out.extend(z>>j&1 for j in range(len(w)))
        assert tuple(out)==x;tests+=1
print('weighted',tests)
# Synthetic drift. Switch between selective and duplication, full information from simulated faults.
m=train([]);score=[0.,0.];total=[0,0,0];ctx=[0.,0.];long=short=0
for t in range(600):
    x=[int(rng.random()<(.03 if (t//30)%2==0 else .7)) for _ in range(128)]
    policy=int(score[1]<score[0]);choice=int(ctx[1]<ctx[0])
    a,b,_=trial(x,'tree',m)
    fault=rng.random() < (.02 if t<300 else .85)
    c=trial(x,'tree',m,a//2)[1] if fault else b
    d=a+a//2+2 if fault else 2*a
    total[0]+=c;total[1]+=d;total[2]+=[c,d][policy]
    # counterfactual cost known here only because the injected error index is specified
    score=[.85*score[0]+c,.85*score[1]+d]
    z=[trial(x,p,m)[1] for p in [(16,16),(1,1)]]
    long+=z[choice];short+=z[int(ctx[1]<ctx[0])] if t==0 else z[int(prev[1]<prev[0])]
    prev=z;ctx=[.9*ctx[0]+z[0],.9*ctx[1]+z[1]]
print('selective duplicate switch',total,'memory vs last',long,short)
