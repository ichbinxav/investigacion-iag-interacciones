"""Refuta B4, resultado 43: busca una maquina de S estados (avance libre) con T menor que N-(S-1)+S(S-1)/(2N), y llamadas amnesicas de longitud variable."""
import numpy as np, time, sys, itertools as it
r = np.random.default_rng(3); t0 = time.process_time(); lim = float(sys.argv[1])
def val_grad(W):
    S, N, _ = W.shape; P = np.exp(W - W.max((1, 2), keepdims=True)); P /= P.sum((1, 2), keepdims=True); G = np.zeros_like(P); t = 0.; Q = P.sum(1)
    for c in range(N):
        A = np.eye(S) - (Q - P[:, c]); x = np.linalg.solve(A, np.ones(S)); y = np.linalg.solve(A.T, np.eye(S)[0]); t += x[0] / N
        g = y[:, None, None] * x[None, None, :] / N; g = np.repeat(g, N, 1); g[:, c] = 0; G += g
    return t, P * (G - (P * G).sum((1, 2), keepdims=True))
for N, S in [(3, 2), (4, 2), (4, 3), (5, 3)]:
    V = N - (S - 1) + S * (S - 1) / (2 * N); b = 9e9; k = 0; t1 = time.process_time()
    while time.process_time() - t1 < lim / 6:
        W = r.normal(0, 2, (S, N, S)); m = v = 0; k += 1
        for i in range(1, 700):
            try: t, g = val_grad(W)
            except np.linalg.LinAlgError: break
            if not np.isfinite(t) or t < 0: break
            b = min(b, t); m = .9 * m + .1 * g; v = .99 * v + .01 * g * g; W = W - .15 * (m / (1 - .9 ** i)) / (np.sqrt(v / (1 - .99 ** i)) + 1e-9)
    print(f'maquina N={N} S={S}: conjetura {V:.4f}, mejor hallada {b:.4f} ({k} arranques)', flush=True)
for N, m in [(3, 2), (4, 2), (4, 3)]:
    L = [s for l in range(1, m + 1) for s in it.permutations(range(N), l)]; pos = np.array([[s.index(c) + 1 if c in s else len(s) for c in range(N)] for s in L], float); hay = np.array([[c in s for c in range(N)] for s in L], float); b = 9e9
    for _ in range(1500):
        p = r.dirichlet(np.ones(len(L)) * r.choice([.02, .1, 1])); e = p @ hay
        if e.min() > 0: b = min(b, ((p @ pos) / e).mean())
    print(f'llamadas de largo variable N={N} m={m}: cota {N-(m-1)+m*(m-1)/(2*N):.4f}, mejor {b:.4f}')
