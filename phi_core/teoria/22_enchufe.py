"""22. Enchufe al nucleo: el censo de diferencias transporta las observaciones de entrenamiento por las simetrias halladas.
Solo toca los episodios de AJUSTE; los de comprobacion siguen siendo reales, asi que una simetria falsa la castiga la comprobacion.
Probado con el lenguaje ENTEROS y universos de juguete hechos aqui (no los del examen).
Uso: 22_enchufe.py [semillas=3] [n=120] [c] [PhiCore|PhiSim]"""
import sys, os, math, importlib.util, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQ, '..'))
from nucleo import PhiCore, examina, carga
_s = importlib.util.spec_from_file_location('sim22', os.path.join(AQ, '22_simetria.py')); S = importlib.util.module_from_spec(_s); _s.loader.exec_module(S)
# ---- enchufe (20 lineas)
class PhiSim(PhiCore):
    "a cada (u, o) visto le suma sus imagenes (u+a, o+b) por las traslaciones de la entrada que el censo acepta en TODAS las salidas"
    def _parte(s):
        A, V = super()._parte(); ent = s.forma['entrada']
        if not A or not ent or not all(e[2] for e in ent): return A, V
        R = {tuple(u): o for e in A for u, o in e[1:]}; X = list(R); G = None
        for j in range(len(s.forma['salida'])):
            g = {a: b for a, (b, _) in S.censo(X, [R[x][j] for x in X]).items()}
            G = {a: (b,) for a, b in g.items()} if G is None else {a: G[a] + (g[a],) for a in G if a in g}
        extra = []
        for a, b in (G or {}).items():                                                    # se transporta el episodio entero: el reset no cambia
            for sg in (1, -1):
                for e in A:
                    t = [e[0]]
                    for u, o in e[1:]:
                        v = tuple(x + sg * y for x, y in zip(u, a))
                        if all(lo <= x <= hi for x, (lo, hi, _) in zip(v, ent)): t.append((v, tuple(p + sg * q for p, q in zip(o, b))))
                        elif len(t) > 1: extra.append(t); t = [e[0]]                       # se sale de la caja: se corta en trozos
                    if len(t) > 1: extra.append(t)
        s.n_transporte = len(extra); return A + extra[:6 * len(A)], V
# ---- juguete: y = h[(u0+u1) mod 6, u2] + c*u0, sin memoria
class U:
    tol = 0; forma = dict(entrada=[(0, 5, True)] * 3, salida=['entero'])
    def __init__(s, k, c): r = np.random.default_rng([22, k]); s.h = r.integers(0, 6, (6, 6)); s.c = c; s.r = r
    def limpio(s, u): return (int(s.h[(u[0] + u[1]) % 6, u[2]] + s.c * u[0]),)
    def reset(s): return (0,)
    def step(s, u): return s.limpio(u)
if __name__ == '__main__':
    sem = int(sys.argv[1]) if len(sys.argv) > 1 else 3; n = int(sys.argv[2]) if len(sys.argv) > 2 else 120
    L = [l for x in carga('lenguajes', 'LENGUAJES') for l in x if l.nombre.lower().startswith('enter')]
    cs = [int(sys.argv[3])] if len(sys.argv) > 3 else [0, 1]; ks = [x for x in (PhiCore, PhiSim) if len(sys.argv) < 5 or x.__name__ == sys.argv[4]]
    for c in cs:
        for cls in ks:
            R = [examina(U(k, c), cls(L, semilla=k, seg=.5), n=n) for k in range(sem)]
            print(f'c={c} {cls.__name__:8s} n={n} acierto={np.mean([r["acierto"] for r in R]):.3f}', [r['estado'] for r in R])
