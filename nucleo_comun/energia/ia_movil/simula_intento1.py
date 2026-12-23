"""Cuenta pasadas y propuestas sobre las respuestas guardadas. Sin red neuronal. Coste de pasada: m+(1-m)(1+g)."""
import json,random,collections
F=[json.loads(l) for l in open('fichas.jsonl')]
for r in F: r['s']=r['ctx']+r['sal']; r['p']=len(r['ctx'])
K=16
def tabla(r):
    """por posición: (longitud de coincidencia hasta 8, propuestas correctas seguidas hasta K, propuestas disponibles)."""
    s,p=r['s'],r['p']; vis={}; out=[]
    for i in range(1,len(s)):
        if i>=p:
            L=0;j=None
            for n in range(8,0,-1):
                if i>=n:
                    j=vis.get(tuple(s[i-n:i]))
                    if j is not None: L=n;break
            a=0;d=0
            if j is not None:
                d=min(K,i-j)                       # solo se copia texto ya escrito
                while a<d and i+a<len(s) and s[j+a]==s[i+a]: a+=1
            out.append((L,a,d))
        for n in range(1,9):
            if i>=n: vis[tuple(s[i-n:i])]=i        # la aparición más reciente que ya tiene continuación
    return out
for r in F: r['t']=tabla(r)
def corre(r,m,g_de):
    t=r['t'];i=0;c=0;pas=0;prop=0;ac=0;ult=0
    while i<len(t):
        L,a,d=t[i]; g=min(d,g_de(L,ult),len(t)-i-1); k=min(a,g)
        c+=m+(1-m)*(1+g); pas+=1; prop+=g; ac+=k; i+=k+1
        if g: ult=1 if k==g else -1
    return c,len(t),pas,prop,ac
def suma(R,m,g):
    z=[corre(r,m,g) for r in R]; return [sum(x) for x in zip(*z)]
def equil(R,m,g):       # media por tipo de coste/ficha
    d=collections.defaultdict(list)
    for r in R: d[r['tarea']].append(r)
    return sum((lambda z:z[0]/z[1])(suma(v,m,g)) for v in d.values())/len(d)
def suelo(r,m):
    t=r['t'];n=len(t);V=[0.]*(n+1)
    for i in range(n-1,-1,-1):
        a=min(t[i][1],n-i-1); V[i]=min(m+(1-m)*(1+k)+V[i+k+1] for k in range(a+1))
    return V[0],n
aj=[r for r in F if r['doc']<4]; ex=[r for r in F if r['doc']>=4]
def fija(A,m):
    return min((equil(A,m,lambda L,u,n=n,G=G:G if L>=n else 0),n,G) for n in range(1,9) for G in (1,2,3,4,6,8,12,16))
def aprende(A,m):
    """prob. de que acierten las j primeras, por coincidencia y resultado de la última propuesta; luego umbral (1-m)/rho iterando rho."""
    h=collections.defaultdict(lambda:[0,[0]*(K+1)])
    for r in A:
        ult=0
        i=0
        while i<len(r['t']):
            L,a,d=r['t'][i]
            if L:
                q=h[L,ult]; q[0]+=1
                for j in range(1,min(a,K)+1): q[1][j]+=1
                ult=1 if a>=4 else -1
            i+=max(1,min(a,8)+1)
    rho=1.
    for _ in range(12):
        G={}
        for k,(n,q) in h.items():
            g=0
            while g<K and (q[g+1]+.2)/(n+1)>(1-m)/rho: g+=1
            G[k]=g
        pol=lambda L,u,G=G:G.get((L,u),0)
        z=[equil(A,m,pol)]; 
        if abs(z[0]-rho)<1e-9: break
        rho=z[0]
    return rho,G,pol
random.seed(1); res={}
tipos=list(dict.fromkeys(r['tarea'] for r in F))
for m in (.5,.7,.79,.9,.98):
    fa,n,G=fija(aj,m); pf=lambda L,u:G if L>=n else 0
    ra,tab,pa=aprende(aj,m)
    f,a=equil(ex,m,pf),equil(ex,m,pa); B=[]
    por=collections.defaultdict(list)
    for r in ex: por[r['tarea'],r['doc']].append(r)
    for _ in range(1000):
        def media(p,ds):
            return sum((lambda z:z[0]/z[1])([sum(x) for x in zip(*[C[p][k,d] for d in ds[k]])]) for k in tipos)/len(tipos)
        if _==0: C=[{q:suma(v,m,P) for q,v in por.items()} for P in (pf,pa)]
        comun=[random.choice(range(4,8)) for _ in range(4)]+[random.choice(range(8,12)) for _ in range(4)]
        ds={k:[d for d in comun if (k,d) in por] for k in tipos}
        B.append(media(1,ds)/media(0,ds))
    B.sort(); t={}
    for k in tipos:
        R=[r for r in ex if r['tarea']==k]; z=suma(R,m,pf);y=suma(R,m,pa); s=[suelo(r,m) for r in R]
        t[k]=dict(fija=z[0]/z[1],adapt=y[0]/y[1],suelo=sum(x[0] for x in s)/sum(x[1] for x in s),L=z[1]/z[2],acierto=z[4]/max(1,z[3]))
    res[m]=dict(rival=(n,G),fija=f,adapt=a,razon=a/f,ic=(B[25],B[974]),tipos=t,tabla={str(k):v for k,v in sorted(tab.items())})
    print(f"\nm={m} rival coincidencia>={n} propone {G} | fija {f:.3f} adapt {a:.3f} razón {a/f:.3f} [{B[25]:.3f};{B[974]:.3f}]")
    for k,v in t.items(): print(f"  {k:9s}"+' '.join(f"{x} {y:.3f}" for x,y in v.items()))
json.dump(res,open('resultado.json','w'),indent=1)
