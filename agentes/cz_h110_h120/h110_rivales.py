"""H110: repetición de consultas y rival de pesada (Lindström / Cantor-Mills). Uso: h110_rivales.py CARPETA_H110 SALIDA"""
import sys,json,csv,random,collections
sys.path.insert(0,sys.argv[1])
import engine
from engine import Learner,Meter,refine,construct,split
from experiment import make,oracle
from residual import repair
import numpy as np
engine.decode=repair   # como hace validate.py

def sub(a):
    s=a
    while True:
        yield s
        if s==0:return
        s=(s-1)&a

class Lindstrom:
    """Preguntas fijas que determinan cualquier vector binario de n elementos con conteos."""
    def __init__(self,n):
        self.n=n;q=0;c=0
        while c<n:q+=1;c+=q.bit_count()
        self.q=q;self.masks=[0]*(q+1);self.coins={};nxt=0
        for a in range(1,q+1):
            k=a.bit_count();pares=[x for x in sub(a) if x and x.bit_count()%2==0];impares=[x for x in sub(a) if x.bit_count()%2]
            cs=[]
            for j in range(k):
                if nxt>=n:break
                # los pesos altos primero para que un corte final siga siendo descifrable
                S=set(impares) if j==k-1 else set(pares[:1<<j])
                peso=-len(S) if j==k-1 else len(S)
                cs.append((nxt,peso))
                for x in range(1,q+1):
                    if (x&a) in S:self.masks[x]|=1<<nxt
                nxt+=1
            self.coins[a]=cs
        assert nxt==n
        self.pop=[-1 if x.bit_count()%2 else 1 for x in range(q+1)]
    def __call__(self,meter,m):
        y=[None]+[meter(s) for s in self.masks[1:]];out=[]
        for r in range(m):
            v=[0]+[y[x][r] for x in range(1,self.q+1)];row=0
            for a in sorted(self.coins,key=lambda a:-a.bit_count()):
                if not self.coins[a]:continue
                t=0
                for x in sub(a):t+=self.pop[x]*(v[x]-(row&self.masks[x]).bit_count() if x else 0)
                # t = suma de pesos de las monedas de a presentes
                neg=[c for c in self.coins[a] if c[1]<0]
                if t<0:
                    i,w=neg[0];row|=1<<i;t-=w
                for i,w in self.coins[a]:
                    if w>0 and t&w:row|=1<<i;t-=w
                assert t==0,(a,t)
            out.append(row)
        return tuple(out)

L=Lindstrom(64)
class Hibrido:
    def __init__(s):s.groups=((1<<64)-1,);s.plan=construct(64,s.groups)
    def episode(s,ask,write):
        meter=Meter(ask);n=64;m=16
        class Falla(Exception):pass
        def fb(*a):raise Falla
        if len(s.groups)>=32 or len(s.groups)==1:rows=L(meter,m)
        else:
            import residual
            old=residual.split;residual.split=fb
            try:
                try:rows=repair(meter,n,m,s.groups,s.plan)[0]
                except Falla:rows=L(meter,m)
            finally:residual.split=old
        if write:
            o=s.groups;s.groups=refine(o,rows)
            if s.groups!=o:s.plan=construct(n,s.groups)
        return rows,meter.calls

def secuencia(seed,fam):
    cases=make(seed,fam);res={}
    for mode in ('direct','groups','adaptive'):
        b=Learner(64,16);c=[]
        for j,r in enumerate(cases):
            a=b.episode(oracle(r),mode,j<39);assert a[0]==r;c.append(a[1])
        res[mode]=c
    c=[]
    for r in cases:
        M=Meter(oracle(r));assert L(M,16)==r;c.append(M.calls)
    res['lindstrom']=c
    h=Hibrido();c=[]
    for j,r in enumerate(cases):
        rows,k=h.episode(oracle(r),j<39);assert rows==r;c.append(k)
    res['hibrido']=c
    return {k:(sum(v),sum(v[39:])) for k,v in res.items()}

def ic(d,rng):
    d=np.array(d,float);b=d[rng.integers(0,len(d),(10000,len(d)))].mean(1)
    return [round(float(x),2) for x in (d.mean(),*np.percentile(b,[2.5,97.5]))]

print('preguntas Lindström para 64 entradas',L.q)
rng=random.Random(9110999);t=0
for _ in range(3000):
    d=rng.choice([.02,.2,.5,.9,1]);rows=tuple(sum(1<<i for i in range(64) if rng.random()<d) for _ in range(16))
    assert L(Meter(oracle(rows)),16)==rows;t+=16
print('vectores al azar bien descifrados',t)
pub=collections.defaultdict(dict)
for r in csv.DictReader(open(sys.argv[1]+'/replication.csv')):pub[r['seed'],r['family']][r['mode']]=(int(r['calls']),int(r['final_calls']))
fams=['stable','exception','pair','mixture','drift','unstructured'];out={};mal=0;n=0
for f in fams:
    for s in range(2200000,2200024):
        g=secuencia(s,f)
        for k in ('direct','groups','adaptive'):n+=1;mal+=g[k]!=pub[str(s),f][k]
print('comparaciones con lo publicado',n,'distintas',mal)
g=np.random.default_rng(9110001)
for f in fams:
    R=[secuencia(s,f) for s in range(9110000,9110040)]
    o={}
    for k in R[0]:o[k]=[round(float(np.mean([x[k][i] for x in R])),2) for i in (0,1)]
    for k in ('adaptive','hibrido'):
        for i,nm in enumerate(('total','final')):o[f'{k}-lindstrom {nm}']=ic([x[k][i]-x['lindstrom'][i] for x in R],g)
    out[f]=o;print(f,json.dumps(o))
json.dump(dict(preguntas=L.q,distintas=mal,comparadas=n,familias=out),open(sys.argv[2],'w'),indent=1)
