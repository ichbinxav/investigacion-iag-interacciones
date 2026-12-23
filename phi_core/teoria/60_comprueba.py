"""Comprueba 60.md. Fracciones exactas en 1 y 2. Uso: python 60_comprueba.py [1|2|3|4]"""
import sys, random, itertools
from fractions import Fraction as Q
R = random.Random(60)
def q(a, b, d=12): return Q(R.randint(a * d, b * d), d)

def criba(K):
    "coste de evaluar datos (sigma, b) en su mejor orden; y supervivencia"
    v, p = Q(0), Q(1)
    for s, b in sorted(K, key=lambda t: t[1] / (1 - t[0])): v += p * b; p *= s
    return v, p

def uno(n=4000):
    "teorema 1: programa dinamico sin restricciones frente a las reglas"
    vis = dict(identidad=0, umbral=0, nunca_guardar=0, tres=0); mal = 0; tarde = 0
    for _ in range(n):
        N = R.randint(2, 9); K = [(q(0, 1) * Q(11, 12), q(1, 3)) for _ in range(R.randint(0, 3))]; x = (q(0, 1) * Q(11, 12), q(1, 3))
        a, c, w, F = q(0, 12), q(0, 2) * R.choice([Q(1, 10), 1]), R.choice([Q(0), Q(1), q(0, 1)]), q(1, 9)
        E, S = criba(K); E1, _ = criba(K + [x]); beta = E + S * x[1] - E1; assert beta >= 0
        h = [q(0, 1) for _ in range(N)]
        if R.random() < .6: h.sort(reverse=True)
        # final: o la ultima ley es la cierta, o tras la N sigue una cola en la que ya se compra (a, 0)
        fin = R.random() < .5
        if fin: h[-1] = Q(1)
        Z = q(0, 5); Gw = E + S * (a + x[1] + x[0] * F); Gn = c + E1 + S * x[0] * F
        V0 = Q(0) if fin else a; V1 = Q(0); D = [None] * N; H = [None] * N; compra = [None] * N; guarda = [None] * N
        L1 = Q(0); mejor = V0  # comprar en el mejor momento y guardar siempre
        for j in range(N - 1, -1, -1):
            g = 1 - h[j]
            ley1 = g * (Gn + V1) + h[j] * (Z + c)
            ley0 = g * (Gw + S * V1 + (1 - S) * V0) + h[j] * (Z + w * a)
            v0 = min(ley0, a + ley1); compra[j] = (a + ley1) - ley0
            v1 = min(ley1, ley0); guarda[j] = ley1 - ley0
            l1 = g * (Gn + L1) + h[j] * (Z + c)
            espera = g * (Gw + S * L1 + (1 - S) * mejor) + h[j] * (Z + w * a)
            compra_luego = g * (Gw + S * L1 + (1 - S) * (a + L1)) + h[j] * (Z + w * a)
            D[j] = g * beta - c - h[j] * (1 - w) * a; H[j] = D[j] + a * (1 - (1 - S) * g)
            mal += compra_luego - (a + l1) != D[j]
            vis['identidad'] += 1
            L1, mejor = l1, min(a + l1, espera); V0, V1 = v0, v1
        if all(y >= 0 for y in H):
            vis['tres'] += 1; mal += (V0 != mejor)
            # regla: primera ley con D>=0, si desde ahi D no vuelve a ser negativa y antes lo era
            k = next((i for i in range(N) if D[i] >= 0), N)
            if all(y >= 0 for y in D[k:]):
                v, L = Q(0) if fin else a, Q(0); vis['umbral'] += 1; tarde += (0 < k < N)
                for j in range(N - 1, -1, -1):
                    g = 1 - h[j]; l1 = g * (Gn + L) + h[j] * (Z + c)
                    v = a + l1 if j >= k else g * (Gw + S * L + (1 - S) * v) + h[j] * (Z + w * a); L = l1
                mal += (v != V0)
        if fin and all(y < 0 for y in H):
            vis['nunca_guardar'] += 1; v = Q(0)
            for j in range(N - 1, -1, -1): v = (1 - h[j]) * (Gw + v) + h[j] * (Z + w * a)
            mal += (v != V0)
    print('TEOREMA 1', vis, 'compra a mitad:', tarde, 'FALLOS', mal)

def dos(n=300):
    "teorema 2: datos iguales, profundidad de muerte con ley cualquiera; DP con compras y borrados libres"
    mal = 0; tot = 0
    for _ in range(n):
        M = R.randint(2, 5); N = R.randint(1, 6); p = [R.randint(0, 6) for _ in range(M + 1)]; p[1] += 1; p[0] = 0; s = sum(p); p = [Q(x, s) for x in p]
        a, c = q(1, 9), q(0, 3); cola = [sum(p[i + 1:]) for i in range(M + 1)]
        ks = next(k for k in range(M + 1) if a * cola[k] <= c)
        V = [Q(0)] * (M + 1); W = V[:]
        for _ in range(N):
            f = [c * k + a * sum(p[g] * max(0, g - k) for g in range(M + 1)) for k in range(M + 1)]
            mv = [min(V[:k + 1]) for k in range(M + 1)]
            ley = [f[k] + sum(p[g] * mv[max(k, g)] for g in range(M + 1)) for k in range(M + 1)]
            V = [min(ley[i] + a * max(0, i - k) for i in range(M + 1)) for k in range(M + 1)]
            W = [f[min(k, ks)] + sum(p[g] * W[max(min(k, ks), g)] for g in range(M + 1)) for k in range(M + 1)]
        tot += 1; mal += V[0] != W[0]
    print('TEOREMA 2', tot, 'FALLOS', mal)

def tres(n=250, m=3, N=60):
    "varios datos a la vez: indice voraz frente al optimo (coma flotante)"
    r = []; subs = [frozenset(i for i in range(m) if t >> i & 1) for t in range(2 ** m)]
    for _ in range(n):
        s = [R.uniform(.02, .95) for _ in range(m)]; b = [R.uniform(.3, 3) for _ in range(m)]; a = [10 ** R.uniform(0, 2) for _ in range(m)]
        c = 10 ** R.uniform(-2, 0); F = 30; w = R.choice([0, 1]); K0 = [(R.uniform(.1, .7), 1.)] * R.randint(0, 3)
        orden = sorted(range(m), key=lambda i: (a[i] + b[i]) / (1 - s[i])); G = {}; P = {}
        for H in subs:
            e, p = 0., 1.
            for si, bi in sorted(K0 + [(s[i], b[i]) for i in H], key=lambda t: t[1] / (1 - t[0])): e += p * bi; p *= si
            v = c * len(H) + e; tr = {}; T = H; pide = {}
            for i in orden:
                if i in H: continue
                pide[i] = p; tr[T] = tr.get(T, 0) + p * (0 if T != H else 0); v += p * (a[i] + b[i]); q0 = p; p *= s[i]; T = T | {i}; tr[T] = tr.get(T, 0) + (q0)
            G[H] = v + p * F; P[H] = pide
            # prob de acabar exactamente en cada prefijo
            L = [H]; pr = [1.]
            for i in orden:
                if i not in H: L.append(L[-1] | {i}); pr.append(pide[i])
            G[H, 't'] = [(L[k], pr[k] - (pr[k + 1] if k + 1 < len(pr) else 0)) for k in range(len(L))]
        def ley(H, h, V): return (1 - h) * (G[H] + sum(p * V[T] for T, p in G[H, 't'])) + h * (c * len(H) + w * sum(a[i] for i in range(m) if i not in H))
        def I(i, K, h):
            S = P[K][i]; be = G[K] - G[K | {i}] - S * a[i] + c; d = (1 - h) * be - c - h * (1 - w) * a[i]
            return d, d + a[i] * (1 - (1 - S) * (1 - h))
        VO = {H: 0. for H in subs}; VI = dict(VO); VL = dict(VO); VA = dict(VO); VG = dict(VO)
        for j in range(N, 0, -1):
            h = 1 / (j + 1) if j < N else 1.; hh = 1 / (j + 1)
            mo = {H: min(VO[T] for T in subs if T <= H) for H in subs}
            lo = {H: ley(H, h, mo) for H in subs}; VO = {H: min(lo[B] + sum(a[i] for i in B - H) for B in subs if H <= B) for H in subs}
            pol = {}
            for modo, V in (('I', VI), ('L', VL), ('A', VA), ('G', VG)):
                l = {H: ley(H, h, V) for H in subs}; n2 = {}
                for H in subs:
                    K, g = H, 0.
                    if modo in 'IL':  # suelta lo que no paga su sitio, solo si ya lo tenia
                        while K:
                            x, i = min((I(i, K - {i}, hh)[1], i) for i in K)
                            if x >= 0: break
                            K = K - {i}
                    if modo == 'I':
                        while len(K) < m:
                            x, i = max((I(i, K, hh)[0], i) for i in range(m) if i not in K)
                            if x < 0: break
                            K = K | {i}; g += 0 if i in H else a[i]
                    if modo == 'A': g = sum(a[i] for i in range(m) if i not in K); K = subs[-1]
                    n2[H] = l[K] + g
                V.clear(); V.update(n2)
        z = subs[0]; o = VO[z]; r.append((VI[z] / o, VL[z] / o, VA[z] / o, VG[z] / o))
    for k, t in enumerate(('indice', 'perezosa (guarda segun indice, nunca compra)', 'todo al principio', 'perezosa y guarda todo')):
        v = sorted(x[k] for x in r); print('  %-46s media %.3f  mediana %.3f  p95 %.3f  peor %.3f  exacta en %d/%d' % (t, sum(v) / n, v[n // 2], v[int(.95 * n)], v[-1], sum(x < 1 + 1e-9 for x in v), n))

def cuatro(rep=3000):
    "leyes de verdad: y=(p*x+r)//d. Tres datos flojos gratis; el experimento x=97 es letal y cuesta a. Las leyes NO son independientes"
    leyes = [(p, r, d) for p in range(1, 41) for r in range(20) for d in range(1, 21)]; f = lambda l, x: (l[0] * x + l[1]) // l[2]
    flojos, X, resto = (0, 1, 2), 97, (53, 31, 71, 13, 89, 41, 7, 61); casos = []
    for _ in range(rep):
        J = min(3000, int(1 / (1 - R.random()))) - 1; ls = R.sample(leyes, J + 1); v = ls[J]; y = {x: f(v, x) for x in flojos + (X,) + resto}; C = []
        for l in ls[:J]:
            e = next((i + 1 for i, x in enumerate(flojos) if f(l, x) != y[x]), 4); mx = f(l, X) == y[X]; t = next((i + 1 for i, x in enumerate(resto) if f(l, x) != y[x]), len(resto)) if mx else 0
            C.append((min(e, 3), e == 4, mx, t))
        casos.append(C)
    T = [x for C in casos for x in C]; print('leyes', len(leyes), 'miradas', len(T), 'S medida %.3f' % (sum(x[1] for x in T) / len(T)), 'sigma del experimento %.3f' % (sum(x[2] for x in T) / len(T)), 'beta %.3f' % (sum(x[0] + x[1] - 1 - (x[0] if x[2] else 0) for x in T) / len(T)))
    for a in (.3, 3, 30, 300):
        for c in (.05, .3, 1.5):
            su = [[] for _ in range(4)]
            for C in casos:
                J = len(C); cola = a / 10 + 1
                cw = [e + (a + 1 + t * cola if v else 0) for e, v, m, t in C]; cn = [c + 1 + (e + (t * cola if v else 0) if m else 0) for e, v, m, t in C]
                def corre(tau, guarda=True):
                    t, ten = 0., False
                    for i in range(J + 1):
                        if not ten and i >= tau: ten = True; t += a
                        if i == J: return t + c * ten
                        t += cn[i] if ten else cw[i]; ten = ten or (C[i][1] and guarda)
                def indice():
                    "h=1/(j+1) por el orden del catalogo; beta y S estimadas con las leyes ya miradas; w=0"
                    t, ten, sb, ss = 0., False, 0, 0
                    for i in range(J + 1):
                        h = 1 / (i + 2); be = sb / i - 1 if i else 0; S = (ss + .5) / (i + 1)
                        if not ten and i >= 5 and (1 - h) * be - c - h * a >= 0: ten = True; t += a
                        elif ten and (1 - h) * (S * a + be) < c: ten = False
                        if i == J: return t + c * ten
                        t += cn[i] if ten else cw[i]; ten = ten or C[i][1]; sb += C[i][0] + C[i][1]; ss += C[i][1]
                k = [corre(10 ** 9), corre(0), indice(), corre(10 ** 9, False)]
                for i, z in enumerate(k): su[i].append(z)
            m = [sum(z) / rep for z in su]
            def dif(i):
                d = [x - y for x, y in zip(su[2], su[i])]; z = sum(d) / rep; return '%.1f+-%.1f' % (z, (sum((x - z) ** 2 for x in d) / rep / rep) ** .5)
            print('  a=%5.1f c=%.2f | nunca compra %7.1f | al principio %7.1f | indice %7.1f | ni compra ni guarda %8.1f | indice-nunca %s | indice-nada %s' % (a, c, *m, dif(0), dif(3)))
if __name__ == '__main__':
    k = sys.argv[1:] or '1234'
    for t in k: {'1': uno, '2': dos, '3': tres, '4': cuatro}[t]()
