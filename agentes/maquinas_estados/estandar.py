"""Metodos estandar escritos desde cero para este contrato, con el MISMO contador que compact.py.
La maquina se ve como un transductor cuyas letras son (etiqueta,hueco). Un camino c es una tupla de letras.
Los sufijos que distinguen son palabras de etiquetas: se compara la respuesta residual completa.
Aprendizaje: L* (tabla completa + Rivest-Schapire) y TTT (arbol + acortado de discriminadores).
Prueba: W (Chow/Vasilevskii), Wp (Fujiwara), HSI (Petrenko/Luo) y H (Dorofeeva), todas con N-m estados extra."""
import sys,pathlib,random
from itertools import product,combinations
A=pathlib.Path(__file__).parent;sys.path[:0]=[str(A),str(A/'original')]
from compact import PrefixSession,maximal      # contador literal del proyecto
from inquire import access                     # recorrido en anchura literal
from comun import salida
def et(c):return tuple(a for a,_ in c)
def hijos(r):
    g=0
    for c in r:
        if c=='x':g+=1
        else:yield g,ord(c)-65
def lee(raw):
    "forma de la regla a partir de la respuesta a (a,0)"
    return ''.join('x' if v==0 else '?' for i,v in enumerate(raw) if v==0 or i==0 or raw[i-1]==0)
def trozos(y):
    "patron de ceros/bloques y contenido de cada bloque por hueco"
    f=[];b={};g=0;ab=False
    for v in y:
        if v==0:f.append(0);g+=1;ab=False
        else:
            if not ab:f.append(1);b[g]=[];ab=True
            b[g].append(v-1)
    return f,b
def coincide(y,h,camino):
    "compara dos respuestas solo a lo largo de un camino de huecos"
    for _,g in camino:
        (fy,by),(fh,bh)=trozos(y),trozos(h)
        if fy!=fh:return False
        y,h=by[g],bh[g]
    return trozos(y)[0]==trozos(h)[0]
def camino_fallo(y,h,w):
    c=()
    while True:
        (fy,by),(fh,bh)=trozos(y),trozos(h)
        if fy!=fh:return c
        g=next(g for g in by if by[g]!=bh[g]);c+=((w[len(c)],g),);y,h=by[g],bh[g]
class Aprendiz:
    def __init__(s,n,consulta,N,tope=60000,prefijos=True):
        s.o=PrefixSession(n,consulta,tope,prefijos);s.n=n;s.N=N;s.fases=[0,0,0];s.rondas=0
    def ver(s,c,w):return s.o.observe(c,w)
    def fila(s,c):return tuple(lee(s.ver(c,(a,0))) for a in range(s.n))
    def corta(s,c,w):
        "Rivest-Schapire por busqueda binaria sobre las sustituciones por representantes"
        p,reps=s.p,s.reps
        q=[0]
        for a,g in c:q.append(dict(hijos(p[q[-1]][a]))[g])
        def bien(i):return coincide(s.ver(reps[q[i]],w[i:]),salida(p,w[i:],q[i]),c[i:])
        lo,hi=0,len(c)
        while hi-lo>1:
            k=(lo+hi)//2
            if bien(k):hi=k
            else:lo=k
        v=w[hi:];x=s.ver(reps[q[lo]]+(c[lo],),v);y=s.ver(reps[q[hi]],v)
        assert x!=y
        k=next(k for k in range(1,len(v)+1) if tuple(t for t in x if t<k)!=tuple(t for t in y if t<k))
        return reps[q[lo]]+(c[lo],),q[hi],v[:k]
    def corre(s,prueba,orden,semilla=0):
        r=random.Random(semilla);s.inicia()
        while True:
            t=len(s.o.direct);s.modelo();s.fases[0]+=len(s.o.direct)-t
            if len(s.p)>s.N:raise RuntimeError('cota rota')
            f=next((w for w,y in s.o.direct.items() if salida(s.p,w)!=y),None)
            t=len(s.o.direct)
            if f is None:
                plan=prueba(s)
                if orden=='azar':r.shuffle(plan)
                f=next((w for w in plan if s.o.ask(w)!=salida(s.p,w)),None)
            s.fases[2]+=len(s.o.direct)-t
            if f is None:return s.p
            t=len(s.o.direct);s.rondas+=1
            s.aprende(*s.corta(camino_fallo(s.o.ask(f),salida(s.p,f),f),f));s.fases[1]+=len(s.o.direct)-t
class LStar(Aprendiz):
    def inicia(s):s.E=[]
    def aprende(s,c,q,v):s.E.append(v)
    def modelo(s):
        "tabla cerrada; columnas = formas de cada regla + sufijos E (sin atajos: filas completas)"
        f=lambda c:(s.fila(c),tuple(s.ver(c,v) for v in s.E))
        reps=[()];num={f(()):0};p=[]
        for c in reps:
            fila=[]
            for a,sh in enumerate(s.fila(c)):
                g=0;t=''
                for x in sh:
                    if x=='x':t+='x';g+=1
                    else:
                        k=f(c+((a,g),))
                        if k not in num:num[k]=len(reps);reps.append(c+((a,g),))
                        t+=chr(65+num[k])
                fila.append(t)
            p.append(fila)
        s.p=p;s.reps=access(p)[0]
    def sufijos(s):return s.E
class TTT(Aprendiz):
    "arbol: nodo interno [v,{respuesta:hijo}], hoja = indice en s.acc"
    def inicia(s):s.acc=[()];s.arbol=0;s.mapa=None
    def criba(s,c):
        t=s.arbol
        while type(t) is list:
            y=s.ver(c,t[0])
            if y not in t[1]:
                s.acc.append(c);t[1][y]=len(s.acc)-1
            t=t[1][y]
        return t
    def modelo(s):
        s.dest={};p=[]
        for i,c in enumerate(s.acc):   # s.acc puede crecer durante el recorrido
            fila=[]
            for a,sh in enumerate(s.fila(c)):
                g=0;t=''
                for x in sh:
                    if x=='x':t+='x';g+=1
                    else:t+=chr(65+s.criba(c+((a,g),)))
                fila.append(t)
            p.append(fila)
        # renombra en anchura; los accesos en anchura son caminos reales cribados a esas hojas
        s.crudo=p;ord_=[0]
        for q in ord_:
            for r in p[q]:
                for _,b in hijos(r):
                    if b not in ord_:ord_.append(b)
        s.nom=ord_;pos={q:i for i,q in enumerate(ord_)}
        s.p=[[''.join('x' if x=='x' else chr(65+pos[ord(x)-65]) for x in r) for r in p[q]] for q in ord_]
        s.reps=[s.acc[q] for q in ord_]
    def lca(s,i,j):
        t=s.arbol
        while True:
            ra=next(h for h in t[1].values() if s.tiene(h,i))
            if s.tiene(ra,j):t=ra
            else:return t[0]
    def tiene(s,t,k):return t==k if type(t) is int else any(s.tiene(h,k) for h in t[1].values())
    def aprende(s,c,q,v):
        q=s.nom[q];nuevo=len(s.acc);s.acc.append(c)
        # acortado al estilo TTT: letra + discriminador ya existente
        F,H=s.fila(s.acc[q]),s.fila(c);op=[v]
        for a in range(s.n):
            if F[a]!=H[a]:op.append((a,0));continue
            g=0
            for x in F[a]:
                if x=='x':g+=1
                elif type(s.arbol) is list:
                    i,j=s.criba(s.acc[q]+((a,g),)),s.criba(c+((a,g),))
                    if i!=j and nuevo not in(i,j):op.append((a,)+s.lca(i,j))
        for v in sorted(op,key=lambda z:(len(z),z)):
            y,z=s.ver(s.acc[q],v),s.ver(c,v)
            if y!=z:break
        nodo=[v,{y:q,z:nuevo}]
        def pon(t):
            if type(t) is int:return nodo if t==q else t
            for k in t[1]:t[1][k]=pon(t[1][k])
            return t
        s.arbol=pon(s.arbol)
    def sufijos(s):
        def rec(t):return [] if type(t) is int else [t[0]]+[v for h in t[1].values() for v in rec(h)]
        return list(dict.fromkeys(rec(s.arbol)))
# ---------- conjuntos de prueba ----------
def banco(p,extra):
    "mascara de parejas separadas -> palabras cortas; siempre incluye la mas corta de cada pareja"
    n=len(p[0]);m=len(p);par=list(combinations(range(m),2));todo=(1<<len(par))-1;B={};junto=0
    def mete(w):
        y=[salida(p,w,q) for q in range(m)];k=sum(1<<j for j,(a,b) in enumerate(par) if y[a]!=y[b])
        if k and k not in B:B[k]=w
        return k
    L=1
    while L<=3 or (junto!=todo and L<=m):
        for w in product(range(n),repeat=L):
            if L<=4 or not junto==todo:junto|=mete(w)
        L+=1
    for w in extra:junto|=mete(tuple(w))
    assert junto==todo
    return par,todo,B
def cubre(B,meta,r=None):
    "cobertura voraz de las parejas de meta"
    sal=[];q=meta
    while q:
        k=max(B,key=lambda b:((b&q).bit_count(),-len(B[b]),r.random() if r else 0));sal.append((B[k],k&q));q&=~k
    return sal
def dominio(p,m):
    reps,edges=access(p);idx={c:i for i,c in enumerate(reps)}
    return [et(c) for c in reps],{(et(c),idx[r]) for c,r in edges}
def plan(p,N,dentro,fuera):
    """V.A^{<=k}.dentro[q] y ultima capa .fuera[q]; k=N-m+1 pasos desde V. Las aristas del arbol llevan a otro representante."""
    reps,niv=dominio(p,len(p));n=len(p[0]);W=set();k=N-len(p)
    tr=[[(a,b) for a,r in enumerate(q) for b in {b for _,b in hijos(r)}] for q in p]
    muda=[[a for a,r in enumerate(q) if set(r)=={'x'}] for q in p]
    def pon(u,q,I,interior):
        W.update(u+e for e in I[q])
        if interior:W.update(u+(a,0) for a in muda[q])
    for q,u in enumerate(reps):pon(u,q,dentro,True)
    for d in range(k+1):
        for u,q in niv:pon(u,q,dentro if d<k else fuera,d<k)
        if d<k:niv={(u+(a,),b) for u,q in niv for a,b in tr[q]}
    return maximal(W)
def ids_W(p,B,par,todo,r=None):
    W=[w for w,_ in cubre(B,todo,r)];return [W]*len(p),[W]*len(p)
def ids_Wp(p,B,par,todo,r=None):
    W=cubre(B,todo,r);inv={w:k for k,w in B.items()};S={inv[w]:w for w,_ in W};F=[]
    for q in range(len(p)):
        F.append([w for w,_ in cubre(S,sum(1<<j for j,x in enumerate(par) if q in x),r)])
    return [[w for w,_ in W]]*len(p),F
def ids_HSI(p,B,par,todo,r=None):
    H=[set() for _ in p]
    for w,k in cubre(B,todo,r):
        for j,x in enumerate(par):
            if k>>j&1:
                for q in x:H[q].add(w)
    H=[sorted(h) for h in H];return H,H
def suite(f,ajuste=0):
    def g(s):
        p=s.p
        if len(p)==1:return [w for w in plan(p,s.N,[[(0,)]],[[(0,)]]) if not cubierta(s,w)]
        par,todo,B=banco(p,s.sufijos());mejor=None
        ops=[f(p,B,par,todo)]
        if ajuste:   # coste calculado sobre la hipotesis, sin preguntar nada
            r=random.Random(7)
            ops+=[([[w]]*len(p),)*2 for k,w in B.items() if k==todo][:12]+[f(p,B,par,todo,r) for _ in range(ajuste)]
        for d,u in ops:
            t=[w for w in plan(p,s.N,d,u) if not cubierta(s,w)]
            if mejor is None or len(t)<len(mejor):mejor=t
        return mejor
    return g
def cubierta(s,w):return w in s.o.cache or (s.o.use and w in s.o.cover)
def metodo_Hmas(s):
    "H probando ademas a preferir los identificadores de HSI; se queda con el plan mas corto (sin preguntar)"
    a=metodo_H(s)
    if len(s.p)==1:return a
    par,todo,B=banco(s.p,s.sufijos());b=metodo_H(s,{w for h in ids_HSI(s.p,B,par,todo)[0] for w in h});c=PRUEBAS['HSI+'](s)
    return min(a,b,c,key=len)
def metodo_H(s,pref=()):
    """H: V.A^{<=k+1} y, para cada pareja exigida de llegadas con estados distintos, algun sufijo comun que las separe.
    Parejas: V x todo, y antecesor-descendiente dentro de cada paseo."""
    p,N=s.p,s.N;m=len(p);n=len(p[0]);k=N-m
    if m==1:return [w for w in plan(p,N,[[(0,)]],[[(0,)]]) if not cubierta(s,w)]
    par,todo,B=banco(p,s.sufijos());nump={x:j for j,x in enumerate(par)}
    T=set()
    def mete(w):
        while w and w not in T:T.add(w);w=w[:-1]
    for w in plan(p,N,[[(0,)]]*m,[[]]*m):mete(w)
    for w in s.o.direct:mete(w)       # lo ya preguntado es gratis
    reps,niv=dominio(p,m);V=list(zip(reps,range(m)))
    memo={}
    def separa(a,b,w):
        z=(a,b,w)
        if z not in memo:memo[z]=salida(p,w,a)!=salida(p,w,b)
        return memo[z]
    nietos={}
    def ya(u,a,v,b):
        "busca en el arbol comun bajo u y v un sufijo que separe a y b"
        pila=[()]
        while pila:
            w=pila.pop()
            for e in range(n):
                x=w+(e,)
                if u+x in T and v+x in T:
                    if separa(a,b,x):return True
                    pila.append(x)
        return False
    def exige(u,a,v,b):
        if a==b or ya(u,a,v,b):return
        j=nump[min(a,b),max(a,b)]
        def coste(w):
            c=0
            for t in(u,v):
                if t+w not in T:
                    i=len(w)
                    while i and t+w[:i] not in T:i-=1
                    c+=0 if not any(t+w[:i]+(e,) in T for e in range(n)) else 1
            return w not in pref if pref else 0,c,len(w),w
        w=min((w for q,w in B.items() if q>>j&1),key=coste);mete(u+w);mete(v+w)
    for (u,a),(v,b) in combinations(V,2):exige(u,a,v,b)
    tr=[[(a,b) for a,r in enumerate(q) for b in sorted({b for _,b in hijos(r)})] for q in p];hechos=set()
    def baja(u,q,ant,d):
        z=(u,q,ant)
        if z in hechos:return
        hechos.add(z)
        for v,b in V:exige(u,q,v,b)
        for v,b in ant:exige(u,q,v,b)
        if d<k:
            for a,b in tr[q]:baja(u+(a,),b,ant+((u,q),),d+1)
    for u,q in sorted(niv):baja(u,q,(),0)
    return [w for w in maximal(T) if not cubierta(s,w)]
PRUEBAS={'W':suite(ids_W),'Wp':suite(ids_Wp),'HSI':suite(ids_HSI),'W+':suite(ids_W,10),'Wp+':suite(ids_Wp,10),'HSI+':suite(ids_HSI,10),'H':metodo_H,'H+':metodo_Hmas}
def certifica(ap,pr,orden,n,consulta,N=7,prefijos=True,semilla=0):
    s={'L*':LStar,'TTT':TTT}[ap](n,consulta,N,prefijos=prefijos);p=s.corre(PRUEBAS[pr],orden,semilla)
    d=s.o.direct
    return p,dict(consultas=len(d),entrada=sum(map(len,d)),salida=sum(map(len,d.values())),rondas=s.rondas,fases=s.fases)
