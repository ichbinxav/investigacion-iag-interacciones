"""Refutador B1. Programa propio para 25, 26 y 28."""
import itertools as I, math, random, sys
import numpy as np
r=random.Random(7)
def t25():
    mal=0
    for _ in range(300):                       # T1 con 4 resultados y 5 planes, familias al azar
        m,P=4,5; G=[{x for x in range(m) if r.random()<.5} for _ in range(r.randint(3,6))]
        M=[{i for i,S in enumerate(G) if o in S} for o in range(m)]; anti=not any(M[a]<=M[b] for a in range(m) for b in range(m) if a!=b); fija=True
        W=[w for w in I.product(range(m),repeat=P) if len(set(w))==m and w[0]<=1]
        for w in r.sample(W,12)+[(b,b)+tuple(x for x in range(m) if x!=b) for b in range(m)]:
            for f in I.product(range(m),repeat=P):
                if f==w: continue
                if all((not any(x in S for x in w)) or (any(x in S for x in f) and all(y in S for x,y in zip(f,w) if x in S)) for S in G): fija=False; break
            if not fija: break
        mal+=fija!=anti
    print('25 T1 m=4: discrepancias',mal,'de 300')
    for T in range(2,7):                       # T3, ejemplo extremo: cota superior por intercambio, comprobada par a par
        p=max([(a-b)/T for a in range(T+1) for b in range(T+1) if abs(a-b)<=1]+[abs(a-b)/T-2*(abs(a-b)-1) for a in range(T+1) for b in range(T+1) if abs(a-b)>=2]); assert abs(p-1/T)<1e-12
    print('25 T3 ejemplo extremo: 1/T para T=2..6')
def perm_inv(k): return list(I.permutations(range(k)))
def t26():
    def local(T,s,g,S):                        # g: S->letras; respeta el patron de salidas?
        v={(0,0)}; c=[(0,0)]; f={}; b={}
        for x,y in c:
            if f.setdefault(s[x],s[y])!=s[y] or b.setdefault(s[y],s[x])!=s[x]: return False
            for a in S:
                z=(T[x][a],T[y][g[a]])
                if z not in v: v.add(z); c.append(z)
        return True
    mal=hom=0; N=400
    for _ in range(N):
        n,k=r.randint(2,4),3+(_%4==0); T=[[r.randrange(n) for _ in range(k)] for _ in range(n)]; s=[r.randrange(2) for _ in range(n)]
        Gs=[p for p in I.permutations(range(k)) if local(T,s,p,range(k))]; ho=es=True
        for q in range(k+1):
            for S in I.combinations(range(k),q):
                for h in I.permutations(range(k),q):
                    g=dict(zip(S,h))
                    if local(T,s,g,S) and not any(all(p[a]==g[a] for a in S) for p in Gs):
                        ho=False
                        if sum(g[a]!=a for a in S)<=1 : es=False      # deja fijas todas menos una: peldano de una letra
        hom+=ho; mal+=ho!=es
    print('26 T1: mundos',N,'homogeneos',hom,'discrepancias',mal)
def t28():
    peor=0; mal=lar=0; N=1500
    for _ in range(N):
        n,k0,a=r.randint(1,3),r.randint(0,8),r.randint(1,3); m=n+k0; F=[r.sample(range(m),m) for _ in range(a)]; W=set()
        al=set(range(n)); c=list(al)
        for x in c:
            for f in F:
                if f[x] not in al: al.add(f[x]); c.append(f[x])
        k=len(al)-n
        def seg(x,w):
            W.add(w)
            for u in w: x=F[u][x]
            return x if x<n else None
        L=[((x,()),((),x)) for x in range(n)]; mapa={}; i=0
        while i<len(L):
            (x,w),(e,v)=L[i]
            for u in range(a):
                y=seg(x,w+(u,))
                if y is not None: mapa[i,u]=y; continue
                q=next((q for q in range(n,len(L)) if seg(x,w+(u,)+L[q][1][0])==L[q][1][1]),None)
                if q is None:
                    j=1
                    while True:
                        z=seg(x,w+(u,)*(1+j))
                        if z is not None: sal=((u,)*j,z); break
                        if i>=n and seg(x,w+(u,)*(1+j)+e)==v: sal=((u,)*j+e,v); break
                        j+=1
                    q=len(L); L.append(((x,w+(u,)),sal))
                mapa[i,u]=q
            i+=1
        def real(p):
            (x,w),_=L[p]
            for u in w: x=F[u][x]
            return x
        R=[real(p) for p in range(len(L))]; mal+=sorted(R)!=sorted(al) or any(F[u][R[p]]!=R[q] for (p,u),q in mapa.items())
        co=a*(1+k)**2+2*k*k; mal+=len(W)>co; lar+=max(map(len,W))>k*k+k+1; peor=max(peor,len(W)/co)
    print('28 T1-T2: mundos',N,'(k hasta 8) mapas o cuentas mal',mal,'largos mal',lar,'peor uso de la cota %.2f'%peor)
{'25':t25,'26':t26,'28':t28}[sys.argv[1]]()
