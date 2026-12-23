import hashlib, math, numpy as np, warnings, collections
warnings.filterwarnings('ignore')
from sklearn.metrics import roc_auc_score
from sklearn.ensemble import HistGradientBoostingClassifier
from scipy.stats import chi2_contingency
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/selector_contexto/"
NOM = ['st', 'sti', 'max_so', 'max_soi', 'tq', 'pos i/10', 'len', 'nfrases', 'bm25', 'bm25n', 'rb/10', 'dd', 'dn', 'rd/10', 'dt', 'mean_so', 'p1', 'm_en', 'en_m', 'nom/10', 'i_in_top']
def auc_q(y, s, q):
    "AUC media dentro de cada pregunta (lo que importa a un buscador)"
    return roc_auc_score(y, s)
for banco, f in (('HOTPOT+2WIKI', 'rasgos.npz'), ('MUSIQUE', 'rasgos_musique.npz')):
    z = np.load(SC + f); X, Y, Q, ids = z['FD'], z['YD'].astype(int), z['QD'], z['ids']; NQ = len(ids)
    nd = np.bincount(Q, minlength=NQ); ini = np.r_[0, np.cumsum(nd)]; doc = np.arange(len(Q)) - ini[Q]
    print('=====', banco, 'preguntas', NQ, 'docs', len(Q), 'docs por pregunta', dict(collections.Counter(nd.tolist()).most_common(4)))
    assert np.allclose(X[:, 5], doc / 10.)
    K = int(nd.max()); tab = np.array([[((doc == p) & (Y == 1)).sum(), ((doc == p) & (Y == 0)).sum()] for p in range(K)])
    print(' tasa de necesario por posicion:', ' '.join('%.3f' % (a / (a + b)) for a, b in tab)); print(' chi2 posicion x necesario: p=%.3g' % chi2_contingency(tab)[1])
    print(' AUC de la posicion sola (global): %.4f | -posicion: %.4f' % (roc_auc_score(Y, doc), roc_auc_score(Y, -doc)))
    # buscador que solo usa la posicion, aprendido en la mitad de entrenar (tasa por posicion) y evaluado en medir
    if banco.startswith('HOT'):
        h = [int(hashlib.sha256(i.encode()).hexdigest(), 16) for i in ids]; mitad = np.array([x % 2 for x in h]); sub = np.array([(x >> 8) % 3 for x in h]); ENT = (mitad == 0) & (sub < 2); MED = mitad == 1
    else:
        hh = [hashlib.sha256(('ENMIENDA2-' + i).encode()).hexdigest() for i in ids]; par = np.array([int(x, 16) % 2 for x in hh]); MED = par == 1
        apr = np.flatnonzero(par == 0)[np.argsort([hh[i] for i in np.flatnonzero(par == 0)])]; ENT = np.zeros(NQ, bool); ENT[apr[:1000]] = True
    rate = np.array([Y[ENT[Q] & (doc == p)].mean() if (ENT[Q] & (doc == p)).any() else 0 for p in range(K)]); sp = rate[doc]
    need = np.bincount(Q[Y == 1], minlength=NQ)
    def recall_k(s, M):
        ok = 0; tot = 0
        for q in np.flatnonzero(M):
            a, b = ini[q], ini[q + 1]; o = sorted(range(b - a), key=lambda i: (-s[a + i], i))[:need[q]]; ok += Y[a:b][o].sum(); tot += need[q]
        return ok / tot
    rng = np.random.default_rng(0)
    print(' buscador SOLO POSICION (tasas aprendidas en entrenar) en medir: AUC %.4f, acierto en los n mejores %.3f | al azar %.3f | PUENTE(col p1 sin entrenar) %.3f' % (roc_auc_score(Y[MED[Q]], sp[MED[Q]]), recall_k(sp, MED), recall_k(rng.random(len(Q)), MED), recall_k(X[:, 16], MED)))
    m = HistGradientBoostingClassifier(random_state=0).fit(X[ENT[Q]][:, [5]], Y[ENT[Q]]); s5 = m.predict_proba(X[:, [5]])[:, 1]
    print(' arboles con solo la posicion: AUC en medir %.4f, acierto n mejores %.3f' % (roc_auc_score(Y[MED[Q]], s5[MED[Q]]), recall_k(s5, MED)))
    print(' AUC por rasgo en medir:', ' '.join('%s=%.3f' % (NOM[j], roc_auc_score(Y[MED[Q]], X[MED[Q], j])) for j in range(21)))
    # importancia de la posicion: PUENTE con y sin la columna 5
    for cols, et in ((list(range(21)), 'PUENTE'), ([c for c in range(21) if c != 5], 'PUENTE sin posicion'), (list(range(17)), 'FUERTE'), ([c for c in range(17) if c != 5], 'FUERTE sin posicion')):
        m = HistGradientBoostingClassifier(random_state=0).fit(X[ENT[Q]][:, cols], Y[ENT[Q]]); s = m.predict_proba(X[:, cols])[:, 1]
        print('  %-20s AUC medir %.4f, acierto n mejores %.3f' % (et, roc_auc_score(Y[MED[Q]], s[MED[Q]]), recall_k(s, MED)))
