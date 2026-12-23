"""47. Valor exacto del juego de los golpes (minimax completo, N pequeno). Uso: 47_exhaustivo.py N tau r s
Estado = que conjuntos de tau puntos siguen tocando todos los fallos vistos. La maquina elige s catas; el rival, un fallo de <=r puntos que las esquive."""
import sys
from itertools import combinations as K
from math import comb, inf
from functools import lru_cache
sys.setrecursionlimit(10**6)
def valor(N, t, r, s):
    T = [sum(1 << x for x in c) for c in K(range(N), t)]
    # cada fallo F y la mascara de los T que lo tocan
    F = [(f, sum(1 << i for i, a in enumerate(T) if a & f)) for f in (sum(1 << x for x in c) for q in range(1, r + 1) for c in K(range(N), q))]
    S = [sum(1 << x for x in c) for c in K(range(N), min(s, N))]
    J = [[toca for f, toca in F if not f & a] for a in S]
    @lru_cache(None)
    def V(E):
        # valor de cada jugada del rival; una que no quita nada se repite para siempre
        mejor = inf
        for js in J:
            peor = 0
            for q in js:
                n = E & q
                if not n: continue
                if n == E: peor = inf; break
                peor = max(peor, 1 + V(n))
                if peor >= mejor: break
            mejor = min(mejor, peor)
        return mejor
    v = V((1 << len(T)) - 1); return v, V.cache_info().currsize
if __name__ == '__main__':
    N, t, r, s = map(int, sys.argv[1:5]); v, n = valor(N, t, r, s)
    print(f'N={N} tau={t} r={r} s={s}: valor={v}  cota inferior={-(-comb(r+s,t)//comb(s,t))-1 if s>=t else "inf"}  C(r+tau,tau)-1={comb(r+t,t)-1}  estados={n}', flush=True)
