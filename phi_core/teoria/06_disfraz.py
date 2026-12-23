"""Quitar el disfraz. ACTIVO: forma normal de filas (vale para cualquier grupo, sin saber cual). PASIVO: lenguaje 'disfraz' (ciclico) para datos al azar con ruido."""
import itertools, math, sys, time
import numpy as np
from scipy.optimize import linear_sum_assignment as hung
# ---------- grupos
def grupo(nom):
    if nom[0] == 'Z': 
        ds = [int(x) for x in nom[1:].split('x')]; E = list(itertools.product(*map(range, ds))); op = lambda a, b: tuple((i + j) % d for i, j, d in zip(a, b, ds))
    elif nom[0] == 'D': n = int(nom[1:]) // 2; E = list(itertools.product(range(n), range(2))); op = lambda a, b: ((a[0] + (-1) ** a[1] * b[0]) % n, a[1] ^ b[1])
    else: 
        k = int(nom[1:]); E = [p for p in itertools.permutations(range(k)) if nom[0] == 'S' or sum(p[i] > p[j] for i in range(k) for j in range(i + 1, k)) % 2 == 0]; op = lambda a, b: tuple(a[i] for i in b)
    D = {e: i for i, e in enumerate(E)}; return np.array([[D[op(a, b)] for b in E] for a in E])
def disfraza(G, r): n = len(G); a, b, c = (r.permutation(n) for _ in range(3)); return c[G[a][:, b]]
class Mundo:
    def __init__(s, F, e, r): s.F, s.e, s.r, s.q, s.v = F, e, r, 0, set()
    def __call__(s, x, y): s.q += 1; s.v.add((int(x), int(y))); return int(s.F[x, y]) if s.r.random() >= s.e else int((s.F[x, y] + s.r.integers(1, len(s.F))) % len(s.F))
# ---------- activo
def forma_normal(f, n, ventaja=1):
    """filas x0,x1.. hasta que las permutaciones rho_i generan un grupo regular; cada otra fila, 1 celda. Devuelve (tabla, grupo R) o None si NO es un grupo disfrazado"""
    def lee(x, y):
        c = {}
        while True:
            z = f(x, y); c[z] = c.get(z, 0) + 1; v = sorted(c.values())[-2:]
            if v[-1] - (v[0] if len(v) > 1 else 0) >= ventaja: return max(c, key=c.get)
    def fila(x):
        w = np.array([lee(x, y) for y in range(n - 1)]); falta = set(range(n)) - set(w.tolist()); return np.append(w, falta.pop()) if len(falta) == 1 else None
    f0 = fila(0)
    if f0 is None: return None
    inv = np.argsort(f0); R = {tuple(range(n))}; gen = []; T = -np.ones((n, n), int); T[0] = f0
    for x in range(1, n):
        s = inv[lee(x, 0)]; h = [g for g in R if g[0] == s]
        if h: T[x] = f0[list(h[0])]; continue
        w = fila(x)
        if w is None: return None
        T[x] = w; gen.append(inv[w]); R = {tuple(range(n))}; fr = list(R)
        while fr:
            nu = []
            for g in fr:
                for q in gen:
                    k = tuple(q[list(g)].tolist())
                    if k not in R:
                        R.add(k); nu.append(k)
                        if len(R) > n: return None
            fr = nu
        if any(sum(g[i] == i for i in range(n)) for g in R if g != tuple(range(n))): return None
    return T, R
# ---------- pasivo
def disfraz(D, n, seg=1., r=None):
    "D: filas (x,y,z). Busca alfa(x)+beta(y)=gamma(z) mod n: iteracion de fases sobre el tensor de datos y luego votos con etiquetas distintas"
    r = r or np.random.default_rng(0); x, y, z = D.T; V = (x, y, z); mejor = (-1,); t = time.process_time(); buenos = 0
    while time.process_time() - t < seg:
        P = [np.exp(2j * np.pi * r.random(n)) for _ in range(3)]
        for k in range(60):
            for j in (2, 0, 1):
                q = P[0][x] * P[1][y] if j == 2 else P[2][z] * np.conj(P[1 - j][V[1 - j]]); u = np.bincount(V[j], q.real, n) + 1j * np.bincount(V[j], q.imag, n); u -= u.mean() * .9; P[j] = u / (abs(u) + 1e-9)
        L = [np.round(np.angle(p) * n / 2 / np.pi).astype(int) % n for p in P]
        for k in range(12):
            for j in (2, 0, 1):
                q = (L[0][x] + L[1][y] if j == 2 else L[2][z] - L[1 - j][V[1 - j]]) % n; C = np.bincount(V[j] * n + q, minlength=n * n).reshape(n, n); L[j] = hung(-C)[1]
            a = int(((L[0][x] + L[1][y] - L[2][z]) % n == 0).sum())
            if a > mejor[0]: mejor = (a, [l.copy() for l in L]); q0 = k
            elif k > q0 + 3 if a == mejor[0] else k > 5: break
        buenos += a >= .8 * mejor[0] and a >= .6 * len(D)
        if mejor[0] == len(D) or buenos >= 6: break
    a, (A, B, Ga) = mejor; return a, np.argsort(Ga)[(A[:, None] + B) % n]
def cuentas(D, n): C = np.zeros((n, n, n)); np.add.at(C, tuple(D.T), 1); return C
def tabla(D, n): C = cuentas(D, n); g = C.sum((0, 1)).argmax(); C[:, :, g] += .5; return C.argmax(2)
def latina(D, n, it=30):
    "rival: tabla que ademas sabe que cada simbolo sale una vez por fila y por columna (Sinkhorn)"
    P = cuentas(D, n) * 3; P = np.exp(P - P.max(2, keepdims=True))
    for _ in range(it): P /= P.sum(2, keepdims=True); P /= P.sum(1, keepdims=True); P /= P.sum(0, keepdims=True)
    return P.argmax(2)
if __name__ == '__main__':
    r = np.random.default_rng(6); que = sys.argv[1]
    if que == 'activo':
        print('sin ruido: grupo, n, celdas distintas (media), max, 3n, suelo por informacion (sin Aut), n^2, exactas/20')
        for g in ('Z7', 'Z16', 'Z2x2x2x2', 'D16', 'A4', 'S4', 'Z31', 'D32', 'Z2x2x2x2x2', 'A5'):
            G = grupo(g); n = len(G); Q = []; ok = 0
            for _ in range(20):
                F = disfraza(G, r); f = Mundo(F, 0, r); T = forma_normal(f, n); Q.append(len(f.v)); ok += T is not None and (T[0] == F).all()
            print(f'{g:11} {n:3} {np.mean(Q):6.1f} {max(Q):4} {3*n:4} {(3*math.lgamma(n+1))/math.log(n)-2:6.1f} {n*n:5} {ok}', flush=True)
        # impostores: grupo con un trozo cambiado (intercambio de un ciclo entre dos filas): sigue siendo latino
        mal = det = 0
        for _ in range(200):
            F = disfraza(grupo('D16'), r); n = 16; i, j = r.choice(n, 2, False); y = 0; cy = [0]
            while True:
                y = int(np.where(F[i] == F[j][cy[-1]])[0][0])
                if y == 0: break
                cy.append(y)
            F[i, cy], F[j, cy] = F[j, cy].copy(), F[i, cy].copy()
            if len(cy) == n: continue
            T = forma_normal(Mundo(F, 0, r), n); det += T is None; mal += T is not None and not (T[0] == F).all()
        print('impostores D16 con un ciclo cambiado: rechazados', det, 'aceptados con tabla mala', mal)
        print('con ruido 10%: grupo, ventaja, observaciones, tabla exacta/30; rivales con las MISMAS observaciones repartidas: tabla, latina (acierto medio); y tabla por votos con la misma ventaja: observaciones')
        for g in ('Z16', 'D16', 'S4', 'Z31'):
            G = grupo(g); n = len(G)
            for v in (2, 3):
                Q = []; ok = 0; a = []; b = []; c = []
                for _ in range(30):
                    F = disfraza(G, r); f = Mundo(F, .1, r); T = forma_normal(f, n, v); Q.append(f.q); ok += T is not None and (T[0] == F).all(); c.append(0 if T is None else (T[0] == F).mean())
                    s = np.concatenate([r.permutation(n * n) for _ in range(1 + f.q // n ** 2)])[:f.q]; h = Mundo(F, .1, r); D = np.array([(k // n, k % n, h(k // n, k % n)) for k in s]); a.append((tabla(D, n) == F).mean()); b.append((latina(D, n) == F).mean())
                print(f'{g:5} {v} obs {np.mean(Q):6.0f} exacta {ok}/30 acierto {np.mean(c):.3f} | tabla {np.mean(a):.3f} latina {np.mean(b):.3f}', flush=True)
    else:
        print('pasivo, pares al azar: n, ruido, m, acierto en toda la tabla: disfraz, tabla, latina; veces exacto; segundos')
        for n, e, M in ((12, 0., (60, 100)), (12, .1, (100, 150, 300)), (16, 0., (80, 120)), (16, .1, (120, 160, 200, 300)), (31, .1, (300, 500, 700))):
            for m in M:
                a = [[], [], []]; ex = 0; t = time.process_time(); R = 8
                for _ in range(R):
                    F = disfraza(grupo(f'Z{n}'), r); f = Mundo(F, e, r); D = np.array([(x, y, f(x, y)) for x, y in r.integers(n, size=(m, 2))]); T = disfraz(D, n, .5, r)[1]; ex += (T == F).all()
                    for k, U in enumerate((T, tabla(D, n), latina(D, n))): a[k].append((U == F).mean())
                print(n, e, m, *[f'{np.mean(q):.3f}' for q in a], f'exacto {ex}/{R}', f'{(time.process_time()-t)/R:.2f}s', flush=True)
