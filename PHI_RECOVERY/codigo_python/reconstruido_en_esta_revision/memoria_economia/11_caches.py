"""PHI-77/78: 16.000 tareas, 8.091 resultados distintos; la selectiva guarda 40. Hipotesis: 40 tareas calientes (mitad de las peticiones) + resto casi nunca repetido.
8.091 = 40 + 8.051, y 8.000±63 es lo que daria una moneda. Coste de cada tarea MIO: bucle Python de ~6 us."""
import random, time
from collections import OrderedDict, Counter
from statistics import median
def traza(sem,tipo):
    r=random.Random(sem)
    if tipo=="moneda": return [r.randrange(40) if r.random()<.5 else 40+i for i in range(16000)]
    if tipo=="zipf":
        w=[1/(i+1)**.9 for i in range(20000)]; return r.choices(range(20000),w,k=16000)
    a=[]                                                        # deriva: el grupo caliente cambia cada 2000
    for i in range(16000): a.append((i//2000)*1000+r.randrange(40) if r.random()<.5 else 100000+i)
    return a
def calc(k):
    x=k%997
    for _ in range(60): x=(x*x+7)%997
    return x
def nada(T): return [calc(k) for k in T],0,len(T)
def completa(T):
    M={}; o=[]
    for k in T:
        v=M.get(k)
        if v is None: v=M[k]=calc(k)
        o.append(v)
    return o,len(M),len(M)
def selectiva(cal):
    def f(T):
        M={}; o=[]; n=0
        for k in T:
            v=M.get(k)
            if v is None:
                v=calc(k); n+=1
                if k in cal: M[k]=v
            o.append(v)
        return o,len(M),n
    return f
def lru(C):
    def f(T):
        M=OrderedDict(); o=[]; n=0
        for k in T:
            v=M.get(k)
            if v is None:
                v=calc(k); n+=1; M[k]=v
                if len(M)>C: M.popitem(last=False)
            else: M.move_to_end(k)
            o.append(v)
        return o,len(M),n
    return f
def segunda(C,V=400):
    """admite solo a la segunda vez que ve la clave (portero: ultimas V claves vistas), y expulsa por LRU"""
    def f(T):
        M=OrderedDict(); P=OrderedDict(); o=[]; n=0
        for k in T:
            v=M.get(k)
            if v is None:
                v=calc(k); n+=1
                if k in P:
                    del P[k]; M[k]=v
                    if len(M)>C: M.popitem(last=False)
                else:
                    P[k]=None
                    if len(P)>V: P.popitem(last=False)
            else: M.move_to_end(k)
            o.append(v)
        return o,len(M)+len(P),n
    return f
def lfu(C):
    """LFU con frecuencia recordada solo de lo guardado"""
    def f(T):
        M={}; F={}; o=[]; n=0
        for k in T:
            v=M.get(k)
            if v is None:
                v=calc(k); n+=1
                if len(M)>=C: q=min(F,key=F.get); del M[q],F[q]
                M[k]=v; F[k]=1
            else: F[k]+=1
            o.append(v)
        return o,len(M),n
    return f
def belady(T,C):
    """optimo sin poder rechazar entrada? No: aqui se permite no guardar (cota inferior de fallos)"""
    sig=[0]*len(T); u={}
    for i in range(len(T)-1,-1,-1): sig[i]=u.get(T[i],10**9); u[T[i]]=i
    M={}; f=0
    for i,k in enumerate(T):
        if k in M: M[k]=sig[i]; continue
        f+=1
        if sig[i]==10**9: continue
        if len(M)<C: M[k]=sig[i]
        else:
            q=max(M,key=M.get)
            if M[q]>sig[i]: del M[q]; M[k]=sig[i]
    return f
for tipo in ("moneda","zipf","deriva"):
    T=traza(1,tipo); E=traza(2,tipo)[:4000]; cal={k for k,_ in Counter(E).most_common(40)}   # la selectiva aprende con 4000 tareas aparte
    fs={"sin memoria":nada,"completa":completa,"selectiva aprendida (40)":selectiva(cal),"LRU 40":lru(40),"LFU 40":lfu(40),"2.a vez + LRU 40":segunda(40),"LRU 440":lru(440)}
    R={k:[] for k in fs}; I={}; ref=nada(T)[0]
    for rep in range(9):
        for k in (list(fs) if rep%2 else list(fs)[::-1]):
            t=time.perf_counter(); o,m,n=fs[k](T); R[k].append(1e3*(time.perf_counter()-t)); assert o==ref; I[k]=(m,n)
    print(f"traza {tipo}: distintas {len(set(T))}; minimo posible de calculos con 40 huecos (Belady) {belady(T,40)}")
    for k,v in R.items(): print(f"   {k:26s} {median(v):7.2f} ms (min {min(v):6.2f})  entradas {I[k][0]:5d}  calculos {I[k][1]:5d}")
