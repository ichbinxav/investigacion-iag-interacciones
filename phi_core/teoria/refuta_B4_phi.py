"""Refuta B4, resultados 42 y 44: sus propios experimentos propuestos, con el lenguaje 'programas' que PHI CORE YA tiene (sin lupa ni recodifica).
uso: latino|latino5|xor (latino5: orden 5, casi nunca lineal) numero_de_mundos. Mundos sinteticos propios."""
import sys, os, time, importlib.util, numpy as np
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def trae(n, p): s = importlib.util.spec_from_file_location(n, os.path.join(A, p)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
nu = trae('nucleo', 'nucleo.py'); pr = trae('programas', 'lenguajes/programas.py')
class M:
    tol = 0
    def __init__(s, sem, tipo):
        r = np.random.default_rng([9, sem])
        if tipo.startswith('latino'):
            q = int(tipo[6:] or 3); n = 40; R = r.choice(n, 3, replace=False); P = [r.permutation(q) for _ in range(4)]; s.f = lambda u: int(P[3][sum(P[j][u[R[j]]] for j in range(3)) % q]); a = q - 1; b = q
        else:
            n = 10; a = 1; b = 2
            while True:
                B = r.integers(0, 2, (3, n)); g = r.integers(0, 2, 8)
                if len({tuple(np.array(c) @ B % 2) for c in np.ndindex(2, 2, 2)}) == 8 and 0 < g.sum() < 8: break
            s.f = lambda u: int(g[(B @ np.array(u) % 2) @ [1, 2, 4]])
        s.forma = dict(entrada=[(0, a, True)] * n, salida=['entero'])
    def reset(s): return (0,)
    def limpio(s, u): return (s.f(u),)
    def step(s, u): return s.limpio(u)
t, k = sys.argv[1], int(sys.argv[2])
for i in range(k):
    m = nu.PhiCore(lenguajes=pr.LENGUAJES); d = nu.examina(M(i, t), m, n=300 if t[0] == 'l' else 200); print(t, i, {q: str(v)[:110] for q, v in d.items()}, flush=True)
