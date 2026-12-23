"""Comprueba las proposiciones en casos pequeños, por enumeración exacta."""
import signal; signal.alarm(0)
import itertools, numpy as np
from scipy.optimize import linprog
rng = np.random.default_rng(1); mal1 = mal2 = mal3 = 0; hol = []
# 1. descomposición exacta
for _ in range(500):
    n = 5; c = rng.integers(1, 9, n); H = set(np.flatnonzero(rng.random(n) < .4)); C = np.r_[0, c.cumsum()]; T = max(H, default=-1) + 1; t = rng.integers(0, n + 1); h = sum(c[list(H)]) if H else 0
    mal1 += C[t] != h + (C[T] - h) + max(C[t] - C[T], 0) - max(C[T] - C[t], 0) or (t >= T and C[T] > C[t])
# 2. orden p/c con un solo documento pendiente
for _ in range(300):
    n = 5; p = rng.dirichlet(np.ones(n)); c = rng.random(n) + .1; f = lambda o: sum(p[j] * c[list(o[:k + 1])].sum() for k, j in enumerate(o)); mal2 += f(sorted(range(n), key=lambda j: -p[j] / c[j])) > min(map(f, itertools.permutations(range(n)))) + 1e-9
# 3. suelo de la parada: árbol binario de 3 observaciones; el óptimo sale de un programa lineal sobre políticas con azar
for _ in range(200):
    n = 3; c = rng.random(n) + .1; L = list(itertools.product((0, 1), repeat=n)); pr = rng.dirichlet(np.ones(8 * 4)).reshape(8, 4); a = rng.choice([0, .02, .1, .3])   # caso = (señales, T en 0..3)
    S = [()] + [s for k in (1, 2, 3) for s in itertools.product((0, 1), repeat=k)]; ix = {s: i for i, s in enumerate(S)}; C = np.r_[0, c.cumsum()]
    m = {s: sum(pr[i] for i, l in enumerate(L) if l[:len(s)] == s) for s in S}               # masa conjunta (estado, T)
    # x[s] = P(no haber parado antes de actuar en s | s), y[s] = P(parar en s | s); x[hijo] = x[s]-y[s]
    k = len(S); obj = np.zeros(2 * k); r = np.zeros(2 * k); Aeq = []; b = []
    for s in S:
        t = len(s); obj[k + ix[s]] = sum(m[s][T] * max(C[t] - C[T], 0) for T in range(4)); r[k + ix[s]] = m[s][t + 1:].sum(); e = np.zeros(2 * k); e[ix[s]] = 1
        if t: e[ix[s[:-1]]] = -1; e[k + ix[s[:-1]]] = 1; b.append(0)
        else: b.append(1)
        Aeq.append(e)
        if t == n: e = np.zeros(2 * k); e[ix[s]] = 1; e[k + ix[s]] = -1; Aeq.append(e); b.append(0)
    Au = [r] + [np.eye(2 * k)[k + i] - np.eye(2 * k)[i] for i in range(k)]; o = linprog(obj, A_ub=Au, b_ub=[a] + [0] * k, A_eq=Aeq, b_eq=b, bounds=(0, 1)); assert o.status == 0
    s_ = 0
    for t in range(n):
        N_ = [s for s in S if len(s) == t]; v = np.array([c[t] * m[s][:t + 1].sum() for s in N_]); q = np.array([m[s][t + 1:].sum() for s in N_]); z = linprog(-v, A_ub=[q], b_ub=[a], bounds=(0, 1)); s_ += v.sum() + z.fun
    mal3 += s_ > o.fun + 1e-7; hol.append((s_, o.fun))
h = np.array(hol); print('descomposición mal', mal1, 'de 500; orden p/c mal', mal2, 'de 300; suelo de parada mal', mal3, 'de 200; suelo/óptimo medio', round(h[:, 0].sum() / h[:, 1].sum(), 3))
p = dict([((0, 1), .5), ((2,), .5)])               # dos pendientes a la vez: p/c voraz no es óptimo
c = [1, 1, 1.5]; f = lambda o: sum(w * sum(c[j] for j in o[:max(o.index(x) for x in H) + 1]) for H, w in p.items()); print('contraejemplo', {o: f(o) for o in itertools.permutations(range(3))})
