"""Comprobaciones exhaustivas de los teoremas de 08.md (casos pequenos)."""
import itertools as it, math, heapq, numpy as np
from math import comb

def trocea(L, q, B, entrada=None):
    "olvido por bits EN LINEA: las piezas llegan de una en una y solo se puede recortar. Devuelve bits guardados"
    b = [0] * len(L); h = []; tot = 0
    for i in (entrada or range(len(L))):
        b[i] = L[i]; tot += L[i]
        if L[i]: heapq.heappush(h, (q[i], i))          # valor del ultimo bit de una pieza entera: q*2^0
        while tot > B:
            v, j = heapq.heappop(h); b[j] -= 1; tot -= 1
            if b[j]: heapq.heappush(h, (2 * v, j))
    return b
coste = lambda L, q, b: sum(w * 2 ** (l - x) for l, w, x in zip(L, q, b))

def teorema1():
    "minimo numero de estados de memoria M para que toda biblioteca de n piezas de N quede dentro de una lista de a candidatos (exacto)"
    from scipy.optimize import milp, LinearConstraint, Bounds
    print('T1  N n a | M minimo exacto | cota (N)_n/(a)_n | a >= N*M^(-1/n) ?'); mal = 0; c = 0
    for N in range(3, 8):
        for n in range(1, 4):
            for a in range(n, N):
                S = list(it.combinations(range(N), n)); A = list(it.combinations(range(N), a))
                X = np.array([[set(s) <= set(t) for t in A] for s in S], float)
                r = milp(np.ones(len(A)), constraints=LinearConstraint(X, 1, np.inf), integrality=np.ones(len(A)), bounds=Bounds(0, 1), options=dict(time_limit=5))
                if r.status != 0: print('   sin cerrar', N, n, a); continue
                M = round(r.fun); c += 1; ok = M >= comb(N, n) / comb(a, n) - 1e-9 and a >= N * M ** (-1 / n) - 1e-9; mal += not ok
                if N == 7: print('   ', N, n, a, '|', M, '| %.2f | %s' % (comb(N, n) / comb(a, n), ok))
    print('   casos', c, 'fallos', mal)

def teorema2(casos=4000):
    "en linea == mejor reparto posible (fuerza bruta), para todo orden de llegada probado y TODO momento"
    r = np.random.default_rng(0); mal = 0; m = 0
    for _ in range(casos):
        n = int(r.integers(1, 5)); L = [int(x) for x in r.integers(1, 6, n)]; q = [float(x) for x in r.choice([1, 2, 3, 5, 7, .5, .1, 20], n)]; B = int(r.integers(0, sum(L) + 1))
        for t in range(1, n + 1):
            b = trocea(L[:t], q[:t], B)
            opt = min(coste(L[:t], q[:t], x) for x in it.product(*[range(l + 1) for l in L[:t]]) if sum(x) <= B)
            m += 1; mal += abs(coste(L[:t], q[:t], b) - opt) > 1e-9 * opt or sum(b) > B
    print('T2  en linea contra optimo a posteriori: casos', m, 'fallos', mal)

def teorema3():
    "todas las memorias posibles: L bits por pieza, n piezas, M estados. Media de intentos >= 2^(L-B/n)/e"
    peor = 9
    for N, n, M in [(2, 2, 2), (2, 2, 3), (3, 2, 2), (2, 3, 2), (4, 1, 2), (4, 1, 3), (5, 1, 2), (3, 1, 2)]:
        X = list(it.product(range(N), repeat=n)); best = 1e9
        for f in it.product(range(M), repeat=len(X)):
            t = 0
            for m in range(M):
                Y = [x for x, g in zip(X, f) if g == m]
                for i in range(n):
                    c = sorted((sum(y[i] == v for y in Y) for v in range(N)), reverse=True); t += sum((k + 1) * z for k, z in enumerate(c))
            best = min(best, t / len(X) / n)
        cota = N * M ** (-1 / n) / math.e; peor = min(peor, best / cota); print('T3  N=%d n=%d M=%d optimo %.4f cota %.4f' % (N, n, M, best, cota))
    print('   optimo/cota minimo', round(peor, 3))

def precio(casos=2000):
    "ley del precio: coste con demanda creida p / coste optimo = media aritmetica / geometrica de q/p (reparto real, sin topes)"
    r = np.random.default_rng(1); e = 0
    for _ in range(casos):
        n = int(r.integers(2, 9)); q = np.exp(r.normal(size=n)); p = np.exp(r.normal(size=n)); g = lambda v: np.exp(np.log(v).mean())
        x = 1 / p * g(p); o = 1 / q * g(q); e = max(e, abs((q @ x) / (q @ o) - (q / p).mean() / g(q / p)))
    print('L4  error maximo de la ley del precio', e)

def cuando_borrar(casos=3000):
    "codigo de propuestas: borrar i gana sii x*L < h(x), x = q/(q+resto). Contraste numerico directo"
    r = np.random.default_rng(2); mal = 0; h = lambda x: -x * math.log2(x) - (1 - x) * math.log2(1 - x)
    f = lambda y: y * math.log2(y)
    for _ in range(casos):
        L = float(r.uniform(.5, 14)); q = 10 ** float(r.uniform(-6, 0)); R = 10 ** float(r.uniform(-2, 0)); x = q / (q + R)
        guardar = -f(q) - f(R); borrar = -f(q + R) + q * L; mal += (borrar < guardar) != (x * L < h(x))
    print('T5  regla de borrado: fallos', mal, 'de', casos)
    for L in (4, 8, 12, 18):
        a, b = 1e-15, .5
        for _ in range(200): m = math.sqrt(a * b); a, b = (m, b) if m * L < h(m) else (a, m)
        print('    pieza de', L, 'bits: borrar solo si su uso relativo es menor que 1 de cada %.0f' % (1 / a))
if __name__ == '__main__': teorema1(); teorema2(); teorema3(); precio(); cuando_borrar()
