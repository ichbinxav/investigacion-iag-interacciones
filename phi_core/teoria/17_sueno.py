"""Herencia sonada: en mundos con memoria, P(ley nueva clava el episodio) >= P(testigo lo clava) - P(discrepan dentro del sueno del testigo).
uso: exhaustivo | contraejemplo | vidas <tipo> <s0> <s1>"""
import sys, itertools, time, importlib.util, os
import numpy as np
s = importlib.util.spec_from_file_location('t17', os.path.join(os.path.dirname(os.path.abspath(__file__)), '17_testigos.py')); t17 = importlib.util.module_from_spec(s); s.loader.exec_module(t17)
MIRA = [24, 40, 64, 100, 154, 235, 300]; S, U, O, T = 4, 3, 3, 12
def discrepa(m, k, T=T):
    "probabilidad EXACTA de que m se separe del testigo k en T pasos si el mundo fuera k; no gasta observaciones"
    (dm, om), (dk, ok) = m, k; p = {(0, 0): 1.}
    for _ in range(T):
        q = {}
        for (a, b), w in p.items():
            for u in range(U):
                if om[a, u] == ok[b, u]: c = (int(dm[a, u]), int(dk[b, u])); q[c] = q.get(c, 0.) + w / U
        p = q
    return 1 - sum(p.values())
def clava(m, E):
    r = []
    for us, os_ in E:
        z = 0; b = True
        for u, o in zip(us, os_):
            if m[1][z, u] != o: b = False; break
            z = m[0][z, u]
        r.append(b)
    return np.array(r, bool)
def inventa(D, Om, E):
    "para cada esqueleto del lenguaje repara las salidas vistas; gana el que menos falla mas lo que ha tenido que cambiar"
    K = len(D); C = np.zeros((K, S, U, O)); a = np.arange(K)
    for us, os_ in E:
        z = np.zeros(K, int)
        for u, o in zip(us, os_): C[a, z, u, o] += 1; z = D[a, z, u]
    n = C.sum(3); v = np.where(C.max(3) > np.take_along_axis(C, Om[..., None], 3)[..., 0], C.argmax(3), Om)
    mal = (n - np.take_along_axis(C, v[..., None], 3)[..., 0]).sum((1, 2)); j = int((3 * mal + (v != Om).sum((1, 2))).argmin()); return D[j], v[j]
def vida(tipo, r, alfa=.05):
    from scipy.stats import beta
    K = 1500; D = r.integers(0, S, (K, S, U)); Om = r.integers(0, O, (K, S, U)); j = r.integers(K); d, o = D[j].copy(), Om[j].copy()
    for _ in range(2): o[r.integers(S), r.integers(U)] = r.integers(O)
    if tipo == 'falsa': d[r.integers(1, S), r.integers(U)] = r.integers(S)
    w = (d, o); E = []
    for _ in range(300 // (T + 1)):
        us = r.integers(0, U, T); z = 0; os_ = []
        for u in us: os_.append(int(o[z, u])); z = d[z, u]
        E.append((us, os_))
    W = []; nac = []; sal = {m: [] for m in ('apartar 1/3', 'testigo solo', 'herencia sonada', 'ultima ley, heredada')}; ver = lambda m: 1 - discrepa(m, w)
    for q, n in enumerate(MIRA):
        e = n // (T + 1); m = inventa(D, Om, E[:e]); A = [x for i, x in enumerate(E[:e]) if i % 3 != 2]; V = E[:e][2::3]; mh = inventa(D, Om, A); k = int(clava(mh, V).sum()) if V else 0
        sal['apartar 1/3'].append((float(beta.ppf(alfa / len(MIRA), k, len(V) - k + 1)) if k else 0., ver(mh)))
        L = [t17.banda(int(clava(x, E[a:e]).sum()), e - a, alfa / ((i + 1) * (i + 2)))[0] for i, (x, a) in enumerate(zip(W, nac))]
        if not W: [sal[x].append((0., ver(m))) for x in list(sal)[1:]]
        else:
            i = int(np.argmax(L)); h = max(max(0., l - discrepa(m, x)) for l, x in zip(L, W)); a, b = (L[i], ver(W[i])), (h, ver(m))
            sal['testigo solo'].append(a); sal['ultima ley, heredada'].append(b); sal['herencia sonada'].append(b if b[0] >= a[0] else a)
        W.append(m); nac.append(e)
    return sal
if __name__ == '__main__':
    if sys.argv[1] == 'exhaustivo':
        # A) las 16 leyes o' = f(o,u) en los 16 mundos; B) 400 x 400 x 60 maquinas de 2 estados que ademas leen la salida real
        def tabla(L, mundos, T):                         # L: (delta[z,u,o], sal[z,u,oprev])
            P = [np.array(p) for p in itertools.product((0, 1), repeat=T)]; R = np.zeros((len(L), len(mundos), len(P)), bool)
            for a, (d, f) in enumerate(L):
                for b, w in enumerate(mundos):
                    for c, us in enumerate(P):
                        z = 0; op = 0; ok = True; zw = 0; ow = 0
                        for u in us:
                            o = w[1][zw, u, ow]
                            if f[z, u, op] != o: ok = False; break
                            z = d[z, u, o]; zw = w[0][zw, u, o]; op = ow = o
                        R[a, b, c] = ok
            return R
        cero = np.zeros((2, 2, 2), int); L1 = [(cero, np.stack([np.array(x).reshape(2, 2)] * 2)) for x in itertools.product((0, 1), repeat=4)]
        r = np.random.default_rng(17); L2 = [(r.integers(0, 2, (2, 2, 2)), r.integers(0, 2, (2, 2, 2))) for _ in range(70)]
        for nom, L in (('16 leyes sin interior, todas', L1), ('70 maquinas al azar', L2)):
            for TT in (3, 5):
                R = tabla(L, L, TT).mean(2); sue = 1 - R           # sue[m, k] = P(m se separa del testigo k en el sueno de k)
                H = R[:, None, :] - (R[None, :, :] - sue[:, :, None]); print(nom, 'T', TT, 'ternas', H.size, 'fallos', int((H < -1e-12).sum()), 'igualdades no triviales', int(((abs(H) < 1e-12) & (R[None] > 0) & (sue[:, :, None] > 0) & (R[None] < 1)).sum()))
    elif sys.argv[1] == 'contraejemplo':
        r = np.random.default_rng(1); a = b = n = 0          # testigo: siempre 0. ley nueva: 0 hasta ver un 1; despues siempre 1. mundo: 1 con prob. 0.1
        for _ in range(4000):
            x = r.random(50) < .1; antes = np.concatenate([[0], np.cumsum(x)[:-1]]) > 0; a += (~x).sum(); b += (x == antes).sum(); n += 50
        print('discrepancia en el sueno 0; acierto por paso del testigo', a / n, 'y de la ley nueva', b / n)
    else:
        R = []; t0 = time.time(); tipo = sys.argv[2]
        for sd in range(int(sys.argv[3]), int(sys.argv[4])):
            if time.time() - t0 > 50: break
            R.append(vida(tipo, np.random.default_rng([170, sd])))
        print(tipo, 'vidas', len(R), 'segundos', round(time.time() - t0))
        for m in R[0]:
            Q = np.array([x[m] for x in R]); print(f"  {m:21s} promesa rota {np.mean((Q[:, :, 0] > Q[:, :, 1] + 1e-9).any(1)):.3f} | certifica con 154: {Q[:, 4, 0].mean():.3f}, con 300: {Q[:, -1, 0].mean():.3f} | clava de verdad {Q[:, -1, 1].mean():.3f} | se fia(60%) {np.mean(Q[:, -1, 0] >= .6):.3f}")
