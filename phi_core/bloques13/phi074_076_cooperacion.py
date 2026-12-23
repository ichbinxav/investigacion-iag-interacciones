"""PHI-74/76: cooperacion entre inventores, memoria selectiva, utilidad compartida.
RECONSTRUCCION NUESTRA (dic-2026), NO es el programa original, que no existe.
Documento: 90 problemas; 78.408 base / 97.977 protegido / 86.289 compartido; 97,15 / 122,18 / 133,97 ms.
Supuestos MIOS, fijados antes de ejecutar:
 S1 mundo: funciones de Z7 en Z7; base {x+1, 2x, x^2}; inventor evolucionado = base + macros {x+2, 4x^2} (las de PHI-68/70).
 S2 cada inventor es una busqueda en anchura desde la identidad; una evaluacion = aplicar una operacion a una funcion.
 S3 protegido = 4 pasos de la base por 1 del evolucionado; compartido = lo mismo, pero (funcion, operacion) ya calculada no se paga.
 S4 tres repartos de tareas: funciones alcanzables al azar; programas al azar de 1 a 8 operaciones base; programas de 1 a 4 con macros.
Rival fuerte: UNA sola busqueda en anchura que no se borra entre problemas (mapa perezoso)."""
import random, sys, time
PARTE=(sys.argv[1:] or ["todo"])[0]                        # cooperacion | memoria | todo (por partes tarda < 60 s)
from collections import OrderedDict
from statistics import mean
ID=tuple(range(7)); B=[(1,2,3,4,5,6,0),tuple(2*x%7 for x in ID),tuple(x*x%7 for x in ID)]; M=[tuple((x+2)%7 for x in ID),tuple(4*x*x%7 for x in ID)]
def busca(n):                                              # generador: pide (f, op), recibe el resultado
    ops=range(n); vis={ID}; q=[ID]
    for f in q:
        for o in ops:
            g=yield f,o
            if g not in vis: vis.add(g); q.append(g)
OPS=B+M
def ev(f,o): t=OPS[o]; return tuple([t[y] for y in f])
def solo(obj,n):
    if obj==ID: return 0
    G=busca(n); p=next(G); c=0
    while True:
        g=ev(*p); c+=1
        if g==obj: return c
        p=G.send(g)
def mezcla(obj,comparte,r=4):
    """devuelve evaluaciones pagadas, evitadas y si gano el experimental"""
    if obj==ID: return 0,0,0
    G=[busca(3),busca(5)]; P=[next(G[0]),next(G[1])]; mem={}; c=ev_=0
    while True:
        for k in (0,)*r+(1,):
            p=P[k]; g=mem.get(p) if comparte else None
            if g is None:
                g=ev(*p); c+=1
                if comparte: mem[p]=g
            else: ev_+=1
            if g==obj: return c,ev_,k
            try: P[k]=G[k].send(g)
            except StopIteration: return c,ev_,k
def mapa(objs):                                            # rival: una busqueda reanudable para todas las tareas
    G=busca(3); p=next(G); visto={ID}; c=0
    for o in objs:
        while o not in visto: g=ev(*p); c+=1; visto.add(g); p=G.send(g)
    return c
alc=[ID]; v={ID}
for f in alc:
    for o in range(3):
        g=ev(f,o)
        if g not in v: v.add(g); alc.append(g)
print(f"funciones alcanzables {len(alc)}; agotar el mapa cuesta {3*len(alc)} evaluaciones")
def prog(R,ops,a,b):
    f=ID
    for _ in range(R.randint(a,b)): f=ev(f,R.choice(ops))
    return f
REP={"alcanzables al azar":lambda R:R.choice(alc),"programas base 1-8":lambda R:prog(R,(0,1,2),1,8),"programas con macros 1-4":lambda R:prog(R,range(5),1,4)}
print("documento: base 78.408, protegido 97.977 (+25,0 %), compartido 86.289 (+10,1 %), evitadas 11.688; tiempo x1,26 y x1,38")
for nom,h in (REP.items() if PARTE!="memoria" else ()):
    S=[]
    for s in range(8):
        R=random.Random(740+s); T=[h(R) for _ in range(90)]; t={}; F={"base":lambda:[solo(o,3) for o in T],"solo evol":lambda:[solo(o,5) for o in T],"prot":lambda:[mezcla(o,0) for o in T],"comp":lambda:[mezcla(o,1) for o in T],"mapa":lambda:mapa(T)}; X={}
        for k in R.sample(list(F),5): a=time.perf_counter(); X[k]=F[k](); t[k]=1e3*(time.perf_counter()-a)
        b=X["base"]; pr=X["prot"]; co=X["comp"]
        for c,(x,_,g),(y,e,g2) in zip(b,pr,co):            # comprobar el teorema en cada problema
            if c: assert x<=c+(c-1)//4 and y+e==x and (g or c<=y<=x)
        S.append([sum(b),sum(X["solo evol"]),sum(x[0] for x in pr),sum(x[0] for x in co),X["mapa"],sum(x[1] for x in co),sum(x[2] for x in pr),t["base"],t["prot"],t["comp"],t["mapa"]])
    m=[mean(c) for c in zip(*S)]; e_=mean(r[5]/max(1,r[2]-r[0]) for r in S)
    print(f"{nom}: base {m[0]:,.0f} [{min(r[0] for r in S):,}-{max(r[0] for r in S):,}]; solo evolucionado {m[1]:,.0f}; protegido {m[2]:,.0f} ({100*(m[2]/m[0]-1):+.1f} %); compartido {m[3]:,.0f} ({100*(m[3]/m[0]-1):+.1f} %); evitadas {m[5]:,.0f}; gana el experimental {m[6]:.1f} de 90; MAPA {m[4]:,.0f} ({m[0]/m[4]:.0f} veces menos que la base)\n    ms: base {m[7]:.0f}, protegido x{m[8]/m[7]:.2f}, compartido x{m[9]/m[7]:.2f}, mapa x{m[10]/m[7]:.3f}",flush=True)
print(f"fraccion compartida del documento: 11.688/(97.977-78.408) = {11688/19569:.3f}; el evolucionado tiene 3 operaciones comunes de 5 = 0,600")
if PARTE=="cooperacion": sys.exit()
print("== PHI-75/76: memoria limitada entre problemas (90 tareas, peticiones = prefijos de la misma busqueda)")
for nom,h in list(REP.items())[:2]:
    R=random.Random(75); L=[solo(h(R),3) for _ in range(90)]; tot=sum(L)
    for K in (200,1000):
        c=OrderedDict(); lru=0; cu=OrderedDict(); vistos=set(); sel=0
        for n in L:
            for i in range(n):
                if i in c: c.move_to_end(i); lru+=1
                else:
                    c[i]=1
                    if len(c)>K: c.popitem(0)
                if i in cu: cu.move_to_end(i); sel+=1      # admitir solo a la segunda peticion
                elif i in vistos:
                    cu[i]=1
                    if len(cu)>K: cu.popitem(0)
                else: vistos.add(i)
        prim=sum(min(n,K) for n in L)-min(K,max(L))
        print(f"  {nom}, hueco {K}: de {tot:,} evaluaciones ahorra LRU {100*lru/tot:.0f} %, admitir a la segunda {100*sel/tot:.0f} %, quedarse las K primeras {100*prim/tot:.0f} %, mapa sin limite {100*(1-max(L)/tot):.0f} %")
def ns(f,n=100000): a=time.perf_counter(); [f() for _ in range(n)]; return 1e9*(time.perf_counter()-a)/n
d={(f,0):f for f in alc}; k=(alc[500],0); vac=ns(lambda:None); E=ns(lambda:ev(alc[500],0))-vac; Rr=ns(lambda:d.get(k))-vac; W=ns(lambda:d.__setitem__(k,1))-vac
print(f"  costes reales: calcular E={E:.0f} ns, recuperar R={Rr:.0f} ns, guardar W={W:.0f} ns -> n(E-R)>W pide n > {W/(E-Rr):.2f} usos")
