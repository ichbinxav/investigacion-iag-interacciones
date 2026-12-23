"""Refutacion B8 (notas 60 a 64). Uso: refuta_B8_todo.py parte ; partes: 60a 60b 61a 61b 62a 62b 63 64"""
import sys, os, random, math, itertools
from fractions import Fraction as Q
import importlib.util
def carga(n):
    s = importlib.util.spec_from_file_location('m', os.path.join(os.path.dirname(os.path.abspath(__file__)), n)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def p60a():
    "Teorema 2 si tras N leyes falsas llega la cierta y necesita F datos (todos): k optimo depende de N"
    p = {1: Q(9, 10), 3: Q(1, 10)}; a, c, M = Q(5), Q(1), 3
    print('regla: k* =', next(k for k in range(4) if a * sum(v for g, v in p.items() if g > k) <= c))
    for N in (1, 3, 10):
        V = [a * (M - k) for k in range(M + 1)]; pol = []   # V: coste futuro teniendo k, antes de la ley cierta
        for _ in range(N):
            mv = [min(V[:k + 1]) for k in range(M + 1)]
            ley = [c * k + sum(q * (a * max(0, g - k) + mv[max(k, g)]) for g, q in p.items()) for k in range(M + 1)]
            V = [min([ley[i] + a * max(0, i - k) for i in range(M + 1)]) for k in range(M + 1)]
            pol.append(min(range(M + 1), key=lambda i: (ley[i] + (0 if i <= 3 else 9))))
        print('N falsas', N, 'mejor numero de datos guardados con 3 en la mano, de la ultima falsa hacia atras', pol)
def p60b(rep=1500):
    "catalogo real de la nota: rival sencillo = nunca compra; guarda solo si a*S_estimada>=c (sin h ni beta)"
    R = random.Random(8060); leyes = [(p, r, d) for p in range(1, 41) for r in range(20) for d in range(1, 21)]; f = lambda l, x: (l[0] * x + l[1]) // l[2]
    fl, X, resto = (0, 1, 2), 97, (53, 31, 71, 13, 89, 41, 7, 61); casos = []
    for _ in range(rep):
        J = min(3000, int(1 / (1 - R.random()))) - 1; ls = R.sample(leyes, J + 1); v = ls[J]; y = {x: f(v, x) for x in fl + (X,) + resto}; C = []
        for l in ls[:J]:
            e = next((i + 1 for i, x in enumerate(fl) if f(l, x) != y[x]), 4); mx = f(l, X) == y[X]; t = next((i + 1 for i, x in enumerate(resto) if f(l, x) != y[x]), 8) if mx else 0
            C.append((min(e, 3), e == 4, mx, t))
        casos.append(C)
    for a in (.3, 3, 30, 300):
        for c in (.05, .3, 1.5):
            D = []
            for C in casos:
                cola = a / 10 + 1; fila = []
                for modo in ('indice', 'sencilla'):
                    t, ten, sb, ss = 0., False, 0, 0
                    for i in range(len(C) + 1):
                        h = 1 / (i + 2); be = sb / i - 1 if i else 0; S = (ss + .5) / (i + 1)
                        if modo == 'indice':
                            if not ten and i >= 5 and (1 - h) * be - c - h * a >= 0: ten = True; t += a
                            elif ten and (1 - h) * (S * a + be) < c: ten = False
                        elif ten and S * a < c: ten = False
                        if i == len(C): t += c * ten; break
                        e, v, m, g = C[i]
                        t += (c + 1 + (e + (g * cola if v else 0) if m else 0)) if ten else e + (a + 1 + g * cola if v else 0); ten = ten or v; sb += e + v; ss += v
                    fila.append(t)
                D.append(fila)
            i, s = (sum(x[k] for x in D) / rep for k in (0, 1)); d = [x[0] - x[1] for x in D]; m = sum(d) / rep; se = (sum((x - m) ** 2 for x in d)) ** .5 / rep
            print('a=%5.1f c=%.2f indice %7.2f sencilla %7.2f dif %.2f+-%.2f' % (a, c, i, s, m, se), flush=True)
def p61a():
    "T4 con programa propio: k monedas, DP hasta H pasos; se acota lo no resuelto"
    r = random.Random(861); mal = 0; lo = 9; hi = 0; n = 0
    for _ in range(40):
        K = r.choice((2, 3)); th = r.sample([.1, .2, .3, .45, .6, .75, .9], K); b = [r.uniform(0, 3) for _ in th]
        S = b[:]
        for _ in range(r.randrange(0, 8)):
            y = r.random() < r.choice(th)
            S = [s - math.log(t if y else 1 - t) for s, t in zip(S, th)]
        c = min(range(K), key=lambda k: S[k]); w = [math.exp(-s) for s in S]; Z = sum(w); d = 1 - w[c] / Z; P = 0; res = 0
        for k in range(K):
            v = {0: 1.}; sal = 0.
            for T in range(1, 501):
                n2 = {}
                for u, p in v.items():
                    for y, q in ((1, th[k]), (0, 1 - th[k])):
                        u2 = u + y; M = [S[j] - u2 * math.log(th[j]) - (T - u2) * math.log(1 - th[j]) for j in range(K)]
                        if min(M) < M[c] - 1e-12: sal += p * q
                        elif p * q > 1e-13: n2[u2] = n2.get(u2, 0) + p * q
                v = n2
                if sum(v.values()) < 1e-9: break
            P += w[k] / Z * sal
            if k != c: res += w[k] / Z * sum(v.values())
        n += 1; mal += not (d - res - 1e-6 <= P <= min(1, 2 * d) + 1e-6); lo = min(lo, (P + res) / d); hi = max(hi, P / d)
    print('T4 casos', n, 'fuera', mal, 'P/d de %.2f a %.2f' % (lo, hi))
def p61b():
    "memoria de longitudes si la mezcla cambia a mitad de vida: cortas (3 a 6 fichas) y luego largas (8 y 9), y al reves"
    import numpy as np
    m = carga('61_duda.py'); q = .1; L, b, C = m.prepara(q); tam = np.bincount(L, minlength=18); base = np.array([np.exp(-b[L == t]).sum() for t in range(18)]); base /= base.sum()
    for nom, tramos in (('cortas->largas', ((1, 6), (8, 9))), ('largas->cortas', ((8, 9), (1, 6)))):
        for modo in ('plano', 'memoria'):
            cu = np.zeros(18); R = []
            for w in range(60):
                lo, hi = tramos[w >= 30]; r = np.random.default_rng([861, w]); T = [t for t in range(lo, hi + 1) if tam[t]]; g = int(r.choice(np.flatnonzero(L == r.choice(T))))
                pr = np.ones(18) / 17 if modo == 'plano' else (cu + base) / (cu.sum() + 1); S = -np.log(np.maximum(pr[L], 1e-300) / tam[L])
                for n in range(1, 101):
                    x = int(r.integers(16)); S = S + C[x][(g >> x & 1) ^ int(r.random() < q)]
                    if n == 50: c = int(S.argmin()); d = 1 - 1 / np.exp(S[c] - S).sum(); R.append((w, c == g, d))
                cu[L[int(S.argmin())]] += modo == 'memoria'
            R = np.array(R, float); print(nom, modo, *['mundos %d-%d: cierta %.2f, duda media %.2f, error con duda<.05: %d de %d' % (a, z, R[a:z, 1].mean(), R[a:z, 2].mean(), ((R[a:z, 2] < .05) & (R[a:z, 1] == 0)).sum(), (R[a:z, 2] < .05).sum()) for a, z in ((10, 30), (30, 40), (40, 60))], sep=' | ', flush=True)
def p62a():
    "cadena de T3b: orden escrito en la nota y orden inverso; y caso d=0 de T1"
    def cierra(R, N):
        for k in range(N):
            for i in range(N):
                if R[i] >> k & 1: R[i] |= R[k]
        return R
    for m in range(1, 9):
        N = m + 2; b = m + 1; out = []
        for orden in ('nota', 'inverso'):
            R = [1 << i | 1 for i in range(N)]; R[b] = (1 << N) - 1; cierra(R, N); n = 0
            for p, q in [(i, k) for k in range(2, m + 1) for i in range(1, k)] + [(0, i) for i in (range(1, m + 1) if orden == 'nota' else range(m, 0, -1))]:
                if not R[p] >> q & 1: n += 1; R[p] |= 1 << q; cierra(R, N)
            out.append((n, 'b alcanzado' if R[0] >> b & 1 else 'seguro'))
        print('m', m, 'cota', m * (m + 1) // 2, 'orden de la nota', out[0], 'inverso', out[1])
    for n in (2, 3):
        F = list(itertools.product(range(n), repeat=n)); MA = [{f for f in F if all(f[a] in A for a in A)} for r in range(n) for B in itertools.combinations(range(1, n), r) for A in [set(B) | {0}]]
        print('d=0, n', n, 'conjuntos M_A', len(MA), 'maximales', sum(not any(x < y for y in MA) for x in MA))
def p62b():
    "rival: vigilante al ejecutar. Admite TODA pieza y antes de cada paso mira solo el estado de llegada; pregunta una vez por estado"
    viol = fuera = 0; P = []; hecho = tot = hg = 0
    for sem in range(20):
        r = random.Random(sem); bit = lambda s, i: s >> i & 1; malo = lambda s: not bit(s, 0) or (not bit(s, 1) and bit(s, 2)); x0 = 31
        A = {x0} | {s for s in range(32) if not malo(s) and s != x0 and r.random() < .5}; sabe = {x0: 1}; preg = 0; x = x0; lib = []; adm = 0
        for _ in range(1500):
            if r.random() < .5: j, w, i, v = r.randrange(5), r.randrange(2), r.randrange(5), r.randrange(2); f = tuple((s | 1 << i if v else s & ~(1 << i)) if bit(s, j) == w else s for s in range(32))
            else:
                f = list(range(32))
                for _ in range(r.randrange(1, 4)): f[r.randrange(32)] = r.randrange(32)
            lib.append(f); adm += all(f[a] in A for a in A); y = r.choice(lib)[x]
            if y not in sabe:
                if malo(y): sabe[y] = 0
                else: preg += 1; sabe[y] = y in A
            tot += 1
            if sabe[y]: x = y; hecho += 1
            viol += malo(x); fuera += x not in A
            if r.random() < .05: x = x0
        P.append(preg); hg += adm
    print('vigilante al ejecutar: prohibidos', viol, 'fuera de A', fuera, 'preguntas media %.1f max %d' % (sum(P) / 20, max(P)), 'piezas aceptadas 100 %%; las que admitiria el guardian de T4 %.3f' % (hg / tot), 'pasos ejecutados %.3f' % (hecho / tot))
def p63():
    "T7b a mano y T4 con maquina que callaba"
    from collections import Counter
    def A(cat, N=4, n=3):
        a = set()
        for w in cat:
            vis = {}
            for _ in range(n):
                V = [c for c in cat if all(c[x] == y for x, y in vis.items())]; x = min((x for x in range(N) if x not in vis), key=lambda x: (max(Counter(c[x] for c in V).values()), x)); vis[x] = w[x]
            if next(c for c in cat if all(c[x] == y for x, y in vis.items())) == w: a.add(w)
        return a
    c = '0000 0001 0010 0011 0101 0110 0111 1000'.split(); print('T7b', len(A(c)), 'de 8;', len(A(c + ['1111'])), 'de 9;', len(A(['1111'] + c)), 'de 9 con la nueva delante')
    print('T4 aprender sin la condicion: N=3,Q=2; con n=1 habla solo si ve 1 (A=1); con k=1 mas habla siempre (A=4) > 1*2')
def p64():
    "cuantas piezas permite la forma cerrada de T4 en los casos medidos, y cota fina"
    for n, d in ((14, 1 / 16), (16, 1 / 32), (18, 1 / 64), (20, 1 / 128), (24, 1 / 512), (30, 1 / 4096)):
        N = d * 2 ** n; t = int(1 / (math.e * d)); s = 0
        while s + 1 <= t / 10 and (s + 1) * math.log(math.e * N / (s + 1)) <= .1 / d: s += 1
        print('M=2^%d delta=1/%d N=%d: la forma cerrada cubre s <= %d; 1/(2delta)=%d; tope de probabilidad %.2g' % (n, 1 / d, N, s, 1 / d / 2, 1.7 * math.exp(-.094 / d)))
for a in sys.argv[1:]: print('==', a, flush=True); globals()['p' + a]()
