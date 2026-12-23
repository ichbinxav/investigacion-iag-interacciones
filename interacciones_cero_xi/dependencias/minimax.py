"""Contraste independiente de la fórmula contra todo orden de lectura."""
from collections import defaultdict,deque
from functools import lru_cache
from pathlib import Path
import numpy as np
from ventanas import estructura
import json


def resolver(m,b):
    n=m*b
    clases=defaultdict(list)
    for x in range(1<<n):
        or_grupo=[bool(x>>(j*b)&((1<<b)-1)) for j in range(m)]
        h=tuple(a or z for a,z in zip(or_grupo,or_grupo[1:]))
        clases[h].append(x)
    maxima=0
    for h,palabras in clases.items():
        inicio=(1<<len(palabras))-1
        uno=[sum(1<<i for i,x in enumerate(palabras) if x>>j&1) for j in range(n)]
        def ramas(s):
            for col in uno:
                t=s&col
                if t and t!=s:yield t,s^t
        # Distancia más corta a cada singleton, certificado individual exacto.
        pendientes=deque([inicio]);coste={inicio:0}
        while pendientes:
            s=pendientes.popleft()
            for a,z in ramas(s):
                for v in (a,z):
                    if v not in coste:
                        coste[v]=coste[s]+1;pendientes.append(v)
        @lru_cache(None)
        def peor(s):
            if s.bit_count()==1:return -coste[s]
            return 1+min(max(peor(a),peor(z)) for a,z in ramas(s))
        e=peor(inicio)
        assert e==estructura(np.array(h,bool))[-1]
        maxima=max(maxima,e)
        peor.cache_clear()
    return dict(grupos=m,ancho=b,resumenes=len(clases),entradas=1<<n,mayor_exceso=maxima)


if __name__=='__main__':
    r=[resolver(m,b) for b in [2,3,4] for m in range(2,10//b+1)]
    print(r)
    Path(__file__).with_name('minimax.json').write_text(json.dumps(r,indent=2)+'\n')
