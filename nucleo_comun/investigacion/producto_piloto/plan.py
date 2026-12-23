"""Cuentas del piloto. Solo usa la mitad de DESARROLLO de votos, y solo para planificar (no confirma nada)."""
import hashlib, itertools, json, sys, numpy as np
from scipy import stats
R={}
def guarda(k,v): R[k]=v; json.dump(R,open('plan.json','w'),indent=1,ensure_ascii=False); print(k,json.dumps(v,ensure_ascii=False),flush=True)
# ---------- 0. comprobaciones pequeñas
def gana(v):                       # más votada; empate: la que apareció antes
    return max(dict.fromkeys(v),key=lambda c:(v.count(c),-v.index(c)))
def exacta(v,K):                   # votos leídos cuando ninguna continuación cambia el ganador
    k=len(v); assert k==K
    for t in range(1,K+1):
        p=v[:t]; o=dict.fromkeys(p); g=gana(p); r=K-t; ok=True
        for c in o:
            if c!=g:
                d=p.count(g)-p.count(c)-r
                if d<0 or (d==0 and p.index(c)<p.index(g)): ok=False
        if r>p.count(g): ok=False     # una clase aún no vista; con r==cuenta empata y pierde, por aparecer después
        if ok: return t,g
def margen(v,m):                   # para con m de ventaja, tope len(v)
    for t in range(1,len(v)+1):
        c=sorted((v[:t].count(x) for x in set(v[:t])),reverse=True)+[0]
        if c[0]-c[1]>=m: return t,gana(v[:t])
    return len(v),gana(v)
n=mal=nomin=menor=0
for K,C in((3,3),(5,3),(4,4),(7,2)):
    for v in itertools.product(range(C),repeat=K):
        t,g=exacta(v,K); n+=1; mal+=g!=gana(v); menor+=t<K//2+(K%2)
        # minimalidad: un voto antes existe continuación con otro ganador (con una clase nueva permitida)
        if t>1:
            nomin+=len({gana(v[:t-1]+w) for w in itertools.product(range(C+1),repeat=K-t+1)})==1
guarda('exacta_enumerada',dict(secuencias=n,ganador_distinto=mal,no_minimas=nomin,menos_de_mitad=menor))
# ---------- 1. tamaño para calidad (binomial exacta)
def tam(d,p,a=.05,b=.1):
    for c in range(0,400):
        lo,hi=c+1,10**6
        while lo<hi:
            m=(lo+hi)//2
            if stats.binom.cdf(c,m,d)<=a: hi=m
            else: lo=m+1
        pw=stats.binom.cdf(c,lo,p)
        if pw>=1-b: return lo,c,round(float(pw),3)
guarda('n_calidad',{f'{d}|{f}':tam(d,d*f) for d in(.005,.01,.02,.03) for f in(0,.1,.25,.5)})
z=stats.norm.ppf(.95)+stats.norm.ppf(.9)
guarda('n_por_brazo_sin_emparejar',{f'error {p}, margen {d}':int(np.ceil(z*z*2*p*(1-p)/d/d)) for p in(.02,.05,.1) for d in(.01,.02)})
# ---------- 2. pares de lotes para el dinero
def pares(ef,t,a=.05,b=.1):
    for n in range(4,2000):
        if 1-stats.nct.cdf(stats.t.ppf(1-a,n-1),n-1,ef/t*n**.5)>=1-b: return n
guarda('pares_lotes',{f'holgura {e}, desv {t}':pares(e,t) for e in(.05,.1,.15,.2) for t in(.05,.1,.15,.2,.3)})
# ---------- 3. banco de votos, mitad de desarrollo
z=np.load('../../datos/votos.npz'); V=np.split(z['voto'],np.cumsum(z['n'])[:-1])
D=[i for i in range(10000) if int(hashlib.sha256(f'nucleo-comun-20261223-img:{i}'.encode()).hexdigest(),16)%2==0]
dif=np.array([1-np.bincount(V[i]).max()/len(V[i]) for i in D]); T={}; guardado={}
for K in(3,5,7,11):
    A=[tuple(int(x) for x in V[i][:K]) for i in D]; ref=[gana(v) for v in A]
    f={'exacta':[exacta(v,K) for v in A],'ventaja 2':[margen(v,2) for v in A],'ventaja 3':[margen(v,3) for v in A]}
    for k in range(1,K,2): f[f'fijo {k}']=[(k,gana(v[:k])) for v in A]
    for nom,x in f.items():
        c=np.array([a for a,_ in x]); y=np.array([g!=r for (_,g),r in zip(x,ref)]); h=dif>=.2
        T[f'K={K} {nom}']=dict(votos=round(c.mean(),3),desv=round(c.std(),3),ahorro=round(1-c.mean()/K,4),discrepa=round(y.mean(),5),ahorro_dif=round(1-c[h].mean()/K,3),discrepa_dif=round(y[h].mean(),4)); guardado[K,nom]=(c,y)
guarda('casos_desarrollo',dict(n=len(D),dificiles=int((dif>=.2).sum()))); guarda('banco',T)
np.savez_compressed('k5.npz',ce=guardado[5,'exacta'][0],cr=guardado[5,'ventaja 2'][0],yr=guardado[5,'ventaja 2'][1])
