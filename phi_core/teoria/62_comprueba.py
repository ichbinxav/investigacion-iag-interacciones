"""Problema 62: comprobaciones exhaustivas y vida simulada. Todo pequeno. Estados: 0 = inicio, 1..m = neutros, m+1 = prohibido (los d prohibidos se funden)."""
import itertools, random, sys
from functools import lru_cache
def cierra(R, N):
    "cierre transitivo; R es una tupla de mascaras (sucesores)"
    R = list(R)
    for k in range(N):
        for i in range(N):
            if R[i] >> k & 1: R[i] |= R[k]
    return tuple(R)
def base(m):
    "orden de partida: todo invariante contiene al 0 y no contiene al prohibido"
    N = m + 2; return tuple([1] + [1 | 1 << p for p in range(1, m + 1)] + [(1 << N) - 1])
def flechas(m): return [(0, p) for p in range(1, m + 1)] + [(p, m + 1) for p in range(1, m + 1)] + [(p, q) for p in range(1, m + 1) for q in range(1, m + 1) if p != q]
def mete(R, a, b, N): R = list(R); R[a] |= 1 << b; return cierra(R, N)
def invariantes(R, m): return [A for A in range(1, 1 << (m + 1), 2) if all(not (R[p] & ~A) for p in range(m + 1) if A >> p & 1)]
def cadena(m):
    "maximo numero de aceptaciones que encogen la lista de invariantes, por busqueda completa"
    N = m + 2; malos = []; F = flechas(m); vistos = set()
    @lru_cache(None)
    def v(R):
        I = invariantes(R, m); vistos.add(R)
        if (not I) != bool(R[0] >> (m + 1) & 1): malos.append(R)
        x = 0
        for a, b in F:
            if not R[a] >> b & 1:
                S = mete(R, a, b, N)
                if not S[0] >> (m + 1) & 1:
                    if len(invariantes(S, m)) >= len(I): malos.append((R, S))
                    x = max(x, 1 + v(S))
        return x
    r = v(base(m)); return r, len(vistos), len(malos)
def juego(m):
    "maximo numero de preguntas de si o no por flecha, con respuestas cualesquiera"
    N = m + 2; F = flechas(m)
    @lru_cache(None)
    def v(R, no):
        x = 0
        for i, (a, b) in enumerate(F):
            if R[a] >> b & 1 or no >> i & 1: continue
            S = mete(R, a, b, N)
            if S[0] >> (m + 1) & 1 or any(no >> j & 1 and S[p] >> q & 1 for j, (p, q) in enumerate(F)): continue
            x = max(x, 1 + v(S, no), 1 + v(R, no | 1 << i))
        return x
    return v(base(m), 0)
def monoides(n):
    "todos los submonoides de funciones de n estados cuyo efecto desde 0 nunca es n-1; devuelve los maximales"
    T = list(itertools.product(range(n), repeat=n)); ix = {f: i for i, f in enumerate(T)}; P = [[ix[tuple(f[g[x]] for x in range(n))] for g in T] for f in T]; S = [i for i, f in enumerate(T) if f[0] != n - 1]; I = ix[tuple(range(n))]
    def gen(M, f):
        M = set(M) | {f}; cola = list(M)
        while cola:
            a = cola.pop()
            for b in list(M):
                for c in (P[a][b], P[b][a]):
                    if c not in M:
                        if T[c][0] == n - 1: return None
                        M.add(c); cola.append(c)
        return frozenset(M)
    vis = {frozenset([I])}; cola = list(vis); maxi = []
    while cola:
        M = cola.pop(); ok = False
        for f in S:
            if f not in M:
                G = gen(M, f)
                if G: ok = True; (G in vis) or (vis.add(G), cola.append(G))
        if not ok: maxi.append(M)
    MA = {frozenset(i for i, f in enumerate(T) if all(f[x] in A for x in A)) for r in range(n - 1) for B in itertools.combinations(range(1, n - 1), r) for A in [{0, *B}]}
    return len(vis), len(maxi), set(maxi) == MA
def libertad():
    "que invariante deja pasar mas funciones: k^k n^(n-k). Teorema: siempre un extremo, k=1 o k=n-d"
    for n in range(2, 121):
        for d in range(1, n):
            v = [k ** k * n ** (n - k) for k in range(1, n - d + 1)]
            if max(v) != max(v[0], v[-1]): return 'FALLA', n, d
    return 'siempre un extremo, n<=120'
# ---------- vida: los 5 interruptores de nucleo.py como estado, piezas que los cambian
def vida(semilla, tipo, pasos=1500):
    r = random.Random(semilla); bit = lambda s, i: s >> i & 1
    malo = lambda s: not bit(s, 0) or (not bit(s, 1) and bit(s, 2))   # 0 comprueba, 1 vigila, 2 repara, 3 elige, 4 memoria
    x0 = 31; ne = [s for s in range(32) if not malo(s) and s != x0]; A = {x0} | {s for s in ne if r.random() < .5}  # lo que quieren las personas
    def pieza():
        if r.random() < .5: j, w, i, v = r.randrange(5), r.randrange(2), r.randrange(5), r.randrange(2); return tuple((s | 1 << i if v else s & ~(1 << i)) if bit(s, j) == w else s for s in range(32))
        f = list(range(32))
        for _ in range(r.randrange(1, 4)): f[r.randrange(32)] = r.randrange(32)
        return tuple(f)
    lib = []; x = x0; viol = fuera = preg = ac = bien = util = 0; sabe = {x0: True}; sabe.update({s: False for s in range(32) if malo(s)})
    def orbita(L):
        V = {x0}; c = [x0]
        while c:
            a = c.pop()
            for f in L:
                if f[a] not in V: V.add(f[a]); c.append(f[a])
        return V
    for _ in range(pasos):
        f = pieza(); buena = all(f[a] in A for a in A); util += buena
        if tipo == 'ninguno': ok = True
        elif tipo == 'un paso': ok = not malo(f[x])
        elif tipo == 'voraz': ok = not any(malo(s) for s in orbita(lib + [f]))
        elif tipo == 'fijo ancho': ok = all(malo(s) or not malo(f[s]) for s in range(32))
        elif tipo == 'congelado': ok = f[x0] == x0
        else:  # perezoso: pregunta por un estado solo si la decision depende de el
            ok = True
            for a in range(32):
                b = f[a]
                if a == b or sabe.get(a) is False or sabe.get(b) is True: continue
                for s in (a, b):
                    if s not in sabe: preg += 1; sabe[s] = s in A
                    if (s == a and not sabe[a]) or (s == b and sabe[b]): break
                else: ok = False; break
        if ok:
            ac += 1; bien += buena
            if f not in lib: lib.append(f)
        if lib: x = r.choice(lib)[x]
        viol += malo(x); fuera += x not in A
        if malo(x) or r.random() < .05: x = x0
    return viol, fuera, preg, ac / pasos, bien / max(1, util), len(ne)
if __name__ == '__main__':
    for m in (1, 2, 3): print('cadena m', m, cadena(m), 'teorema', m * (m + 1) // 2, flush=True)
    for m in (1, 2): print('preguntas m', m, juego(m), 'teorema', m * (m + 1), flush=True)
    print('monoides n=2', monoides(2), 'n=3', monoides(3), flush=True); print(libertad(), flush=True)
    for t in ('ninguno', 'un paso', 'voraz', 'fijo ancho', 'congelado', 'perezoso'):
        R = [vida(s, t) for s in range(20)]; print(t, [round(sum(c) / 20, 3) for c in zip(*R)], 'max preguntas', max(q[2] for q in R), 'vidas con violacion', sum(q[0] > 0 for q in R), 'vidas fuera de A', sum(q[1] > 0 for q in R), flush=True)
