"""44. Mirar o tocar. Comprobaciones exhaustivas y medidas.
uso: python 44_comprueba.py [latin|identidad|cota|juego|activo|pasivo]"""
import sys, itertools as it, math
from fractions import Fraction as Fr
import numpy as np

def tabla(m, k, f):  # f: tupla de m**k valores, orden lexicografico
    return np.array(f).reshape((m,) * k)

def es_latino(T):
    m, k = T.shape[0], T.ndim
    for i in range(k):
        S = np.sort(np.moveaxis(T, i, -1), axis=-1)
        if not (S == np.arange(m)).all(): return False
    return True

def ciego(T, orden):
    "ningun grupo de 'orden' entradas informa de la salida (entradas uniformes)"
    m, k = T.shape[0], T.ndim; Y = T.ravel(); P = np.bincount(Y, minlength=m) / Y.size
    X = np.array(list(it.product(range(m), repeat=k)))
    for S in it.combinations(range(k), orden):
        cod = sum(X[:, j] * m ** a for a, j in enumerate(S))
        for c in np.unique(cod):
            q = np.bincount(Y[cod == c], minlength=m) / (cod == c).sum()
            if np.abs(q - P).max() > 1e-12: return False
    return True

def latin():
    for m, k in [(2, 2), (2, 3), (2, 4), (3, 2)]:
        n = mal = nl = nc = 0
        for f in it.product(range(m), repeat=m ** k):
            T = tabla(m, k, f); rango = len(set(f)) == m
            a = ciego(T, k - 1) and rango; b = es_latino(T)
            n += 1; nl += b; nc += a; mal += a != b
        print(f"m={m} k={k}: {n} funciones, ciegas de orden k-1 con rango m: {nc}, latinas: {nl}, discrepancias: {mal}")

def actividad(T, B, p):
    "probabilidad exacta de que cambie la salida al resortear las entradas del bloque B; p[i] = ley de la entrada i"
    m, k = T.shape[0], T.ndim; tot = 0.
    for x in it.product(range(m), repeat=k):
        px = np.prod([p[i][x[i]] for i in range(k)])
        for y in it.product(*[range(m) if i in B else [x[i]] for i in range(k)]):
            py = np.prod([p[i][y[i]] for i in B]); tot += px * py * (T[x] != T[y])
    return tot

def gini_cond(T, B, p):
    "E sobre x fuera de B de la impureza de Gini de Y dada esa parte = G(Y) - E||q - P||^2"
    m, k = T.shape[0], T.ndim; fuera = [i for i in range(k) if i not in B]; g = 0.; G = 0.; P = np.zeros(m)
    for x in it.product(range(m), repeat=k):
        P[T[x]] += np.prod([p[i][x[i]] for i in range(k)])
    var = 0.
    for xf in it.product(range(m), repeat=len(fuera)):
        pf = np.prod([p[i][v] for i, v in zip(fuera, xf)]) if fuera else 1.; q = np.zeros(m)
        for xb in it.product(range(m), repeat=len(B)):
            x = [0] * k
            for i, v in zip(fuera, xf): x[i] = v
            for i, v in zip(B, xb): x[i] = v
            q[T[tuple(x)]] += np.prod([p[i][v] for i, v in zip(B, xb)]) if B else 1.
        g += pf * (1 - (q ** 2).sum()); var += pf * ((q - P) ** 2).sum()
    return g, 1 - (P ** 2).sum() - var

def identidad():
    r = np.random.default_rng(1); peor = 0.; cuenta = 0
    for m, k in [(2, 3), (3, 2)]:
        for f in it.product(range(m), repeat=m ** k):
            T = tabla(m, k, f)
            for uni in (True, False):
                if m == 3 and (uni or r.random() > .03): continue  # 3x3: muestra al azar con leyes no uniformes
                p = [np.ones(m) / m if uni else r.dirichlet(np.ones(m)) for _ in range(k)]
                for s in range(0, k + 1):
                    for B in it.combinations(range(k), s):
                        a = actividad(T, list(B), p); g1, g2 = gini_cond(T, list(B), p)
                        peor = max(peor, abs(a - g1), abs(a - g2)); cuenta += 1
    print(f"identidad A_B = E G(Y|X fuera de B) = G(Y) - E||q-P||^2: {cuenta} casos, peor diferencia {peor:.2e}")

def cota():
    "A_i >= G(Y) - I(X_-i;Y) en nats, todas las funciones pequenas, entradas uniformes"
    peor = 1e9; ajuste = 0.; n = 0
    for m, k in [(2, 3), (3, 2), (2, 4)]:
        X = np.array(list(it.product(range(m), repeat=k)))
        for f in it.product(range(m), repeat=m ** k):
            Y = np.array(f); P = np.bincount(Y, minlength=m) / Y.size; G = 1 - (P ** 2).sum()
            for i in range(k):
                cod = sum(X[:, j] * m ** a for a, j in enumerate([j for j in range(k) if j != i]))
                Q = np.zeros((cod.max() + 1, m)); np.add.at(Q, (cod, Y), 1); Q /= m
                A = 1 - (Q ** 2).sum(1).mean()
                with np.errstate(divide='ignore', invalid='ignore'):
                    I = np.nansum(Q * np.log(np.where(Q > 0, Q / P, 1))) / Q.shape[0]
                h = A - (G - I); peor = min(peor, h); n += 1
                if I > 1e-12: ajuste = max(ajuste, (G - A) / I)
    print(f"A_i - (G - I_nats): minimo {peor:.3e} en {n} casos (>=0 confirma); mayor (G-A)/I = {ajuste:.4f} (<=1)")

def juego():
    "minimax exacto: encontrar R (|R|=k) entre n preguntando 'R dentro de S?' con |S|<=s"
    for n, k, s in [(5, 2, 2), (5, 2, 3), (6, 2, 2), (6, 2, 3), (6, 2, 4), (6, 3, 3)]:
        C = list(it.combinations(range(n), k)); idx = {c: i for i, c in enumerate(C)}
        Q = [sum(1 << idx[c] for c in it.combinations(S, k)) for t in range(k, s + 1) for S in it.combinations(range(n), t)]
        memo = {}
        def v(st):
            if st & (st - 1) == 0: return 0
            if st in memo: return memo[st]
            b = 99
            for q in Q:
                a, c = st & q, st & ~q
                if a and c: b = min(b, 1 + max(v(a), v(c)))
                if b <= max(1, math.ceil(math.log2(bin(st).count('1')))): break
            memo[st] = b; return b
        tot = len(C); low = math.ceil((tot - 1) / math.comb(s, k))
        print(f"n={n} k={k} s={s}: minimo peor caso {v((1 << tot) - 1)}, cota (C(n,k)-1)/C(s,k) = {low}, log2 C(n,k) = {math.log2(tot):.2f}", flush=True)

# ------------------------------------------------ medidas
def mundo_latino(n, k, m, r):
    R = sorted(r.choice(n, k, replace=False)); P = [r.permutation(m) for _ in range(k + 1)]
    f = lambda x: int(P[k][sum(P[j][x[R[j]]] for j in range(k)) % m]); return R, f

def mundo_y(n, k, m, r):  # "y" de k umbrales: lo contrario de ciego
    R = sorted(r.choice(n, k, replace=False)); return R, lambda x: int(all(x[i] == m - 1 for i in R))

def lupa(f, n, m, r, t=12):
    "busca las entradas que importan tocando: pares gemelos + busqueda binaria en la cadena entre ellos"
    F = []; q = 0; fallos = 0
    while fallos < t:
        x = r.integers(0, m, n); y = r.integers(0, m, n); y[F] = x[F]; q += 2
        a, b = f(x), f(y)
        if a == b: fallos += 1; continue
        fallos = 0; D = [i for i in range(n) if x[i] != y[i]]; lo, hi = 0, len(D)  # z_j: x con D[:j] de y
        def z(j): w = x.copy(); w[D[:j]] = y[D[:j]]; return w
        while hi - lo > 1:
            mid = (lo + hi) // 2; c = f(z(mid)); q += 1
            if c != a: hi, b = mid, c
            else: lo, a = mid, c
        F.append(D[lo])
    return sorted(F), q

def activo():
    r = np.random.default_rng(5)
    for nombre, gen, m in [('latino', mundo_latino, 3), ('paridad', mundo_latino, 2), ('y de umbrales', mundo_y, 3)]:
        for n, k in [(64, 3), (1000, 3), (1000, 5)]:
            if nombre == 'y de umbrales' and k == 5: continue
            Q = []; ok = 0
            for _ in range(40):
                R, f = gen(n, k, m, r); F, q = lupa(f, n, m, r, t=12 if nombre != 'y de umbrales' else 200); Q.append(q); ok += F == list(R)
            if nombre == 'y de umbrales':
                G = [(1 / m) ** j * 2 * p * (1 - p) for j, p in [(j, (1 / m) ** (k - j)) for j in range(k)]]  # Gini residual medio
            else: G = [1 - 1 / m] * k
            T = 12 if nombre != 'y de umbrales' else 200; pred = sum(2 / g for g in G) + k * math.log2(n) + 2 * T
            print(f"{nombre:14s} m={m} n={n:4d} k={k}: aciertos {ok}/40, preguntas media {np.mean(Q):7.1f} (formula con parada ~{pred:6.1f}), log_m C(n,k) = {math.log(math.comb(n, k), m):.1f}")

def pasivo():
    "solo mirar: datos al azar; busca el trio que hace a Y funcion de el (choques)"
    r = np.random.default_rng(6); m, k = 3, 3
    for n in (24, 48):
        R, f = mundo_latino(n, k, m, r); C = list(it.combinations(range(n), k))
        for N in (30, 60, 120, 240):
            X = r.integers(0, m, (N, n)); Y = np.array([f(x) for x in X])
            # orden 1 y 2: informacion mutua estimada de cada entrada y pareja (deberia ser ruido)
            vivos = 0
            for S in C:
                cod = X[:, S[0]] * 9 + X[:, S[1]] * 3 + X[:, S[2]]; T = np.full(27, -1); bien = True
                for c, y in zip(cod, Y):
                    if T[c] == -1: T[c] = y
                    elif T[c] != y: bien = False; break
                vivos += bien
            print(f"pasivo n={n} N={N}: trios examinados {len(C)}, trios compatibles {vivos} (el verdadero siempre lo es)")
    X = r.integers(0, m, (3000, 24)); R, f = mundo_latino(24, 3, 3, r); Y = np.array([f(x) for x in X])
    def mi(cod):
        Q = np.zeros((cod.max() + 1, m)); np.add.at(Q, (cod, Y), 1); Q /= Q.sum(); P = Q.sum(0); A = Q.sum(1)
        with np.errstate(divide='ignore', invalid='ignore'): return np.nansum(Q * np.log(Q / np.outer(A, P)))
    s1 = max(mi(X[:, i]) for i in range(24)); s2 = max(mi(X[:, i] * 3 + X[:, j]) for i, j in it.combinations(range(24), 2))
    s2r = max(mi(X[:, i] * 3 + X[:, j]) for i, j in it.combinations(R, 2)); s3 = mi(X[:, R[0]] * 9 + X[:, R[1]] * 3 + X[:, R[2]])
    print(f"3000 datos: max info de 1 entrada {s1:.4f}, de 2 entradas {s2:.4f} (parejas buenas {s2r:.4f}), del trio bueno {s3:.4f}; techo log3 = {math.log(3):.4f}")

if __name__ == '__main__': globals()[sys.argv[1]]()
