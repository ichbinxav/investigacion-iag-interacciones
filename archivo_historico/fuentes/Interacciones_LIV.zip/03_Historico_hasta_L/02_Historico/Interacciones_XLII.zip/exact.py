from itertools import product
from fractions import Fraction
def solution(x,f,singleton,flips):
    # A,B,AB. Follow first matching template, switch to reliable fallback if inconsistent.
    d=f+1
    code=['A','B','C']
    t={'00':'C'*d,'01':'A'*d+'C'*d,'10':'A'*d+'B'*d,'11':'A'*d+'B'*d}
    def answer(k,y):return int(any(a=='1' for a in (y if k=='C' else y[0 if k=='A' else 1])))
    hist=[]
    def ask(k):
        z=answer(k,x)^(len(hist) in flips);hist.append((k,z));return z
    a=c=None
    if singleton:
        a=ask('A')
        if not a:c=ask('C')
    else:
        c=ask('C')
        if c:a=ask('A')
    if c==0:target='00';desired='C'*d
    elif a==0:target='01';desired='A'*d+'C'*d
    else:
        b=ask('B');target='1'+str(b)
        desired='A'*d+'B'*d if b else 'A'*(d-int(c==1))+'B'*d+'C'*int(c==1)
    for k in code:
        for _ in range(desired.count(k)-sum(h==k for h,_ in hist)):ask(k)
    if any(answer(k,target)!=z for k,z in hist):
        target=''.join(str(int(sum(ask(k) for _ in range(2*f+1))>f)) for k in 'AB')
    assert target==x
    return len(hist)
count=0
for f in (1,2,3):
 for x in ('00','01','10','11'):
    def path(e,s):
        global count
        count+=1;q=solution(x,f,s,e)
        if len(e)<f:
            for j in range(e[-1]+1 if e else 0,q):path(e+(j,),s)
    for s in (False,True):path((),s)
    costs=[solution(x,f,s,()) for s in (False,True)]
    ratio=Fraction(2*costs[0]+costs[1],3*(f+1)*(1 if x=='00' else 2))
    print(f,x,costs,ratio)
print(count)
