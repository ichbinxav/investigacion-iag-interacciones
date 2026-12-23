import hashlib, math, numpy as np, pickle, time, warnings
warnings.filterwarnings('ignore')
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from scipy.stats import ks_2samp
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/selector_contexto/"
t0 = time.time()
z = np.load(SC + 'rasgos.npz'); ids = z['ids']; dom = z['dom']; NQ = len(ids)
X, Y, Q = z['FD'], z['YD'].astype(int), z['QD']; P = np.load(SC + 'puntuaciones_doc.npz')
h = [int(hashlib.sha256(i.encode()).hexdigest(), 16) for i in ids]
mitad = np.array([x % 2 for x in h]); sub = np.array([(x >> 8) % 3 for x in h])
ENT = (mitad == 0) & (sub < 2); CONF = (mitad == 0) & (sub == 2); MED = mitad == 1
ent = ENT[Q]; print('docs de entrenamiento', ent.sum())
S = {}
for n, c in (('FUERTE', 17), ('PUENTE', 21)):
    m = HistGradientBoostingClassifier(random_state=0).fit(X[ent][:, :c], Y[ent]); S[n] = m.predict_proba(X[:, :c])[:, 1]
    print(n, 'reentrenado: dif max con puntuaciones_doc.npz %.1e | iteraciones %d | %.0f s' % (np.abs(S[n] - P[n]).max(), m.n_iter_, time.time() - t0))
mu, sd = X[ent].mean(0), X[ent].std(0) + 1e-9
cl = LogisticRegression(C=1., max_iter=2000).fit(((X - mu) / sd)[ent][:, :8], Y[ent]).predict_proba(((X - mu) / sd)[:, :8])[:, 1]
print('CLAS reentrenado: dif max %.1e' % np.abs(cl - P['CLAS']).max())
D = pickle.load(open('mnpr.pkl', 'rb'))
for n in ('BM25', 'DENSO', 'CLAS', 'FUERTE', 'PUENTE'):
    s = P[n].astype(float); mn, pr = D[n]
    au = [roc_auc_score(Y[M[Q]], s[M[Q]]) for M in (ENT, CONF, MED)]
    print('%-7s AUC ENT %.4f CONF %.4f MED %.4f | peor puesto medio ENT %.2f CONF %.2f MED %.2f | KS mn CONF-MED p=%.3f | KS pr p=%.3f | recall@2/4 exacto ENT %.3f CONF %.3f MED %.3f'
          % (n, *au, pr[ENT].mean(), pr[CONF].mean(), pr[MED].mean(), ks_2samp(mn[CONF], mn[MED]).pvalue, ks_2samp(pr[CONF], pr[MED]).pvalue,
             *[(pr[M] == np.bincount(Q[Y == 1], minlength=NQ)[M]).mean() for M in (ENT, CONF, MED)]))
# distribucion del peor puesto FUERTE
mn, pr = D['FUERTE']
for nom, M in (('ENT', ENT), ('CONF', CONF), ('MED', MED)): print('FUERTE peor puesto', nom, np.round(np.bincount(pr[M].astype(int), minlength=11)[1:] / M.sum(), 3).tolist())
mn, pr = D['PUENTE']
for nom, M in (('ENT', ENT), ('CONF', CONF), ('MED', MED)): print('PUENTE peor puesto', nom, np.round(np.bincount(pr[M].astype(int), minlength=11)[1:] / M.sum(), 3).tolist())
# quienes son los 33 de MED con FUERTE ultimo
mn, pr = D['FUERTE']; bad = np.flatnonzero(MED & (pr >= 10)); print('MED con FUERTE ultimo: n', len(bad), 'hot', (dom[bad] == 'hot').sum(), 'wiki', (dom[bad] == 'wiki').sum())
ini = np.r_[0, np.cumsum(np.bincount(Q, minlength=NQ))]
pos_last = []
for q in bad:
    a, b = ini[q], ini[q + 1]; s = P['FUERTE'][a:b]; y = Y[a:b]; i = int(np.argmin(np.where(y == 1, s, 9))); pos_last.append(i)
print('  posicion (indice en el banco) del necesario peor puntuado:', np.bincount(pos_last, minlength=10).tolist())
# tasa de necesario por posicion en CONF
doc = np.arange(len(Q)) - ini[Q]
for d in ('hot', 'wiki'):
    for nom, M in (('ENT', ENT), ('CONF', CONF), ('MED', MED)):
        mm = (dom == d)[Q] & M[Q]; print(d, nom, 'tasa por posicion', ' '.join('%.3f' % Y[mm & (doc == p)].mean() for p in range(10)), '| n', M[dom == d].sum())
