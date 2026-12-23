from apply128 import run
from replay import choose
import random,json
rng=random.Random(44)
for f in [1,2,3,13,14,15]:
 obj=json.load(open('prefix%d.json'%min(f+1,3)))
 counts=[]
 for i in range(500):
    p=[0,.001,.02,.15,.5,1][i%6]
    y=[int(rng.random()<p) for j in range(128)]
    times=set(range(f)) if i%2 else set(rng.sample(range(8*(f+1)),f))
    q=0
    def read(l,r):
        global q
        q+=1
        return int(any(y[l:r]))^((q-1) in times)
    assert run(128,f+1,choose(obj,rng),read)==y
    assert q>max(times)
    counts.append(q)
 print(f,len(counts),sum(counts)/len(counts),max(counts))
