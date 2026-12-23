"""Executable randomized prefix-tree strategy for 128 positions, OR width 16."""
from replay import choose
import random,json
from core import complete
from fractions import Fraction as F
def run(n,d,tree,read):
    discovered=[];history=[]
    def ask(i,j):
        assert 0<=i<j<=n and j-i<=16
        b=read(i,j);history.append((i,j,b));return b
    def fallback():
        return [int(sum(ask(i,i+1) for _ in range(2*d-1))>=d) for i in range(n)]
    while len(discovered)<n:
        i=len(discovered);t=tree
        while type(t)!=int:
            a,l,r=t;t=l if ask(i,min(i+a,n)) else r
        if t==16:discovered.extend([0]*min(16,n-i))
        elif i+t>=n:return fallback()
        else:discovered.extend([0]*t+[1])
    if any(int(any(discovered[i:j]))!=b for i,j,b in history):return fallback()
    for i,j,b in list(complete(discovered,history,d-1)):
        if ask(i,j)!=b:return fallback()
    return discovered
def trials():
 from game import cert
 from prefix_check import check
 rng=random.Random(4343)
 obj=json.load(open('prefix3.json'));d=3
 bound=check(d)[1]
 table=[0,(1<<128)-1]+[1<<i for i in range(128)]
 for k in range(1,129):
    table.append(sum(1<<j for j in range(0,128,k)))
 for p in [.002,.02,.1,.25,.5,.75,.98]:
    for _ in range(64):table.append(sum(1<<i for i in range(128) if rng.random()<p))
 mx=0;total=0
 for x in table:
    a=[(x>>i)&1 for i in range(128)]
    def test(tree,errors):
        q=0
        def read(i,j):
            nonlocal q
            z=int(any(a[i:j]))^(q in errors);q+=1;return z
        ans=run(128,d,tree,read);assert ans==a
        return q
    v=F(0)
    for p,t in obj['trees']:
        q=test(t,());v+=F(p)*q
        test(t,(0,1));test(t,tuple(rng.sample(range(q),2)))
        total+=3
    r=v/(cert(x,128,16)*d);assert r<=bound
    mx=max(mx,r)
 print('inputs',len(table),'executions',total,'max clean expected ratio tested',mx,float(mx),'bound',bound)
if __name__=='__main__':trials()
