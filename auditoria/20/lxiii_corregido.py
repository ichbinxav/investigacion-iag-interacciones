"""LXIII: mismo experimento guardado, con el sesgo de los logits corregido en las 400 de ajuste.
Uso: python -I -B lxiii_corregido.py CARPETA_LXIII   (solo lee words.json, plan.json, logits.npz, paired.csv)"""
import sys, json, csv, numpy as np
from scipy.stats import betabinom
D = sys.argv[1] + '/'
d = json.load(open(D+'words.json')); p = json.load(open(D+'plan.json')); z = np.load(D+'logits.npz')
y = np.array([v[1] for v in d['words']]); K = ['full', 'short', 'zero']
M = np.stack([z[k][:, 0]-z[k][:, 1] for k in K]); L = {k: len(pre)+1 for k, pre, _ in p}

# 1. Que ve el modelo tras cada ejemplo y que se le puntua
dos = dict((k, v) for k, v, _ in p)["full"][20:]
fin = sorted({(d['examples'][j][-1], dos[4*j+1]) for j in range(24)})
print('1. ids tras los ejemplos:', fin, '| ids puntuados por run63.py: + 10, - 12')

def umbral(m, y):  # maximo acierto; en empate, el centro
    s = np.sort(m); c = np.r_[s[0]-1, (s[1:]+s[:-1])/2, s[-1]+1]
    a = np.array([((m > h) == y).mean() for h in c]); return np.median(c[a == a.max()])

def mide(cal, test):
    r = {}; full0 = (M[0] > 0) == y; H = {}
    for k, m in zip(K, M):
        H[k] = umbral(m[cal], y[cal])
        for nom, h in [('0', 0.), ('ajustado', H[k]), ('mediana', np.median(m[cal]))]:
            ok = (m > h) == y; r[k, nom] = ok[test].sum(), (full0 & ~ok)[test].sum()
    ref = (M[0] > H['full']) == y
    r['short', 'pierde de full ajustado'] = (((M[1] > H['short']) == y) & ~ref)[test].sum(), (ref & ~((M[1] > H['short']) == y))[test].sum()
    # escalera sin ejemplos -> corto, ambos ajustados; margen minimo que en ajuste no baja de "corto"
    a0, a1 = np.abs(M[2]-H['zero']), (M[1] > H['short']) == y; b0 = (M[2] > H['zero']) == y
    for t in np.sort(np.r_[-1, a0[cal]]):
        ok = np.where(a0 <= t, a1, b0)
        if ok[cal].sum() >= a1[cal].sum(): break
    r['escalera zero-short', 'ajustada'] = ok[test].sum(), round(100*(1-(L['zero']+L['short']*(a0 <= t)[test].mean())/L['full']), 2)
    bad = full0 & ((M[1] > 0) != y); tau = max([0.]+list(np.abs(M[1])[cal & bad]))
    r['cascada original', 'perdidos'] = (bad & (np.abs(M[1]) > tau))[test].sum(), 0
    return r
i = np.arange(2000); r = mide(i < 400, i >= 400)
print('2. reparto original, 1600 de examen: (aciertos, aciertos de full sin corregir que se pierden)')
for k, v in r.items(): print('  ', *k, *v)
rng = np.random.default_rng(20); R = []
for _ in range(300):
    c = np.zeros(2000, bool); c[rng.permutation(2000)[:400]] = 1; R.append(mide(c, ~c))
print('3. 300 repartos 400/1600 (solapados: mide estabilidad, no significacion): media [5%, 95%]')
for k in r:
    v = np.array([x[k][0] for x in R]); print('  ', *k, round(v.mean(), 1), np.quantile(v, [.05, .95]))
v = np.array([x['cascada original', 'perdidos'][0] for x in R]); print('   cascada original sin perdidas en', (v == 0).sum(), 'de 300')
print('   teoria: P(>=9 perdidas en 1600 con el maximo de 400) = %.3f' % betabinom.sf(8, 1600, 1, 400))

# 4. Puerta de cache: el selector ya se ha pagado al decidir; no debe contar en la decision
a = list(csv.DictReader(open(D+'paired.csv')))
print('4. puerta de cache (coste $, preguntas comprimidas, perdidas)')
for hf, hs in [(0, 0), (.5, 0), (.8, 0), (.8, .8), (.95, .95)]:
    o = []
    for hundido in [0, 1]:
        C = n = l = 0
        for q in a:
            f, s, e = float(q['tokens0']), float(q['tokens1']), float(q['selector'])/3600
            pf, ps = f*(2-1.8*hf)/1e6, s*(2-1.8*hs)/1e6
            u = ps+(0 if hundido else e) < pf
            C += e+(ps+8e-6*float(q['out1']) if u else pf+8e-6*float(q['out0'])); n += u; l += u and q['EM0'] == '1' and q['EM1'] == '0'
        o.append((round(C, 6), n, l))
    print('  ', hf, hs, 'original', o[0], 'corregida', o[1])
