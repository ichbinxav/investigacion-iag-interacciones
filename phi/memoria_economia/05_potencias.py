"""PHI-114/118 (potencias de x->ax+b) y PHI-119/120 (exponenciacion)."""
import numpy as np, random, time
from statistics import median
print("== 1. ¿Que rango de t explica las cifras? (nº de pasos = bits-1 + unos-1, o solo unos)")
for lo,hi in ((1,10000),(1000,10000),(1,11000),(1,8191),(1,16383)):
    t=np.arange(lo,hi+1); pc=np.array([bin(k).count("1") for k in t]); bl=np.array([int(k).bit_length() for k in t])
    def z(tot,x,n): return (tot-n*x.mean())/(x.std()*n**.5)
    print(f"  t en [{lo},{hi}]: PHI-117 suma t 1.656.608 z={z(1656608,t,300):+.1f}; pasos 5.808 con bits+unos z={z(5808,bl+pc,300):+.1f}, con bits-1+unos z={z(5808,bl-1+pc,300):+.1f}, bits+unos-2 z={z(5808,bl+pc-2,300):+.1f} | PHI-114 suma t 2.709.030 z={z(2709030,t,480):+.1f}; consultas 3.234 con unos z={z(3234,pc,480):+.1f}")
print("  preparacion 5.304 = 24 leyes x 17 estados x 13 duplicaciones (13 duplicaciones llegan a 2^13=8192 <= 10000 < 2^14):",24*17*13)
print("== 2. Exponentes de PHI-119: multiplicaciones medias por exponente (documento 93,03 binario; 86,42 PHI base 4)")
def binario(b,e,m):
    r=None; n=0
    for c in bin(e)[2:]:
        if r is not None: r=r*r%m; n+=1
        if c=="1":
            if r is None: r=b
            else: r=r*b%m; n+=1
    return r,n
def fija(w):
    def f(b,e,m):
        M=(1<<w)-1; D=[]; 
        while e: D.append(e&M); e>>=w
        T=[1,b]; n=0
        for _ in range(2,1<<w): T.append(T[-1]*b%m); n+=1
        r=T[D[-1]]
        for d in D[-2::-1]:
            for _ in range(w): r=r*r%m
            n+=w
            if d: r=r*T[d]%m; n+=1
        return r,n
    return f
def desliz(w):
    """ventana deslizante estandar, solo potencias impares"""
    def f(b,e,m):
        s=bin(e)[2:]; b2=b*b%m; T={1:b}; n=1
        for k in range(3,1<<w,2): T[k]=T[k-2]*b2%m; n+=1
        r=None; i=0; L=len(s)
        while i<L:
            if s[i]=="0": r=r*r%m; n+=1; i+=1; continue
            j=min(i+w,L)
            while s[j-1]=="0": j-=1
            if r is None: r=T[int(s[i:j],2)]
            else:
                for _ in range(j-i): r=r*r%m
                n+=j-i+1; r=r*T[int(s[i:j],2)]%m
            i=j
        return r,n
    return f
MOD=(1<<61)-1
for nb in (63,64):
    g=random.Random(1); E=[g.randrange(1,1<<nb) for _ in range(20000)]
    pc=np.array([bin(e).count("1") for e in E]); bl=np.array([e.bit_length() for e in E]); x=bl+pc-2
    print(f"  exponentes uniformes <2^{nb}: binario {x.mean():.2f}; z del documento {(186065-2000*x.mean())/(x.std()*2000**.5):+.2f}")
g=random.Random(7); E=[g.randrange(1,1<<64) for _ in range(2000)]; B=[g.randrange(2,MOD) for _ in E]
met={"binario":binario,"base 4 (la de PHI)":fija(2),"base 8":fija(3),"base 16":fija(4),"deslizante w=3":desliz(3),"deslizante w=4":desliz(4)}
R={k:[] for k in met}; R["pow de Python"]=[]; N={}
for rep in range(9):
    ks=list(R); 
    if rep%2: ks.reverse()
    for k in ks:
        t0=time.perf_counter()
        if k=="pow de Python": S=[pow(b,e,MOD) for b,e in zip(B,E)]
        else:
            f=met[k]; S=[f(b,e,MOD) for b,e in zip(B,E)]
        R[k].append(1e3*(time.perf_counter()-t0))
        if k!="pow de Python":
            N[k]=sum(s[1] for s in S); assert all(s[0]==pow(b,e,MOD) for s,b,e in zip(S[:200],B,E))
for k,v in R.items(): print(f"  {k:20s} mult {N.get(k,0):7d} ({N.get(k,0)/2000:.2f}/exp)  {median(v):7.2f} ms (min {min(v):.2f})")
print("== 3. Potencia afin f^t(x) mod p, 300 predicciones con t en [1000,10000]")
p=10007; r=random.Random(3); Q=[(r.randrange(2,p),r.randrange(p),r.randrange(p),r.randint(1000,10000)) for _ in range(300)]
def it(Q):
    o=[]
    for a,b,x,t in Q:
        for _ in range(t): x=(a*x+b)%p
        o.append(x)
    return o
def comp(Q):
    o=[]
    for a,b,x,t in Q:
        A,B=1,0
        while t:
            if t&1: A,B=a*A%p,(a*B+b)%p
            a,b=a*a%p,(a*b+b)%p; t>>=1
        o.append((A*x+B)%p)
    return o
def cerrada(Q):
    o=[]
    for a,b,x,t in Q:
        if a==1: o.append((x+t*b)%p)
        else:
            c=b*pow(1-a,-1,p); o.append((pow(a,t,p)*(x-c)+c)%p)   # punto fijo c=b/(1-a)
    return o
def lote(Q):
    q=np.array(Q,dtype=np.int64); a,b,x,t=q.T.copy(); A=np.ones_like(a); B=np.zeros_like(a)
    while t.any():
        s=(t&1)==1; A2=a*A%p; B2=(a*B+b)%p; A=np.where(s,A2,A); B=np.where(s,B2,B); a,b=a*a%p,(a*b+b)%p; t>>=1
    return ((A*x+B)%p).tolist()
fs={"iterar":it,"composicion binaria (PHI)":comp,"formula cerrada+pow":cerrada,"composicion en lote numpy":lote}; T={k:[] for k in fs}; ref=it(Q)
for rep in range(9):
    for k in (list(fs) if rep%2 else list(fs)[::-1]):
        t0=time.perf_counter(); o=fs[k](Q); T[k].append(1e3*(time.perf_counter()-t0)); assert o==ref
print(f"  pasos directos {sum(q[3] for q in Q):,}")
for k,v in T.items(): print(f"  {k:28s} {median(v):8.3f} ms (min {min(v):.3f})")
print("== 4. PHI-51/52: coste fisico por operacion:",405.08e6/1104953,"ns antes;",377.53e6/587188,"ns despues -> cada operacion sale",(377.53/587188)/(405.08/1104953),"veces mas cara")
