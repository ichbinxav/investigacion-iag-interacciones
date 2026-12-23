"""PHI-51/52, compresion de caminos y amortizacion. RECONSTRUCCION NUESTRA, no el programa original (no existe).
Lo que consta: 30.000 problemas, 1.104.953 -> 587.188 operaciones (-46,86 %), 405,08 -> 377,53 ms (-6,80 %); "composicion afin especializada no comparada".
SUPUESTOS MIOS, fijados antes de ejecutar:
 S1 Problema = aplicar a x un programa de L pasos {x+1,2x,3x} mod 1009, L uniforme 7..67 (media 37, porque 1.104.953/30.000=36,83).
 S2 "Comprimir" = sustituir parejas de pasos por una macro precalculada. Variantes: las 9 parejas; solo las 4 mas vistas en 300 programas.
 S3 Variante aparte: "compresion de caminos" al pie de la letra, union-find con 30.000 busquedas.
 S4 Una aplicacion afin = 1 operacion; componer dos afines = 2 operaciones.
RIVALES: bloques de m pasos con m optimo (los "cuatro rusos"), compilar a (a,b) y, en union-find, union por tamano.
DEMOSTRACION 1 (bloques). Con g pasos distintos y T pasos en total, la tabla de todos los bloques de largo <= m cuesta <= 2*g^(m+1)/(g-1) y ejecutar T/m + N (restos).
 Luego el ahorro con parejas no puede pasar del 50 %, y con m ~ log_g T - log_g log T el coste tiende a T/log_g T: mas problemas, bloques mas largos.
DEMOSTRACION 2 (cuando inventar). Inventar cuesta D (con verificar), cada uso ahorra s=S-A>0. Regla: inventar en cuanto lo perdido, k*s, llega a D.
 Si los usos N no llegan: coste = el optimo. Si llegan: se ha pagado de mas < D+s respecto a inventar al principio. O sea, sin saber N: coste < optimo + D + s.
 Es la regla de alquilar o comprar (ski rental), conocida: ronda el doble del optimo en el peor caso. Con usos enteros y D pequeno se pasa algo de 2 (abajo, 2,43)."""
import random, time
from collections import Counter
from statistics import median
p=1009; OPS=((1,1),(2,0),(3,0)); r=random.Random(51)
PR=[tuple(r.randrange(3) for _ in range(r.randint(7,67))) for _ in range(30000)]; X=[r.randrange(p) for _ in PR]
def comp(f,g): return (f[0]*g[0]%p,(g[0]*f[1]+g[1])%p)      # primero f, luego g
def directo():
    o=[]; n=0
    for P,x in zip(PR,X):
        for i in P: a,b=OPS[i]; x=(a*x+b)%p
        n+=len(P); o.append(x)
    return o,n
def bloques(m):
    T={(i,):OPS[i] for i in range(3)}; n=0; cap=list(T)
    for _ in range(m-1):
        cap=[w+(i,) for w in cap for i in range(3)]
        for w in cap: T[w]=comp(T[w[:-1]],OPS[w[-1]]); n+=2
    o=[]
    for P,x in zip(PR,X):
        for j in range(0,len(P),m): a,b=T[P[j:j+m]]; x=(a*x+b)%p; n+=1
        o.append(x)
    return o,n
def cuatro():
    c=Counter(w for P in PR[:300] for w in zip(P,P[1:])); T={w:comp(OPS[w[0]],OPS[w[1]]) for w,_ in c.most_common(4)}; n=8; o=[]
    for P,x in zip(PR,X):
        j=0; L=len(P)
        while j<L:
            q=T.get(P[j:j+2])
            if q: j+=2
            else: q=OPS[P[j]]; j+=1
            x=(q[0]*x+q[1])%p; n+=1
        o.append(x)
    return o,n
def compila():                       # programa usado una sola vez
    o=[]; n=0
    for P,x in zip(PR,X):
        a,b=1,0
        for i in P: u,v=OPS[i]; a=a*u%p; b=(b*u+v)%p
        n+=2*len(P)+1; o.append((a*x+b)%p)
    return o,n
M=[("directo",directo),("4 parejas mas vistas",cuatro),("las 9 parejas",lambda:bloques(2))]+[(f"RIVAL bloques de {m}",lambda m=m:bloques(m)) for m in (3,4,5,6,7,8,9)]+[("compilar a (a,b), un uso",compila)]
ref,n0=directo(); T={k:[] for k,_ in M}; ops={}
for rep in range(3):
    for k,f in (M if rep%2 else M[::-1]):
        t=time.perf_counter(); o,ops[k]=f(); T[k].append(1e3*(time.perf_counter()-t)); assert o==ref
t0=median(T["directo"]); print("PHI-51, 30.000 programas de un solo uso, mismas respuestas. Las operaciones incluyen hacer las tablas; NO cuentan consultar la tabla, por eso va tambien el tiempo")
for k,_ in M: print(f"  {k:26s} {ops[k]:9,d} operaciones ({100*(ops[k]/n0-1):+6.2f} %)  {median(T[k]):6.1f} ms ({100*(median(T[k])/t0-1):+.0f} %)")
print("Variante S3, union-find: 30.000 elementos, 30.000 uniones al azar y 30.000 busquedas; se cuentan saltos de puntero (tambien los de las uniones)")
for sem in (1,2,3):
    S=[]
    for tam in (0,1):
        for cam in (0,1):
            r=random.Random(sem); n=30000; P=list(range(n)); Z=[1]*n; c=0
            def busca(x):
                global c
                y=x
                while P[y]!=y: y=P[y]; c+=1
                if cam:
                    while P[x]!=y: P[x],x=y,P[x]
                return y
            for _ in range(n):
                a,b=busca(r.randrange(n)),busca(r.randrange(n))
                if a!=b:
                    if tam and Z[a]>Z[b]: a,b=b,a
                    P[a]=b; Z[b]+=Z[a]
            for _ in range(n): busca(r.randrange(n))
            S.append(c)
    print(f"  semilla {sem}: sin nada {S[0]:,}; comprimir caminos {S[1]:,} ({100*(S[1]/S[0]-1):+.1f} %); RIVAL union por tamano sin comprimir {S[2]:,}; las dos {S[3]:,} (comprimir anade {100*(S[3]/S[2]-1):+.1f} %)")
print("PHI-52: 30.000 peticiones de programas que se repiten segun Zipf(s) entre 10.000. Ejecutar=L; compilar=2L; usar compilado=1")
r=random.Random(52); Lg=[r.randint(7,67) for _ in range(10000)]
for s in (0,.7,1,1.5):
    U=Counter(r.choices(range(10000),[(i+1)**-s for i in range(10000)],k=30000))
    nun=sum(k*Lg[i] for i,k in U.items()); sie=sum(2*Lg[i]+k for i,k in U.items()); opt=sum(min(k*Lg[i],2*Lg[i]+k) for i,k in U.items()); onl=0; peor=0
    for i,k in U.items():
        L=Lg[i]; g=-(-2*L//(L-1)); c=k*L if k<=g else g*L+2*L+(k-g); onl+=c; o=min(k*L,2*L+k); assert c<o+2*L+(L-1); peor=max(peor,c/o)
    print(f"  s={s}: nunca {nun:,}; siempre {sie:,}; regla sin saber el futuro {onl:,}; optimo sabiendolo {opt:,} | regla/optimo {onl/opt:.3f}, peor programa {peor:.2f}; mejor de nunca/siempre {min(nun,sie)/opt:.3f}")
