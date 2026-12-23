"""XXI: mismas particiones, mismo arranque y misma parada por coste; solo cambia como se elige la siguiente lectura.
Uso: rivales_xxi.py CARPETA_XXI maquina"""
import sys, inspect
sys.path.insert(0, sys.argv[1])
import numpy as np, adaptive as M
from adaptive import KFold, loadmat, qlevel, decide
src = inspect.getsource(M.path)
linea = [l for l in src.splitlines() if l.strip().startswith('w=np.exp')][0]
fin = [l for l in src.splitlines() if l.strip().startswith('v[seen]=-np.inf')][0]
def variante(nuevo_w=None, extra=''):
    s = src
    if nuevo_w: s = s.replace(linea, nuevo_w)
    s = s.replace(fin, extra + fin); ns = dict(M.__dict__); exec(s, ns); return ns['path']
P = {'umbral(adaptive_cost)': variante(),
     'varianza_integrada': variante('        w=np.ones(p);w[seen]=0'),
     'varianza_maxima': variante(extra='        v=sd**2\n'),
     'azar': variante(extra='        v=np.random.default_rng(t).random(p)\n')}
X = loadmat(sys.argv[1] + '/corn.mat', simplify_cells=True)[sys.argv[2] + 'spec']['data']; out = {}
for f, (train, test) in enumerate(KFold(5, shuffle=True, random_state=2026).split(X)):
    train = np.random.default_rng(202600 + f).permutation(train); nc = max(24, len(train) // 3); cal, fit = train[:nc], train[nc:]
    mu, sd = X[fit].mean(0), X[fit].std(0); sd[sd < 1e-12] = 1
    z, ca, te = [(X[i] - mu) / sd for i in (fit, cal, test)]; th = np.quantile(z, .9, axis=0); U = z / np.sqrt(len(fit) - 1)
    for k, ex, noms in ((4, 16, list(P)), (4, 0, ['umbral(adaptive_cost)']), (8, 0, ['umbral(adaptive_cost)'])):
        ix = np.linspace(0, X.shape[1] - 1, k, dtype=int)
        for n in noms:
            q = qlevel([max(s[3] for s in P[n](x, U, th, ix, ex)) for x in ca], .05)
            nm = n if ex else 'sin adaptar, %d fijas' % k
            for i, x in zip(test, te): out.setdefault(nm, []).append((i, *decide(P[n](x, U, th, ix, ex), q, x, th)))
for n, v in out.items(): v = np.array(sorted(v)); print(sys.argv[2], n, 'lecturas', round(v[:, 1].mean(), 4), 'mediana', np.median(v[:, 1]), 'FN', v[:, 2].sum(), 'FP', v[:, 3].sum()); 
np.save(sys.argv[3] + '/xxi_' + sys.argv[2] + '.npy', {n: np.array(sorted(v))[:, 1] for n, v in out.items()}, allow_pickle=True)
