"""Execute an exact mixed policy. Certificate verification is separate in verify_game.py."""
from fractions import Fraction as F
import random,math,json
from itertools import combinations
def choose(proof,rng):
    choices=proof['trees'];D=math.lcm(*(F(p).denominator for p,t in choices))
    pick=rng.randrange(D)
    for p,t in choices:
        pick-=int(F(p)*D)
        if pick<0:return t
    raise ValueError()
def query_tree(n,B,d,node,ask):
    tests=[(i,j) for i in range(n) for j in range(i+1,min(n,i+B)+1)]
    H=[]
    while type(node)!=int:
        a,left,right=node;i,j=tests[a]
        z=ask(i,j);H.append((i,j,z));node=right if z else left
    y=[node>>i&1 for i in range(n)]
    if not all(int(any(y[i:j]))==v for i,j,v in H):
        raise AssertionError('Tree not coherent')
    need=[d]*n
    for i,j,v in H:
        if v==0:
            for k in range(i,j):need[k]-=1
        elif sum(y[i:j])==1:need[y.index(1,i,j)]-=1
    for i in range(n):
        while need[i]>0:
            j=i+1
            if not y[i]:
                while j<min(n,i+B) and not y[j]:j+=1
            if ask(i,j)!=y[i]:
                return [int(sum(ask(h,h+1) for _ in range(2*d-1))>=d) for h in range(n)]
            for k in range(i,j):need[k]-=1
    return y
if __name__=='__main__':
    count=0
    for n in range(2,7):
        P=json.load(open(f'proofs/n{n}b{n}d3.json'));d=P['d']
        for p,t in P['trees']:
            for x in range(1<<n):
                def test(errors):
                    global count
                    calls=0
                    def ask(i,j):
                        nonlocal calls
                        z=int(bool(x&((1<<j)-(1<<i))))^(calls in errors);calls+=1;return z
                    y=query_tree(n,n,d,t,ask)
                    assert x==sum(bit<<i for i,bit in enumerate(y))
                    count+=1
                    if len(errors)<2:
                        for k in range(errors[-1]+1 if errors else 0,calls):test(errors+(k,))
                test(())
        print('n',n,'cumulative trials',count,flush=True)
