import hashlib, math, numpy as np, pickle, time, warnings
warnings.filterwarnings('ignore')
from sklearn.ensemble import HistGradientBoostingClassifier
from scipy.stats import betabinom
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/selector_contexto/"
t0 = time.time()
z0 = np.load(SC + 'rasgos.npz'); i0 = z0['ids']; h0 = [int(hashlib.sha256(i.encode()).hexdigest(), 16) for i in i0]
mit0 = np.array([x % 2 for x in h0]); sub0 = np.array([(x >> 8) % 3 for x in h0]); ENT0 = (mit0 == 0) & (sub0 < 2); CONF0 = (mit0 == 0) & (sub0 == 2)
X0, Y0, Q0 = z0['FD'], z0['YD'].astype(int), z0['QD']
z = np.load(SC + 'rasgos_musique.npz'); ids = z['ids']; NQ = len(ids); X, Y, Q, C, grp, saltos = z['FD'], z['YD'].astype(int), z['QD'], z['TD'].astype(float), z['grp'], z['saltos']
sp = pickle.load(open('mus_split.pkl', 'rb')); ENT = np.zeros(NQ, bool); ENT[sp['ENT']] = True; MED = np.zeros(NQ, bool); MED[sp['MED']] = True
hh = [hashlib.sha256(('ENMIENDA2-' + i).encode()).hexdigest() for i in ids]; cal_ord = np.array(sorted(sp['CONF'], key=lambda i: hh[i])); CONF = np.zeros(NQ, bool); CONF[cal_ord] = True
ini = np.r_[0, np.cumsum(np.bincount(Q, minlength=NQ))]; COMP = np.bincount(Q, weights=C, minlength=NQ); nm = int(MED.sum()); im = np.flatnonzero(MED)
S = {'BM25': X[:, 9].astype(float), 'DENSO': X[:, 12].astype(float)}; S0 = {}
for n, c in (('FUERTE', 17), ('PUENTE', 21)):
    v = HistGradientBoostingClassifier(random_state=0).fit(X0[ENT0[Q0]][:, :c], Y0[ENT0[Q0]]); S['VIEJO-' + n] = v.predict_proba(X[:, :c])[:, 1]; S0[n] = v.predict_proba(X0[:, :c])[:, 1]
    S['NUEVO-' + n] = HistGradientBoostingClassifier(random_state=0).fit(X[ENT[Q]][:, :c], Y[ENT[Q]]).predict_proba(X[:, :c])[:, 1]
print('entrenados %.0f s' % (time.time() - t0))
def porq(s, Y=Y, ini=ini, n=NQ):
    mn = np.full(n, np.inf); pr = np.zeros(n, int)
    for q in range(n):
        a, b = ini[q], ini[q + 1]; sq = s[a:b]; y = Y[a:b] == 1
        if y.any():
            mn[q] = sq[y].min(); o = sorted(range(b - a), key=lambda i: (-sq[i], i)); rk = np.empty(b - a, int); rk[o] = np.arange(1, b - a + 1); pr[q] = rk[y].max()
    return mn, pr
def rangos(s):
    r = np.empty(len(s), int)
    for q in range(NQ):
        a, b = ini[q], ini[q + 1]; o = sorted(range(b - a), key=lambda i: (-s[a + i], i)); rk = np.empty(b - a, int); rk[o] = np.arange(1, b - a + 1); r[a:b] = rk
    return r
coste = lambda sel: np.bincount(Q[sel], weights=C[sel], minlength=NQ)
lim = lambda a, nc: betabinom.ppf(.95, nm, int(math.floor(a * (nc + 1))), nc + 1 - int(math.floor(a * (nc + 1)))) / nm
def tau_de(mncal, a): k = int(math.floor(a * (len(mncal) + 1))); return np.sort(mncal)[k - 1] if k >= 1 else -np.inf
ini0 = np.r_[0, np.cumsum(np.bincount(Q0, minlength=len(i0)))]
print('== A. sin adaptar')
for n in ('FUERTE', 'PUENTE'):
    m0, _ = porq(S0[n], Y0, ini0, len(i0)); s = S['VIEJO-' + n]; mn, pr = porq(s)
    for a in (.02, .05):
        tau = tau_de(m0[CONF0], a); print('  VIEJO-%s alfa %.0f%%: fallos %.1f%% (limite %.1f%%), tokens %.1f%%' % (n, 100 * a, 100 * (mn < tau)[MED].mean(), 100 * lim(a, int(CONF0.sum())), 100 * coste(s >= tau)[MED].sum() / COMP[MED].sum()))
print('== B. recalibrar umbral con n nuevas (VIEJO-PUENTE)')
s = S['VIEJO-PUENTE']; mn, pr = porq(s); rng = np.random.default_rng(0)
for n in (50, 100, 200, 500):
    for a in (.02, .05):
        tau = tau_de(mn[cal_ord[:n]], a); f = (mn < tau)[MED].mean()
        # variabilidad: otras 300 elecciones al azar de n preguntas de calibrar entre las 500
        fs = []; cs = []
        for rep in range(300):
            cc = rng.choice(cal_ord, n, replace=False); t2 = tau_de(mn[cc], a); fs.append((mn < t2)[MED].mean()); cs.append(coste(s >= t2)[MED].sum() / COMP[MED].sum())
        print('  n=%3d alfa %.0f%%: fallos %.1f%% (limite %.1f%%), tokens %.1f%% | otras 300 submuestras: fallos media %.1f%% [min %.1f, max %.1f], P(> limite)=%.3f, tokens media %.1f%%'
              % (n, 100 * a, 100 * f, 100 * lim(a, n), 100 * coste(s >= tau)[MED].sum() / COMP[MED].sum(), 100 * np.mean(fs), 100 * min(fs), 100 * max(fs), np.mean(np.array(fs) > lim(a, n)), 100 * np.mean(cs)))
print('== C. todos, calibrados con las 500'); RES = {}; triv = 0
for n, s in S.items():
    mn, pr = porq(s); r = rangos(s); RES[n] = (s, mn, pr, r)
    for a in (.02, .05):
        tau = tau_de(mn[CONF], a); kk = int(math.ceil((1 - a) * 501)); K = np.sort(pr[CONF])[kk - 1]
        cu = coste(s >= tau); cf = coste(r <= K); RES[n, a] = (cu, cf); L = lim(a, 500); fu = (mn < tau)[MED].mean(); ff = (pr > K)[MED].mean()
        triv += (cu[MED].sum() == COMP[MED].sum()) + (cf[MED].sum() == COMP[MED].sum())
        print('  %-13s alfa %.0f%%: UMBRAL fallos %.1f%% %s tokens %.1f%% | FIJO K=%d fallos %.1f%% %s tokens %.1f%% | limite %.1f%%' % (n, 100 * a, 100 * fu, 'ok' if fu <= L else 'FUERA', 100 * cu[MED].sum() / COMP[MED].sum(), K, 100 * ff, 'ok' if ff <= L else 'FUERA', 100 * cf[MED].sum() / COMP[MED].sum(), 100 * L))
print('  casos triviales (se manda el 100 %% y no puede fallar): %d de 24' % triv)
# remuestreo por grupos (propio, 2000)
ug, gi = np.unique(grp[im], return_inverse=True); rng = np.random.default_rng(42); PESO = np.stack([np.bincount(rng.integers(0, len(ug), len(ug)), minlength=len(ug))[gi] for _ in range(2000)]).astype(float)
PQ = np.stack([np.bincount(rng.integers(0, nm, nm), minlength=nm) for _ in range(2000)]).astype(float)
def razon(c1, c2, P=PESO): a, b = c1[im], c2[im]; q = (P @ a) / (P @ b) - 1; return '%+.1f%% [%+.1f a %+.1f]' % (100 * (a.sum() / b.sum() - 1), *np.percentile(100 * q, [2.5, 97.5]))
print('== E. VIEJO-PUENTE recalibrado frente a NUEVO-PUENTE, UMBRAL: ', ' | '.join('alfa %.0f%%: grupos %s, por pregunta %s' % (100 * a, razon(RES['VIEJO-PUENTE', a][0], RES['NUEVO-PUENTE', a][0]), razon(RES['VIEJO-PUENTE', a][0], RES['NUEVO-PUENTE', a][0], PQ)) for a in (.02, .05)))
print('== 2o salto NUEVO-PUENTE frente a NUEVO-FUERTE, UMBRAL: ', ' | '.join('alfa %.0f%%: %s' % (100 * a, razon(RES['NUEVO-PUENTE', a][0], RES['NUEVO-FUERTE', a][0])) for a in (.02, .05)))
s, mn, pr, r = RES['NUEVO-PUENTE']; tau = tau_de(mn[CONF], .05)
for k in (2, 3, 4): m = MED & (saltos == k); print('  %d saltos: %d preguntas, fallos %.1f%%' % (k, m.sum(), 100 * (mn < tau)[m].mean()))
pickle.dump({n: RES[n] for n in S}, open('mus_res.pkl', 'wb')); print('%.0f s' % (time.time() - t0))
