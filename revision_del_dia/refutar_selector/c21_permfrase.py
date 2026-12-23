import hashlib, math, numpy as np
from scipy.stats import betabinom
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/selector_contexto/"
z = np.load(SC + 'rasgos.npz'); ids = z['ids']; NQ = len(ids); Y, Q = z['YS'].astype(int), z['QS']; P = np.load(SC + 'puntuaciones_frase.npz')
h = [int(hashlib.sha256(i.encode()).hexdigest(), 16) for i in ids]; mitad = np.array([x % 2 for x in h]); sub = np.array([(x >> 8) % 3 for x in h]); CONF = (mitad == 0) & (sub == 2); MED = mitad == 1
ini = np.r_[0, np.cumsum(np.bincount(Q, minlength=NQ))]; nc, nm = int(CONF.sum()), int(MED.sum()); ALF = (.01, .02, .05, .10); D = {}
for n in ('BM25', 'DENSO', 'CLAS', 'FUERTE', 'PUENTE'):
    s = P[n].astype(float); mn = np.full(NQ, np.inf); pr = np.zeros(NQ, int)
    for q in range(NQ):
        a, b = ini[q], ini[q + 1]; sq = s[a:b]; y = Y[a:b] == 1
        if y.any(): o = np.lexsort((np.arange(b - a), -sq)); rk = np.empty(b - a, int); rk[o] = np.arange(1, b - a + 1); mn[q] = sq[y].min(); pr[q] = rk[y].max()
    D[n] = (mn, pr)
LBB = {a: betabinom.ppf(.95, nm, int(math.floor(a * (nc + 1))), nc + 1 - int(math.floor(a * (nc + 1)))) for a in ALF}
def casos(cal, med):
    out = {}
    for n, (mn, pr) in D.items():
        v = np.sort(mn[cal]); w = np.sort(pr[cal])
        for a in ALF: out[n, 'UMBRAL', a] = int((mn[med] < v[int(math.floor(a * (nc + 1))) - 1]).sum()); out[n, 'FIJO', a] = int((pr[med] > w[int(math.ceil((1 - a) * (nc + 1))) - 1]).sum())
    return out
obs = casos(np.flatnonzero(CONF), np.flatnonzero(MED)); sobre = [k for k, v in obs.items() if v > LBB[k[2]]]; print('frases: sobre el limite beta-binomial:', len(sobre), sobre)
pool = np.flatnonzero(CONF | MED); rng = np.random.default_rng(5); cnt = []; ge = {k: 0 for k in sobre}
for b in range(2000):
    p = rng.permutation(pool); c = casos(p[:nc], p[nc:]); cnt.append(sum(v > LBB[k[2]] for k, v in c.items()))
    for k in sobre: ge[k] += c[k] >= obs[k]
cnt = np.array(cnt); print('permutacion: casos sobre el limite, media %.2f, P(>=4)=%.3f, P(>2)=%.3f' % (cnt.mean(), (cnt >= 4).mean(), (cnt > 2).mean())); print({k: v / 2000 for k, v in ge.items()})
