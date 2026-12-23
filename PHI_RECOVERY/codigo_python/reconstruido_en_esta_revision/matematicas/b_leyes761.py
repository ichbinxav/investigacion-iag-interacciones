"""PHI-124-126: de donde salen 761 hipotesis, y que valen 435, 3020 y 'cota 5'.
Idea: 761 = 1 + 4*10 + 16*C(10,2): leyes con <=2 terminos de 10 monomios, coeficientes en Z_5.
10 = numero de monomios de grado <=2 en 3 variables (y tambien de grado <=3 en 2 variables)."""
import itertools, math, sys, time
import numpy as np

def cuentas():
    print("Cuantas (q, M, terminos<=s) dan exactamente 761 leyes:")
    for q in range(2, 32):
        for M in range(1, 60):
            for s in range(1, 5):
                if sum(math.comb(M, i) * (q - 1) ** i for i in range(s + 1)) == 761:
                    c = 0; v = 1
                    while v < 761: v *= q; c += 1
                    print(f"  q={q} M={M} s={s}  techo(log_q 761)={c}")
    for q in (3, 4, 5, 6, 7):
        c = 0; v = 1
        while v < 761: v *= q; c += 1
        print(f"  q={q}: techo(log_q 761)={c}, log_q 761={math.log(761, q):.3f}")

def familia(nv, grado, q=5):
    pts = np.array(list(itertools.product(range(q), repeat=nv)))
    mons = [e for e in itertools.product(range(grado + 1), repeat=nv) if sum(e) <= grado]
    ev = np.stack([np.prod(pts ** np.array(e), axis=1) % q for e in mons], 1)
    C = [np.zeros(len(mons), int)]
    for i in range(len(mons)):
        for a in range(1, q):
            c = np.zeros(len(mons), int); c[i] = a; C.append(c)
    for i, j in itertools.combinations(range(len(mons)), 2):
        for a in range(1, q):
            for b in range(1, q):
                c = np.zeros(len(mons), int); c[i] = a; c[j] = b; C.append(c)
    C = np.array(C); H = (C @ ev.T) % q
    return pts, mons, ev, C, H

def voraz(H, q, criterio="pares"):
    """Profundidad de cada hipotesis en el arbol voraz COMPLETO (todas, no una muestra)."""
    prof = np.zeros(len(H), int); nodos = 0; evals = 0
    pila = [(np.arange(len(H)), 0)]
    while pila:
        ids, d = pila.pop()
        if len(ids) == 1: prof[ids[0]] = d; continue
        nodos += 1; evals += len(ids) * H.shape[1]
        cont = np.stack([(H[ids] == y).sum(0) for y in range(q)])
        if criterio == "pares": k = int(np.argmin((cont ** 2).sum(0)))
        elif criterio == "minimax": k = int(np.argmin(cont.max(0)))
        else:
            p = cont / len(ids); k = int(np.argmin(np.where(p > 0, p * np.log(np.where(p > 0, p, 1)), 0).sum(0)))
        for y in range(q):
            s = ids[H[ids, k] == y]
            if len(s): pila.append((s, d + 1))
    return prof, nodos, evals

def secuencial(H, orden):
    """Consultas hasta que solo queda una hipotesis compatible, leyendo puntos en 'orden'."""
    n = np.zeros(len(H), int); clase = np.zeros(len(H), int); vivos = np.ones(len(H), bool)
    for t, k in enumerate(orden, 1):
        _, clase, cnt = np.unique(clase * 5 + H[:, k], return_inverse=True, return_counts=True)
        solo = vivos & (cnt[clase] == 1); n[solo] = t; vivos &= ~solo
        if not vivos.any(): break
    assert not vivos.any() or len(orden) < H.shape[1]
    return n

if __name__ == "__main__":
    cuentas()
    rng = np.random.default_rng(0)
    for nv, gr in ((3, 2), (2, 3)):
        pts, mons, ev, C, H = familia(nv, gr)
        print(f"\n== {nv} variables, grado<={gr}: {len(mons)} monomios, {len(H)} leyes, "
              f"{len(np.unique(H, axis=0))} funciones distintas, {len(pts)} puntos")
        s = secuencial(H, range(len(pts)))
        S = [s[rng.integers(761, size=100)].sum() for _ in range(20000)]
        print(f" secuencial en orden de lista: media {s.mean():.3f} max {s.max()} | suma de 100 leyes: media {np.mean(S):.0f}, "
              f"95% [{np.percentile(S,2.5):.0f},{np.percentile(S,97.5):.0f}]  (PHI: 3020)")
        for c in ("pares", "minimax", "entropia"):
            t = time.perf_counter(); p, nod, evs = voraz(H, 5, c); t = time.perf_counter() - t
            S = [p[rng.integers(761, size=100)].sum() for _ in range(20000)]
            print(f" voraz '{c}': media {p.mean():.4f} max {p.max()} sobre LAS 761, reparto {dict(zip(*[a.tolist() for a in np.unique(p, return_counts=True)]))}; "
                  f"suma de 100: media {np.mean(S):.0f}, 95% [{np.percentile(S,2.5):.0f},{np.percentile(S,97.5):.0f}] (PHI: 435); arbol {nod} nodos {t*1e3:.0f} ms, {evs/1e6:.1f} M lecturas de tabla")
        r = []; peor = 0
        for _ in range(300):
            s = secuencial(H, rng.permutation(len(pts))); r.append(s.mean()); peor = max(peor, s.max())
        print(f" orden al azar (rival sin seleccion): media {np.mean(r):.3f}, peor {peor}")
