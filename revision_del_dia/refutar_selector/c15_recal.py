"""Cuanto se mueve el 'ahorro de UMBRAL frente a FIJO' y 'PUENTE frente a FUERTE' si cambian las 539 preguntas de calibrar (re-reparto CONF/MED)."""
import hashlib, math, numpy as np
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/selector_contexto/"
z = np.load(SC + 'rasgos.npz'); ids = z['ids']; NQ = len(ids); Y, TD, Q = z['YD'].astype(int), z['TD'].astype(float), z['QD']; P = np.load(SC + 'puntuaciones_doc.npz')
h = [int(hashlib.sha256(i.encode()).hexdigest(), 16) for i in ids]; mitad = np.array([x % 2 for x in h]); sub = np.array([(x >> 8) % 3 for x in h]); CONF = (mitad == 0) & (sub == 2); MED = mitad == 1
ini = np.r_[0, np.cumsum(np.bincount(Q, minlength=NQ))]; pool = np.flatnonzero(CONF | MED); nc = int(CONF.sum()); COMP = np.bincount(Q, weights=TD, minlength=NQ)
D = {}
for n in ('FUERTE', 'PUENTE'):
    s = P[n].astype(float); mn = np.full(NQ, np.inf); pr = np.zeros(NQ, int); CF = np.zeros((NQ, 11)); SS = np.full((NQ, 10), -1.)
    for q in range(NQ):
        a, b = ini[q], ini[q + 1]; o = np.array(sorted(range(b - a), key=lambda i: (-s[a + i], i))); so = s[a:b][o]; y = Y[a:b][o] == 1; cc = np.cumsum(TD[a:b][o])
        mn[q] = so[y].min(); pr[q] = np.flatnonzero(y).max() + 1; CF[q, 1:b - a + 1] = cc; CF[q, b - a + 1:] = cc[-1]; SS[q, :b - a] = so
    D[n] = (mn, pr, CF, SS)
def cu(n, tau, idx): mn, pr, CF, SS = D[n]; k = (SS[idx] >= tau).sum(1); return CF[idx, k]
rng = np.random.default_rng(9); out = {a: [] for a in (.01, .02, .05, .10)}
for rep in range(600):
    p = rng.permutation(pool) if rep else np.r_[np.flatnonzero(CONF), np.flatnonzero(MED)]; cal, med = p[:nc], p[nc:]
    for a in out:
        k = int(math.floor(a * (nc + 1))); kk = int(math.ceil((1 - a) * (nc + 1))); r = {}
        for n in D:
            mn, pr, CF, SS = D[n]; tau = np.sort(mn[cal])[k - 1]; K = int(np.sort(pr[cal])[kk - 1]); r[n] = (cu(n, tau, med).sum(), CF[med, K].sum(), (mn[med] < tau).mean(), (pr[med] > K).mean(), K)
        out[a].append((r['PUENTE'][0] / r['PUENTE'][1] - 1, r['PUENTE'][0] / r['FUERTE'][0] - 1, r['PUENTE'][0] / COMP[med].sum(), r['PUENTE'][4], r['PUENTE'][2], r['PUENTE'][3]))
for a, v in out.items():
    v = np.array(v); o = v[0]; w = v[1:]
    print('alfa %2.0f%%: publicado UMBRAL/FIJO %+.1f%%, PUENTE/FUERTE %+.1f%%, tokens %.1f%% (K=%d) | al cambiar las de calibrar: UMBRAL/FIJO mediana %+.1f%% [2.5-97.5: %+.1f a %+.1f], P(ahorro>=15%%)=%.2f, P(ahorro<=0)=%.3f | PUENTE/FUERTE [%+.1f a %+.1f] | tokens UMBRAL [%.1f a %.1f]%% | K de FIJO: %s | fallos reales UMBRAL media %.2f%%, FIJO media %.2f%%'
          % (100 * a, 100 * o[0], 100 * o[1], 100 * o[2], o[3], 100 * np.median(w[:, 0]), *np.percentile(100 * w[:, 0], [2.5, 97.5]), (w[:, 0] <= -.15).mean(), (w[:, 0] >= 0).mean(), *np.percentile(100 * w[:, 1], [2.5, 97.5]), *np.percentile(100 * w[:, 2], [2.5, 97.5]),
             dict(sorted({int(k): int(c) for k, c in zip(*np.unique(w[:, 3], return_counts=True))}.items())), 100 * w[:, 4].mean(), 100 * w[:, 5].mean()))
