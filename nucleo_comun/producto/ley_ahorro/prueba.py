import numpy as np, itertools, json, time
from scipy.optimize import linprog, brentq
from scipy.stats import norm
from scipy.sparse import lil_matrix
rng=np.random.default_rng(7); t0=time.time(); R={}
def guarda(k,v): R[k]=v; json.dump(R,open('resultados.json','w'),indent=1); print(k,v,round(time.time()-t0,1),flush=True)
# ---------- suelo medio: dual  max W-K d
def suelo(tv,f,mu,d,c=None):   # tv(x,y)->vector por consulta
    m=len(f); pares=[(x,y) for x in range(m) for y in range(m) if f[x]!=f[y]]
    if not pares: return 0.
    q=len(tv(0,1)); c=np.ones(q) if c is None else c; P=len(pares)
    A=lil_matrix((m*q+m,P+1)); b=np.zeros(m*q+m)
    for x in range(m): b[x*q:x*q+q]=mu[x]*c; A[m*q+x,P]=-mu[x]
    for j,(x,y) in enumerate(pares):
        for i,v in enumerate(tv(x,y)):
            if v: A[x*q+i,j]=v
        A[m*q+x,j]+=1; A[m*q+y,j]+=1
    obj=-np.ones(P+1); obj[P]=d
    r=linprog(obj,A_ub=A.tocsr(),b_ub=b,bounds=(0,None),method='highs'); assert r.status==0,r.message
    return -r.fun
# ---------- óptimo exacto: cada bit se lee hasta r veces con error eps
def prepara(n,r,eps):
    X=np.array(list(itertools.product([0,1],repeat=n)))
    loc=[(a,b) for a in range(r+1) for b in range(r+1-a)]
    E=sorted(itertools.product(loc,repeat=n),key=lambda s:-sum(a+b for a,b in s)); ix={s:i for i,s in enumerate(E)}
    L=np.ones((len(E),2**n))
    for i,s in enumerate(E):
        for j,(a,b) in enumerate(s):   # a lecturas 0, b lecturas 1
            p1=np.where(X[:,j]==1,1-eps,eps); L[i]*=(1-p1)**a*p1**b
    hij=[]
    for s in E:
        h=[]
        for j,(a,b) in enumerate(s):
            if a+b<r: h.append((ix[s[:j]+((a+1,b),)+s[j+1:]],ix[s[:j]+((a,b+1),)+s[j+1:]]))
        hij.append(h)
    return X,L,hij
def optimo(L,hij,f,mu,d):
    M=L*mu; tot=M.sum(1); uno=M@f; err=np.minimum(uno,tot-uno).tolist(); tot=tot.tolist(); m=len(hij)
    def V(lam):
        v=[0.]*m
        for i in range(m):
            z=lam*err[i]
            for a,b in hij[i]:
                w=tot[i]+v[a]+v[b]
                if w<z: z=w
            v[i]=z
        return v[-1]
    g=lambda l:V(l)-l*d
    if d==0: return g(1e7)
    a,b=0.,1e4      # concava: razon aurea
    k=(5**.5-1)/2; c,e=b-k*(b-a),a+k*(b-a); gc,ge=g(c),g(e)
    for _ in range(60):
        if gc>=ge: b,e,ge=e,c,gc; c=b-k*(b-a); gc=g(c)
        else: a,c,gc=c,e,ge; e=a+k*(b-a); ge=g(e)
    return max(gc,ge,0.)
def tanda(n,r,eps,cuantas):
    X,L,hij=prepara(n,r,eps); tv=lambda x,y:(X[x]!=X[y])*(1-2*eps); m=2**n; q=[]; peor=-9
    for t in range(cuantas):
        f=rng.integers(0,2,m)
        if f.min()==f.max(): continue
        mu=np.ones(m)/m if t%2 else rng.dirichlet(np.ones(m)); d=[0,.02,.1][t%3]
        if eps and d==0: d=.15
        s,o=suelo(tv,f,mu,d),optimo(L,hij,f,mu,d)
        # con ruido y tope de lecturas, d puede ser inalcanzable: g crece sin techo, y el suelo sigue siendo valido
        peor=max(peor,s-o)
        if o>1e-6 and o<n*r+1e-6: q.append(s/o)
    return dict(casos=cuantas,peor_exceso=float(peor),razon_mediana=float(np.median(q)),razon_min=float(min(q)),razon_max=float(max(q)))
guarda('B_3bits',tanda(3,1,0.,150)); guarda('B_4bits',tanda(4,1,0.,60)); guarda('B_3bits_ruido',tanda(3,2,.1,30))
# ---------- ley del margen
phi=lambda e:(1-2*e)*np.log((1-e)/e)
eg=np.concatenate([np.geomspace(1e-14,1e-3,4000),np.linspace(1.001e-3,.5,6000)]); dphi=2*np.log((1-eg)/eg)+(1-2*eg)/(eg*(1-eg))
def suelo_margen(M,d):
    k=2*M**2
    ef=lambda lam:np.interp(-lam*k,-dphi,eg)
    l=np.exp(brentq(lambda u:ef(np.exp(u)).mean()-d,-40,60)); e=ef(l); return float((phi(e)/k).mean()),float((e>.25).mean())
def fija(M,d): return brentq(lambda N:norm.sf(np.sqrt(N)*M).mean()-d,1e-6,1e9)
def leyes(u):
    return {'constante':np.ones_like(u),'dos_niveles_80_20':np.where(u<.2,1,3.),'lognormal':np.exp(.6*norm.ppf(u)),'medio_normal':norm.ppf(.5+u/2)}
U=(np.arange(4000)+.5)/4000
for nom in leyes(U):
    for d in (.05,.01):
        M=leyes(U)[nom]; esc=np.sqrt(fija(M,d)/150); M=M*esc; N=fija(M,d); s,dej=suelo_margen(M,d)
        def datos(m):
            mm=leyes(rng.random(m))[nom]*esc; H=1200
            return mm,np.cumsum(rng.standard_normal((m,H),dtype=np.float32)+mm[:,None].astype(np.float32),1)
        def corre(S,fam,a,H,r):
            n=np.arange(1,S.shape[1]+1); b=a*np.sqrt(n+r) if fam=='raiz' else a*np.ones(len(n))
            W=np.abs(S[:,:H])>=b[:H]; W[:,-1]=True; T=W.argmax(1); return T+1,S[np.arange(len(S)),T]<0
        r=1/np.mean(M**2); Ma,Sa=datos(5000); best=None
        for fam,aa in (('raiz',np.linspace(.8,3.2,13)),('recta',np.linspace(3,40,20))):
            for a in aa:
                for H in (100,150,225,340,500,800,1200):
                    T,E=corre(Sa,fam,a,H,r)
                    if E.mean()<=.9*d and (best is None or T.mean()<best[0]): best=(T.mean(),fam,float(a),H)
        del Sa; T=[];E=[]
        for _ in range(3):
            Mb,Sb=datos(5000); t,e=corre(Sb,*best[1:],r); T.append(t);E.append(e)
        T=np.concatenate(T);E=np.concatenate(E)
        guarda(f'margen_{nom}_{d}',dict(fija=round(N,1),suelo=round(s,1),techo_ahorro=round(1-s/N,3),regla=best[1:],coste=round(float(T.mean()),1),et=round(float(T.std()/len(T)**.5),2),error=round(float(E.mean()),4),ahorro=round(1-float(T.mean())/N,3),p99_coste=int(np.quantile(T,.99)),abandonados=round(dej,3)))
# ---------- dígitos: suelo de una lista cerrada de fotos
from sklearn.datasets import load_digits
D=load_digits(); ii=rng.permutation(len(D.target))[:100]; B=D.images[ii].reshape(100,4,2,4,2).transpose(0,1,3,2,4).reshape(100,16,4); f=D.target[ii]
G=(B[:,None]!=B[None]).any(-1)
guarda('digitos_100fotos',dict(bloques=16,suelo_riesgo1=float(suelo(lambda x,y:G[x,y],f,np.ones(100)/100,.01)),fraccion_bloques_distintos=float(np.mean([G[x,y].mean() for x in range(100) for y in range(100) if f[x]!=f[y]]))))
