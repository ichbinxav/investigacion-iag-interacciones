"""47. Catas: memoria de COMO falla cada pieza. Pieza de juguete + PhiCore sin tocar nucleo.py, y simulacion larga."""
import sys, os
from itertools import product
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
class Catas:
    "por pieza: los fallos enteros que ya enseno. catas() = un conjunto minimo de entradas que los toca todos"
    def __init__(s, grande=10**9, tope=4): s.f, s.c, s.g, s.tope, s.rota = [], [], grande, tope, False
    def catas(s): return s.c
    def aprende(s, fallo):
        fallo = frozenset(fallo)
        if not fallo or len(fallo) > s.g or s.rota: return
        s.f.append(fallo)
        if fallo & set(s.c): return
        for t in range(max(1, len(s.c)), s.tope + 1):
            r = s._busca(s.f, t)
            if r is not None: s.c = r; return
        s.rota = True   # demostrado: ningun grupo de 'tope' catas explica sus fallos; se queda con las ultimas
    def _busca(s, f, t):
        f = [x for x in f if x]
        if not f: return []
        if t == 0: return None
        # rama por el fallo mas corto; los puntos que mas fallos tocan, primero
        for x in sorted(min(f, key=len), key=lambda p: (-sum(p in q for q in f), p)):
            r = s._busca([q for q in f if x not in q], t - 1)
            if r is not None: return [x] + r
def simula(semilla, mundos=600, N=400, tau=3, r=6, comparten=True, extra=0):
    "la mitad de los mundos rompen la pieza en r puntos. comparten: todo fallo pasa por uno de tau puntos debiles"
    g = np.random.default_rng([47, semilla]); W = g.choice(N, tau, replace=False); M = Catas(); vistos = set(); R = {k: [0, 0] for k in ('nada', 'azar', 'autopsia', 'solo el punto')}; tarde = 0
    for w in range(mundos):
        F = set()
        if g.random() < .5:
            F = {int(x) for x in g.choice(N, r, replace=False)}
            if comparten: F = set(list(F)[:r - 1]) | {int(g.choice(W))}
        c = M.catas(); k = len(c)
        for n, S in (('nada', set()), ('azar', {int(x) for x in g.choice(N, max(k, tau), replace=False)}), ('autopsia', set(c)), ('solo el punto', set(vistos))):
            R[n][1] += len(S)
            if F and not F & S:
                R[n][0] += 1
                if n == 'autopsia': tarde = w + 1
                if n == 'solo el punto': vistos.add(int(g.choice(sorted(F))))
        if F: M.aprende(F)
    return {k: (v[0], round(v[1] / mundos, 1)) for k, v in R.items()}, tarde, set(M.catas()) == {int(x) for x in W}
if __name__ == '__main__' and sys.argv[1] == 'simula':
    for comp in (True, False):
        o = [simula(k, comparten=comp) for k in range(10)]
        print('fallos con punto debil comun' if comp else 'fallos sin nada en comun (control)')
        for k in o[0][0]: print(f'  {k:14s} golpes por vida: media {np.mean([x[0][k][0] for x in o]):6.1f}  max {max(x[0][k][0] for x in o):4d}   catas por mundo {np.mean([x[0][k][1] for x in o]):6.1f}')
        print('  ultimo golpe con autopsia, en el mundo', max(x[1] for x in o), '  puntos debiles hallados', sum(x[2] for x in o), 'de 10', flush=True)
if __name__ == '__main__' and sys.argv[1] == 'phi':
    sys.path.insert(0, os.path.dirname(AQUI)); import nucleo
    Q = 10
    class Ley:
        def __init__(s, exc): s.e, s.bits = exc, 4. + 10 * len(exc)
        def inicia(s, o): return 0
        def avanza(s, z, u, o): return 0
        def predice(s, z, u): return (s.e.get(u, (u[0] + u[1]) % Q),)
        def logp(s, z, u, o): return float(np.log(.99 if o == s.predice(z, u) else .01 / (Q - 1)))
        def texto(s): return f'suma con {len(s.e)} excepciones'
    class Lengua:
        nombre = 'suma'
        def aplica(s, f): return True
        def ajusta(s, E, f, m, seg): return [Ley({}), Ley({u: o[0] for e in E for u, o in e[1:] if o[0] != sum(u) % Q})]
    class Mundo:
        forma = dict(entrada=[(0, Q - 1, True)] * 2, salida=['entero'])
        def __init__(s, F): s.F = F
        def reset(s): return (0,)
        def step(s, u): return ((sum(u) + (3 if u in s.F else 0)) % Q,)
    class ConCatas(nucleo.PhiCore):
        catas = ()
        def nuevo(s, forma): super().nuevo(forma); s.cola = list(s.catas)
        def _prueba(s): return s.cola.pop() if s.cola else super()._prueba()
    def fia(m, w, n):
        m.nuevo(w.forma); m.explora(w, n)
        # se fia de la pieza limpia y ninguna observacion la ha desmentido
        return m.estado == 'fiable' and all(o[0] == sum(u) % Q for e in m.E for u, o in e[1:])
    for n in (30, 60):
        T = {'sin catas': [0, 0, 0], 'con catas': [0, 0, 0]}
        for sem in range(4):
            g = np.random.default_rng([470, sem]); X = list(product(range(Q), repeat=2)); W = [X[i] for i in g.choice(100, 2, replace=False)]; a, b, M = nucleo.PhiCore([Lengua()], sem), ConCatas([Lengua()], sem), Catas()
            for w in range(60):
                F = {X[i] for i in g.choice(100, 2, replace=False)} | {W[g.integers(2)]} if g.random() < .5 else set(); mundo = Mundo(F); b.catas = M.catas()
                for k, m in (('sin catas', a), ('con catas', b)):
                    q = fia(m, mundo, n); T[k][0] += bool(q and F); T[k][1] += bool(q and not F); T[k][2] += not F
                M.aprende(F)   # autopsia: el uso posterior ensena la tabla entera
        for k, v in T.items(): print(f'{n} observaciones, {k}: se fio de la pieza rota {v[0]} veces de {240 - v[2]}; de la sana {v[1]} de {v[2]}', flush=True)
