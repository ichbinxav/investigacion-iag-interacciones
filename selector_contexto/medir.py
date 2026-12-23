"""Enmienda 1: coste a igual garantia. Entrena en 2/3 de la mitad de calibrar, calibra umbrales (conforme) en el otro
tercio y mide en la mitad de medir. Unidades: documentos (principal) y frases (secundario). Uso: medir.py [doc|frase]"""
import hashlib, json, math, sys, warnings
import numpy as np
from scipy.stats import binom
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
warnings.filterwarnings('ignore')
U = sys.argv[1] if len(sys.argv) > 1 else 'doc'
z = np.load('rasgos.npz'); ids = z['ids']; dom = z['dom']; NQ = len(ids); nb, nf, npu = int(z['nbase']), int(z['nfuerte']), int(z['npuente'])
h = [int(hashlib.sha256(i.encode()).hexdigest(), 16) for i in ids]
mitad = np.array([x % 2 for x in h]); sub = np.array([(x >> 8) % 3 for x in h])
ENT = (mitad == 0) & (sub < 2); CONF = (mitad == 0) & (sub == 2); MED = mitad == 1
print('preguntas: entrenar %d, calibrar %d, medir %d' % (ENT.sum(), CONF.sum(), MED.sum()))
FD, YD, TD, QD = z['FD'], z['YD'].astype(int), z['TD'].astype(float), z['QD']
if U == 'doc':
    X, Y, Q, C = FD, YD, QD, TD; cols = dict(CLAS=list(range(nb)), FUERTE=list(range(nf)), PUENTE=list(range(npu)))
    BM, DE = FD[:, 9], FD[:, 12]                              # ya divididos por el mejor de la pregunta
    def coste(sel): return np.bincount(Q[sel], weights=C[sel], minlength=NQ)
else:
    X, Y, Q, C, DS = z['FS'], z['YS'].astype(int), z['QS'], z['TS'].astype(float), z['DS'].astype(int)
    k = X.shape[1]; cols = dict(CLAS=list(range(nb)) + list(range(npu, k - 1)), FUERTE=list(range(nf)) + list(range(npu, k - 1)), PUENTE=list(range(k)))
    BM = X[:, 9]; dsr = X[:, npu + 2]; mx = np.full(NQ, -9.); np.maximum.at(mx, Q, dsr); DE = np.where(mx[Q] > 0, dsr / np.maximum(mx[Q], 1e-9), 0.)
    TT = z['TT'].astype(float); off = np.r_[0, np.cumsum(np.bincount(QD, minlength=NQ))]
    def coste(sel):
        c = np.bincount(Q[sel], weights=C[sel], minlength=NQ); toc = np.zeros(len(TT), bool); toc[off[Q[sel]] + DS[sel]] = True
        return c + np.bincount(QD[toc], weights=TT[toc], minlength=NQ)
COMP = np.bincount(QD, weights=TD, minlength=NQ)            # contexto completo
ent = ENT[Q]; S = {'BM25': BM.astype(float), 'DENSO': DE.astype(float)}
mu, sd = X[ent].mean(0), X[ent].std(0) + 1e-9
S['CLAS'] = LogisticRegression(C=1., max_iter=2000).fit(((X - mu) / sd)[ent][:, cols['CLAS']], Y[ent]).predict_proba(((X - mu) / sd)[:, cols['CLAS']])[:, 1]
for n in ('FUERTE', 'PUENTE'):
    S[n] = HistGradientBoostingClassifier(random_state=0).fit(X[ent][:, cols[n]], Y[ent]).predict_proba(X[:, cols[n]])[:, 1]
# puesto de cada elemento dentro de su pregunta (1 = el mejor), estable
def puestos(s):
    o = np.lexsort((np.arange(len(s)), -s, Q)); r = np.empty(len(s), int); ini = np.r_[0, np.flatnonzero(np.diff(Q[o])) + 1]
    r[o] = np.arange(len(s)) - np.repeat(ini, np.diff(np.r_[ini, len(s)])) + 1; return r
pos = Y == 1; tiene = np.bincount(Q[pos], minlength=NQ) > 0
rng = np.random.default_rng(20261223); im = np.flatnonzero(MED); BOO = rng.integers(0, len(im), (10000, len(im)))
ALF = (.01, .02, .05, .10); RES = {}
print('\n%-7s %-6s %5s | %7s %14s | %9s %8s' % ('buscador', 'regla', 'alfa', 'fallos', '(limite 95 %)', 'tokens', 'del total'))
viol = 0
for n, s in S.items():
    r = puestos(s); mn = np.full(NQ, np.inf); np.minimum.at(mn, Q[pos], s[pos]); pr = np.zeros(NQ); np.maximum.at(pr, Q[pos], r[pos])
    nc = int(CONF.sum())
    for a in ALF:
        k = int(math.floor(a * (nc + 1))); v = np.sort(mn[CONF])
        tau = v[k - 1] if k >= 1 else -np.inf                              # UMBRAL: deja fuera como mucho k de nc+1
        kk = int(math.ceil((1 - a) * (nc + 1))); w = np.sort(pr[CONF]); K = w[kk - 1] if kk <= nc else np.inf   # FIJO
        for regla, sel in (('UMBRAL', s >= tau), ('FIJO', r <= K)):
            fuera = np.bincount(Q[pos & ~sel], minlength=NQ) > 0; f = int(fuera[MED].sum()); nm = int(MED.sum())
            lim = int(binom.ppf(.95, nm, a)); c = coste(sel); viol += (f > lim) if U == 'doc' else 0
            RES[n, regla, a] = (c, fuera)
            print('%-7s %-6s %4.0f%% | %6.2f%% %14s | %9.0f %7.1f%%' % (n, regla, 100 * a, 100 * f / nm, '<= %.2f%% %s' % (100 * lim / nm, 'ok' if f <= lim else 'FUERA'), c[MED].mean(), 100 * c[MED].sum() / COMP[MED].sum()))
print('\ncasos por encima del limite: %d de %d' % (viol, len(S) * 2 * len(ALF)))
print('\nAhorro de UMBRAL frente a FIJO (mismo buscador, misma garantia), tokens en la mitad de medir [IC95]:')
for n in S:
    for a in ALF:
        u, f = RES[n, 'UMBRAL', a][0][im], RES[n, 'FIJO', a][0][im]; q = u[BOO].sum(1) / f[BOO].sum(1) - 1
        print('  %-7s alfa %2.0f%%: %+6.1f%% [%+6.1f a %+6.1f]' % (n, 100 * a, 100 * (u.sum() / f.sum() - 1), *np.percentile(100 * q, [2.5, 97.5])))
print('\nPUENTE frente a FUERTE con UMBRAL:')
for a in ALF:
    u, f = RES['PUENTE', 'UMBRAL', a][0][im], RES['FUERTE', 'UMBRAL', a][0][im]; q = u[BOO].sum(1) / f[BOO].sum(1) - 1
    print('  alfa %2.0f%%: %+6.1f%% [%+6.1f a %+6.1f]' % (100 * a, 100 * (u.sum() / f.sum() - 1), *np.percentile(100 * q, [2.5, 97.5])))
print('\nPor banco, PUENTE con UMBRAL a alfa 2 %:')
for d in sorted(set(dom)):
    m = MED & (dom == d); c, fu = RES['PUENTE', 'UMBRAL', .02]; cf = RES['PUENTE', 'FIJO', .02][0]
    print('  %-5s %4d preguntas: fallos %.2f%%, tokens %.1f%% del total; FIJO %.1f%%' % (d, m.sum(), 100 * fu[m].mean(), 100 * c[m].sum() / COMP[m].sum(), 100 * cf[m].sum() / COMP[m].sum()))
np.savez_compressed(f'medida_{U}.npz', **{f'{n}|{r}|{a}': np.c_[v[0], v[1]] for (n, r, a), v in RES.items()}, MED=MED, COMP=COMP)

# ===================== POSTERIOR (no estaba en la enmienda; descriptivo) =====================
print('\n\n== POSTERIOR 1. Limite correcto: cuenta tambien el azar de las %d preguntas de calibrar (beta-binomial, 95 %%)' % int(CONF.sum()))
rg = np.random.default_rng(7); nc = int(CONF.sum()); nm = int(MED.sum()); v2 = 0; tot = 0
for a in ALF:
    k = int(math.floor(a * (nc + 1))); p = rg.beta(max(k, 1e-9), nc + 1 - k, 200000) if k >= 1 else np.zeros(200000)
    lim = np.percentile(rg.binomial(nm, p), 95)
    fs = {(n, r): int(RES[n, r, a][1][MED].sum()) for n in S for r in ('UMBRAL', 'FIJO')}
    mal = [f'{n}-{r}' for (n, r), f in fs.items() if f > lim]; v2 += len(mal); tot += len(fs)
    print('  alfa %2.0f%%: limite %.2f%%; por encima: %s' % (100 * a, 100 * lim / nm, mal or 'ninguno'))
print('  casos por encima del limite correcto: %d de %d' % (v2, tot))
print('\n== POSTERIOR 2. A igual fraccion REAL de fallos en la mitad de medir (las dos reglas ajustadas ahi; FIJO puede mezclar k y k+1)')
def frontera_umbral(s):
    mn = np.full(NQ, np.inf); np.minimum.at(mn, Q[pos], s[pos]); out = []
    for tau in np.unique(np.quantile(mn[MED & tiene], np.linspace(0, .3, 121))):
        sel = s >= tau; fu = (mn < tau)[MED].mean(); out.append((fu, coste(sel)[MED].sum() / COMP[MED].sum()))
    return sorted(out)
def frontera_fijo(s):
    r = puestos(s); pr = np.zeros(NQ); np.maximum.at(pr, Q[pos], r[pos])
    return sorted(((pr > K)[MED].mean(), coste(r <= K)[MED].sum() / COMP[MED].sum()) for K in range(1, int(r.max()) + 1))
def a_nivel(F, m, mezcla):
    ok = [(f, c) for f, c in F if f <= m]; mal = [(f, c) for f, c in F if f > m]
    if not ok: return float('nan')
    f0, c0 = min(ok, key=lambda x: x[1])
    if not mezcla or not mal: return c0
    best = c0
    for f1, c1 in mal:                      # mezcla al azar de dos tamanos para clavar el nivel
        if c1 < c0: w = (m - f0) / (f1 - f0); best = min(best, c0 + w * (c1 - c0))
    return best
print('  %-7s %6s | %8s %8s | %s' % ('buscador', 'fallos', 'UMBRAL', 'FIJO', 'ahorro de UMBRAL'))
for n in S:
    FU, FF = frontera_umbral(S[n]), frontera_fijo(S[n])
    for m in (.01, .02, .05):
        u, f = a_nivel(FU, m, False), a_nivel(FF, m, True)
        print('  %-7s %5.0f%% | %7.1f%% %7.1f%% | %+.1f%%' % (n, 100 * m, 100 * u, 100 * f, 100 * (u / f - 1)))
np.savez_compressed(f'puntuaciones_{U}.npz', **{n: s.astype(np.float32) for n, s in S.items()})
