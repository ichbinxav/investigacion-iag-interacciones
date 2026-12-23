# Juegos exactos con costes por bit: valor V del exceso, cota inferior por familias, algoritmo de precios.
import itertools, random, json, time, sys
def prepara(n,w,k):
    W=[list(range(s,s+w)) for s in range(n-w+1)]
    return W
def certs(n,w,k,c):
    m=w-k+1; W=[sum(1<<i for i in range(s,s+w)) for s in range(n-w+1)]
    N=1<<n; cost=[sum(c[i] for i in range(n) if S>>i&1) for S in range(N)]
    orden=sorted(range(N),key=lambda S:cost[S]); pc=[bin(S).count('1') for S in range(N)]
    C=[0]*N
    for x in range(N):
        req=[(v&x,k) if pc[v&x]>=k else (v&~x,m) for v in W]
        for S in orden:
            if all(pc[S&a]>=r for a,r in req): C[x]=cost[S]; break
    return C
def valor(n,w,k,c,C):
    m=w-k+1; W=[sum(1<<i for i in range(s,s+w)) for s in range(n-w+1)]
    full=(1<<n)-1; memo={}
    def f(R,v):                       # leidas R, valores v; devuelve (V, min C compatible)
        if (R,v) in memo: return memo[R,v]
        if R==full: r=(sum(c)-C[v],C[v]); memo[R,v]=r; return r
        q=sum(c[i] for i in range(n) if R>>i&1); mejor=1e9; mc=None
        for i in range(n):
            if not R>>i&1:
                a=f(R|1<<i,v); b=f(R|1<<i,v|1<<i); mejor=min(mejor,max(a[0],b[0])); mc=min(a[1],b[1])
        if all(bin(u&v).count('1')>=k or bin(u&R&~v).count('1')>=m for u in W): mejor=q-mc
        memo[R,v]=(mejor,mc); return memo[R,v]
    return f(0,0)[0]
def inferior(n,w,k,c):                # Teorema 3: familias de conjuntos libres
    d=max(k,w-k+1)-1; W=[sum(1<<i for i in range(s,s+w)) for s in range(n-w+1)]; best=0
    for F in range(1<<n):
        T=set(); ok=True
        for u in W:
            t=bin(u&F).count('1')
            if t>d+1: ok=False;break
            if t==d+1: T.add(u&F)
        if ok and all(a&b==0 for a,b in itertools.combinations(T,2)):
            best=max(best,sum((lambda l:sum(l)-max(l))([c[i] for i in range(n) if a>>i&1]) for a in T))
    return best
def bloques(n,w,k,c):                 # candidata a cota superior: d mas caros por tramo de w+1, mejor desplazamiento
    d=max(k,w-k+1)-1; r=1e9
    for a in range(w+1):
        cor=[0]+list(range(a,n,w+1))+[n] if a else list(range(0,n,w+1))+[n]
        r=min(r,sum(sum(sorted(c[p:q])[-d:]) for p,q in zip(cor,cor[1:]) if q>p))
    return r
def precios(n,w,k,c,x):               # algoritmo de precios (Teorema 1); devuelve coste y Y
    m=w-k+1; res=list(c); R={}; Y=0
    for s in range(n-w+1):
        V=range(s,s+w)
        while True:
            a=sum(R.get(i)==1 for i in V); b=sum(R.get(i)==0 for i in V)
            if a>=k or b>=m: break
            M=max(k-a,m-b); S=sorted((i for i in V if i not in R),key=lambda i:res[i])[:M]
            e=res[S[0]]; Y+=e
            for i in S: res[i]-=e
            R[S[0]]=x>>S[0]&1
    return sum(c[i] for i in R),Y
def derecha(n,w,k,c,x):
    m=w-k+1;R={}
    for s in range(n-w+1):
        for i in range(s+w-1,s-1,-1):
            a=sum(R.get(j)==1 for j in range(s,s+w)); b=sum(R.get(j)==0 for j in range(s,s+w))
            if a>=k or b>=m: break
            if i not in R: R[i]=x>>i&1
    return sum(c[i] for i in R)
if __name__=="__main__":
    random.seed(1); t0=time.time(); out=open("juegos.jsonl","w")
    casos=[(n,w,k) for w in (3,4,5) for k in range(2,w) for n in range(w,8)]
    rep=0
    while time.time()-t0<40:
        for n,w,k in casos:
            if time.time()-t0>45: break
            c=[1]*n if rep==0 else [random.randint(1,6) for _ in range(n)]
            C=certs(n,w,k,c); V=valor(n,w,k,c,C)
            P=[precios(n,w,k,c,x) for x in range(1<<n)]
            r=dict(n=n,w=w,k=k,c=c,V=V,inf=inferior(n,w,k,c),bloq=bloques(n,w,k,c),
              pre=max(p[0]-C[x] for x,p in enumerate(P)),der=max(derecha(n,w,k,c,x)-C[x] for x in range(1<<n)),
              razon=max(p[0]/C[x] for x,p in enumerate(P)),dual_ok=all(p[1]<=C[x] and p[0]<=max(k,w-k+1)*p[1] for x,p in enumerate(P)))
            out.write(json.dumps(r)+"\n"); out.flush()
        rep+=1
