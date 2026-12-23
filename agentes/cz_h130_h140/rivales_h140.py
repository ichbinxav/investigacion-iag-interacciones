"""Rivales de H140 con la tarifa del autor (1 por valor leido o impuesto).
uso: rivales_h140.py CARPETA_H140 semilla_ini n salida.csv [dos.json]"""
import sys,csv,json,random
import numpy as np
sys.path.insert(0,sys.argv[1])
import discover as a, codebook as cb
from holdout.worlds import build
s0,n,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
N=16;R=a.RULES
OP=np.array([('copy','min','max','gap').index(r[0]) for r in R]);I=np.array([r[1] for r in R]);J=np.array([max(r[2],0) for r in R]);D=np.array([r[3] for r in R])
def resp(x):
    x=np.asarray(x);u,v=x[I],x[J]
    return np.clip(np.select([OP==0,OP==1,OP==2],[u,np.minimum(u,v),np.maximum(u,v)],np.abs(u-v))+D,0,127)
for _ in range(20):
    z=[random.Random(5).randrange(128) for _ in range(16)];assert resp(z).tolist()==[a.apply(r,z) for r in R]
def elimina(tick,stim,max_int=10**6):
    """Eliminacion de versiones: lee solo salidas dudosas y omite estimulos inutiles."""
    V=[np.arange(len(R))]*N;ints=reads=0
    for x in stim:
        if all(len(v)==1 for v in V):break
        r=resp(x);ask=[j for j in range(N) if len(V[j])>1 and np.any(r[V[j]]!=r[V[j][0]])]
        if not ask:continue
        y=tick(list(map(int,x)));ints+=1;reads+=len(ask)
        for j in ask:V[j]=V[j][r[V[j]]==y[j]];assert len(V[j])
        if ints==max_int:break
    return V,ints,reads
def azar(rng):
    while True:yield [rng.randrange(128) for _ in range(N)]
book=json.load(open(sys.argv[1]+'/results/probes.json'))['probes']
dos=json.load(open(sys.argv[5])) if len(sys.argv)>5 else None
if dos:
    P=[dos['x'],dos['y']];assert len({tuple(t) for t in np.stack([resp(p) for p in P],1).tolist()})==len(R)
STEPS=(1,2,4,8,16,32);rows=[]
for seed in range(s0,s0+n):
    tick,meta=build(seed);truth=[R.index(tuple(r)) for r in meta['rules']]
    def reg(name,ints,reads,**k):rows.append(dict(seed=seed,familia=meta['family'],metodo=name,T=k.pop('T',''),intervenciones=ints,lecturas=reads,impuestos=16*ints))
    def ok(V):assert [int(v[0]) for v in V]==truth and all(len(v)==1 for v in V)
    calls=[]
    def run(x,ids):
        y=tick(x);calls.append(len(ids));return [y[j] for j in ids]
    m,log,_=a.fit(run,'active',seed);assert [list(q) for q in m]==meta['rules'];reg('A1_activo',len(log),sum(calls))
    q=list(range(192));random.Random(seed+100).shuffle(q)
    V,i,l=elimina(tick,[a.POOL[k] for k in q[::-1]]);ok(V);reg('A2_azar192',i,l)
    V,i,l=elimina(tick,azar(random.Random(seed+777)));ok(V);reg('A3_azar_fresco',i,l)
    V,i,l=elimina(tick,book);ok(V);reg('A4_plan3',i,l)
    if dos:V,i,l=elimina(tick,P);ok(V);reg('A5_plan2',i,l)
    # A7: enlaces conocidos. Una intervencion si x separa operacion y suma en cada nodo.
    ps=[r[1:3] for r in meta['rules']];rr=random.Random(seed+5);hecho=False
    for t in range(20000):
        x=[rr.randrange(3,125) for _ in range(N)]
        if all(j<0 or min(abs(x[i]-x[j]),abs(abs(x[i]-x[j])-x[i]),abs(abs(x[i]-x[j])-x[j]))>=7 and 3<=abs(x[i]-x[j]) for i,j in ps):hecho=True;break
    reg('A7_enlaces',1 if hecho else 2,16 if hecho else 32)
    reg('A8_leyes',0,0)
    # A6: perezoso sobre el panel; mismos estados que run.py (semilla+810000)
    for T in STEPS:
        rng=random.Random(seed+810000);V=[np.arange(len(R))]*N;reads=0
        for c in range(8):
            x=[rng.randrange(128) for _ in range(16)]
            for t in range(T):
                y=tick(x)
                if any(len(v)>1 for v in V):
                    r=resp(x)
                    for j in range(N):
                        if len(V[j])>1:
                            g=r[V[j]]
                            if np.any(g!=g[0]):reads+=1;V[j]=V[j][g==y[j]]
                x=y
        reg('A6_perezoso',0,reads,T=T)
with open(out,'w',newline='') as f:w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
def tabla(T):
    base=128+8*T*16;print('--- T',T,'referencia por red',base)
    M=sorted({r['metodo'] for r in rows});C={}
    for m in M:
        c=np.array([128+r['lecturas']+r['impuestos'] for r in rows if r['metodo']==m and r['T'] in ('',T)]);C[m]=c
    rg=np.random.default_rng(1);ix=rg.integers(0,n,(4000,n))
    for m in M:
        c=C[m];d=(c-C['A1_activo'])[ix].mean(1)
        z=[r for r in rows if r['metodo']==m and r['T'] in ('',T)]
        print(f"{m:15s} interv {np.mean([r['intervenciones'] for r in z]):6.3f} lect {np.mean([r['lecturas'] for r in z]):7.3f} coste {c.mean():8.2f} ahorro {100*(1-c.mean()/base):6.2f} dif vs activo [{np.quantile(d,.025):.2f},{np.quantile(d,.975):.2f}] suma {c.sum()}")
for T in STEPS:tabla(T)
