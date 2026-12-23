"""Refutacion 2: cifras que los revisores llaman exactas o deducidas. Codigo propio.
a) circuitos XOR  b) ¿son unicas las '28 logicas'?  c) ¿es unico el rango de t?  d) recurrencias: aceptar 'son dos' mirando tambien las raices  e) L* con otros alfabetos"""
import numpy as np, itertools, random, sys, collections
que=sys.argv[1]
if que=="circuitos":
    def cod(M,n): return sum(int(r)<<(n*i) for i,r in enumerate(M))
    def bfs(n,rad=99):
        m=(1<<n)-1; e=cod([1<<i for i in range(n)],n); vis={e:0}; F=[e]; niv=[1]; d=0; apl=0
        while F and d<rad:
            N=[]; d+=1
            for a in F:
                fil=[(a>>(n*i))&m for i in range(n)]
                for i in range(n):
                    for j in range(n):
                        if i!=j:
                            apl+=1; b=a^(fil[j]<<(n*i))
                            if b not in vis: vis[b]=d; N.append(b)
            F=N
            if N: niv.append(len(N))
        return vis,niv,apl
    v3,n3,a3=bfs(3); print("GL(3,2):",len(v3),"matrices, suma optima",sum(v3.values()),"niveles",n3)
    v4,n4,a4=bfs(4); print("GL(4,2):",len(v4),"aplicaciones",a4,"suma optima",sum(v4.values()))
    def gj(a,n,modo):
        m=(1<<n)-1; f=[(a>>(n*i))&m for i in range(n)]; c=0
        for k in range(n):
            cand=[j for j in range(k,n) if f[j]>>k&1]
            if not (f[k]>>k&1):
                j=cand[0]
                if modo=="swap": f[k],f[j]=f[j],f[k]; c+=3
                else: f[k]^=f[j]; c+=1
            for j in range(n):
                if j!=k and f[j]>>k&1: f[j]^=f[k]; c+=1
        return c
    def trasp(a,n):
        m=(1<<n)-1; f=[(a>>(n*i))&m for i in range(n)]; return cod([sum(((f[i]>>j)&1)<<i for i in range(n)) for j in range(n)],n)
    for n,v in ((3,v3),(4,v4)):
        s=sum(gj(a,n,"swap") for a in v); u=sum(gj(a,n,"suma") for a in v); t=sum(min(gj(a,n,"suma"),gj(trasp(a,n),n,"suma")) for a in v); o=sum(v.values())
        print(f"  n={n}: Gauss con intercambio=3 {s}; con 1 XOR {u}; lo mismo eligiendo entre la matriz y su traspuesta {t}; optimo {o}. Ahorro {100*(1-o/s):.1f} / {100*(1-o/u):.1f} / {100*(1-o/t):.1f} %")
    v8,n8,a8=bfs(8,3); print("8 bits radio 3:",n8,sum(n8))
if que=="logicas":
    # monoides de funciones de 4 puntos con 28 elementos, cerrados, que necesiten 3 coordenadas. ¿Hay mas de uno?
    T=list(itertools.product(range(4),repeat=4)); ID=(0,1,2,3); R=random.Random(1); hall={}
    def cierra(gens,tope=28):
        S=set(gens)|{ID}; P=list(S)
        while P:
            f=P.pop()
            for g in list(gens):
                for h in (tuple(f[g[x]] for x in range(4)),):
                    if h not in S:
                        S.add(h); P.append(h)
                        if len(S)>tope: return None
        return S
    def minsep(F):
        for k in range(1,5):
            for q in itertools.combinations(range(4),k):
                if len({tuple(f[i] for i in q) for f in F})==len(F): return k
    for _ in range(400000):
        S=cierra([R.choice(T) for _ in range(R.choice((2,3,3,4)))])
        if S and len(S)==28: hall[frozenset(S)]=1
    c=collections.Counter()
    ej={}
    for S in hall:
        k=(minsep(S),sum(len(set(f))==4 for f in S),all(f[3]==f[0]^f[1]^f[2] for f in S)); c[k]+=1; ej[k]=1
    print("monoides cerrados de 28 funciones hallados al azar:",len(hall)); print("  (coordenadas minimas, nº de permutaciones, cumple el XOR) -> cuantos"); [print("  ",k,v) for k,v in sorted(c.items())]
if que=="rango":
    tot={}
    N=20000; t=np.arange(N+1); pc=np.array([bin(k).count("1") for k in t]); bl=np.array([int(k).bit_length() for k in t]); cs=lambda x: np.r_[0,np.cumsum(x.astype(float))]
    A={n:(cs(x),cs(x**2)) for n,x in (("t",t.astype(float)),("pc",pc.astype(float)),("bp",(bl+pc).astype(float)))}
    def z(n,lo,hi,suma,m):
        a,b=A[n]; k=hi-lo+1; mu=(a[hi+1]-a[lo])/k; s=((b[hi+1]-b[lo])/k-mu*mu)**.5; return (suma-m*mu)/(s*m**.5)
    ok=[]
    for lo in range(0,5001,50):
        for hi in range(max(lo+100,5000),14001,100):
            q=[z("t",lo,hi,1656608,300),z("bp",lo,hi,5808,300),z("t",lo,hi,2709030,480),z("pc",lo,hi,3234,480)]
            if max(map(abs,q))<2: ok.append((lo,hi,round(max(map(abs,q)),2)))
    print("rangos [lo,hi] compatibles (|z|<2 en las cuatro):",len(ok),"lo de",min(o[0] for o in ok),"a",max(o[0] for o in ok),"; hi de",min(o[1] for o in ok),"a",max(o[1] for o in ok)); print("  ejemplos",sorted(ok,key=lambda o:o[2])[:6])
if que=="recurrencia":
    print("4 observaciones, verdad con k componentes. % aceptado: (A) Hankel no singular, como el revisor; (B) ademas exige DOS razones distintas y no nulas en el cuerpo")
    for p in (31,1009,10007):
        cuad={x*x%p for x in range(p)}
        for k in (2,3,4):
            R=random.Random(9); a=b=0; M=4000
            for _ in range(M):
                r=R.sample(range(1,p),k); u=[R.randrange(1,p) for _ in r]; s=[sum(x*pow(y,t,p) for x,y in zip(u,r))%p for t in range(4)]
                D=(s[0]*s[2]-s[1]*s[1])%p
                if D==0: continue
                i=pow(D,-1,p); c1=(s[0]*s[3]-s[1]*s[2])*i%p; c0=(s[1]*s[3]-s[2]*s[2])*i%p     # s2=c1 s1 - c0 s0
                a+=1; d=(c1*c1-4*c0)%p; b+= d!=0 and d in cuad and c0!=0
            print(f"  p={p} k={k}: A {100*a/M:.1f} %   B {100*b/M:.1f} %")
    g=np.random.default_rng(4); a=b=0; M=20000
    for _ in range(M):
        while True:
            r=np.sort(g.uniform(.3,1.1,3))
            if np.diff(r).min()>.05: break
        u=g.uniform(1,3,3)*g.choice([-1,1],3); s=[(u*r**t).sum() for t in range(4)]; H=np.array([[s[0],s[1]],[s[1],s[2]]]); c=np.linalg.solve(H,[s[2],s[3]]); d=c[1]**2+4*c[0]; a+=1
        if d>1e-9:
            q=(c[1]+np.array([-1,1])*d**.5)/2; b+= (q>0).all() and (q<1.5).all()
    print(f"  reales, k=3 con razones en [0,3 1,1]: A 100 %  B (dos razones reales positivas <1,5) {100*b/M:.1f} %")
if que=="lstar":
    def aut(R,n,k):
        while True:
            D=[[R.randrange(n) for _ in range(k)] for _ in range(n)]; F=[R.randrange(2) for _ in range(n)]
            vis={0}; P=[0]
            while P:
                s=P.pop()
                for q in D[s]:
                    if q not in vis: vis.add(q); P.append(q)
            if len(vis)<n: continue
            c=F[:]
            for _ in range(n):
                ids={}; c=[ids.setdefault((c[s],)+tuple(c[q] for q in D[s]),len(ids)) for s in range(n)]
            if len(set(c))==n: return D,F
    def ce(D,F,E,G,k):
        q=collections.deque([(0,0,())]); v={(0,0)}
        while q:
            a,b,w=q.popleft()
            if F[a]!=G[b]: return w
            for x in range(k):
                z=(D[a][x],E[b][x])
                if z not in v: v.add(z); q.append((*z,w+(x,)))
    def lstar(D,F,k,clasico):
        mem={}
        def m(w):
            if w not in mem:
                s=0
                for x in w: s=D[s][x]
                mem[w]=F[s]
            return mem[w]
        S=[()]; E=[()]; fila=lambda s: tuple(m(s+e) for e in E)
        while True:
            cam=True
            while cam:
                cam=False; T={fila(s) for s in S}
                for s in list(S):
                    for x in range(k):
                        if fila(s+(x,)) not in T: S.append(s+(x,)); T.add(fila(s+(x,))); cam=True
                if clasico and not cam:
                    for s,t in itertools.combinations(S,2):
                        if fila(s)==fila(t):
                            for x in range(k):
                                for e in E:
                                    if m(s+(x,)+e)!=m(t+(x,)+e): E.append((x,)+e); cam=True; break
                                if cam: break
                        if cam: break
            rep={}
            for s in S: rep.setdefault(fila(s),s)
            L=list(rep); num={f:i for i,f in enumerate(L)}; D2=[[num[fila(rep[f]+(x,))] for x in range(k)] for f in L]; G=[m(rep[f]) for f in L]
            w=ce(D,F,D2,G,k)
            if w is None: return len(mem)
            if clasico: S+=[w[:i] for i in range(1,len(w)+1) if w[:i] not in S]
            else:
                def pre(i):
                    s=0
                    for x in w[:i]: s=D2[s][x]
                    return rep[L[s]]+w[i:]
                lo,hi=0,len(w); v0=m(pre(0))
                while hi-lo>1:
                    q=(lo+hi)//2
                    if m(pre(q))==v0: lo=q
                    else: hi=q
                E.append(w[hi:])
    print("consultas de L* con oraculo por cada 40 automatas de 7 estados (documento 4.994)")
    for k in (2,3,4,5):
        R=random.Random(11); A=[aut(R,7,k) for _ in range(200)]
        for c in (True,False): print(f"  {k} letras, {'clasico' if c else 'busqueda binaria'}: {sum(lstar(D,F,k,c) for D,F in A)/5:.0f}",flush=True)
