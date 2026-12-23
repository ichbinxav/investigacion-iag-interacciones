"""Mínimo exacto de consultas para una DECISIÓN compartida (n pequeño).

La tarea es una firma Y(x), no necesariamente reconstruir x. Todas las
consultas OR permitidas son exactas, coste unitario y riesgo cero.
"""
from functools import lru_cache
from itertools import product


def analiza(n, ancho, salida, p=.5):
    xs=list(product((0,1), repeat=n))
    ys=[salida(x) for x in xs]
    mass=[p**sum(x)*(1-p)**(n-sum(x)) for x in xs]
    qs=[(a,b) for a in range(n) for b in range(a+1,min(n,a+ancho)+1)]
    mask=[sum(1<<i for i,x in enumerate(xs) if any(x[a:b])) for a,b in qs]
    full=(1<<len(xs))-1

    @lru_cache(None)
    def terminal(s):
        return len({ys[i] for i in range(len(xs)) if s>>i&1})==1

    @lru_cache(None)
    def solve(s):
        if terminal(s):return 0.,None
        z=sum(mass[i] for i in range(len(xs)) if s>>i&1)
        best=(float('inf'),None)
        for j,q in enumerate(mask):
            a=s&q;b=s&~q
            if not a or not b:continue
            za=sum(mass[i] for i in range(len(xs)) if a>>i&1)
            v=1+(za*solve(a)[0]+(z-za)*solve(b)[0])/z
            if v<best[0]-1e-12:best=(v,j)
        return best

    # Certificado retrospectivo exacto de la decisión Y(x), por búsqueda de
    # cobertura de mundos con otra respuesta. Solo apto para casos pequeños.
    @lru_cache(None)
    def cert(i):
        others=sum(1<<k for k in range(len(xs)) if ys[k]!=ys[i])
        if not others:return 0
        cubre=[]
        for q in mask:
            bit=bool(q>>i&1)
            cubre.append(others & (~q if bit else q))
        @lru_cache(None)
        def rec(left):
            if not left:return 0
            pivot=left&-left
            return 1+min(rec(left&~q) for q in cubre if q&pivot)
        return rec(others)
    val,j=solve(full)
    oracle=sum(mass[i]*cert(i) for i in range(len(xs)))
    return dict(n=n,ancho=ancho,media_optima=round(val,6),
                certificado_medio=round(oracle,6),
                precio_de_descubrir=round(val-oracle,6),
                primera_pregunta=qs[j] if j is not None else None,
                estados=solve.cache_info().currsize)


if __name__=='__main__':
    for label, fn in [
        ('reconstruir',lambda x:x),
        ('un_positivo',lambda x:int(any(x))),
        ('mayoria',lambda x:int(sum(x)>=3)),
        ('dos_decisiones_compartidas',lambda x:(int(any(x[:3])),int(any(x[2:])))),
    ]:
        print(label, analiza(5,3,fn,p=.1))
