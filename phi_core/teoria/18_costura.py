"""COSTURA: une lenguajes distintos dentro de una ley. y = f_c(reales) + g, donde (c, g) son etiquetas enteras que salen de OTRO lenguaje.
1 separa los datos en trozos (rectas, o una curva comun con saltos)  2 junta los trozos que solo se diferencian en una suma: quedan etiquetas (clase, salto)
3 la historia de etiquetas es un universo nuevo de salida entera: se la da tal cual a los lenguajes de maquinas y de programas  4 cose: log suma P_B(etiqueta) P_A(salida)"""
import math, time, itertools
import numpy as np
LN = lambda r, s: -.5 * (r / s) ** 2 - np.log(s * 2.5066)
def _base(X, g): return np.column_stack([np.ones(len(X))] + [X ** d for d in range(1, g + 1)])
def _em(B, y, W, comun, vueltas=40):
    "mezcla de K leyes lineales en la base B. comun=True: misma curva y distinto salto. W = reparto inicial"
    K = W.shape[1]; n, p = B.shape
    for _ in range(vueltas):
        pi = (W.sum(0) + 1) / (n + K)
        if comun:
            Z = np.vstack([np.column_stack([B[:, 1:], np.tile(np.eye(K)[k], (n, 1))]) for k in range(K)]); w = np.sqrt(W.T.ravel())
            q = np.linalg.lstsq(Z * w[:, None], np.tile(y, K) * w, rcond=None)[0]; Q = np.column_stack([np.r_[q[p - 1 + k], q[:p - 1]] for k in range(K)])
        else: Q = np.column_stack([np.linalg.lstsq(B * np.sqrt(W[:, k:k + 1]), y * np.sqrt(W[:, k]), rcond=None)[0] for k in range(K)])
        R = y[:, None] - B @ Q; s = math.sqrt((W * R * R).sum() / n) + 1e-4 * y.std() + 1e-9; L = np.log(pi) + LN(R, s); m = L.max(1, keepdims=True); W = np.exp(L - m); z = W.sum(1, keepdims=True); W /= z
    ll = float((m + np.log(z)).sum()); par = (p - 1 + K if comun else p * K) + K
    return ll - .5 * par * math.log(n), Q, s, W
def _semillas(B, y, K, r):
    "pela: la recta que pasa por unos pocos puntos y a la que mas datos se pegan; se quitan y se repite"
    vivo = np.arange(len(y)); Q = []; p = B.shape[1]; tol = .06 * y.std()
    for _ in range(K):
        if len(vivo) < p + 2: return None
        mejor = (-1, None)
        for _ in range(150):
            i = r.choice(vivo, p, replace=False)
            try: q = np.linalg.solve(B[i], y[i])
            except np.linalg.LinAlgError: continue
            c = int((abs(y[vivo] - B[vivo] @ q) < tol).sum())
            if c > mejor[0]: mejor = (c, q)
        if mejor[1] is None: return None
        Q.append(mejor[1]); vivo = vivo[abs(y[vivo] - B[vivo] @ mejor[1]) >= tol]
    R = abs(y[:, None] - B @ np.array(Q).T); return np.eye(K)[R.argmin(1)]
class Cosida:
    nombre = 'cosida'
    def __init__(s, g, C, G, s2, BB, ent, rea, leyes): s.g, s.C, s.G, s.s, s.BB, s.ent, s.rea = g, C, G, s2, BB, ent, rea; s.leyes = leyes; s.bits = 16. * (C.size + len(G)) + sum(b.bits for b in BB)
    def _pu(s, u): return tuple(int(u[i]) for i in s.ent) or (0,)
    def inicia(s, o): return tuple(b.inicia((0,)) for b in s.BB)
    def _lp(s, z, u):
        v = s._pu(u); L = []
        for b, x, n in zip(s.BB, z, (s.C.shape[0], len(s.G))): l = np.array([max(-30., b.logp(x, v, (i,))) for i in range(n)]); m = l.max(); L.append(l - m - math.log(np.exp(l - m).sum()))
        return L[0][:, None] + L[1][None, :]
    def _mu(s, u): return (_base(np.array([[u[i] for i in s.rea]], float), s.g) @ s.C.T).T + s.G[None, :]
    def predice(s, z, u): L = s._lp(z, u); i = np.unravel_index(L.argmax(), L.shape); return (float(s._mu(u)[i]),)
    def logp(s, z, u, o): L = s._lp(z, u) + LN(o[0] - s._mu(u), s.s); m = L.max(); r = m + math.log(np.exp(L - m).sum()); return max(-30., float(np.logaddexp(r + math.log(.99), math.log(.01) + LN(o[0] - s.my, s.sy))))
    def avanza(s, z, u, o): L = s._lp(z, u) + LN(o[0] - s._mu(u), s.s); i = np.unravel_index(L.argmax(), L.shape); v = s._pu(u); return tuple(b.avanza(x, v, (int(k),)) for b, x, k in zip(s.BB, z, i))
    def texto(s): return f"y = f_c(x) + g; {s.C.shape[0]} ecuaciones, {len(s.G)} saltos; clase: {s.leyes[0]}, salto: {s.leyes[1]}"
class _Fija:
    bits = 0.
    def inicia(s, o): return 0
    avanza = lambda s, z, u, o: 0
    def logp(s, z, u, o): return 0.
class Costura:
    nombre = 'costura'
    def __init__(s, enteros): s.B = enteros            # otros lenguajes, tal cual
    def aplica(s, f): return f['salida'] == ['real'] and any(not e for _, _, e in f['entrada'])
    def ajusta(s, E, forma, memoria, segundos):
        ent = [i for i, e in enumerate(forma['entrada']) if e[2]]; rea = [i for i, e in enumerate(forma['entrada']) if not e[2]]; P = [(u, o) for e in E for u, o in e[1:]]; r = np.random.default_rng(len(P))
        X = np.array([[u[i] for i in rea] for u, _ in P], float); y = np.array([o[0] for _, o in P]); H = []
        for g, comun, K in [(1, False, k) for k in range(2, 7)] + [(d, True, k) for d in (3, 7) for k in range(2, 5)]:
            B = _base(X, g)
            if len(y) < 4 * B.shape[1] + 4 * K: continue
            for _ in range(3):
                if comun: e = y - B @ np.linalg.lstsq(B, y, rcond=None)[0]; W = np.eye(K)[np.argsort(np.argsort(e + 1e-9 * r.random(len(e)))) * K // len(e)] if _ == 0 else r.dirichlet(np.ones(K) * .3, len(y))
                else: W = _semillas(B, y, K, r)
                if W is not None: H.append(_em(B, y, W, comun) + (g, comun))
        if not H: return []
        q, Q, sd, W, g, comun = max(H, key=lambda h: h[0]); K = Q.shape[1]; Q = Q.T; se = sd / math.sqrt(len(y) / K) / X.std()
        # cociente: dos trozos con la misma forma son una clase; los saltos parecidos son el mismo salto
        cl = []; c = []; 
        for k in range(K):
            j = next((j for j, a in enumerate(cl) if np.abs(Q[k, 1:] - Q[a, 1:]).max() < 6 * se), None) if not comun else (0 if cl else None)
            if j is None: cl.append(k); j = len(cl) - 1
            c.append(j)
        C = np.array([np.r_[0., Q[a, 1:]] for a in cl]); sal = Q[:, 0]; G = []; gg = []
        for k in range(K):
            j = next((j for j, a in enumerate(G) if abs(a - sal[k]) < 6 * sd / math.sqrt(len(y) / K)), None)
            if j is None: G.append(sal[k]); j = len(G) - 1
            gg.append(j)
        if len(cl) == K or len(cl) * len(G) > K: C = Q; G = [0.]; c = list(range(K)); gg = [0] * K          # sin suma comun: solo clases
        et = W.argmax(1); M = []; op = []
        for lab, n in ((c, len(C)), (gg, len(G))):
            if n == 1: op.append([('fija', _Fija())]); continue
            it = iter(et); D = [[(None, (0,))] + [(tuple(int(u[i]) for i in ent) or (0,), (int(lab[next(it)]),)) for u, _ in e[1:]] for e in E]; f2 = dict(entrada=[forma['entrada'][i] for i in ent] or [(0, 0, True)], salida=['entero']); w = []
            for l in s.B:
                if l.aplica(f2):
                    try: w += [(l.nombre, m) for m in l.ajusta(D, f2, {}, segundos)[:1]]
                    except Exception: pass
            op.append(w)
        for a, b in itertools.product(*op): m = Cosida(g, C, np.array(G), sd, (a[1], b[1]), ent, rea, (a[0], b[0])); m.my, m.sy = float(y.mean()), float(y.std()) * 1.5 + 1e-6; M.append(m)
        return M[:8]
