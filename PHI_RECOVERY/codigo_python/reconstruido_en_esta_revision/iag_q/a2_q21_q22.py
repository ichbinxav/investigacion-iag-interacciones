"""Q21/Q22: memoria de leyes f(x)=a.x+b (64 bits) frente a (1) no tener memoria y (2) una identificacion mejor
con la MISMA garantia: para cualquier a, P(respuesta falsa) <= delta.
Uso: a2_q21_q22.py q21|q22|garantia|flujo semillas..."""
import random, math, json, sys, pathlib
from time import perf_counter as reloj
AQUI=pathlib.Path(__file__).resolve().parent
n=64
def par(x): return x.bit_count()&1
# ---------------- originales (misma logica y mismo generador; solo cambia la semilla)
def q21(sem):
    r=random.Random(sem); lib=[r.getrandbits(n) for _ in range(32)]; out=[]
    for q in (4,8,12,16,24):
        cost=errors=learned=nuevas=0; memory=[]; t0=reloj()
        for i in range(5000):
            a=r.choice(lib) if r.random()<.9 else r.getrandbits(n); r.randrange(2)
            xs=[r.getrandbits(n) for _ in range(q)]; ys=[par(a&x) for x in xs]; cost+=q+1
            candidates=[c for c in memory if all(par(c&x)==y for x,y in zip(xs,ys))]
            if len(candidates)==1: pred=candidates[0]
            else:
                pred=sum(par(a&(1<<j))<<j for j in range(n)); cost+=n; learned+=1
                if pred not in memory: memory.append(pred)
            errors+=pred!=a
        out.append(dict(q=q,preguntas=cost,errores=errors,aprendidas=learned,memoria=len(memory),seg=reloj()-t0))
    return out
def tareas(sem,rep=.9,N=5000):
    r=random.Random(sem); lib=[r.getrandbits(n) for _ in range(32)]
    return [(r.choice(lib) if r.random()<rep else r.getrandbits(n),r.randrange(2)) for _ in range(N)]
def q22(tasks,delta,s=123):
    rng=random.Random(s); mem=set(); cost=err=learn=0; t0=reloj(); peor=0
    for a,b in tasks:
        c0=cost
        def query(x): return ((a&x).bit_count()&1)^b
        base=query(0); cost+=1; candidates=list(mem)
        while len(candidates)>1:
            x=rng.getrandbits(n); y=query(x)^base; cost+=1
            candidates=[c for c in candidates if ((c&x).bit_count()&1)==y]
        pred=candidates[0] if candidates else None
        if pred is not None:
            for _ in range(math.ceil(math.log2(1/delta))):
                x=rng.getrandbits(n); cost+=1
                if query(x)^base!=((pred&x).bit_count()&1): pred=None; break
        if pred is None:
            pred=sum((query(1<<j)^base)<<j for j in range(n)); cost+=n; learn+=1; mem.add(pred)
        err+=pred!=a; peor=max(peor,cost-c0)
    return dict(preguntas=cost,errores=err,aprendidas=learn,memoria=len(mem),peor_tarea=peor,seg=reloj()-t0)
# ---------------- rivales
def sin_memoria(tasks):
    cost=err=0; t0=reloj()
    for a,b in tasks:
        base=b; cost+=1; pred=0
        for j in range(n): pred|=(((a>>j&1)^b)^base)<<j
        cost+=n; err+=pred!=a
    return dict(preguntas=cost,errores=err,seg=reloj()-t0)
class Sistema:
    """ecuaciones a.x=y independientes; al llegar a 64 se conoce a sin preguntar nada mas"""
    def __init__(s): s.p={}
    def reduce(s,x,y=0):
        for k,(g,v) in s.p.items():
            if x>>k&1: x^=g; y^=v
        return x,y
    def mete(s,x,y):
        x,y=s.reduce(x,y)
        if not x: return False
        k=x.bit_length()-1
        for j,(g,v) in list(s.p.items()):
            if g>>k&1: s.p[j]=(g^x,v^y)
        s.p[k]=(x,y); return True
    def libres(s): return [j for j in range(n) if j not in s.p]
    def sol(s): return sum(v<<k for k,(g,v) in s.p.items())
def mejor(tasks,delta,frecuencia=True,aprovecha=True,s=123):
    """Preguntas al azar independientes. La ley guardada c se acepta si sobrevive ceil(log2(1/(delta*w_c))) preguntas,
    con w_c fijado ANTES de preguntar y suma de w_c = 1 (cota de la union: error <= sum 2^-m_c <= delta),
    y solo si es la UNICA guardada que sobrevive: asi, si la ley ya estaba guardada, el error es 0, igual que en el original.
    (Mi primera version no exigia la unicidad y daba 3 errores con delta=1e-3 y semilla 42: garantia mas floja.)
    frecuencia: w_c = veces vista / total; si no, w_c = 1/|memoria|.
    aprovecha: si no hay candidata, las preguntas ya hechas cuentan como ecuaciones y solo se completan hasta 64."""
    rng=random.Random(s); mem={}; tot=0; cost=err=learn=peor=0; t0=reloj()
    for a,b in tasks:
        c0=cost; cost+=1; S=Sistema(); m=0; pred=None
        viv=sorted(((math.ceil(math.log2((tot/k if frecuencia else len(mem))/delta)),c) for c,k in mem.items()),key=lambda t:t[0])
        while viv:
            if len(viv)==1 and viv[0][0]<=m: pred=viv[0][1]; break
            if viv[0][0]>=n: break
            x=rng.getrandbits(n)
            if not S.reduce(x)[0]: continue
            y=par(a&x); cost+=1; m+=1; S.mete(x,y)
            viv=[t for t in viv if par(t[1]&x)==y]
        if pred is None:
            if not aprovecha: S=Sistema()
            for j in S.libres():          # coordenadas que faltan: siempre independientes de lo ya preguntado
                S.mete(1<<j,a>>j&1); cost+=1
            pred=S.sol(); learn+=1
        mem[pred]=mem.get(pred,0)+1; tot+=1; err+=pred!=a; peor=max(peor,cost-c0)
    return dict(preguntas=cost,errores=err,aprendidas=learn,memoria=len(mem),peor_tarea=peor,seg=reloj()-t0)
def guarda(nombre,clave,v):
    f=AQUI/f'salidas/a2_{nombre}.json'; R=json.loads(f.read_text()) if f.exists() else {}
    R[clave]=v; f.write_text(json.dumps(R,indent=1))
modo=sys.argv[1]; sem=list(map(int,sys.argv[2:]))
for s in sem:
    if modo=='q21':
        d=q21(s); guarda('q21',str(s),d); print(s,[(x['q'],x['preguntas'],x['errores']) for x in d],flush=True)
    if modo=='q22':
        T=tareas(s); d={'sin_memoria':sin_memoria(T)}
        for dl in (1e-3,1e-6,1e-9):
            d[str(dl)]=dict(original=q22(T,dl),solo_aprovecha=mejor(T,dl,False,True),mejor=mejor(T,dl))
        guarda('q22',str(s),d); print(s,{k:({q:(w['preguntas'],w['errores'],w['peor_tarea'],round(w['seg'],2)) for q,w in v.items()} if k!='sin_memoria' else (v['preguntas'],v['errores'])) for k,v in d.items()},flush=True)
    if modo=='garantia':   # delta grande para ver fallos de verdad: solo pueden fallar las tareas con ley nueva
        T=tareas(s,.5,4000); lib=set(); nuevas=0
        for a,_ in T: nuevas+=a not in lib; lib.add(a)
        d={str(dl):dict(nuevas=nuevas,original=q22(T,dl),mejor=mejor(T,dl)) for dl in (.25,.05,.01)}
        guarda('garantia',str(s),d); print(s,nuevas,{k:(v['original']['errores'],v['mejor']['errores']) for k,v in d.items()},flush=True)
    if modo=='flujo':      # cuanta repeticion hace falta para que la memoria compense
        d={}
        for rep in (0.,.1,.25,.5,.75,.9):
            T=tareas(s,rep,2000); d[str(rep)]=dict(sin=sin_memoria(T)['preguntas'],original=q22(T,1e-6),mejor=mejor(T,1e-6))
        guarda('flujo',str(s),d); print(s,{k:(v['sin'],v['original']['preguntas'],v['mejor']['preguntas'],round(v['original']['seg'],2),round(v['mejor']['seg'],2)) for k,v in d.items()},flush=True)
