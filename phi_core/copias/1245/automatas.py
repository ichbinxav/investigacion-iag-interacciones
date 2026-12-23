"""Lenguaje 'automatas': mundos con estado escondido y salidas enteras.
 A) Maquina de estados: templado sobre las tablas de transicion (partir = clonar un estado, fundir = unir dos), con coste de descripcion; el numero de estados
    sale solo. Moore (la salida depende del estado) o Mealy (de estado y entrada). Mandos con muchos valores: se agrupan en pocas clases.
 B) La misma maquina con azar en las transiciones (Baum-Welch desde A).
 C) Memoria corta: que pocas cosas del pasado (entradas, salidas, reloj) deciden la salida, con retroceso si el contexto es nuevo.
 A y B predicen con una creencia sobre los estados (filtro), asi que un resbalon o un ruido no las pierde para siempre."""
import math, time, itertools
import numpy as np
from numba import njit

# ------------------------------------------------------------------ nucleo rapido
@njit(nogil=True)
def _puntua(T, g, I, S, O, O0, off, grp, K, C, M, moore, libre, nmap, cn, us, tr, vis):
    "log verosimilitud con el ruido ya ajustado menos el coste de la maquina. S simbolos, O salidas (indices), off cortes de episodio"
    J = O.shape[1]; nc = K * (C + 1); cn[:nc] = 0; us[:nc] = 0; tr[:K, :C] = 0; vis[:K] = 0
    for e in range(len(off) - 1):
        s = I[grp[e]]; vis[s] = 1; c = s if moore else K * C + s; us[c] = 1
        for j in range(J): cn[c, j, O0[e, j]] += 1
        for t in range(off[e], off[e + 1]):
            x = g[S[t]]; q = T[s, x]; tr[s, x] = 1; c = q if moore else s * C + x; us[c] = 1; s = q; vis[s] = 1
            for j in range(J): cn[c, j, O[t, j]] += 1
    nt = 0; ks = 0; cel = 0
    for s in range(K):
        ks += vis[s]
        for x in range(C): nt += tr[s, x]
    for c in range(nc): cel += us[c]
    N = len(S) + len(off) - 1; r = -(nt + len(I)) * math.log(ks + 1e-9)
    if C > 1 and nmap > 0: r -= len(g) * math.log(C) if libre else math.log(nmap)
    for j in range(J):
        if M[j] < 2: continue
        F = 0
        for c in range(nc):
            if us[c]:
                a = 0; n = 0
                for m in range(M[j]):
                    v = cn[c, j, m]; n += v
                    if v > a: a = v
                F += n - a
        e = (F + .5) / (N + 1.); r += F * math.log(e / (M[j] - 1)) + (N - F) * math.log(1 - e) - cel * math.log(M[j])
    return r
@njit(nogil=True)
def _templa(sem, T, g, I, S, O, O0, off, grp, K, C, M, moore, libre, GM, n, t0, t1):
    "templado. Cambia T, g, I por lo mejor que encuentra y devuelve (nota, libre)"
    np.random.seed(sem); nc = K * (C + 1); cn = np.zeros((nc, O.shape[1], M.max()), np.int64); us = np.zeros(nc, np.int64); tr = np.zeros((K, C), np.int64); vis = np.zeros(K, np.int64); nm = len(GM)
    a = _puntua(T, g, I, S, O, O0, off, grp, K, C, M, moore, libre, nm, cn, us, tr, vis); mj = a; mT = T.copy(); mg = g.copy(); mI = I.copy(); ml = libre; vT = T.copy(); vg = g.copy(); vI = I.copy(); E = len(off) - 1
    for i in range(n):
        temp = t0 * (t1 / t0) ** (i / n); vl = libre; z = np.random.random(); tg = False; ti = False
        if nm > 0 and z < .15:
            tg = True
            if np.random.random() < .5: g[:] = GM[np.random.randint(nm)]; libre = False
            else: g[S[np.random.randint(len(S))]] = np.random.randint(C); libre = True
        elif z < .2: ti = True; I[np.random.randint(len(I))] = np.random.randint(K)
        else:
            e = np.random.randint(E); fin = np.random.randint(off[e], off[e + 1]); s = I[grp[e]]
            for t in range(off[e], fin): s = T[s, g[S[t]]]
            x = g[S[fin]]
            if z < .75: T[s, x] = np.random.randint(K)
            elif z < .9:                      # partir: clonar el destino en un estado sin usar
                q = T[s, x]; b = np.random.randint(K); hay = False
                for k in range(K):
                    b = (b + 1) % K; usado = b == s or b == q
                    for p in range(K):
                        for y in range(C):
                            if T[p, y] == b and tr[p, y]: usado = True
                    for y in range(len(I)):
                        if I[y] == b: usado = True
                    if not usado: hay = True; break
                if hay:
                    for y in range(C): T[b, y] = T[q, y]
                    T[s, x] = b
                else: T[s, x] = np.random.randint(K)
            else:                             # fundir dos estados
                p = np.random.randint(K); q = np.random.randint(K); ti = True
                for k in range(K):
                    for y in range(C):
                        if T[k, y] == p: T[k, y] = q
                for y in range(len(I)):
                    if I[y] == p: I[y] = q
        b = _puntua(T, g, I, S, O, O0, off, grp, K, C, M, moore, libre, nm, cn, us, tr, vis)
        if b >= a or np.random.random() < math.exp((b - a) / temp):
            a = b; vT[:] = T
            if tg: vg[:] = g
            if ti: vI[:] = I
            if a > mj + 1e-9: mj = a; mT[:] = T; mg[:] = g; mI[:] = I; ml = libre
        else:
            T[:] = vT; libre = vl
            if tg: g[:] = vg
            if ti: I[:] = vI
    T[:] = mT; g[:] = mg; I[:] = mI
    return mj, ml
@njit(nogil=True)
def _filtra(pi, A, B, B0, X, O, O0, off, moore, em, dA, dB, d0, dpi):
    "log verosimilitud con creencia sobre estados (hacia delante). Si em, acumula cuentas esperadas (adelante y atras). B[celda,j,m]"
    K = len(pi); J = O.shape[1]; L = 0.
    for e in range(len(off) - 1):
        n = off[e + 1] - off[e]; al = np.zeros((n + 1, K)); li = np.ones((n, K)); z = 0.
        for s in range(K):
            v = pi[s]
            for j in range(J): v *= B0[s, j, O0[e, j]]
            al[0, s] = v; z += v
        al[0] /= z; L += math.log(z)
        for i in range(n):
            t = off[e] + i; x = X[t]; C = A.shape[0]; z = 0.
            for s in range(K):
                c = s if moore else s * C + x
                for j in range(J): li[i, s] *= B[c, j, O[t, j]]
            for s in range(K):
                w = al[i, s] * (1. if moore else li[i, s])
                if w > 0:
                    for q in range(K): al[i + 1, q] += w * A[x, s, q]
            for q in range(K):
                if moore: al[i + 1, q] *= li[i, q]
                z += al[i + 1, q]
            z = max(z, 1e-300); al[i + 1] /= z; L += math.log(z)
        if em:
            be = np.ones(K)
            for i in range(n - 1, -1, -1):
                t = off[e] + i; x = X[t]; C = A.shape[0]; nb = np.zeros(K); z = 0.
                for s in range(K):
                    for q in range(K): nb[s] += A[x, s, q] * be[q] * (li[i, q] if moore else li[i, s])
                    z += al[i, s] * nb[s]
                if z <= 0: break
                for s in range(K):
                    for q in range(K):
                        w = al[i, s] * A[x, s, q] * be[q] * (li[i, q] if moore else li[i, s]) / z; dA[x, s, q] += w; c = q if moore else s * C + x
                        for j in range(J): dB[c, j, O[t, j]] += w
                be = nb / nb.max()
            z = (al[0] * be).sum()
            for s in range(K):
                w = al[0, s] * be[s] / z; dpi[s] += w
                for j in range(J): d0[s, j, O0[e, j]] += w
    return L

# ------------------------------------------------------------------ traducir entradas y salidas a simbolos
class _Cod:
    "entradas -> simbolo; salidas -> indice; reparto normalizado para valores nunca vistos"
    def __init__(s, E, forma):
        s.ent = forma['entrada']; nb = 16
        while True:
            s.n = [int(b - a + 1) if e and b - a < max(nb, 6) else nb for a, b, e in s.ent]
            if np.prod([float(x) for x in s.n]) <= 400 or nb == 1: break
            nb //= 2
        s.U = int(np.prod(s.n)) if s.n else 1; s.J = len(forma['salida']); s.val = [sorted({o[j] for e in E for _, o in e}) for j in range(s.J)]; s.M = np.array([len(v) for v in s.val]); s.ix = [{v: i for i, v in enumerate(x)} for x in s.val]
        N = sum(map(len, E)); s.esc = [(sum(1 for v in x if sum(o[j] == v for e in E for _, o in e) == 1) + .5) / (N + 2.) for j, x in enumerate(s.val)]; s.hue = [set(range(int(v[0]), int(v[-1]) + 1)) - set(v) if v[-1] - v[0] < 2000 else set() for v in s.val]
    def dig(s, u): return tuple(min(n - 1, max(0, int(x - a) if e and b - a + 1 == n else int((x - a) / (b - a + (1 if e else 0) + 1e-12) * n))) for x, (a, b, e), n in zip(u, s.ent, s.n))
    def sim(s, u):
        r = 0
        for d, n in zip(s.dig(u), s.n): r = r * n + d
        return r
    def raro(s, j, x):
        "log prob de un valor nunca visto: mitad huecos dentro del rango, mitad fuera cayendo como 1/d(d+1)"
        h = s.hue[j]; a, b = min(s.val[j]), max(s.val[j]); q = .5 if h else 1.
        if x in h: return math.log(s.esc[j] * .5 / len(h))
        d = max(1, a - x, x - b); return math.log(s.esc[j] * q * .5 / (d * (d + 1.)))
    def datos(s, E):
        S = np.array([s.sim(u) for e in E for u, _ in e[1:]], np.int64); f = lambda o: [s.ix[j].get(o[j], 0) for j in range(s.J)]
        return S, np.array([f(o) for e in E for _, o in e[1:]], np.int64).reshape(-1, s.J), np.array([f(e[0][1]) for e in E], np.int64).reshape(-1, s.J), np.cumsum([0] + [len(e) - 1 for e in E]).astype(np.int64)
    def mapas(s, C):
        "maneras sencillas de repartir los simbolos en C clases: un mando partido por cortes, por resto, o un valor frente a los demas"
        D = np.array(list(itertools.product(*[range(n) for n in s.n]))).reshape(s.U, -1); R = []
        for i, n in enumerate(s.n):
            d = D[:, i]
            if n < 2: continue
            for c in itertools.combinations(range(1, n), C - 1): R.append(np.searchsorted(c, d, side='right'))
            R.append(d % C)
            if C == 2: R += [(d == v) * 1 for v in range(n)] + [(d % 3 == 0) * 1]
            for k in range(i):
                R.append((d + D[:, k]) % C); q = s.n[k]
                if C == 4: R.append((2 * d >= n) * 2 + (2 * D[:, k] >= q))
                if C == 3: R.append(np.sign(d - D[:, k]) + 1)
                if C == 2: R.append((d > D[:, k]) * 1); R.append((d == D[:, k]) * 1)
        R = [r for r in {tuple(int(v) for v in r) for r in R} if max(r) < C]; R.sort()
        if len(R) > 400: R = R[::len(R) // 400 + 1]
        return np.array(R, np.int64).reshape(-1, s.U)
def _reparte(c, base):
    """probabilidades por celda c[celda, valor]. Dos ideas de ruido, gana la que mejor explica las cuentas: 'un valor bueno y un error comun a todas' o 'cada celda su reparto'.
    base: prob previa (por celda o comun). Devuelve (tabla, log evidencia, error)"""
    from scipy.special import gammaln
    c = np.asarray(c, float); m = c.shape[1]; n = c.sum(1, keepdims=True); base = np.broadcast_to(base, c.shape); mejor = (-1e300, None, 0.)
    if m == 1: return np.ones_like(c), 0., 0.
    lb = np.log(base); N = n.sum()
    for e in (.002, .005, .01, .02, .04, .07, .11, .16, .23, .32, .45):
        q = e / (m - 1); w = lb + c * math.log(1 - e) + (n - c) * math.log(q); a = w.max(1, keepdims=True); z = np.exp(w - a); t = z.sum(1, keepdims=True); L = float((a + np.log(t)).sum()) + .5 * math.log(1 - e)
        if L > mejor[0]: p = z / t; mejor = (L, p * (1 - e) + (1 - p) * q, e)
    for a in (.3, 1., 3., 10., 40.):
        L = float((gammaln(c + a * base) - gammaln(a * base)).sum() + (gammaln(a) - gammaln(a + n)).sum()) - .7
        if L > mejor[0]: mejor = (L, (c + a * base) / (n + a), 1 - float((c.max(1).sum() + .5) / (N + 1)))
    return mejor[1], mejor[0], mejor[2]

# ------------------------------------------------------------------ modelos
class Maquina:
    "A[x,s,q] transiciones, B[celda,j,m] salidas, B0 primera salida, pi arranque. El estado que se arrastra es la creencia"
    nombre = 'maquina'
    def __init__(s, cod, g, pi, A, B, B0, moore, bits, T=None, tipo='fija', vistas=None): s.cod, s.g, s.pi, s.A, s.B, s.B0, s.moore, s.bits, s.T, s.tipo, s.vistas = cod, g, pi, A, B, B0, moore, float(bits), T, tipo, vistas; s.C = A.shape[0]; s.K = len(pi); s.cx = [np.arange(s.K) if moore else np.arange(s.K) * s.C + x for x in range(s.C)]
    def _lik(s, B, c, o):
        "verosimilitud por estado y lo que cuestan los valores nunca vistos"
        r = np.ones(len(c)); k = 0.
        for j, x in enumerate(o):
            i = s.cod.ix[j].get(x)
            if i is None: k += s.cod.raro(j, x)
            else: r = r * B[c, j, i]; k += math.log(1 - s.cod.esc[j])
        return r, k
    def inicia(s, o):
        b = s.pi * s._lik(s.B0, np.arange(s.K), o)[0]; return b / b.sum()
    def _x(s, u): return s.g[s.cod.sim(u)]
    def _pred(s, z, x): return z @ s.A[x] if s.moore else z
    def reparto(s, z, u):
        x = s._x(u); b = s._pred(z, x); return [b @ s.B[s.cx[x], j, :s.cod.M[j]] for j in range(s.cod.J)]
    def predice(s, z, u): return tuple(s.cod.val[j][int(p.argmax())] for j, p in enumerate(s.reparto(z, u)))
    def logp(s, z, u, o):
        x = s._x(u); l, k = s._lik(s.B, s.cx[x], o); return max(-30., math.log(max(1e-300, float(s._pred(z, x) @ l))) + k)
    def avanza(s, z, u, o):
        x = s._x(u); l, _ = s._lik(s.B, s.cx[x], o); b = (z @ s.A[x]) * l if s.moore else (z * l) @ s.A[x]; t = b.sum(); return b / t if t > 1e-300 else np.ones(s.K) / s.K
    def loglik(s, D):
        S, O, O0, off = D; v = np.zeros(1); return _filtra(s.pi, s.A, s.B, s.B0, s.g[S], O, O0, off, s.moore, False, s.A, s.B, s.B0, v)
    def clase(s, x):
        q = [i for i in range(s.cod.U) if s.g[i] == x]; n = s.cod.n; f = []
        for i in q[:6]:
            d = []
            for m in reversed(n): d.append(i % m); i //= m
            f.append(','.join(str(int(a + v)) if e and b - a + 1 == m else f'[{a + (b - a) * v / m:.2g}..{a + (b - a) * (v + 1) / m:.2g})' for v, m, (a, b, e) in zip(reversed(d), n, s.cod.ent)))
        return '|'.join(f) + ('|..' if len(q) > 6 else '')
    def texto(s):
        sal = lambda c: ','.join(str(s.cod.val[j][int(s.B[c, j, :s.cod.M[j]].argmax())]) for j in range(s.cod.J)); T = s.A.argmax(2); r = [f"maquina {s.tipo} de {s.K} estados, empieza en {int(s.pi.argmax())}"]
        for k in range(s.K): r.append(f"en {k}" + (f" sale {sal(k)}" if s.moore else '') + ': ' + ' '.join(f"{s.clase(x)}->{T[x, k]}" + ('' if s.moore else f" (sale {sal(k * s.C + x)})") for x in range(s.C) if s.vistas is None or s.vistas[k, x]))
        return '; '.join(r)
class Memoria:
    "por cada salida: lista ordenada de rasgos del pasado y tablas encadenadas, de contexto corto a largo"
    nombre = 'memoria corta'; L = 4
    def __init__(s, cod, sel, tab, dif, bits, val): s.cod, s.sel, s.tab, s.dif, s.bits, s.val = cod, sel, tab, dif, float(bits), val; s.ix = [{v: i for i, v in enumerate(x)} for x in val]
    def inicia(s, o): return ((o,), (), 0)
    def avanza(s, z, u, o): return ((o,) + z[0][:s.L - 1], (s.cod.dig(u),) + z[1][:s.L - 1], z[2] + 1)
    @staticmethod
    def rasgo(z, d, f):
        "f = ('u', retraso, mando, division) | ('o', retraso, salida) | ('t',)"
        if f[0] == 'u': h = (d,) + z[1]; return h[f[1]][f[2]] // f[3] if f[1] < len(h) else -1
        if f[0] == 'o': return z[0][f[1] - 1][f[2]] if f[1] - 1 < len(z[0]) else None
        return min(z[2], 15)
    def _p(s, z, u, j):
        d = s.cod.dig(u); k = (); p = s.tab[j][0][()]
        for i, f in enumerate(s.sel[j]):
            k += (s.rasgo(z, d, f),); q = s.tab[j][i + 1].get(k)
            if q is None: break
            p = q
        return p
    def predice(s, z, u): return tuple(s.val[j][int(s._p(z, u, j).argmax())] + (z[0][0][j] if s.dif else 0) for j in range(s.cod.J))
    def reparto(s, z, u):
        "sobre los valores ya vistos de cada salida"
        P = [s._p(z, u, j) for j in range(s.cod.J)]
        return [np.array([p[s.ix[j][v - z[0][0][j]]] if v - z[0][0][j] in s.ix[j] else 0. for v in s.cod.val[j]]) for j, p in enumerate(P)] if s.dif else P
    def logp(s, z, u, o):
        r = 0.
        for j, x in enumerate(o):
            i = s.ix[j].get(x - z[0][0][j] if s.dif else x); v = s.val[j]; e = s.cod.esc[j]
            if i is None:            # valor nunca visto: mitad huecos de dentro, mitad fuera cayendo con la distancia
                y = x - z[0][0][j] if s.dif else x; h = int(v[-1] - v[0]) + 1 - len(v); r += math.log(e * .5 / h) if v[0] < y < v[-1] else math.log(e * (.25 if h else .5)) - math.log((d := max(1, v[0] - y, y - v[-1])) * (d + 1.))
            else: r += math.log(max(1e-13, s._p(z, u, j)[i]) * (1 - e))
        return max(-30., r)
    def texto(s):
        n = lambda f: 'reloj' if f[0] == 't' else (f"{'entrada' if f[0] == 'u' else 'salida'}{f[2]}" + (f" de hace {f[1]}" if f[1] else ' de ahora') + (f"//{f[3]}" if f[0] == 'u' and f[3] > 1 else ''))
        return 'memoria corta: ' + '; '.join((f"{'cambio de ' if s.dif else ''}salida{j} segun [" + ', '.join(map(n, q)) + ']') for j, q in enumerate(s.sel))

class Mezcla:
    "varias leyes que explican casi igual lo visto, pesadas por su nota; el peso se corrige dentro de cada episodio. Sirve para no fingir seguridad con pocos datos"
    nombre = 'mezcla'
    def __init__(s, ms, w): s.ms = ms; s.w = np.array(w, float) / sum(w); s.lw = np.log(s.w); s.bits = float(ms[0].bits); s.cod = ms[0].cod
    def inicia(s, o): return (s.lw, [m.inicia(o) for m in s.ms])
    def _peso(s, l): return np.exp(l - l.max()) / np.exp(l - l.max()).sum()
    def reparto(s, z, u): w = s._peso(z[0]); R = [m.reparto(q, u) for m, q in zip(s.ms, z[1])]; return [sum(a * r[j] for a, r in zip(w, R)) for j in range(s.cod.J)]
    def predice(s, z, u): return tuple(s.cod.val[j][int(p.argmax())] for j, p in enumerate(s.reparto(z, u)))
    def _ls(s, z, u, o): return np.array([m.logp(q, u, o) for m, q in zip(s.ms, z[1])])
    def logp(s, z, u, o): w = np.log(s._peso(z[0]) + 1e-300) + s._ls(z, u, o); return max(-30., float(np.logaddexp.reduce(w)))
    def avanza(s, z, u, o): l = z[0] + s._ls(z, u, o); return (l - l.max(), [m.avanza(q, u, o) for m, q in zip(s.ms, z[1])])
    def texto(s): return s.ms[0].texto() + (f"  [mezcla de {len(s.ms)}; esta pesa {s.w[0]:.2f}]" if len(s.ms) > 1 else '')

# ------------------------------------------------------------------ construir modelos desde una maquina encontrada
def _poda(T, g, I, S, off, grp):
    "deja solo los estados visitados, numerados por orden de aparicion"
    o = {}; v = set()
    for e in range(len(off) - 1):
        s = int(I[grp[e]]); o.setdefault(s, len(o))
        for t in range(off[e], off[e + 1]): x = int(g[S[t]]); v.add((s, x)); s = int(T[s, x]); o.setdefault(s, len(o))
    K = len(o); C = T.shape[1]; N = np.full((K, C), -1, np.int64)
    for s, x in v: N[o[s], x] = o[int(T[s, x])]
    return N, np.array([o.get(int(i), 0) for i in I], np.int64)
def _bits(cod, K, C, nt, nce, U=0): return nt * math.log2(max(K, 1)) + nce * sum(math.log2(m) for m in cod.M) + U + 2 * math.log2(K + 1)
def _suma(M, cA, pi, moore, cod, g, K, C, D, bits, T, tipo, eps):
    "cuentas -> modelo"
    dB, d0 = M; J = cod.J; mx = cod.M.max(); B = np.zeros_like(dB); B0 = np.zeros((K, J, mx))
    for j in range(J):
        m = cod.M[j]; tot = dB[:, j, :m].sum(0) + d0[:, j, :m].sum(0); base = (tot + .5) / (tot.sum() + .5 * m)
        c = dB[:, j, :m] + d0[:, j, :m] if moore else np.vstack([dB[:, j, :m], d0[:, j, :m]]); p, _, _ = _reparte(c, base); B[:, j, :m] = p[:len(dB)]; B0[:, j, :m] = p if moore else p[len(dB):]
    return Maquina(cod, g, pi, cA, B, B0, moore, bits, T, tipo, None if T is None else T >= 0)
def _monta(cod, T, g, I, D, grp, moore, bitsg=0., lib=None):
    "maquina fija -> modelo con creencia; el resbalon se elige por verosimilitud. lib = (transiciones conocidas, bits de decir cual): maquina recordada, no se poda"
    S, O, O0, off = D
    if lib is None: T, I = _poda(T, g, I, S, off, grp)
    K, C = T.shape; J = cod.J; mx = cod.M.max(); dB = np.zeros((K if moore else K * C, J, mx)); d0 = np.zeros((K, J, mx)); pi = np.zeros(K); pop = np.zeros(K)
    for e in range(len(off) - 1):
        s = I[grp[e]]; pi[s] += 1
        for j in range(J): d0[s, j, O0[e, j]] += 1
        for t in range(off[e], off[e + 1]):
            x = g[S[t]]; q = T[s, x]; pop[q] += 1; c = q if moore else s * C + x
            for j in range(J): dB[c, j, O[t, j]] += 1
            s = q
    pop = (pop + .5) / (pop.sum() + .5 * K); pi = (pi + .1 / K) / (pi.sum() + .1); nt = int((T >= 0).sum()); bits = _bits(cod, K, C, nt, int((dB[:, 0].sum(1) > 0).sum()), bitsg); mejor = None
    if lib is not None: bits += lib[1] - nt * math.log2(max(K, 1)); T = np.where(lib[0], T, -1)
    for eps in (.003, .02, .06, .15):
        A = np.zeros((C, K, K))
        for x in range(C):
            for s in range(K): A[x, s] = .8 * pop + .2 * np.eye(K)[s] if T[s, x] < 0 else eps * pop + (1 - eps) * np.eye(K)[T[s, x]]
        m = _suma((dB, d0), A, pi, moore, cod, g, K, C, D, bits, T, 'fija', eps); l = m.loglik(D) - (0 if eps == .003 else 1.)
        if mejor is None or l > mejor[0]: mejor = (l, m)
    return mejor[1]
def _em(cod, m, D, it=25):
    "Baum-Welch desde m: transiciones con azar"
    S, O, O0, off = D; X = m.g[S]; K, C = m.K, m.C; pop = m.A.mean((0, 1)); A = .85 * m.A + .15 * pop; B, B0, pi = m.B * .9 + .1 / cod.M.max(), m.B0 * .9 + .1 / cod.M.max(), m.pi * .9 + .1 / K
    for i in range(it):
        dA = np.zeros_like(A); dB = np.zeros_like(B); d0 = np.zeros_like(B0); dp = np.zeros(K); _filtra(pi, A, B, B0, X, O, O0, off, m.moore, True, dA, dB, d0, dp); pop = (dA.sum((0, 1)) + .5) / (dA.sum() + .5 * K)
        A = (dA + .5 * pop) / (dA.sum(2, keepdims=True) + .5); pi = (dp + .2 / K) / (dp.sum() + .2)
        q = _suma((dB, d0), A, pi, m.moore, cod, m.g, K, C, D, 0., None, 'con azar', 0.); B, B0 = q.B, q.B0
    q.bits = _bits(cod, K, C, float((dA > .5).sum()), float((dB[:, 0].sum(1) > .5).sum())) + 2 * float((dA > .5).sum()); q.T = A.argmax(2).T.copy(); q.T[(dA.sum(2) < .5).T] = -1; q.vistas = q.T >= 0
    return q

# ------------------------------------------------------------------ memoria corta
def _ngramas(cod, E, dif, plazo):
    L = Memoria.L; R = []; Y = []; base = Memoria(cod, [], [], dif, 0, [[] for _ in range(cod.J)])
    fs = [('u', k, i, d) for k in range(L) for i, n in enumerate(cod.n) for d in ({1} if n <= 6 else {1, 2, 4} if n <= 16 else {1, 4}) if n > 1] + [('o', k, j) for k in range(1, L) for j in range(cod.J)] + [('t',)]
    for e in E:
        z = base.inicia(e[0][1])
        for u, o in e[1:]: d = cod.dig(u); R.append([base.rasgo(z, d, f) for f in fs]); Y.append([o[j] - (z[0][0][j] if dif else 0) for j in range(cod.J)]); z = base.avanza(z, u, o)
    n = len(Y); F = np.zeros((n, len(fs)), np.int64)
    for i in range(len(fs)): d = {}; F[:, i] = [d.setdefault(r[i], len(d)) for r in R]
    sel = []; tab = []; val = []; bits = 0.; nota_t = 0.
    for j in range(cod.J):
        v = sorted({y[j] for y in Y}) if dif else cod.val[j]; val.append(v); m = len(v); ix = {x: i for i, x in enumerate(v)}; y = np.array([ix[q[j]] for q in Y])
        def nota(k):
            _, a = np.unique(k, return_inverse=True); C = a.max() + 1; c = np.bincount(a * m + y, minlength=C * m).reshape(C, m); f = n - c.max(1).sum(); e = (f + .5) / (n + 1.); return (f * math.log(e / max(1, m - 1)) + (n - f) * math.log(1 - e) - C * math.log(m) if m > 1 else 0.), a
        act, ids, q = nota(np.zeros(n, np.int64))[0], np.zeros(n, np.int64), []
        def crece(act, ids, q):
            while len(q) < 5 and time.process_time() < plazo:
                b = max(((nota(ids * n + F[:, i])[0], i) for i in range(len(fs)) if i not in q), default=(-1e9, 0))
                if b[0] <= act + 1.: break
                act = b[0]; q = q + [b[1]]; ids = nota(ids * n + F[:, b[1]])[1]
            return act, ids, q
        mej = crece(act, ids, q); P = []
        if m > 1 and len(fs) <= 45:
            for a in range(len(fs)):          # parejas: un XOR no se ve mirando los rasgos de uno en uno
                if time.process_time() > plazo: break
                for b in range(a): P.append((nota(F[:, a] * n + F[:, b])[0], a, b))
            P.sort(reverse=True)
            for p, a, b in P[:2]:
                r = crece(p, nota(F[:, a] * n + F[:, b])[1], [b, a])
                if r[0] > mej[0] + 1.: mej = r
        q = mej[2]; nota_t += mej[0] - len(q) * math.log(len(fs) + 1); sel.append([fs[i] for i in q]); c = np.bincount(y, minlength=m); tj = [{(): (c + .5) / (n + .5 * m)}]; bits += len(q) * math.log2(len(fs) + 1) + math.log2(m) * (len(np.unique(mej[1])))
        for i in range(1, len(q) + 1):
            G = {}
            for t in range(n): G.setdefault(tuple(R[t][k] for k in q[:i]), np.zeros(m))[y[t]] += 1
            ks = list(G); pa = np.array([tj[-1][k[:-1]] for k in ks]); p, _, _ = _reparte(np.array([G[k] for k in ks]), np.maximum(pa, 1e-6)); tj.append(dict(zip(ks, p)))
        tab.append(tj)
    m = Memoria(cod, sel, tab, dif, bits, val); m.nota = nota_t; return m

# ------------------------------------------------------------------ el lenguaje
class Automatas:
    nombre = 'automatas'; gasto = .55       # parte del tiempo que se permite buscando maquinas
    def __init__(s, partes='ABCM'): s.partes = partes
    def aplica(s, forma): return len(forma['salida']) > 0 and all(t == 'entero' for t in forma['salida'])
    def ajusta(s, E, forma, memoria, segundos):
        t0 = time.process_time(); E = [e for e in E if len(e) > 1]
        if not E: return []
        cod = _Cod(E, forma); R = []; ancho = int(cod.M.max()) > 24
        if 'C' in s.partes:
            R.append(_ngramas(cod, E, False, t0 + .15 * segundos))
            if cod.M.max() > 3: R.append(_ngramas(cod, E, True, t0 + .25 * segundos))
        if ancho or not ('A' in s.partes or 'B' in s.partes): return R
        D = cod.datos(E); H = s._busca(cod, D, memoria, time.process_time() + s.gasto * segundos, len(E)); Q = []
        for h in H[:4]: Q.append(_monta(cod, h['T'], h['g'], h['I'], D, h['grp'], h['moore'], h['bg'], h.get('lib')))
        B = []
        if 'B' in s.partes:
            for m in Q[:2]:
                if time.process_time() - t0 < .75 * segundos and m.K <= 12 and m.C <= 16: B.append(_em(cod, m, D))
        if 'A' not in s.partes: Q = []
        if 'M' in s.partes and Q:             # promedio de las maquinas casi igual de buenas, con la memoria corta de red
            ms, w, ya = [], [], set()
            for h in sorted(s.pool.values(), key=lambda h: -h['nota']):
                if len(ms) == 6 or h['nota'] < H[0]['nota'] - 6: break
                ms.append(_monta(cod, h['T'], h['g'], h['I'], D, h['grp'], h['moore'], h['bg'], h.get('lib'))); w.append(math.exp(h['nota'] - H[0]['nota']))
            k = sum(w); c = [max(.1, math.exp(min(4., m.nota - H[0]['nota']))) * k for m in R]; Q = [Mezcla(ms + R, w + c)] + Q
        if H: memoria['ultima'] = [(h['T'].copy(), h['g'].copy(), h['moore'], h['C']) for h in H[:2]]
        return (Q[:1] + B[:1] + R + Q[1:] + B[1:])[:8]
    def _busca(s, cod, D, memoria, fin, ne):
        "muchos templados cortos: primero de todo un poco, luego insiste en lo que va ganando; para cuando lo mejor se repite"
        S, O, O0, off = D; rng = np.random.default_rng(len(S)); U = cod.U; vist = len(np.unique(S)); G = {'fijo': np.zeros(ne, np.int64)}; _, a = np.unique(O0, axis=0, return_inverse=True); a = a.reshape(-1).astype(np.int64)
        if a.max() > 0: G['primera'] = a
        G['libre'] = np.arange(ne); ident = np.arange(U); Cs = [(U, ident, np.zeros((0, U), np.int64))] if U <= 12 else []
        if U > 3: Cs += [(c, None, cod.mapas(c)) for c in (2, 3, 4) if c < U]
        Cs = [c for c in Cs if c[1] is not None or len(c[2])]; mej = {}; rep = {}; s.pool = pool = {}; paso = max(1500, min(9000, int(3.2e6 / (len(S) + 60))))
        def corre(T, g, I, grp, K, C, moore, GM, n, t0, clave, extra=0., bg=None):
            T, g, I = T.astype(np.int64).copy(), g.astype(np.int64).copy(), I.astype(np.int64).copy(); r, l = _templa(int(rng.integers(1 << 30)), T, g, I, S, O, O0, off, G[grp], K, C, cod.M, moore, False, GM, n, t0, .25); r += extra
            h = dict(nota=r, T=T, g=g, I=I, grp=G[grp], ngrp=grp, moore=moore, C=C, K=K, GM=GM, bg=(U * math.log2(C) if l else math.log2(len(GM))) if len(GM) else 0.)
            v = mej.get(clave); f = (moore, C, round(r, 5)); pool.setdefault(f, h)
            if v is None or r > v['nota'] + 1e-6: mej[clave] = h; rep[clave] = 1
            elif abs(r - v['nota']) < 1e-6: rep[clave] += 1
            return h
        # lo que recuerda: maquinas de otros universos, con los simbolos cambiados de nombre si son pocos
        cand = []; lib = memoria.get('maquinas', []); z = lambda K, C: (np.zeros((K * (C + 1), cod.J, int(cod.M.max())), np.int64), np.zeros(K * (C + 1), np.int64), np.zeros((K, C), np.int64), np.zeros(K, np.int64))
        for T, i0, moore, C, vis in lib:
            if C != U or U > 12: continue
            K = len(T); P = list(itertools.permutations(range(C))) if C <= 4 else [tuple(range(C))]; w = z(K, C)
            for p in P: g = np.array(p, np.int64); I = np.array([i0], np.int64); cand.append((_puntua(T, g, I, S, O, O0, off, G['fijo'], K, C, cod.M, moore, False, 0, *w), T, g, I, moore, K, C, vis)); cand[-1] = (cand[-1][0] + (int(w[2].sum()) + 1) * math.log(max(1, int(w[3].sum()))),) + cand[-1][1:]
        cand.sort(key=lambda c: -c[0])
        for r, T, g, I, moore, K, C, vis in cand[:3]:
            r -= math.log(2 * len(cand)); f = (moore, 'fijo', C, 'recordada')   # ya no paga cada transicion: solo decir cual de las recordadas es
            h = dict(nota=r, T=T, g=g, I=I, grp=G['fijo'], ngrp='fijo', moore=moore, C=C, K=K, GM=(), bg=0., lib=(vis, math.log2(2 * len(cand)))); pool[f + (round(r, 5),)] = h
            if f not in mej or r > mej[f]['nota']: mej[f] = h; rep[f] = 4
            T2 = np.empty_like(T); T2[:] = T[:, g]; K2 = K + 2; T3 = rng.integers(0, K, (K2, C)); T3[:K] = T2; h = corre(T3, ident, I, 'fijo', K2, C, moore, np.zeros((0, U), np.int64), paso // 2, .4, (moore, 'fijo', C))
        for T, g, moore, C in memoria.get('ultima', []):
            if len(g) == U and any(C == c[0] for c in Cs): c = [c for c in Cs if c[0] == C][0]; corre(T, g, np.zeros(1), 'fijo', len(T), C, moore, c[2], paso // 2, .6, (moore, 'fijo', C))
        ks = [3, 5, 8, 2, 12, 4, 6, 10]; pr = memoria.get('gusto', {}); conf = [(mo, gr, c) for gr in G for c in Cs for mo in (True, False)]; conf.sort(key=lambda c: -pr.get((c[0], c[1]), 0) + (3 if c[1] == 'libre' else 0)); i = 0
        while time.process_time() < fin:
            if i < len(conf): mo, gr, c = conf[i]; K = 6
            else:
                orden = sorted(mej, key=lambda k: -mej[k]['nota']); b = orden[0]
                if rep[b] >= 4 and i > len(conf) + 12: break
                k = orden[min(len(orden) - 1, int(rng.exponential(.8)))] if rng.random() < .8 else None
                if k is None: mo, gr, c = conf[int(rng.integers(len(conf)))]
                else: mo, gr = k[0], k[1]; c = [c for c in Cs if c[0] == k[2]][0]
                K = ks[int(rng.integers(len(ks)))]
            C, g, GM = c; g = ident if g is not None else GM[int(rng.integers(len(GM)))]; corre(rng.integers(0, K, (K, C)), g, rng.integers(0, K, G[gr].max() + 1), gr, K, C, mo, GM, paso * (1 if i < len(conf) else 2), 3., (mo, gr, C)); i += 1
        s.vueltas = i; H = sorted(mej.values(), key=lambda h: -h['nota'])
        for h in H[:4]:                       # simbolos nunca vistos: la clase del vecino mas cercano
            if len(h['GM']):
                v = np.unique(S); X = np.array(list(itertools.product(*[range(n) for n in cod.n]))); 
                for q in set(range(U)) - set(v.tolist()):
                    if h['bg'] > math.log2(len(h['GM'])) + 1e-9: h['g'][q] = h['g'][v[np.abs(X[v] - X[q]).sum(1).argmin()]]
        return H
    def recuerda(s, m, E, memoria):
        "guarda el cableado (sin nombres de salida) y que tipo de maquina gano"
        m = m.ms[0] if isinstance(m, Mezcla) else m
        if not isinstance(m, Maquina) or m.T is None: return
        p = memoria.setdefault('gusto', {}); k = (m.moore, 'fijo'); p[k] = p.get(k, 0) + 1
        if m.C != m.cod.U or m.K < 2: return
        T = np.where(m.T < 0, np.arange(m.K)[:, None], m.T).astype(np.int64); L = memoria.setdefault('maquinas', [])
        if not any(a[0].shape == T.shape and (a[0] == T).all() and a[2] == m.moore for a in L): L.append((T, int(m.pi.argmax()), m.moore, m.C, m.T >= 0)); del L[:-30]
    def repara(s, m, E, forma, segundos):
        "cambia una transicion o una salida (y luego otra) de la maquina vieja; cada cambio paga lo que cuesta decir cual"
        t0 = time.process_time(); E = [e for e in E if len(e) > 1]
        m = m.ms[0] if isinstance(m, Mezcla) else m
        if not isinstance(m, Maquina) or not E: return []
        nuevos = [sorted({o[j] for e in E for _, o in e} - set(m.cod.val[j])) for j in range(m.cod.J)]
        if any(nuevos): m = _amplia(m, nuevos)
        D = m.cod.datos(E); K, C, J = m.K, m.C, m.cod.J; X = m.g[D[0]]; opc = K * C * K + len(m.B) * int(m.cod.M.sum()); coste = math.log(opc); err = max(.01, float(np.median(1 - m.B[:, 0, :m.cod.M[0]].max(1)))) if m.cod.M[0] > 1 else .02; frente = [(m.loglik(D), m, 0)]; todo = []
        for prof in range(2):
            sig = []
            for l, b, _ in frente[:3]:
                cam = [('T', x, k, q) for x in np.unique(X) for k in range(K) for q in range(K) if b.A[x, k, q] < .5] + [('B', c, j, v) for c in range(len(b.B)) for j in range(J) for v in range(m.cod.M[j]) if b.B[c, j, v] < .5]
                for a, i, k, q in cam:
                    if time.process_time() - t0 > .4 * segundos: break
                    if a == 'T': A = b.A.copy(); A[i, k] = .02 / K; A[i, k, q] += .98; B = b.B; B0 = b.B0
                    else: A = b.A; B = b.B.copy(); n = m.cod.M[k]; B[i, k, :n] = err / max(1, n - 1); B[i, k, q] = 1 - err; B0 = B if m.moore else b.B0
                    v = np.zeros(1); r = _filtra(b.pi, A, B, B0, X, D[1], D[2], D[3], m.moore, False, A, B, B0, v) - coste; sig.append((r, A, B, B0, b))
            sig.sort(key=lambda h: -h[0]); nf = []
            for r, A, B, B0, b in sig[:4]: T = A.argmax(2).T.copy(); q = Maquina(m.cod, m.g, m.pi, A, B, B0, m.moore, b.bits + coste / math.log(2), T, f'reparada ({prof + 1})', m.vistas); nf.append((r, q, prof + 1))
            todo += nf; frente = nf
            if not nf: break
        todo.sort(key=lambda h: -h[0]); return [q for _, q, _ in todo[:5]]
def _amplia(m, nuevos):
    "anade a la maquina valores de salida que antes no existian"
    import copy
    c = copy.copy(m.cod); c.val = [list(v) + n for v, n in zip(c.val, nuevos)]; c.M = np.array([len(v) for v in c.val]); c.ix = [{v: i for i, v in enumerate(x)} for x in c.val]; c.hue = [set(range(int(min(v)), int(max(v)) + 1)) - set(v) if max(v) - min(v) < 2000 else set() for v in c.val]; mx = int(c.M.max())
    def f(B):
        R = np.zeros((B.shape[0], B.shape[1], mx)); R[:, :, :B.shape[2]] = B
        for j, n in enumerate(nuevos):
            if n: R[:, j, :c.M[j]] = R[:, j, :c.M[j]] * .98 + .02 / c.M[j]
        return R
    return Maquina(c, m.g, m.pi, m.A, f(m.B), f(m.B0), m.moore, m.bits, m.T, m.tipo, m.vistas)
LENGUAJES = [Automatas()]
def _calienta():
    "compila al cargar, para que no cuente en el primer universo"
    f = dict(entrada=[(0, 1, True)], salida=['entero']); E = [[(None, (0,)), ((1,), (1,)), ((0,), (0,)), ((1,), (1,))]] * 2; l = Automatas(); l.repara(l.ajusta(E, f, {}, .2)[0], E, f, .2)
_calienta()
