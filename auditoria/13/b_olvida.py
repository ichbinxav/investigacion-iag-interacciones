"""B. H110 con olvido: memoria por ventanas, replica mental sin coste y salida universal.
Uso: b_olvida.py CARPETA_H110 CARPETA_cz_h110_h120 semilla0 cuantas SALIDA [familias]
No importa h110_rivales.py entero (al importarlo se ejecuta): toma solo sus clases."""
import sys,json,random,time
from functools import lru_cache
sys.path.insert(0,sys.argv[1])
import engine
from engine import Learner,Meter,refine,construct
import experiment
from experiment import make,oracle
from residual import repair
engine.decode=repair
fuente=open(sys.argv[2]+'/h110_rivales.py').read()
fuente=fuente[fuente.index('def sub(a)'):fuente.index('def secuencia')].replace('L=Lindstrom(64)','L=Lindstrom(64)')
exec(compile(fuente,'h110_rivales(clases)','exec'))
FULL=(1<<64)-1
LIN=lru_cache(None)(Lindstrom)
def pdep(x,cols):return sum(1<<cols[i] for i in items_idx(x))
def items_idx(x):
    while x:
        b=x&-x;yield b.bit_length()-1;x-=b
def lindstrom_en(meter,m,mask):
    """Recupera la submatriz de las columnas de mask."""
    if not mask:return [0]*m
    cols=list(items_idx(mask))
    sub_=LIN(len(cols));o=lambda q:meter(pdep(q,cols))
    return [pdep(r,cols) for r in sub_(o,m)]
def por_grupos(meter,n,m,groups):
    """Lee grupos enteros mientras sigan enteros; al primer grupo roto, preguntas universales para lo que queda.
    Con grupos de 4 o mas columnas cada lectura buena ahorra al menos una pregunta universal, asi que el exceso
    sobre las universales es como mucho 1."""
    filas=[0]*m;resto=(1<<n)-1
    for g in sorted(groups,key=lambda g:-g.bit_count()):
        k=g.bit_count()
        if k<4:break
        y=meter(g)
        if any(v not in(0,k) for v in y):break
        resto&=~g
        for j,v in enumerate(y):
            if v:filas[j]|=g
    return tuple(a|b for a,b in zip(filas,lindstrom_en(meter,m,resto)))
class Falla(Exception):pass
def certificado(meter,n,m,groups,plan):
    import residual
    old=residual.split
    def fb(*a):raise Falla
    residual.split=fb
    try:return repair(meter,n,m,groups,plan)[0]
    finally:residual.split=old
VENT=(1,2,4,8,16,50)
class Olvida:
    """vivo=False: memoria congelada tras la tarea 39 y siempre certificado->grupos->universal.
    vivo=True: tras cada tarea, ya resuelta exactamente, se rehace mentalmente con cada memoria posible (ventana de las
    ultimas w tareas, o de las ultimas w tareas que sorprendieron) y se elige la que menos habria gastado."""
    def __init__(s,vivo=True):s.h=[];s.raras=[];s.nota={};s.vivo=vivo;s.act={('u',0):None}
    def rutas(s):
        r={('u',0):None};memo={}
        for nombre,h in(('',s.h),('s',s.raras)):
            for w in VENT if s.vivo else VENT[-1:]:
                ult=tuple(h[-w:])
                if not ult:continue
                if ult not in memo:memo[ult]=refine((FULL,),[f for t in ult for f in t])
                r['c'+nombre,w]=r['g'+nombre,w]=memo[ult]
        return r
    def ejecuta(s,meter,r,g):
        s.cierto=False
        if r[0]=='u' or len(g)==1 or len(g)>=32:return L(meter,16)
        if r[0][0]=='c':
            try:x=certificado(meter,64,16,g,construct(64,g));s.cierto=True;return x
            except Falla:pass
        return por_grupos(meter,64,16,g)
    def episode(s,ask,write):
        r=s.act;meter=Meter(ask)
        if s.vivo:k=min(r,key=lambda k:(s.nota.get(k,27.),k[0][0]!='c',-k[1]))
        else:k=('c',50) if s.h else ('u',0)
        filas=s.ejecuta(meter,k,r[k]);gasto=meter.calls
        if write:
            sorpresa=True
            if s.vivo:
                falso=oracle(filas);memo={}
                for q,g in r.items():
                    if q[0]=='u':c=(27,False)
                    else:
                        z=(q[0][0],g)
                        if z not in memo:M=Meter(falso);s.ejecuta(M,q,g);memo[z]=(M.calls,s.cierto)
                        c=memo[z]
                    if c[1] and q[0]=='cs':sorpresa=False
                    s.nota[q]=.5*s.nota.get(q,c[0])+.5*c[0]
            s.h.append(filas)
            if sorpresa:s.raras.append(filas)
            s.act=s.rutas()
        return filas,gasto
def hace(seed,fam):
    if fam!='cambia10':return make(seed,fam)
    rng=random.Random(seed);ids=rng.sample(range(64),64);cs=[]
    for i in range(50):
        if i%10==0:rng.shuffle(ids);base=[sum(1<<j for j in ids[k:k+4]) for k in range(0,64,4)]
        cs.append(tuple(rng.choice(base) for _ in range(16)))
    return cs
def secuencia(seed,fam):
    cs=hace(seed,fam);res={'lindstrom':[27]*50}
    for nombre,f,sigue in (('h110',lambda:Learner(64,16),0),('h110+escribe',lambda:Learner(64,16),1),('hibrido',Hibrido,0),('hibrido+escribe',Hibrido,1),
                     ('olvida congelado',lambda:Olvida(False),0),('olvida',lambda:Olvida(True),1)):
        b=f();c=[]
        for j,r in enumerate(cs):
            a=b.episode(oracle(r),'adaptive',j<39 or sigue) if isinstance(b,Learner) else b.episode(oracle(r),j<39 or sigue)
            assert a[0]==r;c.append(a[1])
        res[nombre]=c
    return res
FAMS=['stable','exception','pair','mixture','drift','unstructured','cambia10']
if __name__=='__main__':
    s0,n,sal=int(sys.argv[3]),int(sys.argv[4]),sys.argv[5];out={}
    if len(sys.argv)>6:FAMS=sys.argv[6].split(',')
    for f in FAMS:
        R=[secuencia(s0+i,f) for i in range(n)]
        out[f]={k:dict(total=[sum(x[k]) for x in R],final=[sum(x[k][39:]) for x in R],peor=max(max(x[k]) for x in R)) for k in R[0]}
        print(f,{k:(round(sum(v['total'])/n,1),round(sum(v['final'])/n,1),v['peor']) for k,v in out[f].items()},flush=True)
    json.dump(out,open(sal,'w'))
