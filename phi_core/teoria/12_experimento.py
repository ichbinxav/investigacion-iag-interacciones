"""Que preguntar cuando falta una pieza. Mundo: (h, x), h en 0..96 es lo que ya calculan las leyes de la lista, x son d bits que ninguna usa.
y = T[h][g(x_S)], con T tabla desconocida, S y g desconocidas; en una fraccion q de los h la pieza no se nota. Tarea: decir S exacto.
Todas las politicas deciden igual: el S mas pequeno que toca todas las diferencias culpables (con ruido, el de menor coste)."""
import sys, math, itertools, time
import numpy as np
H = 97
class Mundo:
    def __init__(s, r, d, k, tipo, q, eta):
        s.r, s.d, s.eta, s.n, s.tope = r, d, eta, 0, 10 ** 9; s.S = np.sort(r.choice(d, k, False)); s.act = r.random(H) < q; s.act[r.integers(H)] = True
        s.T = np.array([r.choice(1000, 2, False) for _ in range(H)]); s.T[~s.act, 1] = s.T[~s.act, 0]
        while True:
            s.g = np.array({'y': [i == 2 ** k - 1 for i in range(2 ** k)], 'xor': [bin(i).count('1') & 1 for i in range(2 ** k)]}.get(tipo, r.integers(0, 2, 2 ** k)), int); I = np.arange(2 ** k)
            if all((s.g != s.g[I ^ 1 << j]).any() for j in range(k)): break
        s.D = []
    def f(s, h, x):
        if s.n >= s.tope: raise StopIteration
        y = int(s.T[h, s.g[(x[s.S] << np.arange(len(s.S))).sum()]]); s.n += 1
        if s.eta and s.r.random() < s.eta: y = int(s.r.integers(1000))
        s.D.append((h, x.copy(), y)); return y
SUB = {}
def subs(d, k):
    if (d, k) not in SUB: SUB[d, k] = [(t, sum(1 << i for i in t)) for j in range(k + 1) for t in itertools.combinations(range(d), j)]
    return SUB[d, k]
def decide(m, k, r):
    h = np.array([a for a, _, _ in m.D]); X = np.array([x for _, x, _ in m.D]); y = np.array([c for _, _, c in m.D]); L = subs(m.d, k); M = np.array([b for _, b in L]); b = (X << np.arange(m.d)).sum(1)
    if not m.eta:
        i, j = np.nonzero(np.triu((h[:, None] == h) & (y[:, None] != y))); v = np.ones(len(M), bool)
        for D in set((b[i] ^ b[j]).tolist()): v &= (M & D) != 0
        a = np.nonzero(v)[0]
        if not len(a): return ()
        t = [L[i][0] for i in a]; t = [z for z in t if len(z) == len(t[0])]; return t[r.integers(len(t))]
    best = (1e18, ()); n = len(y)                                                # con ruido: los que no son la moda de su casilla pagan; cada casilla y cada variable tambien
    for t, mm in L:
        c = h * (1 << 24) + (b & mm); o = np.lexsort((y, c)); c, z = c[o], y[o]; p = np.r_[0, np.nonzero((np.diff(c) != 0) | (np.diff(z) != 0))[0] + 1, n]; l = np.diff(p); cc = c[p[:-1]]; q = np.r_[0, np.nonzero(np.diff(cc))[0] + 1]; mx = np.maximum.reduceat(l, q)
        e = (n - mx.sum()) * math.log(1000 / m.eta) + len(q) * math.log(1000) * .5 + len(t) * math.log(m.d)
        if e < best[0]: best = (e, t)
    return best[1]
def azar(m, n, k, r):
    while m.n < n: m.f(int(r.integers(H)), r.integers(0, 2, m.d))
    return decide(m, k, r)
def discrepa(m, n, k, r):
    "la del nucleo: 5 leyes que solo miran h; de 12 candidatas, la de mas desacuerdo; 1 de cada 4 al azar"
    P = r.integers(0, 6, (5, H)); q = [len(set(P[:, i])) for i in range(H)]
    while m.n < n: c = r.integers(0, H, 12); m.f(int(c[0] if r.random() < .25 else max(c, key=lambda i: q[i])), r.integers(0, 2, m.d))
    return decide(m, k, r)
def fibra(m, n, k, r, g=1):
    "rival fuerte: fijar h y gastar todo ahi al azar (g fibras), luego enumerar"
    C = r.choice(H, g, False)
    while m.n < n: m.f(int(C[m.n % g]), r.integers(0, 2, m.d))
    return decide(m, k, r)
def salta(m, n, k, r):
    "rival mas fuerte: una fibra al azar; si 8 respuestas seguidas son iguales se cambia de fibra; al ver una diferencia se queda. Luego enumerar"
    h, v, c = int(r.integers(H)), set(), 0
    while m.n < n:
        v.add(m.f(h, r.integers(0, 2, m.d))); c += 1
        if c == 8 and len(v) == 1: h, v, c = int(r.integers(H)), set(), 0
    return decide(m, k, r)
def uno(m, n, k, r):
    "rival clasico: cambiar un solo mando cada vez"
    S = set()
    while m.n < n:
        h, x = int(r.integers(H)), r.integers(0, 2, m.d); a = m.f(h, x)
        for i in r.permutation(m.d)[:4]:
            if m.n >= n: break
            z = x.copy(); z[i] ^= 1
            if m.f(h, z) != a: S.add(int(i))
    return tuple(sorted(S))
def gemelos(m, n, k, r, t=3, ancla=True):
    S = set(); m.tope = n
    try: _gemelos(m, n, r, t, ancla, S)
    except StopIteration: pass
    return tuple(sorted(S))
def _gemelos(m, n, r, t, ancla, S):
    "grupos de t con el mismo h; si difieren, bajar por mitades hasta un mando; luego seguir desde los dos extremos de esa arista"
    A = []
    def v(h, x):
        a = m.f(h, x)
        if not m.eta: return a
        while m.n < n:
            b = m.f(h, x)
            if a == b: return a
            a = b
        return a
    while m.n < n:
        if A and ancla and r.random() < .75: h, x, a = A[r.integers(len(A))]
        else: h, x = int(r.integers(H)), r.integers(0, 2, m.d); a = m.f(h, x)
        for _ in range(t - 1):
            if m.n >= n: break
            z = r.integers(0, 2, m.d)
            for i in S: z[i] = x[i]
            b = m.f(h, z)
            if b == a: continue
            if m.eta:
                a = v(h, x); b = v(h, z)
                if a == b: continue
            D = np.nonzero(x != z)[0]; x0, a0 = x.copy(), a; ok = True
            while len(D) > 1:
                if m.n >= n: ok = False; break
                w = x0.copy(); M = D[:len(D) // 2]; w[M] = z[M]; c = v(h, w)
                if c != a0: z, b, D = w, c, M
                else: x0 = w; D = D[len(D) // 2:]
            if ok and len(D): S.add(int(D[0])); A += [(h, x0, a0), (h, z, b)]; A = A[-4:]
            break
POL = dict(azar=azar, discrepa=discrepa, uno=uno, fibra1=fibra, salta=salta, fibra8=lambda *a: fibra(*a, g=8), gem2=lambda *a: gemelos(*a, t=2), gem3=gemelos, gem6=lambda *a: gemelos(*a, t=6), gem3sin=lambda *a: gemelos(*a, ancla=False))
if __name__ == '__main__':
    d, k, q, eta, R = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]); B = [int(x) for x in sys.argv[6].split(',')]; P = sys.argv[7].split(',') if len(sys.argv) > 7 else list(POL)
    for tipo in (sys.argv[8].split(',') if len(sys.argv) > 8 else ('y', 'xor', 'tabla')):
        for p in P:
            o = []; t = time.process_time()
            for n in B:
                ok = 0
                for s in range(R): r = np.random.default_rng([12, s, d, k]); m = Mundo(r, d, k, tipo, q, eta); ok += tuple(int(i) for i in POL[p](m, n, k, r)) == tuple(int(i) for i in m.S); assert m.n <= n
                o.append(round(100 * ok / R))
            print(f'd={d} k={k} q={q} ruido={eta} {tipo:6s}{p:9s}', *[f'{x:4d}' for x in o], f'  {1000 * (time.process_time() - t) / R / len(B):.1f} ms', flush=True)
