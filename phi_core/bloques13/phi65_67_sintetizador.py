"""PHI-65/66/67, sintetizador que inventa una macro. RECONSTRUCCION NUESTRA, no el programa original (no existe).
Lo que consta: 11 problemas emparentados, 1.119 -> 556 evaluaciones; 856 con aprendizaje (-23,50 %); la macro era a-b.
SUPUESTOS MIOS, fijados antes de ejecutar:
 S1 Buscador: expresiones por tamano creciente sobre {a,b} con +, * y cambio de signo, quitando las repetidas (mismo valor en 12 pares de enteros). La resta NO esta: si no, no habria que inventarla.
 S2 Evaluacion = expresion construida, repetida o no. S3 Los 11 problemas, elegidos por mi, llevan todos a-b dentro. Control: 11 que no la llevan.
 S4 Aprender = resolver 3 problemas aparte (a-b, 2(a-b), b(a-b)), sacar los trozos con dos huecos de las soluciones y quedarse con el que mas acorta. Se cobra entero.
 Variante: evolucion de verdad (poblacion, cruce y mutacion), con y sin la macro.
RIVALES FUERTES: (r1) UNA sola enumeracion guardada para los 11 problemas; (r2) ese banco sin macro, mirando ademas si el objetivo es -v, u+v o u*v con u y v ya
 guardados (ultimo paso hacia atras). r2 se anadio DESPUES de ver la primera ejecucion, para endurecer la prueba; cada mirada se cobra como una evaluacion.
DEMOSTRACION 1 (banco comun). El orden en que salen las expresiones no depende del problema. Si el problema i aparece en el puesto c_i, resolverlos por separado cuesta suma c_i;
 guardando lo ya construido cuesta max c_i. Una macro solo gana entonces si max c'_i + aprender < max c_i: el ahorro contra "empezar de cero cada vez" no cuenta como invento.
DEMOSTRACION 2 (PHI-66, no se pierde capacidad). Anadir una operacion no quita ninguna expresion, y la macro se puede desplegar: se alcanzan las mismas funciones.
 Lo que si cambia es el puesto: el control lo mide."""
import random
from collections import Counter
from statistics import median
r=random.Random(0); PT=[(r.randint(-9,9),r.randint(-9,9)) for _ in range(12)]; PV=[(r.randint(-99,99),r.randint(-99,99)) for _ in range(300)]
def ev(e,a,b,M):
    if e=='a': return a
    if e=='b': return b
    v=[ev(x,a,b,M) for x in e[1:]]
    return -v[0] if e[0]=='-' else v[0]+v[1] if e[0]=='+' else v[0]*v[1] if e[0]=='*' else ev(M[e[0]],v[0],v[1],M)
class Banco:                          # enumeracion perezosa: genera hasta que aparece lo pedido
    def __init__(s,M={}): s.M=M; s.n=0; s.B=[]; s.pos={}; s.g=s.gen()
    def mete(s,e,v,T):
        s.n+=1
        if v not in s.pos: s.pos[v]=(s.n,e); s.B[T].append((e,v))
        return v
    def gen(s):
        s.B=[[],[]]
        for x in (0,1): yield s.mete('ab'[x],tuple(p[x] for p in PT),1)
        T=1
        while 1:
            T+=1; s.B.append([])
            for e,v in s.B[T-1]: yield s.mete(('-',e),tuple(-x for x in v),T)
            for i in range(1,T-1):
                for e,v in s.B[i]:
                    for f,w in s.B[T-1-i]:
                        if i<=T-1-i:  # + y * conmutan
                            yield s.mete(('+',e,f),tuple(x+y for x,y in zip(v,w)),T); yield s.mete(('*',e,f),tuple(x*y for x,y in zip(v,w)),T)
                        for m,d in s.M.items(): yield s.mete((m,e,f),tuple(ev(d,x,y,s.M) for x,y in zip(v,w)),T)
    def busca(s,fn,tope=3000000):
        t=tuple(fn(*p) for p in PT)
        while t not in s.pos and s.n<tope: next(s.g)
        c,e=s.pos[t]; assert all(ev(e,x,y,s.M)==fn(x,y) for x,y in PV); return c,e
def atras(T,M={}):                    # rival r2: banco comun + ultimo paso hacia atras; 3 miradas por valor distinto y problema
    b=Banco(M); mira=0
    for _,fn in T:
        t=tuple(fn(*p) for p in PT); vis={}; T0=0; sol=None
        while not sol:
            T0+=1
            while len(b.B)<=T0+1: next(b.g)       # tamano T0 completo
            for e,v in b.B[T0]:
                vis[v]=e; mira+=3; d=tuple(x-y for x,y in zip(t,v)); c=None if 0 in v or any(x%y for x,y in zip(t,v)) else tuple(x//y for x,y in zip(t,v))
                sol=e if v==t else ('-',e) if tuple(-x for x in v)==t else ('+',e,vis[d]) if d in vis else ('*',e,vis[c]) if c in vis else None
                if sol: break
        assert all(ev(sol,x,y,M)==fn(x,y) for x,y in PV)
    return b.n+mira,b.n,mira
def tam(e): return 1 if isinstance(e,str) else 1+sum(map(tam,e[1:]))
def trozos(e):                        # trozos con dos huecos distintos (hojas a,b tomadas como huecos)
    if isinstance(e,str): return
    for x in e[1:]: yield from trozos(x)
    m={}
    def abre(x,prof):
        if isinstance(x,str) or prof==0: return m.setdefault(x,'ab'[len(m)] if len(m)<2 else '?')
        return (x[0],)+tuple(abre(y,prof-1) for y in x[1:])
    for d in (1,2,3):
        m.clear(); f=abre(e,d)
        if len(m)==2 and tam(f)>3: yield f
EN=[("a-b",lambda a,b:a-b),("2(a-b)",lambda a,b:2*(a-b)),("b(a-b)",lambda a,b:b*(a-b))]
A=[("b-a",lambda a,b:b-a),("2a-b",lambda a,b:2*a-b),("a-2b",lambda a,b:a-2*b),("a(a-b)",lambda a,b:a*(a-b)),("a-b+ab",lambda a,b:a-b+a*b),("(a-b)^2",lambda a,b:(a-b)**2),
   ("a^2-b",lambda a,b:a*a-b),("a-b^2",lambda a,b:a-b*b),("a-b+a^2",lambda a,b:a-b+a*a),("a^2-b^2",lambda a,b:a*a-b*b),("ab-a",lambda a,b:a*b-a)]
C=[("a+b",lambda a,b:a+b),("ab",lambda a,b:a*b),("a^2+b",lambda a,b:a*a+b),("ab+a",lambda a,b:a*b+a),("a^2 b",lambda a,b:a*a*b),("(a+b)^2",lambda a,b:(a+b)**2),
   ("a^2+b^2",lambda a,b:a*a+b*b),("-(ab)",lambda a,b:-a*b),("a^3",lambda a,b:a**3),("2a+b",lambda a,b:2*a+b),("a^2+ab",lambda a,b:a*a+a*b)]
ba=Banco(); D=0; tr=Counter()
for k,f in EN: c,e=ba.busca(f); D+=c; tr.update(trozos(e)); print("  aprender:",k,c,"evaluaciones ->",e)
mac=max(tr,key=lambda t:tr[t]*(tam(t)-3)); D+=len(tr); print("  trozos:",dict(tr)); print("  macro elegida m(a,b) =",mac,"| aprender cuesta",D,"| aprendiendo con banco comun",max(ba.busca(f)[0] for _,f in EN)+len(tr))
def tabla(nom,T,M):
    b=Banco(); m=Banco(M); c=[b.busca(f)[0] for _,f in T]; d=[m.busca(f)[0] for _,f in T]
    print(nom); print("  sin macro",dict(zip([k for k,_ in T],c))); print("  con macro",dict(zip([k for k,_ in T],d)))
    print(f"  por separado: {sum(c):,} -> {sum(d):,} ({100*(sum(d)/sum(c)-1):+.1f} %); con aprendizaje {sum(d)+D:,} ({100*((sum(d)+D)/sum(c)-1):+.1f} %)")
    print(f"  RIVAL banco comun sin macro: {max(c):,}; banco comun con macro {max(d):,}, con aprendizaje {max(d)+D:,} | macro+aprendizaje por separado contra el rival: {100*((sum(d)+D)/max(c)-1):+.1f} %; banco+macro+aprendizaje contra el rival: {100*((max(d)+D)/max(c)-1):+.1f} %")
    print("  RIVAL r2, banco comun + ultimo paso hacia atras, sin macro: %d (%d construidas + %d miradas)"%atras(T),flush=True)
M={'m':mac}; tabla("== PHI-65: los 11 emparentados",A,M); tabla("== PHI-66: control, 11 sin resta",C,M)
print("== PHI-67: segunda vuelta. Con m ya aprendida, sacar otra macro de 3 problemas y medir en 4 mas dificiles")
E2=[("(a-b)^2",lambda a,b:(a-b)**2),("(a-b)^2+a",lambda a,b:(a-b)**2+a),("b(a-b)^2",lambda a,b:b*(a-b)**2)]
H=[("(a-b)^2-a",lambda a,b:(a-b)**2-a),("(a-b)^2+ab",lambda a,b:(a-b)**2+a*b),("a(a-b)^2",lambda a,b:a*(a-b)**2),("2(a-b)^2",lambda a,b:2*(a-b)**2)]
q=Banco(M); t2=Counter(); D2=0
for k,f in E2: c,e=q.busca(f); D2+=c; t2.update(trozos(e)); print("  ",k,c,e)
m2=max(t2,key=lambda t:t2[t]*(tam(t)-3)); D2+=len(t2); L3=[Banco(),Banco(M),Banco({**M,'n':m2})]
R=[[b.busca(f)[0] for _,f in H] for b in L3]
for n,x,d in zip(("base","1 macro","2 macros"),R,(0,D,D+D2)): print(f"   {n}: {x} suma {sum(x):,}, con aprendizaje {sum(x)+d:,}; banco comun {max(x):,}, con aprendizaje {max(x)+d:,}")
print("   segunda macro:",m2); print("   RIVAL r2 sin ninguna macro: %d (%d construidas + %d miradas)"%atras(H)); print("   r2 con 1 macro: %d; con 2 macros: %d (sin contar aprenderlas)"%(atras(H,M)[0],atras(H,{**M,"n":m2})[0]))
print("== Variante evolutiva: poblacion 60, torneo 3, cruce/mutacion, tope 20.000 evaluaciones, 9 semillas (mediana; F = no resuelto por la mayoria)")
def alea(r,ops,d): return r.choice('ab') if d==0 or r.random()<.25 else (lambda o:(o,)+tuple(alea(r,ops,d-1) for _ in range(1 if o=='-' else 2)))(r.choice(ops))
def sub(e,r): return e if isinstance(e,str) or r.random()<.3 else sub(r.choice(e[1:]),r)
def pon(e,s,r):
    if isinstance(e,str) or r.random()<.3: return s
    i=r.randrange(1,len(e)); return e[:i]+(pon(e[i],s,r),)+e[i+1:]
def gp(fn,M,sem,tope=20000):
    r=random.Random(sem); ops=['+','*','-']+list(M); t=[fn(*p) for p in PT]; n=0; P=[]
    while n<tope:
        if len(P)<60: e=alea(r,ops,3)
        else:
            f=lambda:min(r.sample(P,3))[2]; e=pon(f(),sub(f(),r) if r.random()<.6 else alea(r,ops,2),r)
            if tam(e)>25: e=alea(r,ops,3)
        n+=1; err=sum(min(abs(ev(e,*p,M)-v),10**6) for p,v in zip(PT,t))
        if err==0: return n
        P.append((err,r.random(),e))
        if len(P)>60: P.pop(max(r.sample(range(60),3),key=lambda i:P[i][0]))
    return tope+1
for nom,T in (("emparentados",A),("control",C)):
    for n,mm in (("sin macro",{}),("con macro",M)):
        x=[median(gp(f,mm,s) for s in range(9)) for _,f in T]; print(f"  {nom}, {n}: {['F' if v>20000 else int(v) for v in x]} suma {int(sum(x)):,}",flush=True)
