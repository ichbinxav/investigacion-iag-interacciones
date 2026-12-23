"""Refutador 3, resultado 10. Rivales conocidos contra la Criba con EL MISMO previo gaussiano: muestreo de Thompson."""
import sys, os, importlib.util, math, numpy as np
from scipy.stats import norm
A = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('q', os.path.join(A, '10_enchufe.py')); Q = importlib.util.module_from_spec(s); s.loader.exec_module(Q)
psi = lambda x: norm.pdf(x) - x * norm.sf(x)
def techo(d, s, K): k = K / (K + s * s); return K / 2 * (math.sqrt(k / K + d * d) - d)
class Rival(Q.Criba):
    "muestreo de Thompson conjunto (conocido): 65 % de los ya usados con mayor valor sorteado de la posterior, 35 % sin estrenar"
    def elige(c):
        q = int(round((1 - c.f) * c.K)); v = np.arange(c.nuevo); o = v
        if len(v):
            z = c.r.normal(size=len(v))
            if c.i: U, s, _ = np.linalg.svd(c.V[v, :c.i], full_matrices=False); z = z - U @ ((1 - np.sqrt(np.clip(1 - s**2, 0, 1))) * (U.T @ z))
            x = c.M[v] + z; o = v[np.argsort(-x)]; o = o[c.M[o] < 3 * c.d if c.modo == 'sin fijos' else x[o] > -1e9][:q]
        h = min(c.n, c.nuevo + c.K - len(o)); S = np.r_[o, np.arange(c.nuevo, h)].astype(int); c.nuevo = h; return S
    modo = 'sin fijos'
m = 60; reps = int(sys.argv[1])
for d, s_, K in ((.2, 3, 30), (.5, 3, 30), (1., 3, 30), (.2, 3, 8), (.5, 1, 8)):
    T = techo(d, s_, K); o = []
    for nom in ('criba', 'thompson'):
        G = []
        for i in range(reps):
            r = np.random.default_rng([310, i]); X = r.normal(-d, 1, m * K); c = Q.Criba(m*K, m, d, 1., s_, K, semilla=i) if nom == 'criba' else Rival(m*K, m, d, 1., s_, K, semilla=i)
            for _ in range(m): S = c.elige(); c.anota(S, X[S].sum() + s_ * r.normal())
            G.append(X[c.queda()].sum() / m)
        o.append(f'{nom} {np.mean(G):.3f}±{np.std(G)/reps**.5:.3f} ({np.mean(G)/T:.2f})')
    print(d, s_, K, 'techo', round(T, 3), '|', ' | '.join(o), flush=True)
