import json, time, functools, numpy as np, warnings; warnings.filterwarnings('ignore')
from scipy.stats import binom
from sklearn.datasets import load_digits, make_classification
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
t0 = time.time()
# --- comprobacion exhaustiva del teorema: tamano minimo del certificado ---
def comprueba(N=7):
    import itertools; n = 0
    for R in range(N + 1):
        W = N - R
        for G in range(W + 1):
            for L in range(R + 1):
                # se revelan g ganancias, x W-sin-ganancia, l perdidas, k R-sin-perdida
                mn = {True: 99, False: 99}
                for g, x, l, k in itertools.product(range(G + 1), range(W - G + 1), range(L + 1), range(R - L + 1)):
                    if g - l + (W - g - x) <= 0: mn[False] = min(mn[False], g + x + l + k)
                    if g - l - (R - l - k) > 0: mn[True] = min(mn[True], g + x + l + k)
                assert mn[G > L] == (R + 1 if G > L else W), (R, G, L, mn); n += 1
    return n
def optimo(W, R, G, L):
    """Menor coste medio posible, conociendo G y L, con orden al azar dentro de W y de R (programacion dinamica)."""
    @functools.lru_cache(None)
    def f(g, x, l, k):
        if l + x >= W: return 0.
        o = []; w = W - g - x; r = R - l - k
        if w: p = (G - g) / w; o.append(1 + (p * f(g + 1, x, l, k) if p else 0) + ((1 - p) * f(g, x + 1, l, k) if p < 1 else 0))
        if r: p = (L - l) / r; o.append(1 + (p * f(g, x, l + 1, k) if p else 0) + ((1 - p) * f(g, x, l, k + 1) if p < 1 else 0))
        return min(o)
    return f(0, 0, 0, 0)

def corta(lid, cand, orden):
    """Parada exacta: rechaza cuando ganancias - perdidas + (W sin ver) <= 0. Si no, acaba."""
    W = int((~lid).sum()); a = lid[orden]; c = cand[orden]
    s = np.cumsum(np.where(a, ~c, ~c)) # cada fallo del candidato avanza 1: W sin ganancia o R perdida
    i = np.flatnonzero(s >= W)
    return (int(i[0]) + 1, False) if len(i) else (len(orden), bool((c.sum()) > a.sum()))
def signos(lid, cand, orden, etapas=(25, 50, 100, 200, 400)):
    et = [e for e in etapas if e < len(orden)]
    for e in et:
        i = orden[:e]; g = int((cand[i] & ~lid[i]).sum()); l = int((~cand[i] & lid[i]).sum())
        if binom.cdf(g, g + l, .5) < .05 / len(et): return e, False
    return len(orden), bool(cand.sum() > lid.sum())
def secuencia(M, met, rng):
    N = M.shape[1]; lid = M[0]; coste = N; rech = nr = 0; malas = 0; cota = N
    f = 1. - lid; v = np.ones(N)                                         # historia: solo lo ya evaluado
    for c in M[1:]:
        az = rng.random(N); dif = (f + .5) / (v + 1)
        if met == 'todo': o = np.arange(N); n, ok = N, bool(c.sum() > lid.sum())
        else:
            if met in ('azar', 'signos'): o = np.argsort(az)
            elif met == 'fallos': o = np.lexsort((az, lid))              # primero donde fallo el lider
            else: o = np.lexsort((az, -dif))                             # primero donde mas se ha fallado
            n, ok = (signos if met == 'signos' else corta)(lid, c, o)
        real = bool(c.sum() > lid.sum()); malas += ok != real; coste += n
        cota += N if ok else int((~lid).sum())
        if not ok: rech += n; nr += 1
        f[o[:n]] += ~c[o[:n]]; v[o[:n]] += 1
        if ok: lid = c
    return coste / (len(M) * N), malas, rech / max(nr, 1) / N, nr, cota / (len(M) * N), int(M.sum(1).max() - lid.sum())
def modelos(X, y, Xe, ye):
    ms = [LogisticRegression(C=c, max_iter=100) for c in (1e-4, 1e-3, .01, .1, 1)] + [KNeighborsClassifier(k) for k in (1, 3, 5, 9, 15, 31)] + \
         [DecisionTreeClassifier(max_depth=d, random_state=0) for d in (5, 8, 12, None)] + [RandomForestClassifier(n, max_depth=d, random_state=0) for n in (10, 40) for d in (6, None)] + \
         [GaussianNB(var_smoothing=s) for s in (1e-9, 1e-2)] + [SVC(C=c, gamma=g) for c in (.3, 1, 10) for g in ('scale', .0003, .003)]
    A = np.array([m.fit(X, y).predict(Xe) == ye for m in ms])
    red = MLPClassifier((32,), learning_rate_init=.001, random_state=0); P = []
    for _ in range(40): red.partial_fit(X, y, classes=np.unique(y)); P.append(red.predict(Xe) == ye)
    return A, np.array(P)
if __name__ == '__main__':
    out = {'casos_teorema': comprueba()}
    out['optimo_dp'] = []
    for W, R, G, L in [(6, 24, 2, 4), (6, 24, 1, 2), (10, 40, 4, 6), (10, 40, 2, 10), (15, 15, 5, 8), (20, 10, 15, 9)]:
        if L >= G: out['optimo_dp'].append([W, R, G, L, optimo(W, R, G, L), W + G * (R + 1) / (L + 1)])
    X, y = make_classification(1800, 20, n_informative=10, n_classes=5, class_sep=1.2, random_state=1); D = load_digits()
    for nom, X, y in [('desarrollo_sintetico', X, y), ('examen_digits', D.data, D.target)]:
        p = np.random.default_rng(0).permutation(len(X)); a, b = p[:len(X) // 2], p[len(X) // 2:]
        A, P = modelos(X[a], y[a], X[b], y[b])
        for esc, M, reps in [('candidatos', A, 100), ('puntos_control', P, 20)]:
            for met in ('todo', 'azar', 'fallos', 'historia', 'signos'):
                r = []
                for s in range(reps):
                    g = np.random.default_rng(s); r.append(secuencia(M[g.permutation(len(M))] if esc == 'candidatos' else M, met, g))
                r = np.array(r, float); out[f'{nom}/{esc}/{met}'] = dict(coste=r[:, 0].mean(), p10=np.quantile(r[:, 0], .1), p90=np.quantile(r[:, 0], .9), decisiones_malas=int(r[:, 1].sum()), decisiones=int(reps * (len(M) - 1)), coste_por_rechazo=r[:, 2].mean(), rechazos=r[:, 3].mean(), cota=r[:, 4].mean(), perdida_final_max=int(r[:, 5].max()))
                json.dump(out, open('res_a.json', 'w'), indent=1)
        out[nom] = dict(N=len(b), aciertos_candidatos=[float(x) for x in A.mean(1).round(3)], aciertos_control=[float(x) for x in P.mean(1).round(3)[::5]])
    out['segundos'] = time.time() - t0; json.dump(out, open('res_a.json', 'w'), indent=1); print(json.dumps(out, indent=0))
