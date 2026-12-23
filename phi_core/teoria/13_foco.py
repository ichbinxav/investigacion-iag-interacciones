"""Foco de un lenguaje de excepciones: carga c(x)=P(x en E), M=max c, foco k=M/media de c.
Cota de cualquier estrategia: E[T] >= suma_t (1 - C_t)+ , C_t = suma de las t cargas mayores."""
import numpy as np, itertools as it
def cota(c):
    C = np.concatenate([[0.], np.cumsum(np.sort(c)[::-1])]); return float(np.maximum(0, 1 - C).sum())
def codicioso(H, w):
    "cada vez, el punto con mas masa viva. Devuelve el orden y la espera media exacta"
    v = w.astype(np.float64).copy(); o = []; t = 0.; HF = H.astype(np.float32)
    while v.sum() > 1e-9:
        t += v.sum(); x = int((v.astype(np.float32) @ HF).argmax()); o.append(x); v[H[:, x]] = 0
        if len(o) > H.shape[1]: break
    return o, t
def puntos(d, k): return np.array(list(it.product(range(k), repeat=d)))
def literales(P, k):
    "(texto, conjunto, bits). Las constantes 0 y ultima son mas baratas"
    d = P.shape[1]; L = []; co = lambda a: 1. if a in (0, k - 1) else 1 + np.log2(k)
    for i in range(d):
        for a in range(k): L.append((f'x{i}={a}', P[:, i] == a, 3 + co(a)))
        for a in range(1, k): L.append((f'x{i}<{a}', P[:, i] < a, 4 + co(a - 1))); L.append((f'x{i}>={a}', P[:, i] >= a, 4 + co(a)))
        for m in (2, 3):
            for r in range(m): L.append((f'x{i}%{m}={r}', P[:, i] % m == r, 5 + (0 if r == 0 else 2)))
    for i, j in it.combinations(range(d), 2):
        L.append((f'x{i}=x{j}', P[:, i] == P[:, j], 5.))
        for a in range(k): L.append((f'(x{i}+x{j})%{k}={a}', (P[:, i] + P[:, j]) % k == a, 6 + co(a)))
    return L
def junta(S, bajo=.01, alto=.1):
    "quita repetidos (suma sus pesos) y deja las densidades raras"
    D = {}
    for t, s, b in S:
        if bajo <= s.mean() <= alto:
            q = s.tobytes(); e = D.get(q)
            if e is None: D[q] = [t, s, 2. ** -b, b]
            else:
                e[2] += 2. ** -b
                if b < e[3]: e[0], e[3] = t, b
    T = [e[0] for e in D.values()]; H = np.array([e[1] for e in D.values()]); w = np.array([e[2] for e in D.values()]); return T, H, w / w.sum()
def cortas(d=4, k=6):
    P = puntos(d, k); L = literales(P, k); S = list(L) + [(a[0] + ' y ' + b[0], a[1] & b[1], a[2] + b[2]) for a, b in it.combinations(L, 2)]; return (P,) + junta(S)
def simetrico(d, k, r):
    P = puntos(d, k); S = [(str((I, A)), np.all(P[:, I] == np.array(A), 1), 1.) for I in it.combinations(range(d), r) for A in it.product(range(k), repeat=r)]; return (P,) + junta(S, 0, 1)
def ficha(n, H, w):
    c = w @ H; mu = H.mean(1); az = float((w / mu).sum()); lb = cota(c); o, g = codicioso(H, w)
    print(f'| {n} | {len(H)} | {w @ mu:.3f} | {c.max() / c.mean():.2f} | {az:.1f} | {lb:.1f} | {g:.1f} | {az / lb:.2f} | {az / g:.2f} |', flush=True)
if __name__ == '__main__':
    print('| lenguaje | excepciones | densidad media | foco | azar | cota de cualquiera | codicioso | techo de ganancia | ganancia lograda |\n|---|---|---|---|---|---|---|---|---|')
    for d, k, r in ((2, 10, 1), (4, 10, 1), (3, 5, 2), (4, 3, 2), (4, 6, 2), (6, 3, 2)): P, T, H, w = simetrico(d, k, r); ficha(f'x_I=a, d={d} k={k} r={r}', H, w)
    P, T, H, w = cortas(); ficha('leyes cortas, reparto plano', H, np.full(len(H), 1 / len(H))); ficha('leyes cortas, 2^-bits', H, w)
