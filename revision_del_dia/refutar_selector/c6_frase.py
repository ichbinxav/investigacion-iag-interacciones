import hashlib, math, numpy as np, time, warnings
warnings.filterwarnings('ignore')
from sklearn.ensemble import HistGradientBoostingClassifier
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/selector_contexto/"
t0 = time.time(); z = np.load(SC + 'rasgos.npz'); ids = z['ids']; NQ = len(ids)
h = [int(hashlib.sha256(i.encode()).hexdigest(), 16) for i in ids]
mitad = np.array([x % 2 for x in h]); sub = np.array([(x >> 8) % 3 for x in h]); ENT = (mitad == 0) & (sub < 2); CONF = (mitad == 0) & (sub == 2); MED = mitad == 1
X, Y, Q, C, DS, TT, QD, TD = z['FS'], z['YS'].astype(int), z['QS'], z['TS'].astype(float), z['DS'].astype(int), z['TT'].astype(float), z['QD'], z['TD'].astype(float)
P = np.load(SC + 'puntuaciones_frase.npz'); M = np.load(SC + 'medida_frase.npz')
print('frases', X.shape, 'rasgos; positivos %.3f' % Y.mean(), '| suma tokens frases+titulos == TD:', abs(C.sum() + TT.sum() - TD.sum()))
m = HistGradientBoostingClassifier(random_state=0).fit(X[ENT[Q]], Y[ENT[Q]]); s2 = m.predict_proba(X)[:, 1]; print('PUENTE frase reentrenado: dif max %.1e | %.0f s' % (np.abs(s2 - P['PUENTE']).max(), time.time() - t0))
ini = np.r_[0, np.cumsum(np.bincount(Q, minlength=NQ))]; inid = np.r_[0, np.cumsum(np.bincount(QD, minlength=NQ))]; COMP = np.bincount(QD, weights=TD, minlength=NQ)
nc, nm = int(CONF.sum()), int(MED.sum())
for n in ('PUENTE', 'FUERTE', 'BM25'):
    s = P[n].astype(float); mn = np.full(NQ, np.inf); pr = np.zeros(NQ, int); per = []
    for q in range(NQ):
        a, b = ini[q], ini[q + 1]; sq = s[a:b]; y = Y[a:b] == 1; o = sorted(range(b - a), key=lambda i: (-sq[i], i)); rk = np.empty(b - a, int); rk[o] = np.arange(1, b - a + 1)
        if y.any(): mn[q] = sq[y].min(); pr[q] = rk[y].max()
        per.append((sq, rk, C[a:b], DS[a:b], TT[inid[q]:inid[q + 1]]))
    def coste(f): return np.array([(c[f(sq, rk)].sum() + tt[np.unique(d[f(sq, rk)])].sum()) for sq, rk, c, d, tt in per])
    for a in (.01, .02, .05, .10):
        k = int(math.floor(a * (nc + 1))); tau = np.sort(mn[CONF])[k - 1]; kk = int(math.ceil((1 - a) * (nc + 1))); K = np.sort(pr[CONF])[kk - 1]
        cu = coste(lambda sq, rk: sq >= tau); cf = coste(lambda sq, rk: rk <= K); fu = mn < tau; ff = pr > K
        d = max(np.abs(M[f'{n}|UMBRAL|{a}'][:, 0] - cu).max(), np.abs(M[f'{n}|FIJO|{a}'][:, 0] - cf).max(), np.abs(M[f'{n}|UMBRAL|{a}'][:, 1] - fu).max(), np.abs(M[f'{n}|FIJO|{a}'][:, 1] - ff).max())
        print('%-7s %3.0f%%: UMBRAL fallos %.2f%% tokens %.1f%% | FIJO K=%d fallos %.2f%% tokens %.1f%% | ahorro %+.1f%% | dif con npz %.1e' % (n, 100 * a, 100 * fu[MED].mean(), 100 * cu[MED].sum() / COMP[MED].sum(), K, 100 * ff[MED].mean(), 100 * cf[MED].sum() / COMP[MED].sum(), 100 * (cu[MED].sum() / cf[MED].sum() - 1), d))
print('%.0f s' % (time.time() - t0))
