"""Pieza util: reparar una ley lineal binaria conocida tras un cambio, sabiendo cuando no fiarse. Todo contado en preguntas."""
import random, statistics as st
def par(x): return x.bit_count() & 1
def disenos(n):
    m1 = n.bit_length(); c1 = list(range(1, n + 1))                       # Hamming: techo(log2(n+1))
    m2 = 1 + (n - 1).bit_length(); c2 = [c for c in range(2 ** m2) if par(c)][:n]   # SECDED
    f = lambda m, c: [sum((c[j] >> i & 1) << j for j in range(n)) for i in range(m)]
    return (f(m1, c1), {c: j for j, c in enumerate(c1)}), (f(m2, c2), {c: j for j, c in enumerate(c2)})
def completa(n, q, filas, vals):
    """Reaprender aprovechando las ecuaciones ya preguntadas. Devuelve (a, preguntas nuevas)."""
    piv = {}
    def mete(f, v):
        for b, (g, w) in piv.items():
            if f >> b & 1: f ^= g; v ^= w
        if f:
            b = f.bit_length() - 1
            for k, (g, w) in list(piv.items()):
                if g >> b & 1: piv[k] = (g ^ f, w ^ v)
            piv[b] = (f, v); return True
        assert v == 0; return False
    for f, v in zip(filas, vals): mete(f, v)
    nuevas = 0
    for j in range(n):
        if len(piv) == n: break
        f = 1 << j; g = f
        for b, (h, w) in piv.items():
            if g >> b & 1: g ^= h
        if g: mete(f, q(f)); nuevas += 1
    return sum(v << b for b, (f, v) in piv.items()), nuevas
def metodo(n, viejo, nuevo, D, v, r, aprovecha=True):
    X, donde = D; q = lambda x: par(nuevo & x); filas = list(X); vals = [q(x) for x in X]
    s = sum((y ^ par(viejo & x)) << i for i, (x, y) in enumerate(zip(X, vals)))
    cand = viejo if s == 0 else viejo ^ (1 << donde[s]) if s in donde else None
    if cand is not None:
        for _ in range(v):
            x = r.getrandbits(n); y = q(x); filas.append(x); vals.append(y)
            if y != par(cand & x): cand = None; break
    if cand is not None: return cand == nuevo, len(filas)
    a, k = completa(n, q, filas if aprovecha else [], vals if aprovecha else []); return a == nuevo, len(filas) + k
if __name__ == "__main__":
    r = random.Random(8); T = 1200
    for n in (64, 100):
        H, S = disenos(n); print(f"\nn={n}: Hamming {len(H[0])} preguntas, SECDED {len(S[0])}; reaprender siempre = {n}")
        print("  cambios | PHI tal cual: error, coste | +5 al azar: error, coste | SECDED+5: error, coste (maximo) | igual sin reutilizar ecuaciones: coste")
        for k in (0, 1, 2, 3, 6):
            f = []
            for D, v, ap in ((H, 0, 1), (H, 5, 1), (S, 5, 1), (S, 5, 0)):
                e = c = mx = 0
                for _ in range(T):
                    a = r.getrandbits(n); b = a
                    for j in r.sample(range(n), k): b ^= 1 << j
                    ok, co = metodo(n, a, b, D, v, r, ap); e += not ok; c += co; mx = max(mx, co)
                f.append((e / T, c / T, mx))
            print(f"  {k} | {f[0][0]:6.1%}, {f[0][1]:5.1f} | {f[1][0]:5.1%}, {f[1][1]:5.1f} | {f[2][0]:5.1%}, {f[2][1]:5.1f} ({f[2][2]}) | {f[3][1]:5.1f}")
