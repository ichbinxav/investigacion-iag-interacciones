from functools import lru_cache
from engine import *
from core import train
from itertools import product
def minimax(n,f):
    tests=[mask(i,j) for i in range(n) for j in range(i+1,n+1)]
    @lru_cache(None)
    def feasible(s,h):
        if len(s)<2:return True
        if not h:return False
        for q in tests:
            for z in [1,0]:
                t=tuple((v,e-int(bool(q&v)!=z)) for v,e in s if e or bool(q&v)==z)
                if t==s or not feasible(t,h-1):break
            else:return True
        return False
    s=tuple((i,f) for i in range(1<<n))
    h=n*(f+1)+f
    assert feasible(s,h) and not feasible(s,h-1)
for n in range(1,5):
    for f in range(3):minimax(n,f);print(n,f,'ok',flush=True)
count=0
for n in range(1,10):
    for x in product((0,1),repeat=n):
        for mode in ['tree',(16,1),(1,1),(4,1)]:
            x=list(x);m=train([])
            a,b,_=trial(x,mode,m)
            for e in range(b):trial(x,mode,m,e);count+=1
print('fault paths',count)
