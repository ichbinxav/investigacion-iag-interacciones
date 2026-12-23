"""Cuentas del cierre. Solo mitades de DESARROLLO; no abre ningun examen."""
import json,re,hashlib,collections,itertools,numpy as np
from scipy import stats
F=open('cierre.txt','a')
def p(*a): print(*a,flush=True); print(*a,file=F,flush=True)
# 1. votos: rondas y votos de 3+2 y 3+1+1 (K=5)
def gana(v): return max(dict.fromkeys(v),key=lambda c:(v.count(c),-v.index(c)))
def decidida(w,K):
    t=len(w); return len({gana(w+x) for x in itertools.product(sorted(set(w))+[99],repeat=K-t)})==1
z=np.load('../../datos/votos.npz'); V=np.split(z['voto'],np.cumsum(z['n'])[:-1])
D=[i for i in range(10000) if int(hashlib.sha256(f'nucleo-comun-20261223-img:{i}'.encode()).hexdigest(),16)%2==0]
h=np.array([1-np.bincount(V[i]).max()/len(V[i]) for i in D])>=.2
q=[];s=[];mal=0
for i in D:
    v=tuple(int(x) for x in V[i][:5]); a=len(set(v[:3]))>1; b=a and not decidida(v[:4],5); q.append(a); s.append(b); mal+= (not b) and gana(v[:4] if a else v[:3])!=gana(v)
q=np.array(q);s=np.array(s)
for n,m in(('todos',h|~h),('dificiles',h)):
    Q,S=q[m].mean(),s[m].mean(); p('votos',n,'n',m.sum(),'q',round(Q,4),'s',round(S,4),'votos 3+2',round(3+2*Q,3),'3+1+1',round(3+Q+S,3),'ronda rentable si cuesta menos de',round((Q-S)/S,2),'votos; cambios',mal)
Q,S=q.mean(),s.mean()
p('lote de 100 necesita 2a ronda',1-(1-Q)**100,'3a',1-(1-S)**100)
# 2. pares: dinero y plazo medio por caso (margen +25 %)
def pot(ef,sd,n): return 1-stats.nct.cdf(stats.t.ppf(.95,n-1),n-1,ef/sd*n**.5)
def pares(ef,sd,b): return next((n for n in range(4,5000) if pot(ef,sd,n)>=b),None)
for nom,neto,rond in(('3+2',.9-(3+2*Q)/5,1+Q),('3+1+1',.9-(3+Q+S)/5,1+Q+S)):
  for tau in(.1,.2,.3):
    sm=tau*((1+.81)/2)**.5; st=tau*((1+1.25**2)/2)**.5; em=neto-.10; et=1.25-rond
    a,b=pot(em,sm,16),pot(et,st,16); n=next(n for n in range(4,5000) if pot(em,sm,n)+pot(et,st,n)-1>=.9)
    p('pares',nom,'tau',tau,'neto',round(neto,3),'rondas medias',round(rond,3),'pot dinero16',round(a,3),'pot plazo16',round(b,3),'conjunta garantizada16',round(a+b-1,3),'pares para 90% conjunta',n)
# 3. MuSiQue: componentes y reparto por piezas
R=[json.loads(l)['id'] for l in open('../../datos_nuevos/musique/desarrollo.jsonl')]
I=[frozenset(re.findall(r'\d+',r.split('__',1)[1])) for r in R]; H=[r[0] for r in R]
pa={}
def f(x):
    pa.setdefault(x,x)
    while pa[x]!=x: pa[x]=pa[pa[x]]; x=pa[x]
    return x
for c in I:
    c=list(c)
    for x in c[1:]: pa[f(c[0])]=f(x)
C=collections.Counter(f(next(iter(c))) for c in I); p('componentes',len(C),'mayores',[v for _,v in C.most_common(5)],'de',len(I),'distinto numero de piezas que de pasos',sum(len(c)!=int(k) for c,k in zip(I,H)))
lado=lambda x:int(hashlib.sha256(('pieza-'+x).encode()).hexdigest(),16)%2
def mz(ix): c=collections.Counter(H[i] for i in ix); return len(ix),{k:round(v/len(ix),3) for k,v in sorted(c.items())}
def sueltas(ix):
    us=set();o=[]
    for i in sorted(ix,key=lambda i:hashlib.sha256(('orden-'+R[i]).encode()).hexdigest()):
        if not I[i]&us: us|=I[i];o.append(i)
    return o
for l in(0,1):
    ix=[i for i,c in enumerate(I) if {lado(x) for x in c}=={l}]; p('lado',l,mz(ix),'sin piezas comunes entre si',mz(sueltas(ix)))
m=[int(hashlib.sha256(('mitad-'+r).encode()).hexdigest(),16)%2 for r in R]; A=set().union(*[c for c,k in zip(I,m) if k])
p('una mitad sin ninguna pieza de la otra',mz([i for i,k in enumerate(m) if not k and not I[i]&A]),'de',m.count(0))
