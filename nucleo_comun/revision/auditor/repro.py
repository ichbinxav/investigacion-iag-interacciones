# Reproducción independiente: NO importa nucleo.py, banco.py ni adaptadores
import numpy as np, json, gzip, hashlib, collections, os
from scipy.stats import beta
BASE=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
half=lambda s:int(hashlib.sha256(b'nucleo-comun-20261223-'+s.encode()).hexdigest()[-1],16)&1
cp=lambda k,n,d=.05: beta.ppf(1-d,k+1,n-k)
def boot(a,b,n=2000):
    r=np.random.default_rng(99); q=[]
    for _ in range(n):
        i=r.integers(0,len(a),len(a)); q.append(a[i].sum()/b[i].sum())
    return a.sum()/b.sum(),np.quantile(q,[.025,.975])
z=np.load(BASE+'/datos/votos.npz'); v=z['voto']; n=z['n']; fin=np.cumsum(n); ini=fin-n
print('votos: imágenes',len(n),'votos',len(v),'n min/max',n.min(),n.max(),'clases',v.min(),v.max())
G={'dev':[],'exa':[]}
for i in range(len(n)): G['exa' if half(f'img:{i}') else 'dev'].append(i)
print('reparto votos',{k:len(x) for k,x in G.items()})
def corre(i,regla):
    c=[0]*10; w=v[ini[i]:fin[i]]; t=0
    for x in w:
        c[x]+=1; t+=1; o=sorted(c)
        if regla(o,t): break
    tot=[int((w==k).sum()) for k in range(10)]
    pick=c.index(max(c)); return t, tot[pick]!=max(tot)
for nom,E in G.items():
    ref=np.array([n[i] for i in E],float)
    out={}
    for r,f in (('ventaja3',lambda o,t:o[-1]-o[-2]>=3),('k7',lambda o,t:t>=7)):
        x=np.array([corre(i,f) for i in E],float); out[r]=x
        k=int(x[:,1].sum()); print(nom,r,'coste',x[:,0].mean(),'fallos',k,'tasa',k/len(E),'ahorro',1-x[:,0].sum()/ref.sum(),'CP95 sup',round(cp(k,len(E)),5))
    print(nom,'ref',ref.mean(),'razón ventaja3/k7',boot(out['ventaja3'][:,0],out['k7'][:,0]))
    # frontera completa de ventaja
    for m in (2,3,4):
        x=np.array([corre(i,lambda o,t:o[-1]-o[-2]>=m) for i in E],float); print('   ventaja',m,x[:,0].mean(),x[:,1].mean())
R=[json.loads(l) for l in gzip.open(BASE+'/datos/selector.jsonl.gz','rt')]
print('selector filas',len(R),'ids únicos',len({r['id'] for r in R}),'preguntas únicas',len({r['q'].strip().lower() for r in R}),'sin evidencia',sum(not r['hace'] for r in R))
ev=collections.Counter(len(r['hace']) for r in R); print('frases de evidencia',sorted(ev.items()))
qs=collections.defaultdict(set)
for r in R: qs[r['q'].strip().lower()].add(half(r['id']))
print('preguntas repetidas a ambos lados del reparto',sum(len(x)>1 for x in qs.values()))
for lado,nom in ((0,'dev'),(1,'exa')):
    E=[r for r in R if half(r['id'])==lado]; print(nom,len(E))
    C=np.zeros((len(E),7)); F=np.zeros((len(E),7),bool)
    for a,r in enumerate(E):
        frases=set(); need={(j,k) for j,k in r['hace']}
        F[a,0]=bool(need)
        for t,plan in enumerate(r['planes'],1):
            for j,k in plan: frases.add((j,k))
            C[a,t]=sum(r['ts'][j][k] for j,k in frases)+sum(r['tt'][j] for j in set(j for j,_ in frases)); F[a,t]=not need<=frases
    for t in range(1,7): print('  tamaño',t,'coste',C[:,t].mean(),'ahorro',1-C[:,t].sum()/C[:,6].sum(),'fallos',int(F[:,t].sum()),'tasa',F[:,t].mean(),'CP95',round(cp(int(F[:,t].sum()),len(E)),5))
Do=[json.loads(l) for l in gzip.open(BASE+'/datos/documentos.jsonl.gz','rt')]
print('documentos',len(Do),'mismos ids que selector y mismo orden',[d['id'] for d in Do]==[r['id'] for r in R],'dev/exa',sum(half(d['id'])==0 for d in Do),sum(half(d['id']) for d in Do),'n docs',collections.Counter(len(d['d']) for d in Do),'sin evidencia',sum(not d['hace'] for d in Do),'evidencia',collections.Counter(len(d['hace']) for d in Do))
for l,nom in ((0,'dev'),(1,'exa')):
    E=[d for d in Do if half(d['id'])==l]; print(nom,'ref',np.mean([sum(d['tok']) for d in E]),'prior',np.mean([sum(d['tok'][j] for j in d['prior']) for d in E]),sum(not set(d['hace'])<=set(d['prior']) for d in E))
T=[set(),set()]
for d in Do: T[half(d['id'])]|=set(d['t'])
print('títulos dev/exa/compartidos',len(T[0]),len(T[1]),len(T[0]&T[1]))
print('CP95 documentos: núcleo 23/1632',cp(23,1632),'enlace umbral 35/1632',cp(35,1632))
