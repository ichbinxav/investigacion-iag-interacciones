"""Comprueba los teoremas de 50.md en juegos pequenos. Uso: 50_comprueba.py juegos | leyes | arbol | cuatro | enchufe
Juego: matriz 0/1, fila = ley posible, columna = plan, 1 = el plan consigue la meta si esa ley es la verdadera."""
import sys, itertools, math
import numpy as np
from scipy.optimize import linprog
def minimax(A):
    "v = max_q min_w (A q)_w ; A puede tener cualquier valor"
    m, n = A.shape
    r = linprog([0.] * n + [-1.], A_ub=np.c_[-A, np.ones(m)], b_ub=np.zeros(m), A_eq=[[1.] * n + [0.]], b_eq=[1.], bounds=[(0, None)] * n + [(None, None)])
    return -r.fun
def cubre(A):
    for k in range(1, A.shape[1] + 1):
        if any(A[:, list(c)].any(1).all() for c in itertools.combinations(range(A.shape[1]), k)): return k
def juegos():
    "todas las matrices de 4 leyes x 3 planes sin filas nulas, salvo orden de filas"
    P = list(itertools.permutations(range(3))); mal = 0; n = 0; ext = [9, 0]
    for F in itertools.combinations_with_replacement([f for f in itertools.product((0, 1), repeat=3) if any(f)], 4):
        A = np.array(F, float); v = minimax(A); tau = cubre(A)
        pos = np.array([[next(i + 1 for i, p in enumerate(s) if f[p]) for s in P] for f in F], float); E = -minimax(-pos)
        a, b = (1 / v + 1) / 2, 1 / v; T = A.sum(0).max()
        B2 = max(minimax(np.array([[float(f[i] or f[j]) for i in range(3) for j in range(i, 3)] for f in F])), 0)     # explicacion de 1 bit
        ok = a - 1e-7 <= E <= b + 1e-7 and 1 / v - 1e-7 <= tau <= math.ceil(math.log(4) / v - 1e-9) and v <= T / 4 + 1e-7 and 1 - (1 - v) ** 2 - 1e-7 <= B2 <= min(1, 2 * v) + 1e-7
        mal += not ok; n += 1
        if v < 1 - 1e-7: ext = [min(ext[0], (E - a) / (b - a)), max(ext[1], (E - a) / (b - a))]
    print('juegos', n, 'fallos', mal, 'donde cae E entre las dos cotas (0=abajo,1=arriba)', np.round(ext, 3))
def leyes():
    "todas las tablas de N=3 estados y m=2 entradas; meta: del estado 0 al 2 con una palabra fija. Todas y solo las reversibles (permutaciones)"
    N = 3; per = list(itertools.permutations(range(N)))
    for nom, col in (('todas', list(itertools.product(range(N), repeat=N))), ('reversibles', per)):
        F = list(itertools.product(col, col))
        for L in (2, 3, 4, 5):
            W = list(itertools.product((0, 1), repeat=L)); A = np.zeros((len(F), len(W)))
            for i, f in enumerate(F):
                for j, w in enumerate(W):
                    s = 0
                    for u in w:
                        s = f[u][s]
                        if s == 2: A[i, j] = 1; break
            A = A[A.any(1)]; v = minimax(A); T = A.sum(0).max()
            print(f'{nom:12s} L={L} leyes con solucion {len(A):4d} saber {math.log2(len(A)):.2f} bits; actuar {-math.log2(v):.2f} bits; ahorro {math.log2(len(A) * v):.2f} <= {math.log2(T):.2f}; intentos a ciegas <= {1 / v:.2f}')
def arbol():
    "intentos con b respuestas distintas de fallo: juego de adivinar en un arbol b-ario; comprueba n = cota inferior"
    for b in (2, 3, 4):
        for n in (1, 2, 3, 4):
            K = (b ** n - 1) // (b - 1)          # nodos: leyes y planes
            peor = 0
            for w in range(K):
                p, t = 0, 1
                while p != w:
                    x = w                         # respuesta: rama de p donde cae w, o 'fuera' (nunca pasa bajando desde la raiz)
                    while (x - 1) // b != p: x = (x - 1) // b
                    p = x; t += 1
                peor = max(peor, t)
            cota = next(k for k in range(1, 99) if (b ** k - 1) // (b - 1) >= K)
            print('b', b, 'leyes', K, 'intentos en el peor caso', peor, 'cota', cota, 'a ciegas (media)', (K + 1) / 2)
def cuatro():
    "conjetura con N=4, m=2: todas las 65536 tablas, del 0 al 3, listas de longitud L. Se quedan solo las leyes mas exigentes"
    F = np.array(list(itertools.product(range(4), repeat=8)), np.int8).reshape(-1, 2, 4); k = np.arange(len(F))
    for L in (3, 5, 7, 8):
        A = np.zeros((len(F), 2 ** L), bool)
        for j, w in enumerate(itertools.product((0, 1), repeat=L)):
            s = np.zeros(len(F), int)
            for u in w: s = np.where(s == 3, 3, F[k, u, s])
            A[:, j] = s == 3
        A = np.unique(A[A.any(1)], axis=0); A = A[np.argsort(A.sum(1))]; Q = []
        for f in A:
            if len(Q) == 0 or not (np.array(Q) <= f).all(1).any(): Q.append(f)
        print('L', L, 'filas distintas', len(A), 'exigentes', len(Q), 'v', round(minimax(np.array(Q, float)), 5), flush=True)
def enchufe():
    "el trozo de codigo de 50.md con una maquina de juguete: 3 leyes de 4 estados que solo comparten un camino largo"
    import os, re, importlib.util
    a = os.path.dirname(os.path.abspath(__file__)); e = importlib.util.spec_from_file_location('planifica', os.path.join(a, '..', 'planifica.py')); P = importlib.util.module_from_spec(e); e.loader.exec_module(P)
    exec(re.search(r'```python\n(.*?)```', open(os.path.join(a, '50.md')).read(), re.S).group(1), P.__dict__)
    class M:
        def __init__(s, t): s.t = t
        def inicia(s, o): return o[0]
        def predice(s, z, u): return (s.t[z][u[0]],)
        def avanza(s, z, u, o): return o[0]
        def logp(s, z, u, o): return -.01 if o == s.predice(z, u) else -9.
    class Maq: pass
    q = Maq(); q.forma = dict(entrada=[(0, 1, True)], salida=['entero']); q.E = [[(None, (0,))]]; q.estado = 'no lo se'
    def t(x, y): return [[1, 0], [x, 2], [2, y], [3, 3]]
    q.C = [(.4, M(t(0, 3)), 0, 1), (.3, M(t(1, 3)), 0, 1), (.2, M(t(2, 3)), 0, 1), (.1, M(t(0, 0)), 0, None)]
    print('coinciden en todo lo que importa:', P.quorum(q, lambda o: abs(o[0] - 3)))
    q.C[0] = (.4, M([[1, 0], [0, 2], [3, 2], [3, 3]]), 0, 1); print('una discrepa donde importa:', P.quorum(q, lambda o: abs(o[0] - 3)))
if __name__ == '__main__': globals()[sys.argv[1]]()
