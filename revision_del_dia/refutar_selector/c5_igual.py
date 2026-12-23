"""A igual fraccion real de fallos: UMBRAL exacto frente a FIJO mezclado con envolvente convexa; IC con reajuste dentro del remuestreo;
y version honesta: ajustar en una mitad de MED y medir en la otra."""
import hashlib, math, numpy as np, pickle, sys, time
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/selector_contexto/"
U = sys.argv[1] if len(sys.argv) > 1 else 'doc'
z = np.load(SC + 'rasgos.npz'); ids = z['ids']; dom = z['dom']; NQ = len(ids)
h = [int(hashlib.sha256(i.encode()).hexdigest(), 16) for i in ids]
mitad = np.array([x % 2 for x in h]); MED = mitad == 1; im = np.flatnonzero(MED); nm = len(im)
QD = z['QD']; TD = z['TD'].astype(float); ini = np.r_[0, np.cumsum(np.bincount(QD, minlength=NQ))]
COMP = np.bincount(QD, weights=TD, minlength=NQ)
if U == 'doc':
    P = np.load(SC + 'puntuaciones_doc.npz'); Y = z['YD'].astype(int); Q = QD; C = TD; ii = ini
    def items(q): a, b = ii[q], ii[q+1]; return a, b
    def coste_orden(q, s):
        a, b = ii[q], ii[q+1]; o = np.array(sorted(range(b - a), key=lambda i: (-s[a + i], i))); return o, np.cumsum(C[a:b][o])
else:
    P = np.load(SC + 'puntuaciones_frase.npz'); Y = z['YS'].astype(int); Q = z['QS']; C = z['TS'].astype(float); DS = z['DS'].astype(int); TT = z['TT'].astype(float)
    ii = np.r_[0, np.cumsum(np.bincount(Q, minlength=NQ))]
    def coste_orden(q, s):
        a, b = ii[q], ii[q+1]; o = np.array(sorted(range(b - a), key=lambda i: (-s[a + i], i))); tt = TT[ini[q]:ini[q+1]]; visto = set(); cc = []; t = 0.
        for i in o:
            d = DS[a + i]
            if d not in visto: visto.add(d); t += tt[d]
            t += C[a + i]; cc.append(t)
        return o, np.array(cc)
t0 = time.time(); res = {}
for n in sys.argv[2:]:
    s = P[n].astype(float); KM = int(np.diff(ii).max())
    mnq = np.full(nm, np.inf); prq = np.zeros(nm, int); CF = np.zeros((nm, KM + 1)); SQ = []; CQ = []
    for j, q in enumerate(im):
        a, b = ii[q], ii[q+1]; o, cc = coste_orden(q, s); so = s[a:b][o]; y = Y[a:b][o] == 1
        if y.any(): mnq[j] = so[y].min(); prq[j] = np.flatnonzero(y).max() + 1
        CF[j, 1:len(cc) + 1] = cc; CF[j, len(cc) + 1:] = cc[-1]; SQ.append(so); CQ.append(np.r_[0., cc])
    comp = COMP[im]
    def c_umb(tau): return np.array([CQ[j][np.searchsorted(-SQ[j], -tau, side='right')] for j in range(nm)])   # manda s>=tau
    def umbral_a_nivel(w, m):
        "tau mas alto con fraccion ponderada de fallos <= m (w = pesos de remuestreo)"
        o = np.argsort(mnq); cw = np.cumsum(w[o]); tot = w.sum(); k = np.searchsorted(cw, m * tot + 1e-9, side='right')   # se permiten fallar los k primeros
        tau = mnq[o][k] if k < nm else np.inf; return tau, cw[k - 1] / tot if k > 0 else 0.
    def fijo_mezcla(w, m):
        tot = w.sum(); f = np.array([(w * (prq > K)).sum() / tot for K in range(KM + 1)]); c = (w[:, None] * CF).sum(0) / (w * comp).sum()
        best = np.inf; par = None
        for i in range(KM + 1):
            if f[i] <= m and c[i] < best: best = c[i]; par = (i, i, 0.)
            for j in range(KM + 1):
                if f[i] <= m < f[j]:
                    lam = (m - f[i]) / (f[j] - f[i]); v = c[i] + lam * (c[j] - c[i])
                    if v < best: best = v; par = (i, j, lam)
        det = min(c[i] for i in range(KM + 1) if f[i] <= m)
        return best, par, det
    w1 = np.ones(nm)
    for m in (.01, .02, .05):
        tau, fu = umbral_a_nivel(w1, m); cu = c_umb(tau).sum() / comp.sum(); cf, par, det = fijo_mezcla(w1, m)
        # remuestreo con reajuste (500 replicas)
        rng = np.random.default_rng(3); qs = []
        for b in range(300):
            w = np.bincount(rng.integers(0, nm, nm), minlength=nm).astype(float); tb, _ = umbral_a_nivel(w, m); cub = (w * c_umb(tb)).sum() / (w * comp).sum(); cfb, _, _ = fijo_mezcla(w, m); qs.append(cub / cfb - 1)
        # version honesta: ajustar en mitad A, medir en mitad B (20 repartos)
        hon = []; fa = []
        for rep in range(20):
            A = np.random.default_rng(100 + rep).random(nm) < .5; wA = A.astype(float); wB = (~A).astype(float)
            tA, _ = umbral_a_nivel(wA, m); _, parA, _ = fijo_mezcla(wA, m); cuB = (wB * c_umb(tA)).sum() / (wB * comp).sum(); fuB = (wB * (mnq < tA)).sum() / wB.sum()
            i, j, lam = parA; cfB = ((1 - lam) * (wB * CF[:, i]).sum() + lam * (wB * CF[:, j]).sum()) / (wB * comp).sum(); ffB = ((1 - lam) * (wB * (prq > i)).sum() + lam * (wB * (prq > j)).sum()) / wB.sum()
            hon.append(cuB / cfB - 1); fa.append((fuB, ffB))
        fa = np.array(fa)
        print('%s %-7s m=%.0f%%: UMBRAL %.1f%% (fallos %.2f%%) | FIJO mezcla optima %.1f%% K=%d/%d lam=%.2f (sin mezcla %.1f%%) | ahorro %+.1f%% IC-reajuste [%+.1f a %+.1f] | fuera de muestra A->B: %+.1f%% (rango %+.1f a %+.1f; fallos U %.2f%% F %.2f%%) | %.0fs'
              % (U, n, 100 * m, 100 * cu, 100 * fu, 100 * cf, par[0], par[1], par[2], 100 * det, 100 * (cu / cf - 1), *np.percentile(100 * np.array(qs), [2.5, 97.5]), 100 * np.mean(hon), 100 * min(hon), 100 * max(hon), 100 * fa[:, 0].mean(), 100 * fa[:, 1].mean(), time.time() - t0), flush=True)
