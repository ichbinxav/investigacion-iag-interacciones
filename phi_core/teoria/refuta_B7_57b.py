"""57: la tabla de T4 cobra N piezas pero solo existen menos: por[2..k] tiene 3, 8 y 16 conductas distintas en S_7."""
import importlib.util, os, random, numpy as np
s = importlib.util.spec_from_file_location('e', os.path.join(os.path.dirname(os.path.abspath(__file__)), '57_exhaustivo.py')); e = importlib.util.module_from_spec(s); s.loader.exec_module(e)
n = 7; G = [tuple(range(1, n)) + (0,), (1, 0) + tuple(range(2, n))]; d = e.bola(G, n); W = lambda b, L: (b**(L+1) - b) / (b - 1)
for k in (2, 3, 4):
    T = sum(2**j for j in range(2, k+1)); P = [f for f, c in d.items() if 2 <= c <= k]; dp = e.bola(G + P, n)
    for N in (len(P), T - 1, T):
        q = np.array([W(2, d[f]) / W(2 + N, dp[f]) for f in d if d[f]]); print('k', k, 'umbral', T, 'piezas reales (todas las que existen)', len(P), '| cobradas', N, '| mejoran %.2f%%' % (100*(q > 1).mean()), 'mejor %.2f' % q.max(), flush=True)
