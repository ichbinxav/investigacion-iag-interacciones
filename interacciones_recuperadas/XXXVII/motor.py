from pathlib import Path
import csv,math,itertools
def run(x,method,b=16,policy=None,decode=False):
    n=len(x); y=[]; c=0
    def ask(i,j):
        nonlocal c
        assert 0<=i<j<=n and j-i<=16
        c+=1
        return int(any(x[i:j]))
    def split(i,j,known=False):
        if not known and not ask(i,j):y.extend([0]*(j-i));return False
        if j-i==1:y.append(1);return True
        m=(i+j)//2
        left=split(i,m);split(m,j,not left)
        return True
    while len(y)<n:
        i=len(y); size=policy[y[-1] if y else 0] if policy else b
        j=min(n,i+size)
        if method=='split':split(i,j);continue
        if not ask(i,j):y.extend([0]*(j-i));continue
        if method=='dorf' and j-i>1:
            y.extend(ask(t,t+1) for t in range(i,j));continue
        while j-i>1:
            m=(i+j)//2
            if ask(i,m):j=m
            else:y.extend([0]*(m-i));i=m
        y.append(1)
    assert y==x
    return (c,y) if decode else c
def lower(x):
    return sum(len(list(g)) if a else math.ceil(len(list(g))/16) for a,g in itertools.groupby(x))
# Calibracion sintética independiente: s representa el numero de activos conocidos
models=[lambda s:int(s>0),lambda s:s,lambda s:s%2,lambda s:min(s,2)]
for m in models:
    candidates=models[:]; seq=[]
    while len(candidates)>1:
        s=min(range(17),key=lambda s:max([sum(f(s)==g(s) for f in candidates) for g in candidates]))
        seq.append(s); candidates=[f for f in candidates if f(s)==m(s)]
        assert len(seq)<5
    assert candidates==[m]
    print('cal',models.index(m),seq)
for n in range(1,11):
    for xx in itertools.product((0,1),repeat=n):
        for method in ['split','first','dorf']:
            assert run(list(xx),method)>=lower(xx)
