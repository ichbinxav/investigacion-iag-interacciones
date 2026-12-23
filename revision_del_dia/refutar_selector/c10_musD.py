import numpy as np, pickle, time, sys
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/selector_contexto/"
z = np.load(SC + 'rasgos_musique.npz'); NQ = len(z['ids']); Y, Q, C, grp = z['YD'].astype(int), z['QD'], z['TD'].astype(float), z['grp']
sp = pickle.load(open('mus_split.pkl', 'rb')); im = np.array(sp['MED']); nm = len(im); ini = np.r_[0, np.cumsum(np.bincount(Q, minlength=NQ))]; COMP = np.bincount(Q, weights=C, minlength=NQ); comp = COMP[im]
RES = pickle.load(open('mus_res.pkl', 'rb')); ug, gi = np.unique(grp[im], return_inverse=True); t0 = time.time()
for n in sys.argv[1:]:
    s, mn, pr, r = RES[n]; KM = 20; mnq = mn[im]; prq = pr[im]; CF = np.zeros((nm, KM + 1)); SQ = []; CQ = []
    for j, q in enumerate(im):
        a, b = ini[q], ini[q + 1]; o = np.argsort(r[a:b]); cc = np.cumsum(C[a:b][o]); CF[j, 1:len(cc) + 1] = cc; CF[j, len(cc) + 1:] = cc[-1]; SQ.append(s[a:b][o]); CQ.append(np.r_[0., cc])
    def c_umb(tau): return np.array([CQ[j][np.searchsorted(-SQ[j], -tau, side='right')] for j in range(nm)])
    def umbral_a_nivel(w, m):
        o = np.argsort(mnq); cw = np.cumsum(w[o]); tot = w.sum(); k = np.searchsorted(cw, m * tot + 1e-9, side='right'); return (mnq[o][k] if k < nm else np.inf), (cw[k - 1] / tot if k > 0 else 0.)
    def fijo_mezcla(w, m, adyacente=False):
        tot = w.sum(); f = np.array([(w * (prq > K)).sum() / tot for K in range(KM + 1)]); c = (w[:, None] * CF).sum(0) / (w * comp).sum(); best = np.inf; par = None
        for i in range(KM + 1):
            if f[i] <= m and c[i] < best: best = c[i]; par = (i, i, 0.)
            for j in ([i - 1] if adyacente and i > 0 else range(KM + 1)):
                if f[i] <= m < f[j]:
                    lam = (m - f[i]) / (f[j] - f[i]); v = c[i] + lam * (c[j] - c[i])
                    if v < best: best = v; par = (i, j, lam)
        return best, par
    for m in (.02, .05):
        w1 = np.ones(nm); tau, fu = umbral_a_nivel(w1, m); cu = c_umb(tau).sum() / comp.sum(); cf, par = fijo_mezcla(w1, m); cfa, para = fijo_mezcla(w1, m, True)
        rng = np.random.default_rng(3); fijo_q = []; refit = []
        cu_fix = c_umb(tau); i_, j_, lam = para; cf_fix = (1 - lam) * CF[:, i_] + lam * CF[:, j_]
        for b in range(300):
            w = np.bincount(rng.integers(0, len(ug), len(ug)), minlength=len(ug))[gi].astype(float)
            fijo_q.append((w * cu_fix).sum() / (w * cf_fix).sum() - 1)
            tb, _ = umbral_a_nivel(w, m); cfb, _ = fijo_mezcla(w, m); refit.append((w * c_umb(tb)).sum() / (w * comp).sum() / cfb - 1)
        print('%-13s m=%.0f%%: UMBRAL %.1f%% (fallos %.2f%%) | FIJO mezcla esperada K=%d/%d lam=%.2f -> %.1f%% (envolvente optima %.1f%%, K=%d/%d) | UMBRAL frente a el: %+.1f%% | IC grupos sin reajustar [%+.1f a %+.1f] | IC grupos reajustando [%+.1f a %+.1f] | %.0fs'
              % (n, 100 * m, 100 * cu, 100 * fu, para[0], para[1], para[2], 100 * cfa, 100 * cf, par[0], par[1], 100 * (cu / cfa - 1), *np.percentile(100 * np.array(fijo_q), [2.5, 97.5]), *np.percentile(100 * np.array(refit), [2.5, 97.5]), time.time() - t0), flush=True)
