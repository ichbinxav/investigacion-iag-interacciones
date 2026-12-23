from xl import *
from random import Random
def hybrid(x,mode,flips):
    n=len(x);log=bytearray();hist=[];r=2
    def ask(i,j):
        z=int(any(x[i:j]))^(len(log)//3 in flips);log.extend((i,j,z));return z
    def get(i,j):
        nonlocal r
        if not hist:
            c=[0,0]
            while max(c)<=2:c[ask(i,j)]+=1
            r-=min(c)
            z=int(c[1]>2);hist.extend([(i,j,z)]*3)
        else:z=ask(i,j);hist.append((i,j,z))
        return z
    y=acquire(n,get,mode,None)
    for i,j,z in list(complete(y,hist,r)):ask(i,j)
    while True:
        d,v=marg(n,log)
        amb=[i for i in range(n) if max(v[2*i:2*i+2])<=2]
        if not amb:break
        ask(amb[0],amb[0]+1)
    assert d<=2 and x==[int(v[2*i]>2) for i in range(n)]
    return len(log)//3
if __name__=='__main__':
    from itertools import product,combinations
    count=0
    for n in range(1,6):
        for x in product((0,1),repeat=n):
            for f in combinations(range(3*n+5),2):
                hybrid(list(x),(16,1),f);count+=1
    print(count)
