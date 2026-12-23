"""PHI-51/52: 30.000 problemas, 36,83 operaciones de media. Programas {x+1,2x,3x} mod 1009, longitud 7..67 (media 37) MIOS.
Compara: ejecutar paso a paso / compilar a (a,b) la primera vez y reutilizar. Incluye compilar."""
import random, time
from statistics import median
p=1009; OPS=((1,1),(2,0),(3,0))
def directo(PR,Q):
    o=[]
    for i,x in Q:
        for u,v in PR[i]: x=(u*x+v)%p
        o.append(x)
    return o
def compila(PR,Q):
    M={}; o=[]
    for i,x in Q:
        c=M.get(i)
        if c is None:
            a,b=1,0
            for u,v in PR[i]: a=a*u%p; b=(b*u+v)%p
            c=M[i]=(a,b)
        o.append((c[0]*x+c[1])%p)
    return o
r=random.Random(4)
for n in (30000,15000,10000,3000,300):
    PR=[[OPS[r.randrange(3)] for _ in range(r.randint(7,67))] for _ in range(n)]; Q=[(k%n,r.randrange(p)) for k in range(30000)]
    R={"directo":[],"compila":[]}; ref=None
    for rep in range(5):
        for f in ((directo,compila) if rep%2 else (compila,directo)):
            t=time.perf_counter(); o=f(PR,Q); R[f.__name__].append(1e3*(time.perf_counter()-t)); ref=ref or o; assert o==ref
    a,b=(median(R[k]) for k in ("directo","compila")); print(f"cada programa se usa {30000//n:3d} veces: directo {a:6.1f} ms, compilar y reutilizar {b:6.1f} ms ({100*(b/a-1):+.0f} %)")
