"""Comprobaciones del arbitro. Solo mitades de DESARROLLO; no abre ningun examen."""
import json,re,hashlib,collections,numpy as np
from scipy import stats
def p(*a): print(*a,flush=True)
b=stats.binom
p('n1200/6',{q:round(float(b.cdf(6,1200,q)),4) for q in(.0025,.01)},'alarma',round(float(b.sf(6,320,.01)),4))
for r in(.01,.02,.05):
    for f in(.5,.25):
        for c in range(60):
            n=next(n for n in range(int((c+1)/r*.9),200000) if b.cdf(c,n,r)<=.05)
            if b.cdf(c,n,r*f)>=.9: p('riesgo',r,f,'n exacto',n,'c',c); break
z=stats.norm.ppf(1-1/60)+stats.norm.ppf(.9); p('coste',{(s,d):round(z*z*s*s/d/d) for s in(.25,.35) for d in(.03,.05,.1)})
B='../../datos_nuevos/'
g=np.load(B+'galaxy_zoo/desarrollo.npz',allow_pickle=False); p('galaxy',{k:(g[k].shape,str(g[k].dtype)) for k in g.files})
for k in g.files: p(k,g[k][:4])
R=[json.loads(l) for l in open(B+'musique/desarrollo.jsonl')]
S=lambda r:set(re.findall(r'\d+',r['id'].split('__',1)[1])); H=lambda r:r['id'][0]
o=sorted(R,key=lambda r:hashlib.sha256(('cuatro-'+r['id']).encode()).hexdigest()); us=set(); el=[]
for r in o:
    s=S(r)
    if not s&us: us|=s; el.append(r)
mz=lambda x:{k:round(v/len(x),3) for k,v in sorted(collections.Counter(map(H,x)).items())}
p('musique todas',len(R),mz(R),'elegidas',len(el),mz(el))
m=[int(hashlib.sha256(('arb-'+r['id']).encode()).hexdigest(),16)%2 for r in R]
A=set().union(*[S(r) for r,q in zip(R,m) if q]); q=[bool(S(r)&A) for r,k in zip(R,m) if not k]; p('una mitad al azar de desarrollo comparte subpregunta con la otra',round(np.mean(q),3),len(q))
allS=set().union(*[S(r) for r in R]); rng=0
q=[1-0 for r in el if S(r)&A]; p('de las elegidas, comparten con esa media mitad',round(len(q)/len(el),3))
