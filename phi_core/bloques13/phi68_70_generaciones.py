"""PHI-68/69/70, evolucion en tres generaciones y fracaso en una familia nueva. RECONSTRUCCION NUESTRA, no el programa original (no existe).
Lo que consta: 3 generaciones, 240 tareas, macros x+2 y 4x^2 modulo 7; familia nueva 29.672 -> 71.744 operaciones (+141,79 %); evolucionar 234.848; "proteccion reversible".
SUPUESTOS MIOS, fijados antes de ejecutar:
 S1 Tarea = encontrar una funcion Z7->Z7 componiendo {x+1, 2x, x^2}; busqueda en anchura desde la identidad quitando repetidas; coste = composiciones hasta que sale.
 S2 240 = 3 generaciones de 40 para aprender + 60 de examen de la misma familia + 60 de la familia nueva.
 S3 Familia vieja: 2 a 4 bloques entre {x+2, 4x^2} y como mucho un paso suelto. Nueva (tres variantes): N1 cadenas de 4 a 8 pasos sin x+1,x+1 ni 2x,x^2;
    N2 funciones al azar entre todas las alcanzables; N3 bloques de otro par de macros, (x+1)^2 y 2x+1.
 S4 Cada generacion prueba todas las palabras de largo 2 y 3 como macro, mide las 40 tareas y se queda con la mejor si mejora.
Variante posterior (anadida al ver que las macros tampoco ganaban en su propia familia): bloques 4 a 7, tareas mas largas. Se ejecuta con el argumento "largas".
RIVALES: no tener macros; una sola busqueda guardada para todas las tareas (banco comun).
DEMOSTRACION (por que fracasa fuera). Un buscador saca una composicion por paso. Si hay F funciones alcanzables, sus puestos de primera aparicion son F numeros distintos >= 1,
 asi que la suma de costes sobre TODAS es >= F(F+1)/2 con cualquier lenguaje. La base suma F(F+1)/2 + R, con R = lo que pierde en repetidas.
 Por tanto (lo ganado en unas funciones) - (lo perdido en las demas) <= R: pasado R, cada mejora en una familia se paga entera en otras. Una macro no hace al buscador mejor: lo especializa.
PROTECCION (PHI-69/72). Repartir r pasos al lenguaje original por cada 1 al nuevo cuesta <= (1+1/r) veces el original, pase lo que pase, porque el original recibe r/(r+1) de los pasos."""
import random, sys
from collections import deque
from itertools import product
from statistics import mean
ID=tuple(range(7)); B={"1":tuple((x+1)%7 for x in ID),"2":tuple(2*x%7 for x in ID),"q":tuple(x*x%7 for x in ID)}
def pal(w,o=B):
    f=ID
    for c in w: f=tuple(o[c][y] for y in f)
    return f
def puestos(ops):
    T=list(ops.values()); g={ID:0}; q=deque([ID]); n=0
    while q:
        f=q.popleft()
        for t in T:
            n+=1; h=tuple([t[y] for y in f])
            if h not in g: g[h]=n; q.append(h)
    return g,n
G0,N0=puestos(B); TOD=[f for f in G0 if f!=ID]; Fn=len(TOD)
LO,HI=(4,7) if 'largas' in sys.argv else (2,4)
def vieja(r):
    while 1:
        L=[r.choice(("11","2q")) for _ in range(r.randint(LO,HI))]
        if r.random()<.5: L.insert(r.randrange(len(L)+1),r.choice("12q"))
        f=pal("".join(L))
        if f!=ID and len(set(f))>1: return f
def n1(r):
    while 1:
        w="".join(r.choice("12q") for _ in range(r.randint(4,8))); f=pal(w)
        if "11" not in w and "2q" not in w and f!=ID and len(set(f))>1: return f
def n3(r):
    while 1:
        f=pal("".join(r.choice(("1q","21")) for _ in range(r.randint(2,4))))
        if f!=ID and len(set(f))>1: return f
NUE={"N1 sin esos bloques":n1,"N2 al azar":lambda r:r.choice(TOD),"N3 otras macros":n3}
CACHE={}
def lang(ops):
    k=tuple(ops.values())
    if k not in CACHE: CACHE[k]=puestos(ops)[0]
    return CACHE[k]
def evoluciona(r):
    ops=dict(B); usa=dict.fromkeys(ops); ent=poda=banco=0; hist=[]
    for g in range(3):
        T=[vieja(r) for _ in range(40)]; c=[lang(ops)[f] for f in T]; best=sum(c); ent+=best; poda+=best; banco+=max(c); el=None; vis=set(ops.values())
        for L in (2,3):
            for w in product(ops,repeat=L):
                f=pal(w,ops)
                if f in vis or f==ID: continue
                vis.add(f); G=lang({**ops,"n":f}); c=[G[x] for x in T]; s=sum(c); ent+=s; banco+=max(c); a=0
                for x in c:                      # PHI-70: abandonar en cuanto ya pierde
                    a+=x
                    if a>=best: a=best; break
                poda+=a
                if s<best: best=s; el=f
        if el: ops[f"m{g}"]=el; hist.append(el)
    return ops,hist,ent,poda,banco
def nombre(f):
    for a,b,c in product(range(7),repeat=3):
        if all((a*x*x+b*x+c)%7==f[x] for x in ID): return f"{a}x2+{b}x+{c}"
    return str(f)
G2,_=puestos({**B,"m":pal("11"),"k":pal("2q")}); S0=sum(G0[f] for f in TOD); S2=sum(G2[f] for f in TOD); mi=Fn*(Fn+1)//2; R=S0-mi
gan=sum(max(0,G0[f]-G2[f]) for f in TOD); per=sum(max(0,G2[f]-G0[f]) for f in TOD)
print(f"DEMOSTRACION, comprobada en las {Fn} funciones con las macros del documento: minimo F(F+1)/2={mi:,}; base {S0:,} (R={R:,}); con macros {S2:,} ({100*(S2/S0-1):+.1f} %); ganado {gan:,} - perdido {per:,} = {gan-per:,} <= R: {gan-per<=R}")
print(f"  funciones que salen antes con macros: {sum(G2[f]<G0[f] for f in TOD)} de {Fn}")
def pol(T,G):                         # costes por politica; G=lenguaje evolucionado
    b=[G0[f] for f in T]; m=[G[f] for f in T]; p=lambda r:sum(min(-(-x*(r+1)//r),(r+1)*y) for x,y in zip(b,m))
    act=True; sm=sb=c=0
    for i,(x,y) in enumerate(zip(b,m)):   # interruptor: 1 de cada 5 tareas se hace con los dos lenguajes y se apaga o enciende segun el acumulado
        if i%5==0: c+=x+y; sb=.8*sb+x; sm=.8*sm+y; act=sm<=sb
        else: c+=y if act else x
    return [sum(b),sum(m),p(1),p(4),c,sum(map(min,b,m)),max(b),max(m)]
NO=["sin macros","con macros","protegido 1:1","protegido 4:1","interruptor","eleccion perfecta","BANCO COMUN sin macros","banco comun con macros"]
def tabla(res,tit):
    print(tit)
    for k,v in res.items(): a=[mean(x) for x in zip(*v)]; peores=sum(x[1]>x[0] for x in v); print(f"  {k:20s} "+"; ".join(f"{n} {y:,.0f} ({100*(y/a[0]-1):+.0f} %)" if i else f"{n} {y:,.0f}" for i,(n,y) in enumerate(zip(NO,a)))+f" | las macros empeoran en {peores}/{len(v)} semillas",flush=True)
res={}; fijo={}; E=[]
for sem in range(10):
    r=random.Random(sem); ops,h,ent,poda,ban=evoluciona(r); E.append((ent,poda,ban)); G=lang(ops); ex=[vieja(r) for _ in range(60)]; print(f"  semilla {sem}: macros {[nombre(f) for f in h]}; evolucionar {ent:,}; abandonando pronto {poda:,}; con banco comun por lenguaje {ban:,}",flush=True)
    for k,T in [("examen, misma familia",ex)]+[(k,[g(r) for _ in range(60)]) for k,g in NUE.items()]:
        res.setdefault(k,[]).append(pol(T,G)); fijo.setdefault(k,[]).append(pol(T,G2))
    cc=list(CACHE); [CACHE.pop(k) for k in cc if len(k)>4]
e=[mean(x) for x in zip(*E)]; print(f"evolucionar, media {e[0]:,.0f}; PHI-70 abandonando pronto {e[1]:,.0f} ({100*(e[1]/e[0]-1):+.0f} %), misma eleccion; banco comun {e[2]:,.0f} ({100*(e[2]/e[0]-1):+.0f} %)")
tabla(res,"== Macros EVOLUCIONADAS por nosotros, 60 tareas por casilla, 10 semillas"); tabla(fijo,"== Macros del documento, x+2 y 4x^2")
a=[mean(x) for x in zip(*res["examen, misma familia"])]; s=(a[0]-a[1])/60; print(f"Amortizar: ahorro por tarea {s:.0f}; evolucionar se paga tras {e[0]/s:,.0f} tareas de la misma familia (abandonando pronto {e[1]/s:,.0f}; con banco {e[2]/s:,.0f})" if s>0 else "no ahorra ni en su familia: no se amortiza nunca"); print(f"Agotar el espacio entero sin macros, una vez y para siempre: {N0:,} composiciones")
