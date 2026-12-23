"""PHI-56/64 (certificados y composicion) y PHI-65/76 (macros, evolucion, proteccion r:1)."""
import itertools, random
from collections import deque
from statistics import mean
print("== PHI-59/61: 42 afines mod 7 y 28 'logicas'")
A=[tuple((a*x+b)%7 for x in range(7)) for a in range(1,7) for b in range(7)]
S=[p for p in itertools.permutations(range(4))]+[(c,)*4 for c in range(4)]
def comp(f,g): return tuple(f[g[x]] for x in range(len(g)))
def minsep(F):
    n=len(F[0])
    for k in range(1,n+1):
        for q in itertools.combinations(range(n),k):
            if len({tuple(f[i] for i in q) for f in F})==len(F): return k,q
for nom,F in (("afines mod 7",A),("4! permutaciones + 4 constantes",S)):
    s=set(F); n=0; ok=True
    for f in F:
        for g in F: n+=1; ok&=comp(f,g) in s
    print(f"   {nom}: {len(F)} funciones, {n} composiciones, cerrada {ok}, coordenadas minimas {len(F[0])} -> {minsep(F)}")
print("   suma de composiciones",len(A)**2+len(S)**2,"(documento 2.548)")
print("   la tabla de decodificacion sobra: f(3)=f(0)^f(1)^f(2) en las 28:",all(f[3]==f[0]^f[1]^f[2] for f in S),"; afin: f(x)=u+(v-u)x")
print("== PHI-62/64: (u,v)*(s,t)=(u+(v-u)s, u+(v-u)t)")
for p in (5,2):
    n=0;ok=True
    for u,v,s,t in itertools.product(range(p),repeat=4):
        f=[(u+(v-u)*x)%p for x in range(p)]; g=[(s+(t-s)*x)%p for x in range(p)]; h=[f[g[x]] for x in range(p)]; n+=1
        ok&= (h[0],h[1])==((u+(v-u)*s)%p,(u+(v-u)*t)%p) and h==[(h[0]+(h[1]-h[0])*x)%p for x in range(p)]
    print(f"   p={p}: {n} composiciones, formula correcta {ok}")
print("== PHI-56/58: certificar 'para todo x' en n=101 cuesta 101 (documento 103,0 por funcion: 2 mas que mirar la tabla)")
for m in (10,50,100): print(f"   con {m} comprobaciones al azar se detecta 1 punto cambiado el {100*m/101:.0f} % de las veces; 10 puntos cambiados el {100*(1-__import__('math').comb(91,m)/__import__('math').comb(101,m)):.0f} %" if m<=91 else f"   con {m}: {100*m/101:.0f} % / 100 %")
print("== PHI-65/76: busqueda enumerativa mod 7 con {x+1,2x,x^2}; macros del documento {x+2,4x^2}. TODAS las funciones alcanzables, sin elegir tareas")
B=[lambda x:(x+1)%7,lambda x:2*x%7,lambda x:x*x%7]; M=[lambda x:(x+2)%7,lambda x:4*x*x%7]
def bfs(ops):
    T=[[f(x) for x in range(7)] for f in ops]; e=tuple(range(7)); gen={e:0}; dist={e:0}; q=deque([e]); n=0
    while q:
        f=q.popleft()
        for t in T:
            n+=1; g=tuple(t[y] for y in f)
            if g not in gen: gen[g]=n; dist[g]=dist[f]+1; q.append(g)
    return gen,dist,n
gb,db,nb=bfs(B); ge,de,ne=bfs(B+M); L=[f for f in gb if db[f]>0]
print(f"   funciones alcanzables {len(gb)}; agotar el espacio cuesta {nb} evaluaciones sin macros y {ne} con macros ({100*(ne/nb-1):+.0f} %)")
def fila(nom,G):
    c=mean(gb[f] for f in G); e=mean(ge[f] for f in G); p4=mean(min(1.25*gb[f],5*ge[f]) for f in G); p1=mean(2*min(gb[f],ge[f]) for f in G); o=mean(min(gb[f],ge[f]) for f in G)
    print(f"   {nom} ({len(G)}): sin macros {c:,.0f}; con macros {e:,.0f} ({100*(e/c-1):+.0f} %); protegido 4:1 {p4:,.0f} ({100*(p4/c-1):+.0f} %); 1:1 {p1:,.0f} ({100*(p1/c-1):+.0f} %); eleccion perfecta {o:,.0f} ({100*(o/c-1):+.0f} %); longitud {mean(db[f] for f in G):.2f}->{mean(de[f] for f in G):.2f}")
fila("todas",L)
fila("se acortan 2 pasos o mas",[f for f in L if db[f]-de[f]>=2]); fila("se acortan 1",[f for f in L if db[f]-de[f]==1]); fila("no se acortan",[f for f in L if db[f]==de[f]])
import math
print(f"   regla: con 3 operadores y 2 macros compensa si longitud nueva/vieja < ln3/ln5 = {math.log(3)/math.log(5):.3f}")
for lo,hi in ((1,3),(4,6),(7,9),(10,99)):
    G=[f for f in L if lo<=db[f]<=hi]
    if G: fila(f"distancia {lo}-{hi}",G)
print("   cota r:1 del documento: 4:1 -> como mucho +25 %. PHI-71/73 +24,75 % y PHI-74/76 +24,96 % (la agotan: las macros casi nunca encuentran antes la solucion). En tiempo PHI-75: +25,8 %, por encima de la cota (coordinacion).")
