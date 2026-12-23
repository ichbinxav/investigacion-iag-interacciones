"""PHI-119/120: ¿cuanto depende la ventaja de pow del modulo y de como se escriba el rival? + reducir exponente por Fermat."""
import random, time
from statistics import median
def bin_simple(b,e,m):
    r=1; n=0
    while e:
        if e&1: r=r*b%m; n+=1
        e>>=1
        if e: b=b*b%m; n+=1
    return r,n
class Op:                                   # estilo 'programa simbolico': cada producto pasa por un objeto contador
    def __init__(s,m): s.m=m; s.n=0
    def mul(s,a,b): s.n+=1; return (a*b)%s.m
def bin_objeto(b,e,m):
    o=Op(m); r=None
    for c in bin(e)[2:]:
        if r is not None: r=o.mul(r,r)
        if c=="1": r=b if r is None else o.mul(r,b)
    return r,o.n
def base4_objeto(b,e,m):
    o=Op(m); D=[]
    while e: e,d=divmod(e,4); D.append(d)
    T=[1,b,o.mul(b,b)]; T.append(o.mul(T[2],b)); r=T[D[-1]]
    for d in reversed(D[:-1]):
        r=o.mul(r,r); r=o.mul(r,r)
        if d: r=o.mul(r,T[d])
    return r,o.n
for m in (97,10007,(1<<31)-1,(1<<61)-1):
    g=random.Random(7); E=[g.randrange(1,1<<64) for _ in range(2000)]; B=[g.randrange(2,m) for _ in E]
    fs={"binario simple":lambda b,e:bin_simple(b,e,m),"binario con objeto":lambda b,e:bin_objeto(b,e,m),"base 4 con objeto":lambda b,e:base4_objeto(b,e,m),
        "binario tras e mod (m-1)":lambda b,e:bin_simple(b,e%(m-1),m),"pow":lambda b,e:(pow(b,e,m),0),"pow tras e mod (m-1)":lambda b,e:(pow(b,e%(m-1),m),0)}
    R={k:[] for k in fs}; N={}
    for rep in range(7):
        for k in (list(fs) if rep%2 else list(fs)[::-1]):
            f=fs[k]; t=time.perf_counter(); S=[f(b,e) for b,e in zip(B,E)]; R[k].append(1e3*(time.perf_counter()-t)); N[k]=sum(s[1] for s in S)
            assert all(s[0]%m==pow(b,e,m) for s,b,e in zip(S[:100],B,E))
    p=median(R["pow"]); print(f"modulo {m}"); 
    for k,v in R.items(): print(f"   {k:26s} {median(v):7.2f} ms  x{median(v)/p:5.1f} de pow   {N[k]/2000:6.2f} mult/exp")
print("documento: binario 171,43 ms (x7,7 de pow), base 4 186,54 ms (x8,4), pow 22,34 ms")
