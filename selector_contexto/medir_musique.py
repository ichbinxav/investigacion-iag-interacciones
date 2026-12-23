"""Enmienda 2: el selector en MuSiQue. VIEJO = buscador entrenado en HotpotQA+2Wiki (mismo codigo que medir.py);
NUEVO = entrenado en 1.000 preguntas de MuSiQue. Calibracion conforme. Intervalos por grupos de preguntas."""
import hashlib, math, warnings, sys
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
warnings.filterwarnings('ignore')
# ---------- bancos viejos: se rehace el entrenamiento de medir.py y se comprueba que da las mismas puntuaciones
z0 = np.load('rasgos.npz'); i0 = z0['ids']; h0 = [int(hashlib.sha256(i.encode()).hexdigest(), 16) for i in i0]
mit0 = np.array([x % 2 for x in h0]); sub0 = np.array([(x >> 8) % 3 for x in h0]); ENT0 = (mit0 == 0) & (sub0 < 2); CONF0 = (mit0 == 0) & (sub0 == 2)
X0, Y0, Q0 = z0['FD'], z0['YD'].astype(int), z0['QD']; nf, npu = int(z0['nfuerte']), int(z0['npuente']); COLS = dict(FUERTE=list(range(nf)), PUENTE=list(range(npu)))
VIEJO = {n: HistGradientBoostingClassifier(random_state=0).fit(X0[ENT0[Q0]][:, c], Y0[ENT0[Q0]]) for n, c in COLS.items()}
ref = np.load('puntuaciones_doc.npz')
for n, c in COLS.items(): print('comprobacion: %s viejo repite sus puntuaciones, diferencia maxima %.1e' % (n, np.abs(VIEJO[n].predict_proba(X0[:, c])[:, 1] - ref[n]).max()))
# ---------- MuSiQue
z = np.load('rasgos_musique.npz'); ids = z['ids']; NQ = len(ids); X, Y, Q, C = z['FD'], z['YD'].astype(int), z['QD'], z['TD'].astype(float); grp = z['grp']; saltos = z['saltos']
hh = [hashlib.sha256(('ENMIENDA2-' + i).encode()).hexdigest() for i in ids]; par = np.array([int(x, 16) % 2 for x in hh])
MED = par == 1; apr = np.flatnonzero(par == 0)[np.argsort([hh[i] for i in np.flatnonzero(par == 0)])]
ENT = np.zeros(NQ, bool); ENT[apr[:1000]] = True; CONF = np.zeros(NQ, bool); CONF[apr[1000:1500]] = True; cal_ord = apr[1000:1500]
print('MuSiQue: entrenar %d, calibrar %d, medir %d | parrafos por pregunta %.1f, necesarios %.2f | saltos %s' % (ENT.sum(), CONF.sum(), MED.sum(), len(Q) / NQ, Y.sum() / NQ, np.bincount(saltos)[2:].tolist()))
COMP = np.bincount(Q, weights=C, minlength=NQ); coste = lambda sel: np.bincount(Q[sel], weights=C[sel], minlength=NQ); pos = Y == 1
S = {'BM25': X[:, 9].astype(float), 'DENSO': X[:, 12].astype(float)}
for n, c in COLS.items():
    S['VIEJO-' + n] = VIEJO[n].predict_proba(X[:, c])[:, 1]
    S['NUEVO-' + n] = HistGradientBoostingClassifier(random_state=0).fit(X[ENT[Q]][:, c], Y[ENT[Q]]).predict_proba(X[:, c])[:, 1]
def puestos(s, Q=Q):
    o = np.lexsort((np.arange(len(s)), -s, Q)); r = np.empty(len(s), int); ini = np.r_[0, np.flatnonzero(np.diff(Q[o])) + 1]
    r[o] = np.arange(len(s)) - np.repeat(ini, np.diff(np.r_[ini, len(s)])) + 1; return r
def minimo(s): m = np.full(NQ, np.inf); np.minimum.at(m, Q[pos], s[pos]); return m
def peor(r): p = np.zeros(NQ); np.maximum.at(p, Q[pos], r[pos]); return p
im = np.flatnonzero(MED); gm = grp[im]; ug, gi = np.unique(gm, return_inverse=True); rng = np.random.default_rng(20261223)
PESO = np.zeros((2000, len(im)), np.int16)                      # remuestreo por grupos: cuantas veces entra cada pregunta
for b in range(2000): PESO[b] = np.bincount(rng.integers(0, len(ug), len(ug)), minlength=len(ug))[gi]
def limite(a, nc, nm):
    k = int(math.floor(a * (nc + 1))); g = np.random.default_rng(7)
    return np.percentile(g.binomial(nm, g.beta(k, nc + 1 - k, 100000)), 95) / nm if k >= 1 else 0.
def umbral(mn_cal, a): k = int(math.floor(a * (len(mn_cal) + 1))); return np.sort(mn_cal)[k - 1] if k >= 1 else -np.inf
def kfijo(pr_cal, a): kk = int(math.ceil((1 - a) * (len(pr_cal) + 1))); return np.sort(pr_cal)[kk - 1] if kk <= len(pr_cal) else np.inf
def mide(sel): fu = np.bincount(Q[pos & ~sel], minlength=NQ) > 0; return fu, coste(sel)
ALF = (.02, .05); nm = int(MED.sum()); RES = {}
print('\n== A. SIN ADAPTAR: buscador viejo y umbral viejo (calibrado en los bancos anteriores)')
pos0 = Y0 == 1
for n in COLS:
    s0 = ref[n].astype(float); m0 = np.full(len(i0), np.inf); np.minimum.at(m0, Q0[pos0], s0[pos0]); s = S['VIEJO-' + n]
    for a in ALF:
        fu, c = mide(s >= umbral(m0[CONF0], a)); print('  VIEJO-%-7s alfa %.0f%%: fallos reales %.1f%% (limite %.1f%%), tokens %.1f%% del total' % (n, 100 * a, 100 * fu[MED].mean(), 100 * limite(a, int(CONF0.sum()), nm), 100 * c[MED].sum() / COMP[MED].sum()))
print('\n== B. READAPTAR SOLO EL UMBRAL con n preguntas nuevas (buscador viejo PUENTE, regla UMBRAL)')
s = S['VIEJO-PUENTE']; mn = minimo(s)
for n in (50, 100, 200, 500):
    for a in ALF:
        fu, c = mide(s >= umbral(mn[cal_ord[:n]], a)); RES['B', n, a] = (fu, c)
        print('  n=%3d alfa %.0f%%: fallos %.1f%% (limite %.1f%%) %s, tokens %.1f%%' % (n, 100 * a, 100 * fu[MED].mean(), 100 * limite(a, n, nm), 'ok' if fu[MED].mean() <= limite(a, n, nm) else 'FUERA', 100 * c[MED].sum() / COMP[MED].sum()))
print('\n== C. TODOS LOS BUSCADORES, calibrados con las 500 nuevas')
print('  %-13s %-6s %5s | %7s %9s | %8s' % ('buscador', 'regla', 'alfa', 'fallos', 'limite', 'tokens'))
for n, s in S.items():
    r = puestos(s); mn = minimo(s); pr = peor(r)
    for a in ALF:
        for regla, sel in (('UMBRAL', s >= umbral(mn[CONF], a)), ('FIJO', r <= kfijo(pr[CONF], a))):
            fu, c = mide(sel); RES[n, regla, a] = (fu, c); L = limite(a, 500, nm)
            print('  %-13s %-6s %4.0f%% | %6.1f%% %8s | %7.1f%%' % (n, regla, 100 * a, 100 * fu[MED].mean(), '%.1f%% %s' % (100 * L, 'ok' if fu[MED].mean() <= L else 'FUERA'), 100 * c[MED].sum() / COMP[MED].sum()))
def razon(c1, c2):
    a, b = c1[im].astype(float), c2[im].astype(float); q = (PESO @ a) / (PESO @ b) - 1
    return '%+.1f%% [%+.1f a %+.1f]' % (100 * (a.sum() / b.sum() - 1), *np.percentile(100 * q, [2.5, 97.5]))
print('\n== D. A IGUAL FRACCION REAL DE FALLOS (5 %): UMBRAL frente a FIJO mezclado, ajustados en la mitad de medir')
for n in ('NUEVO-PUENTE', 'NUEVO-FUERTE', 'VIEJO-PUENTE', 'DENSO'):
    s = S[n]; r = puestos(s); mn = minimo(s); pr = peor(r); m = .05
    tau = np.sort(mn[MED])[int(math.floor(m * nm))]; su = s >= tau; fu_u = (mn < tau)[MED].mean()       # UMBRAL clavado al 5 % real
    Ks = sorted({int(k) for k in pr[MED]}); f = {K: (pr > K)[MED].mean() for K in range(1, int(r.max()) + 1)}
    K1 = min(K for K in f if f[K] <= m); K0 = K1 - 1
    if K0 >= 1 and f[K0] > m:
        w = (m - f[K1]) / (f[K0] - f[K1]); u = np.random.default_rng(11).random(NQ) < w; sf = np.where(u[Q], r <= K0, r <= K1)   # mezcla k y k+1 al azar por pregunta
    else: sf = r <= K1; w = 0
    print('  %-13s UMBRAL %.1f%% de tokens (fallos %.1f%%) | FIJO mezclado k=%d/%d %.1f%% (fallos %.1f%%) | UMBRAL frente a el: %s'
          % (n, 100 * coste(su)[MED].sum() / COMP[MED].sum(), 100 * fu_u, K0, K1, 100 * coste(sf)[MED].sum() / COMP[MED].sum(), 100 * (np.bincount(Q[pos & ~sf], minlength=NQ) > 0)[MED].mean(), razon(coste(su), coste(sf))))
print('\n== E. LO APRENDIDO SE REUTILIZA? VIEJO-PUENTE recalibrado con 500 frente a NUEVO-PUENTE, UMBRAL')
for a in ALF: print('  alfa %.0f%%: el viejo manda %s respecto al nuevo' % (100 * a, razon(RES['VIEJO-PUENTE', 'UMBRAL', a][1], RES['NUEVO-PUENTE', 'UMBRAL', a][1])))
print('\n== Segundo salto: NUEVO-PUENTE frente a NUEVO-FUERTE, UMBRAL')
for a in ALF: print('  alfa %.0f%%: %s' % (100 * a, razon(RES['NUEVO-PUENTE', 'UMBRAL', a][1], RES['NUEVO-FUERTE', 'UMBRAL', a][1])))
print('\n== Por numero de saltos, NUEVO-PUENTE UMBRAL alfa 5 % (descriptivo)')
fu, c = RES['NUEVO-PUENTE', 'UMBRAL', .05]
for k in (2, 3, 4):
    m = MED & (saltos == k); print('  %d saltos: %4d preguntas, fallos %.1f%%, tokens %.1f%%' % (k, m.sum(), 100 * fu[m].mean(), 100 * c[m].sum() / COMP[m].sum()))
