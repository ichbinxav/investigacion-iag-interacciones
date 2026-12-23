import hashlib, math, numpy as np, sys, time
from scipy.stats import betabinom, binom
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/selector_contexto/"
z = np.load(SC + 'rasgos.npz'); ids = z['ids']; dom = z['dom']; NQ = len(ids)
FD, YD, TD, QD = z['FD'], z['YD'].astype(int), z['TD'].astype(float), z['QD']
P = np.load(SC + 'puntuaciones_doc.npz')
h = [int(hashlib.sha256(i.encode()).hexdigest(), 16) for i in ids]
mitad = np.array([x % 2 for x in h]); sub = np.array([(x >> 8) % 3 for x in h])
ENT = (mitad == 0) & (sub < 2); CONF = (mitad == 0) & (sub == 2); MED = mitad == 1
ini = np.r_[0, np.cumsum(np.bincount(QD, minlength=NQ))]
# comprobar que BM25 y DENSO guardados son las columnas 9 y 12
print('BM25==col9', np.abs(P['BM25'] - FD[:, 9]).max(), 'DENSO==col12', np.abs(P['DENSO'] - FD[:, 12]).max())
COMP = np.array([TD[ini[q]:ini[q+1]].sum() for q in range(NQ)])
def porq(s):
    "por pregunta, a mi manera: minimo de puntuacion de los necesarios y peor puesto (empates por posicion)"
    mn = np.full(NQ, np.inf); pr = np.zeros(NQ, int); costes = []
    for q in range(NQ):
        a, b = ini[q], ini[q+1]; sq = s[a:b]; y = YD[a:b] == 1; t = TD[a:b]
        o = sorted(range(b - a), key=lambda i: (-sq[i], i)); rk = np.empty(b - a, int); rk[o] = np.arange(1, b - a + 1)
        if y.any(): mn[q] = sq[y].min(); pr[q] = rk[y].max()
        # coste acumulado por puesto (FIJO k) y orden para UMBRAL
        costes.append((sq, t, rk))
    return mn, pr, costes
def c_umbral(costes, tau): return np.array([t[sq >= tau].sum() for sq, t, rk in costes])
def c_fijo(costes, K): return np.array([t[rk <= K].sum() for sq, t, rk in costes])
nc, nm = int(CONF.sum()), int(MED.sum()); ALF = (.01, .02, .05, .10)
print('nc', nc, 'nm', nm)
OUT = {}
print('buscador regla alfa | k/K tau | fallos% | tokens% | lim binom | lim betabin exacto')
for n in ('BM25', 'DENSO', 'CLAS', 'FUERTE', 'PUENTE'):
    s = P[n].astype(float); mn, pr, costes = porq(s); OUT[n] = (s, mn, pr, costes)
    for a in ALF:
        k = int(math.floor(a * (nc + 1))); tau = np.sort(mn[CONF])[k - 1]
        kk = int(math.ceil((1 - a) * (nc + 1))); K = np.sort(pr[CONF])[kk - 1]
        fu = (mn < tau); ff = (pr > K); cu = c_umbral(costes, tau); cf = c_fijo(costes, K)
        lb = binom.ppf(.95, nm, a); lbb = betabinom.ppf(.95, nm, k, nc + 1 - k)
        OUT[n, a] = (fu, ff, cu, cf, tau, K)
        print('%-7s UMBRAL %3.0f%% | k=%d tau=%.4f | %5.2f%% (%d) | %5.1f%% | %.2f%% | %.2f%%' % (n, 100*a, k, tau, 100*fu[MED].mean(), fu[MED].sum(), 100*cu[MED].sum()/COMP[MED].sum(), 100*lb/nm, 100*lbb/nm))
        print('%-7s FIJO   %3.0f%% | K=%d          | %5.2f%% (%d) | %5.1f%% | cal: fallos %.2f%% umbral, %.2f%% fijo' % (n, 100*a, K, 100*ff[MED].mean(), ff[MED].sum(), 100*cf[MED].sum()/COMP[MED].sum(), 100*fu[CONF].mean(), 100*ff[CONF].mean()))
# comparar con medida_doc.npz
M = np.load(SC + 'medida_doc.npz'); mx = 0
for n in ('BM25', 'DENSO', 'CLAS', 'FUERTE', 'PUENTE'):
    for a in ALF:
        fu, ff, cu, cf, tau, K = OUT[n, a]
        for regla, f_, c_ in (('UMBRAL', fu, cu), ('FIJO', ff, cf)):
            v = M[f'{n}|{regla}|{a}']; mx = max(mx, np.abs(v[:, 0] - c_).max(), np.abs(v[:, 1] - f_).max())
print('diferencia maxima con medida_doc.npz (coste y fallo por pregunta):', mx, '| MED igual', (M['MED'] == MED).all(), '| COMP', np.abs(M['COMP'] - COMP).max())
# por banco
for d in ('hot', 'wiki'):
    m = MED & (dom == d); fu, ff, cu, cf, tau, K = OUT['PUENTE', .02]
    print(d, m.sum(), 'PUENTE UMBRAL 2%%: fallos %.2f%% tokens %.1f%% | FIJO fallos %.2f%% tokens %.1f%%' % (100*fu[m].mean(), 100*cu[m].sum()/COMP[m].sum(), 100*ff[m].mean(), 100*cf[m].sum()/COMP[m].sum()))
    for a in (.01, .05, .10):
        fu, ff, cu, cf, tau, K = OUT['PUENTE', a]; print('    alfa %.0f%%: UMBRAL fallos %.2f%% | FIJO %.2f%%' % (100*a, 100*fu[m].mean(), 100*ff[m].mean()))
# bootstrap propio (2000) del ahorro UMBRAL vs FIJO y PUENTE vs FUERTE a alfa 2%
rng = np.random.default_rng(1); im = np.flatnonzero(MED); B = rng.integers(0, len(im), (2000, len(im)))
def ic(u, f): q = u[im][B].sum(1) / f[im][B].sum(1) - 1; return 100*(u[im].sum()/f[im].sum()-1), *np.percentile(100*q, [2.5, 97.5])
for n in ('DENSO', 'CLAS', 'FUERTE', 'PUENTE'):
    for a in ALF: print('ahorro UMBRAL/FIJO %-7s %3.0f%%: %+.1f [%+.1f a %+.1f]' % (n, 100*a, *ic(OUT[n, a][2], OUT[n, a][3])))
for a in ALF: print('PUENTE/FUERTE UMBRAL %3.0f%%: %+.1f [%+.1f a %+.1f]' % (100*a, *ic(OUT['PUENTE', a][2], OUT['FUERTE', a][2])))
import pickle; pickle.dump({n: OUT[n][1:3] for n in ('BM25', 'DENSO', 'CLAS', 'FUERTE', 'PUENTE')}, open('mnpr.pkl', 'wb'))
