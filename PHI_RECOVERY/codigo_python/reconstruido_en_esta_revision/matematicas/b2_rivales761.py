"""Rivales fuertes de PHI-124-126 en la familia reconstruida, y leyes FUERA de la familia."""
import itertools, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b_leyes761 import familia

rng = np.random.default_rng(1)
pts, mons, ev, C, H = familia(3, 2)
q = 5; n = len(H)

# 1) Cota inferior de la MEDIA (Kraft): a hojas a prof. 4, b a prof. 5
b = next(b for b in range(n + 1) if (n - b) * 5 + b <= 5 ** 5)
print(f"cota inferior de la media de cualquier arbol con maximo 5: {((n-b)*4+b*5)/n:.4f}")

# 2) Preguntas FIJAS (no adaptativas): buscar 5, 6, 7 puntos que separen las 761
def pares_sin(Q):
    cod = H[:, Q] @ (5 ** np.arange(len(Q)))
    c = np.bincount(cod); return int((c * (c - 1) // 2).sum())
t = time.perf_counter()
for m in (5, 6, 7):
    mejor = (10 ** 9, None); t0 = time.perf_counter(); rein = 0
    while time.perf_counter() - t0 < 9 and mejor[0] > 0:
        rein += 1; Q = list(rng.choice(125, m, replace=False)); v = pares_sin(Q); mejora = True
        while mejora and v:
            mejora = False
            for i in rng.permutation(m):
                vals = [pares_sin(Q[:i] + [k] + Q[i + 1:]) for k in range(125)]
                k = int(np.argmin(vals))
                if vals[k] < v: v = vals[k]; Q[i] = k; mejora = True
        if v < mejor[0]: mejor = (v, [tuple(int(z) for z in pts[k]) for k in Q])
    print(f"conjunto fijo de {m} preguntas: pares sin separar {mejor[0]} ({rein} reinicios) {mejor[1] if mejor[0]==0 else ''}")

Q5 = [(2, 1, 1), (2, 0, 2), (1, 3, 2), (0, 3, 4), (1, 2, 1)]; i5 = [int(np.flatnonzero((pts == np.array(p)).all(1))[0]) for p in Q5]
print("comprobacion directa: firmas distintas con esas 5 preguntas:", len({tuple(h[i5]) for h in H}), "de", n, "| 100 leyes cuestan 500 (PHI 435, lista 3020)")

# 3) Arbol voraz guardado como tabla y leyes de fuera de la familia
def arbol(ids):
    if len(ids) == 1: return int(ids[0])
    cont = np.stack([(H[ids] == y).sum(0) for y in range(q)]); k = int(np.argmin((cont ** 2).sum(0)))
    return (k, {y: arbol(ids[H[ids, k] == y]) for y in range(q) if (H[ids, k] == y).any()})
T = arbol(np.arange(n))
def identifica(f):
    nodo = T; c = 0; usados = []
    while isinstance(nodo, tuple):
        k, h = nodo; c += 1; usados.append(k); y = int(f[k])
        if y not in h: return None, c, usados
        nodo = h[y]
    return nodo, c, usados

for nombre, funcs in (
    ("3 terminos de los mismos monomios", [(rng.integers(1, 5, 3) @ ev[:, rng.choice(10, 3, replace=False)].T) % 5 for _ in range(4000)]),
    ("cuadratica cualquiera (10 coef. al azar)", [(ev @ rng.integers(0, 5, 10)) % 5 for _ in range(4000)]),
    ("funcion totalmente al azar", [rng.integers(0, 5, 125) for _ in range(4000)])):
    dentro = {tuple(h) for h in H}; funcs = [f for f in funcs if tuple(f) not in dentro]
    acept = 0; pasa = np.zeros(6); acuerdo = []
    for f in funcs:
        h, c, u = identifica(f)
        if h is None: continue
        acept += 1; ig = (H[h] == f); acuerdo.append(ig.mean())
        libres = np.setdiff1d(np.arange(125), u); p = ig[libres].mean()
        for v in range(6): pasa[v] += p ** v
    print(f"fuera de la familia, {nombre}: {len(funcs)} leyes; el arbol entrega una ley FALSA en {acept/len(funcs):.1%}; "
          f"tras 1..5 preguntas extra al azar: {', '.join(f'{x/len(funcs):.2%}' for x in pasa[1:])}; acuerdo maximo {max(acuerdo) if acuerdo else 0:.3f}")

# 4) Tiempo: selector que recalcula en cada ley frente a tabla precalculada
objetivos = rng.integers(n, size=100)
def recalcula():
    s = 0
    for o in objetivos:
        ids = np.arange(n)
        while len(ids) > 1:
            cont = np.stack([(H[ids] == y).sum(0) for y in range(q)]); k = int(np.argmin((cont ** 2).sum(0)))
            ids = ids[H[ids, k] == H[o, k]]; s += 1
    return s
def tabla(): return sum(identifica(H[o])[1] for o in objetivos)
a = []; b = []; c = []
for _ in range(7):
    t = time.perf_counter(); s1 = recalcula(); a.append(time.perf_counter() - t)
    t = time.perf_counter(); arbol(np.arange(n)); c.append(time.perf_counter() - t)
    t = time.perf_counter(); s2 = tabla(); b.append(time.perf_counter() - t)
assert s1 == s2
print(f"100 leyes, {s1} preguntas: recalculando {np.median(a)*1e3:.1f} ms; construir arbol {np.median(c)*1e3:.1f} ms + usarlo {np.median(b)*1e3:.2f} ms")
