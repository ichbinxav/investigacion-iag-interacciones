"""Enchufe: reparar por el rastro para cualquier ley hecha de casillas. La ley da: corre(o0, us) -> (salidas, casillas usadas en cada paso);
opciones(c) -> valores posibles; con(c, v) -> ley nueva; casillas -> cuantas tiene. Abajo, prueba en maquinas de estados."""
import math, sys, time
import numpy as np
def repara_rastro(ley, E, eps=.05, nval=2, tope=4):
    lam = math.log((1 - eps) * (nval - 1) / eps) if nval > 2 else math.log((1 - eps) / eps); trab = 0
    for _ in range(tope):
        F, V, m = {}, {}, 0
        for n, e in enumerate(E):
            P, C = ley.corre(e[0][1], [u for u, _ in e[1:]]); vis = {}; mal = [p != o for p, (_, o) in zip(P, e[1:])]; m += len(mal)
            for t, c in enumerate(C): vis.setdefault(c, t)
            for c, t in vis.items(): F[c] = F.get(c, 0) + sum(mal[t:]); V.setdefault(c, []).append((n, sum(mal)))
        g0, mejor = 0, None
        for c in sorted(F, key=F.get, reverse=True):
            if F[c] <= g0: break                                   # ningun arreglo de c puede ganar mas que los fallos que pasan por c
            for v in ley.opciones(c):
                q = ley.con(c, v); g = 0
                for n, malos in V[c]: e = E[n]; P, _c = q.corre(e[0][1], [u for u, _ in e[1:]]); trab += len(P); g += malos - sum(p != o for p, (_, o) in zip(P, e[1:]))
                if g > g0: g0, mejor = g, (q, c)
        if mejor is None or g0 * lam <= math.log(max(1, len(ley.opciones(mejor[1]))) * min(ley.casillas, m)): break
        ley = mejor[0]
    return ley, trab
class Moore:
    def __init__(s, T, B): s.T, s.B = T, B; s.K, s.casillas = len(T), T.size
    def opciones(s, c): return [v for v in range(s.K) if v != s.T[c]]
    def con(s, c, v): T = s.T.copy(); T[c] = v; return Moore(T, s.B)
    def corre(s, o0, us):
        z = 0; P = []; C = []
        for u in us: C.append((z, u)); z = int(s.T[z, u]); P.append(int(s.B[z]))
        return P, C
if __name__ == '__main__':
    print('maquina de K estados, 3 mandos, 4 salidas, ruido 5%, cambia 1 transicion usada; episodios de 12 pasos | K | episodios | error viejo | reparado | exactas | trabajo frente a probar todas')
    for K in (8, 32, 128):
        for n in (4, 8, 16):
            G = []
            for s in range(12):
                r = np.random.default_rng([161, K, n, s]); L = Moore(r.integers(0, K, (K, 3)), r.integers(0, 4, K)); w = [r.integers(0, 3, 12).tolist() for _ in range(200)]; c = L.corre(0, w[0])[1][r.integers(0, 3)]; M = L.con(c, int(r.choice(L.opciones(c)))); E = []
                for x in w[1:n + 1]: E.append([(None, 0)] + [(u, o if r.random() > .05 else int((o + r.integers(1, 4)) % 4)) for u, o in zip(x, M.corre(0, x)[0])])
                N, t = repara_rastro(L, E, .05, 4); er = lambda q: np.mean([a != b for x in w[50:] for a, b in zip(q.corre(0, x)[0], M.corre(0, x)[0])]); G.append((er(L), er(N), (N.T == M.T).all(), t / (3 * K * (K - 1) * n * 12)))
            print(K, n, *(f'{x:.3f}' for x in np.mean(G, 0)), flush=True)
