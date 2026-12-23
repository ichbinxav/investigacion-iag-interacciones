"""PHI-53/54/55, transferencia entre sistemas, ciclos certificados y eleccion de algoritmo. RECONSTRUCCION NUESTRA, no el original (no existe).
Lo que consta: 600 consultas de orbitas f^t(x); 1.773.497 evaluaciones directas, 70.058 detectando ciclos, 11.006 PHI con entrenamiento (-84,29 %);
"no comparado con cache global de orbitas". Cifras medias: t = 2.956 y 117 evaluaciones por consulta con ciclos.
SUPUESTOS MIOS, fijados antes de ejecutar:
 S1 t uniforme 1000..5000. 20 sistemas y 30 consultas a cada uno; ademas 600 sistemas con 1 y 5 con 120.
 S2 Tipos de sistema: funcion al azar, cuadratica x^2+c, permutacion y afin ax+b, con n = 1009 (y 101).
 S3 "PHI" = guardar por sistema los ciclos ya certificados; una consulta nueva anda solo hasta pisar un ciclo conocido (no guarda las colas).
RIVALES: (r1) grafo compartido: guarda todo f(x) ya visto; (r2) si el sistema es afin, sacar a y b con 2 evaluaciones.
DEMOSTRACION 1 (saltar es exacto). Si f^i(x)=f^j(x), i<j, entonces f^t(x)=f^(i+(t-i) mod (j-i))(x) para t>=i: f es funcion, asi que desde un punto repetido todo se repite.
DEMOSTRACION 2 (el grafo compartido no se puede mejorar sin suponer nada de f). U = union de los puntos f^d(x), d<t, de todas las consultas.
 Supongamos que un algoritmo deja sin preguntar un punto de U y algun otro punto z. Sea y el primer punto sin preguntar de esa consulta (hasta el, el camino es conocido).
 Con f(y)=y la respuesta es y; con f(y)=z, f(z)=z es z. Las dos cuadran con todo lo visto: no puede distinguirlas y falla en una.
 Luego todo algoritmo exacto pregunta >= |U|-1 puntos, y el grafo pregunta exactamente |U|. Ninguna "transferencia" sobre f arbitraria baja de ahi;
 para bajar hay que SABER algo de f (que es afin, por ejemplo), y eso no se certifica con pocas preguntas: un solo punto distinto entre n se escapa a m pruebas con prob. 1-m/n."""
import random
class F:
    def __init__(s,t): s.t=t; s.n=len(t); s.ev=0
    def __call__(s,x): s.ev+=1; return s.t[x]
def hacer(tipo,n,r):
    if tipo=="azar": return [r.randrange(n) for _ in range(n)]
    if tipo=="permutacion": l=list(range(n)); r.shuffle(l); return l
    if tipo=="cuadratica": c=r.randrange(1,n); return [(x*x+c)%n for x in range(n)]
    a,b=r.randrange(2,n),r.randrange(n); t=[(a*x+b)%n for x in range(n)]
    if tipo=="casi afin": t[r.randrange(n)]=r.randrange(n)
    return t
def ciclo(f,Q):
    o=[]
    for x,t in Q:
        v={}; c=[]
        while x not in v and len(c)<t: v[x]=len(c); c.append(x); x=f(x)
        o.append(x if x not in v else c[t] if t<len(c) else c[v[x]+(t-v[x])%(len(c)-v[x])])
    return o
def brent(f,Q):                       # memoria constante
    o=[]
    for x0,t in Q:
        pot=lam=1; a=x0; b=f(x0); n=1
        while a!=b and n<t:
            if pot==lam: a=b; pot*=2; lam=0
            b=f(b); lam+=1; n+=1
        if a!=b: o.append(b); continue
        for _ in range((t-n)%lam): b=f(b)
        o.append(b)
    return o
def phi(f,Q,colas=False):             # colas=True -> grafo compartido (rival)
    sig={}; pos={}; o=[]              # sig: f(x) guardado; pos[x]=(ciclo, indice)
    for x,t in Q:
        v={}; c=[]
        while x not in pos and x not in v and len(c)<t:
            v[x]=len(c); c.append(x)
            if colas:
                if x not in sig: sig[x]=f(x)
                x=sig[x]
            else: x=f(x)
        if x in v:
            C=c[v[x]:]
            for j,y in enumerate(C): pos[y]=(C,j)
            o.append(c[t] if t<len(c) else C[(t-v[x])%len(C)])
        elif x in pos: C,j=pos[x]; o.append(C[(j+t-len(c))%len(C)])
        else: o.append(x)
    return o
def afin(f,Q,m=10,r=random.Random(9)): # rival: suponer afin, m pruebas; si falla alguna, grafo
    n=f.n; b=f(0); a=(f(1)-b)%n
    if any(f(x)!=(a*x+b)%n for x in r.sample(range(2,n),m)): return phi(f,Q,True)
    o=[]
    for x,t in Q:
        A,B,u,v=1,0,a,b
        while t:
            if t&1: A,B=A*u%n,(B*u+v)%n
            u,v=u*u%n,(u*v+v)%n; t>>=1
        o.append((A*x+B)%n)
    return o
MET=[("ciclos sin memoria",ciclo),("Brent",brent),("PHI (ciclos por sistema)",phi),("RIVAL grafo",lambda f,Q:phi(f,Q,True)),("RIVAL afin+10 pruebas, si no grafo",afin)]
def prueba(nom,sist,Qs,ver=True):
    S={}; di=sum(t for Q in Qs for _,t in Q); mal={}
    for k,m in MET:
        e=b=0
        for tab,Q in zip(sist,Qs):
            f=F(tab); o=m(f,Q); e+=f.ev
            for (x,t),y in zip(Q,o):
                for _ in range(t): x=tab[x]
                b+=x!=y
        S[k]=e; mal[k]=b
    c=S["ciclos sin memoria"]; p=S["PHI (ciclos por sistema)"]; g=S["RIVAL grafo"]
    print(f"{nom:34s} directo {di:,} | "+" | ".join(f"{k} {S[k]:,}"+(f" ({mal[k]} FALLOS)" if mal[k] else "") for k,_ in MET)+f" || PHI/ciclos {100*(p/c-1):+.1f} %, PHI/grafo {100*(p/g-1):+.1f} %",flush=True)
print("== PHI-53: 600 consultas, evaluaciones de f, aprendizaje incluido; todas las respuestas comprobadas a pasos")
for n in (1009,101):
    for tipo in ("azar","cuadratica","permutacion","afin"):
        for ns in (5,20,600):
            r=random.Random(53); s=[hacer(tipo,n,r) for _ in range(ns)]
            prueba(f"{tipo} n={n} sistemas={ns}",s,[[(r.randrange(n),r.randint(1000,5000)) for _ in range(600//ns)] for _ in range(ns)])
print("== PHI-55: 20 sistemas mezclados (5 de cada tipo) n=1009, y 200 'casi afines' (un punto cambiado) para ver el fallo de fiarse de 10 pruebas")
r=random.Random(55); s=[hacer(t,1009,r) for t in ("azar","cuadratica","permutacion","afin") for _ in range(5)]
prueba("mezcla",s,[[(r.randrange(1009),r.randint(1000,5000)) for _ in range(30)] for _ in s])
s=[hacer("casi afin",1009,r) for _ in range(200)]; prueba("casi afin",s,[[(r.randrange(1009),r.randint(1000,5000)) for _ in range(3)] for _ in s])
