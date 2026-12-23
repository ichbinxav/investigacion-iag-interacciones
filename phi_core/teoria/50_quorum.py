"""Saber primero, seguir la ley preferida, votar entre planes preferidos (hoy) o buscar el plan de quorum.
Mundo: 5 estados, m entradas, se ve el estado. K leyes candidatas = una base con c flechas cambiadas; la verdad es una de ellas, todas igual de creibles.
Uso: 50_quorum.py mundos K c m [trampas]"""
import sys, itertools
import numpy as np
N, L = 5, 6
def prepara(m): 
    W = [w for l in range(1, L + 1) for w in itertools.product(range(m), repeat=l)]; return W, {w: i for i, w in enumerate(W)}
def llega(F, s, g, W, idx):
    "matriz ley x palabra: la palabra pasa por g (contando desde s). S = estado final"
    S = np.zeros((len(F), len(W)), int); A = np.zeros_like(S, bool); k = np.arange(len(F))
    for i, w in enumerate(W):
        j = idx.get(w[:-1]); a = np.full(len(F), s) if j is None else S[:, j]
        S[:, i] = F[k, a, w[-1]]; A[:, i] = (S[:, i] == g) | (A[:, j] if j is not None else False)
    return A, S
def elige(modo, F, s, g, W, idx, r):
    A, _ = llega(F, s, g, W, idx); masa = A.mean(0)
    if masa.max() == 0: return None, 0.
    if modo == 'preferida': i = r.permutation(np.flatnonzero(A.any(1)))[0]; j = int(A[i].argmax())
    elif modo == 'voto': C = np.unique(A[A.any(1)].argmax(1)); j = int(C[masa[C].argmax()])
    else: j = int(masa.argmax())
    return W[j], masa[j]
def paso(F, V, s, u): t = V[s, u]; return F[F[:, s, u] == t], t
def saber(F, V, W, idx):
    "experimentos hasta que queda una ley (o ninguna prueba las separa); cada paso y cada vuelta a empezar cuesta 1"
    s, n = 0, 0
    while len(F) > 1:
        _, S = llega(F, s, -1, W, idx); d = np.array([len(np.unique(S[:, j])) for j in range(len(W))]); b = np.flatnonzero(d > 1)
        if len(b) == 0:
            if s == 0: break
            s = 0; n += 1; continue
        l0 = len(W[b[0]]); c = [j for j in b if len(W[j]) == l0]
        j = min(c, key=lambda j: max(np.bincount(S[:, j]))); 
        for u in W[j]: F, s = paso(F, V, s, u); n += 1
    return F, n
def lograr(modo, F, V, g, W, idx, r):
    "actua hasta lograr la meta; cambia de plan solo cuando cae alguna ley. Devuelve leyes vivas y coste"
    s, n, plan = 0, 0, ()
    while s != g and n < 400:
        if not plan:
            plan, _ = elige(modo, F, s, g, W, idx, r)
            if plan is None: s = 0; n += 1; continue
        k = len(F); F, s = paso(F, V, s, plan[0]); n += 1; plan = plan[1:]
        if len(F) < k: plan = ()
    return F, n
def sinvuelta(modo, F, V, g, W, idx, r):
    "una sola oportunidad de L pasos, sin volver a empezar, replanificando cuando cae alguna ley (lo que hace hoy actua)"
    s, plan = 0, ()
    for t in range(L):
        if not plan:
            n = sum(len(w) <= L - t for w in W); plan, _ = elige(modo, F, s, g, W[:n], idx, r)
            if plan is None: return 0.
        k = len(F); F, s = paso(F, V, s, plan[0]); plan = plan[1:]
        if s == g: return 1.
        if len(F) < k: plan = ()
    return 0.
def main(M, K, c, m, tr=0):
    r = np.random.default_rng([51, K, c, m] + [tr] * (tr > 0)); W, idx = prepara(m); modos = ('preferida', 'voto', 'quorum'); uno = {q: [] for q in modos}; cos = {q: [] for q in modos + ('saber',)}; viv = {q: [] for q in modos}; pas = {q: [] for q in modos}; hechos = 0; mejora = 0; rep = {q: [] for q in modos}
    while hechos < M:
        B = r.integers(0, N, (N, m)); F = np.repeat(B[None], K, 0)
        for f in F:
            for x in r.choice(N * m, c, replace=False): f[x // m, x % m] = r.integers(N)
        for x in range(N - tr, N): F[:, x] = x                       # trampas: estados sin salida
        F = np.unique(F, axis=0); V = F[r.integers(len(F))]; G = [g for g in range(1, N - tr) if llega(V[None], 0, g, W, idx)[0].any()]
        if len(G) < min(3, N - 1 - tr): continue
        hechos += 1; G = np.resize(r.permutation(G)[:3], 3); q0 = {}
        for q in modos:
            w, p = elige(q, F, 0, G[0], W, idx, r); uno[q].append(float(llega(V[None], 0, G[0], W, idx)[0][0, idx[w]])); q0[q] = p; rep[q].append(sinvuelta(q, F, V, G[0], W, idx, r)); H, l = F, []
            for g in G: H, n = lograr(q, H, V, g, W, idx, r); l.append(n); viv[q].append(len(H)) if len(l) == 1 else None
            cos[q].append(np.cumsum(l))
        mejora += q0['quorum'] > q0['voto'] + 1e-9
        H, n = saber(F, V, W, idx); l = []
        for g in G: H, a = lograr('quorum', H, V, g, W, idx, r); l.append(a)
        cos['saber'].append(n + np.cumsum(l))
    e = lambda x: np.std(x, 0) / M ** .5
    print(f'K={K} flechas cambiadas={c} entradas={m} mundos={M} trampas={tr}. El quorum supera al voto en {mejora / M:.2f} de los mundos')
    for q in modos: print(f'  {q:10s} a ciegas {np.mean(uno[q]):.3f}+-{e(uno[q]):.3f} | sin vuelta, replanificando {np.mean(rep[q]):.3f}+-{e(rep[q]):.3f} | coste acumulado 1,2,3 metas', np.round(np.mean(cos[q], 0), 2), '+-', np.round(e(cos[q]), 2), f'| leyes vivas tras la 1a meta {np.mean(viv[q]):.1f}')
    print('  saber                                        | coste acumulado 1,2,3 metas', np.round(np.mean(cos['saber'], 0), 2), '+-', np.round(e(cos['saber']), 2))
    d = np.array(cos['voto']) - np.array(cos['quorum']); print('  voto - quorum, por parejas', np.round(d.mean(0), 3), '+-', np.round(e(d), 3))
    d = np.array(rep['quorum']) - np.array(rep['voto']); print(f'  sin vuelta: quorum - voto por parejas {d.mean():.3f}+-{e(d):.3f}')
if __name__ == '__main__': main(*map(int, sys.argv[1:]))
