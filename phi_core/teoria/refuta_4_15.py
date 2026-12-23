"""Refutador 4, resultado 15. a: teoremas A y B por fuerza bruta propia (mascaras de bits), incluido (4,3,2,3), que el autor no pudo. b: rivales mas fuertes en casillas no vistas."""
import sys, os, importlib.util, itertools as it
import numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); modo = sys.argv[1]
if modo == 'a':
    for n, m, k in ((3, 2, 2), (3, 3, 2), (4, 2, 2), (4, 2, 3), (4, 3, 2), (4, 3, 3), (3, 4, 2), (5, 2, 2), (5, 2, 3)):
        S = 1 << n * m; f = (1 << m) - 1; Tt = np.arange(S); fil = np.stack([Tt >> m * i & f for i in range(n)], 1); so = np.sort(fil, 1); nf = 1 + (so[:, 1:] != so[:, :-1]).sum(1); K = Tt[nf <= k]; Kj = Tt[nf < k]; X = Tt[nf == k]; pop = np.array([bin(x).count('1') for x in range(S)])
        part = [p for p in it.product(range(k), repeat=n) if all(p[i] <= max(p[:i], default=-1) + 1 for i in range(n))]; todo = S - 1; A = np.zeros(len(X), int); Ns = np.full(len(X), 99); ma = 0
        for mk in range(S):
            c = np.bincount(K & mk, minlength=S); uni = c[X & mk] == 1; menos = np.bincount(Kj & mk, minlength=S)[X & mk] > 0 if len(Kj) else np.zeros(len(X), bool); mf = [mk >> m * i & f for i in range(n)]; val = np.zeros(len(X), int); cob = np.zeros(len(X), bool)
            for p in part:
                ok = np.ones(len(X), bool)
                for i, j in it.combinations(range(n), 2):
                    if p[i] == p[j]: ok &= ((fil[X, i] ^ fil[X, j]) & mf[i] & mf[j]) == 0
                val += ok; cob |= ok & all(np.bitwise_or.reduce([mf[i] for i in range(n) if p[i] == g]) == f for g in range(max(p) + 1))
            cond = (mk == todo) | (~menos & (val == 1) & cob); ma += int((cond != uni).sum()); Ns = np.where(uni, np.minimum(Ns, pop[mk]), Ns)
        mb = 0
        for x, N in zip(X, Ns):
            F = fil[x]; tip = sorted(set(F)); lo = 0; hi = k * m
            for t in tip:
                T = min(bin(q).count('1') for q in range(f + 1) if all((t ^ o) & q for o in tip if o != t)) if k > 1 else 0; ni = int((F == t).sum()); lo += max(m, ni * T); hi += (ni - 1) * T
            mb += not lo <= N <= hi
        print((n, m, 2, k), 'tablas', len(X), 'parejas', len(X) * S, 'fallos A', ma, 'fallos B', mb, flush=True)
if modo == 'b':
    s = importlib.util.spec_from_file_location('o15', os.path.join(AQ, '15_ocultas.py')); O = importlib.util.module_from_spec(s); s.loader.exec_module(O)
    def em(D, n, m, q, k, r, ini=12, a=.05):
        "clases latentes de libro (EM con reinicios), k por BIC/evidencia de la asignacion dura"
        C = np.zeros((n, m, q)); np.add.at(C, tuple(D.T), 1); best = (-1e18, None)
        for _ in range(ini):
            W = r.dirichlet(np.full(k, .3), n)
            for v in range(60):
                G = np.einsum('xk,xcy->kcy', W, C) + a; P = G / G.sum(2, keepdims=True); pi = W.mean(0) + 1e-3; l = np.einsum('xcy,kcy->xk', C, np.log(P)) + np.log(pi / pi.sum()); u = l.max(1, keepdims=True); W = np.exp(l - u); L = (u[:, 0] + np.log(W.sum(1))).sum(); W /= W.sum(1, keepdims=True)
            L += .5 * 0
            if L > best[0]: best = (L, W @ P.reshape(k, -1))
        return best[0] - .5 * (min(len(D), k * m) * (q - 1) * .5 + k) * np.log(len(D)), best[1].reshape(n, m, q)
    for ruido in (0., .1):
        for N in (80, 120, 200):
            R = []
            for w in range(20):
                r = np.random.default_rng([15, w]); g, h = O.mundo(r, 40, 12, 4, 5); F = g[h]; X = r.integers(0, 40, N); C = r.integers(0, 12, N); Y = F[X, C].copy(); z = r.random(N) < ruido; Y[z] = r.integers(0, 5, z.sum()); D = np.c_[X, C, Y]; v = np.zeros((40, 12), bool); v[X, C] = True; ac = lambda P: (P.argmax(2) == F)[~v].mean()
                hh, G, _, _ = O.ajusta(D, 40, 12, 5, semilla=w); e = max((em(D, 40, 12, 5, k, r) for k in range(1, 7)), key=lambda t: t[0])[1]; R.append([ac(O.vecinos(D, 40, 12, 5)), max(0, 0), ac(O.vecinos(D, 40, 12, 5, .3)), ac(e), ac(G[hh])])
            R = np.array(R); print(f'ruido {ruido} N {N}: vecinos {R[:,0].mean():.3f}, vecinos suaves {R[:,2].mean():.3f}, clases latentes EM {R[:,3].mean():.3f}, TIPOS {R[:,4].mean():.3f}; tipos-EM {(R[:,4]-R[:,3]).mean():+.3f} +- {1.96*(R[:,4]-R[:,3]).std()/20**.5:.3f}', flush=True)
