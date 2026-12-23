"""Una de las 16 leyes sale de las 2632. Con que frecuencia se certifica una ley falsa?
uso: fuera_gramatica.py CARPETA_H140 semilla_ini n salida.csv [dos.json]"""
import sys,csv,json,random
import numpy as np
sys.path.insert(0,sys.argv[1])
import discover as a
from holdout.worlds import build
s0,n,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
N=16;R=a.RULES
OP=np.array([('copy','min','max','gap').index(r[0]) for r in R]);I=np.array([r[1] for r in R]);J=np.array([max(r[2],0) for r in R]);D=np.array([r[3] for r in R])
def resp(x):
    x=np.asarray(x);u,v=x[I],x[J]
    return np.clip(np.select([OP==0,OP==1,OP==2],[u,np.minimum(u,v),np.maximum(u,v)],np.abs(u-v))+D,0,127)
S=lambda v:max(0,min(127,int(v)))
def ajena(tipo,r):
    i,j,k=r.sample(range(N),3);d=r.randrange(-3,4)
    if tipo=='suma_mayor':
        op=r.choice(['copy','min','max','gap']);e=r.choice([-6,-5,-4,4,5,6]);q=(op,min(i,j),max(i,j),e);return lambda x,g:a.apply(q,x)
    if tipo=='media':return lambda x,g:S((x[i]+x[j])//2+d)
    if tipo=='suma_dos':return lambda x,g:S(x[i]+x[j]+d)
    if tipo=='min_tres':return lambda x,g:S(min(x[i],x[j],x[k])+d)
    if tipo=='mediana_tres':return lambda x,g:S(sorted((x[i],x[j],x[k]))[1]+d)
    if tipo=='tabla':
        t=[r.randrange(128) for _ in range(128)];return lambda x,g:t[x[i]]
    q=(r.choice(['min','max','gap']),min(i,j),max(i,j),d)
    if tipo=='excepcion_1_128':
        v=r.randrange(128);w=r.randrange(1,128);return lambda x,g:(a.apply(q,x)+w)%128 if x[i]==v else a.apply(q,x)
    if tipo=='excepcion_1_16384':
        v,z=r.randrange(128),r.randrange(128);w=r.randrange(1,128);return lambda x,g:(a.apply(q,x)+w)%128 if (x[i],x[j])==(v,z) else a.apply(q,x)
    if tipo=='umbral':return lambda x,g:S((max if x[k]>63 else min)(x[i],x[j])+d)
    if tipo=='ruido_1_20':return lambda x,g:S(a.apply(q,x)+(g.random()<.05))
TIPOS=('suma_mayor','media','suma_dos','min_tres','mediana_tres','tabla','umbral','excepcion_1_128','excepcion_1_16384','ruido_1_20')
book=json.load(open(sys.argv[1]+'/results/probes.json'))['probes']
PL={'plan3':book}
if len(sys.argv)>5:o=json.load(open(sys.argv[5]));PL['plan2']=[o['x'],o['y']]
def corre(tick,modo,seed,nodo):
    """Igual que H140: solo lee salidas dudosas. Un conjunto vacio en 'nodo' es aviso.
    Devuelve (candidatas del nodo, lecturas de ese nodo)."""
    V=[np.arange(len(R))]*N;lect=0;rng=random.Random(seed+777)
    q=list(range(192));random.Random(seed+100).shuffle(q);k=0
    vt=[tuple(range(len(R)))]*N
    if modo=='perezoso':
        rr=random.Random(seed+810000);panel=[]
        for c in range(8):
            x=[rr.randrange(128) for _ in range(16)]
            for t in range(8):
                y=tick(x);panel.append((x,y));x=y
    while any(len(v)>1 for v in V):
        if modo=='activo':
            sc=sum(a.remaining_pairs(v) for v in vt if len(v)>1);x=a.POOL[int(np.argmin(sc))]
        elif modo=='azar192':
            if k>=192:break
            x=a.POOL[q[k]]
        elif modo=='perezoso':
            if k>=64:break
            x,y=panel[k]
        else:
            if k>=len(PL[modo]):break
            x=PL[modo][k]
        k+=1
        if modo!='perezoso':y=tick(list(x))
        r=resp(x);prog=False
        for j in range(N):
            if len(V[j])<2:continue
            g=r[V[j]]
            if np.any(g!=g[0]):
                prog=True;lect+=j==nodo;V[j]=V[j][g==y[j]];vt[j]=tuple(V[j].tolist())
                if not len(V[j]):return V[nodo],lect,j
        if len(V[nodo])<=1 and modo!='activo':break   # lo que pase en otros nodos no le afecta
        if modo=='activo' and (not prog or len(V[nodo])<=1):break
    return V[nodo],lect,None
MODOS=['activo','azar192']+list(PL)+['perezoso'];rows=[]
for tipo in TIPOS:
    for seed in range(s0,s0+n):
        base,meta=build(seed);r=random.Random(seed*1000+TIPOS.index(tipo));nodo=r.randrange(N);ley=ajena(tipo,r);g=random.Random(seed+31)
        def tick(x):
            y=base(x);y[nodo]=ley(x,g);return y
        rr=random.Random(seed+4242);X=np.array([[rr.randrange(128) for _ in range(N)] for _ in range(4000)]);Y=np.array([ley(x,g) for x in X.tolist()])
        for modo in MODOS:
            v,l,_=corre(tick,modo,seed,nodo)
            est='aviso' if len(v)==0 else 'falsa' if len(v)==1 else 'dudosa'
            err=prim=''
            if est=='falsa':
                q=R[int(v[0])];u=X[:,q[1]];w=X[:,max(q[2],0)]
                p=np.clip({'copy':u,'min':np.minimum(u,w),'max':np.maximum(u,w),'gap':np.abs(u-w)}[q[0]]+q[3],0,127)
                bad=p!=Y;err=float(bad.mean())
                if bad.any():prim=int(bad.argmax())+1
                else: # seguir hasta 200000
                    c=4000;prim=-1
                    gg=np.random.default_rng(seed)
                    while c<200000 and prim<0:
                        Z=gg.integers(0,128,(4000,N)).tolist()
                        for t,x in enumerate(Z):
                            if a.apply(q,x)!=ley(x,g):prim=c+t+1;break
                        c+=4000
            rows.append(dict(tipo=tipo,seed=seed,modo=modo,estado=est,lecturas=l,error=err,primera_alarma=prim))
with open(out,'w',newline='') as f:w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
