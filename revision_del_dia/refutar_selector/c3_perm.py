import hashlib, math, numpy as np, pickle
from scipy.stats import betabinom, binom, hypergeom
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/selector_contexto/"
z = np.load(SC + 'rasgos.npz'); ids = z['ids']; dom = z['dom']; NQ = len(ids)
h = [int(hashlib.sha256(i.encode()).hexdigest(), 16) for i in ids]
mitad = np.array([x % 2 for x in h]); sub = np.array([(x >> 8) % 3 for x in h])
ENT = (mitad == 0) & (sub < 2); CONF = (mitad == 0) & (sub == 2); MED = mitad == 1
for nom, M in (('ENT', ENT), ('CONF', CONF), ('MED', MED)): print(nom, M.sum(), 'hot %.3f' % (dom[M] == 'hot').mean())
D = pickle.load(open('mnpr.pkl', 'rb')); nc, nm = int(CONF.sum()), int(MED.sum()); ALF = (.01, .02, .05, .10)
pool = np.flatnonzero(CONF | MED); rng = np.random.default_rng(5); NP = 4000
def casos(cal, med):
    out = {}
    for n, (mn, pr) in D.items():
        v = np.sort(mn[cal]); w = np.sort(pr[cal])
        for a in ALF:
            k = int(math.floor(a * (nc + 1))); kk = int(math.ceil((1 - a) * (nc + 1)))
            out[n, 'UMBRAL', a] = int((mn[med] < v[k - 1]).sum()); out[n, 'FIJO', a] = int((pr[med] > w[kk - 1]).sum())
    return out
obs = casos(np.flatnonzero(CONF), np.flatnonzero(MED))
LB = {a: binom.ppf(.95, nm, a) for a in ALF}; LBB = {a: betabinom.ppf(.95, nm, int(math.floor(a * (nc + 1))), nc + 1 - int(math.floor(a * (nc + 1)))) for a in ALF}
print('obs sobre binomial:', sum(v > LB[k[2]] for k, v in obs.items()), '| sobre beta-binomial exacto:', sum(v > LBB[k[2]] for k, v in obs.items()), [k for k, v in obs.items() if v > LBB[k[2]]])
ge = {k: 0 for k in obs}; nb = []; nbb = []; cov = {k: [] for k in obs}
for b in range(NP):
    p = rng.permutation(pool); c = casos(p[:nc], p[nc:])
    for k in obs: ge[k] += c[k] >= obs[k]; cov[k].append(c[k])
    nb.append(sum(v > LB[k[2]] for k, v in c.items())); nbb.append(sum(v > LBB[k[2]] for k, v in c.items()))
nb = np.array(nb); nbb = np.array(nbb)
print('PERMUTACION (re-reparto al azar de CONF+MED, %d veces):' % NP)
print('  casos de 40 sobre el limite binomial registrado: media %.2f, P(>2)=%.3f, P(>=8)=%.3f' % (nb.mean(), (nb > 2).mean(), (nb >= 8).mean()))
print('  casos de 40 sobre el limite beta-binomial: media %.2f, P(>=2)=%.3f, P(>2)=%.3f' % (nbb.mean(), (nbb >= 2).mean(), (nbb > 2).mean()))
print('  p por caso (P de fallos >= observado) y cobertura media de la garantia:')
for k in obs:
    c = np.array(cov[k]); print('   %-7s %-6s %3.0f%%: obs %4d (%.2f%%) p=%.3f | media perm %.2f%% | P(perm > lim bb)=%.3f' % (k[0], k[1], 100*k[2], obs[k], 100*obs[k]/nm, ge[k]/NP, 100*c.mean()/nm, (c > LBB[k[2]]).mean()))
# caso concreto FUERTE FIJO K=9
mn, pr = D['FUERTE']; a_c = int((pr[CONF] > 9).sum()); a_m = int((pr[MED] > 9).sum())
print('FUERTE puesto 10: CONF %d/%d, MED %d/%d, ENT %d/%d | hipergeometrica P(CONF<=%d)=%.4f' % (a_c, nc, a_m, nm, (pr[ENT] > 9).sum(), ENT.sum(), a_c, hypergeom.cdf(a_c, nc + nm, a_c + a_m, nc)))
for n in D:
    mn, pr = D[n]; print(n, 'peor puesto==ultimo: CONF %.3f MED %.3f | min necesario==0: CONF %.3f MED %.3f' % ((pr[CONF] >= 10).mean(), (pr[MED] >= 10).mean(), (mn[CONF] <= 0).mean(), (mn[MED] <= 0).mean()))
