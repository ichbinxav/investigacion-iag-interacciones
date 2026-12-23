"""Mira si el encogimiento del dano al cambiar de base es igual en todos los grupos o desigual.
Si fuera igual, no cambiaria el reparto y no habria nada que ganar. Datos ya medidos; no se ejecuta el modelo."""
import numpy as np, collections, re
z = np.load('../nucleo_comun/investigacion/compresion_bits/sueltas.npz', allow_pickle=True)
K = list(z.files)
B = collections.Counter(k.split('|')[0] for k in K)
print('bases:', dict(B))
G = sorted({k.split('|')[1] for k in K}); print(len(G), 'grupos; ejemplo', G[:4], '...', G[-2:])
D = collections.Counter(k.split('|')[2] for k in K); print('cambios de bits:', dict(D))
dat = {}
for k in K:
    b, g, d = k.split('|'); v = z[k]; dat[b, g, int(d)] = (v[0], v[1:])     # bytes, 64 ventanas
nv = len(next(iter(dat.values()))[1]); print('ventanas por medida:', nv)
bases = [b for b, _ in sorted(B.items(), key=lambda x: -x[1])]
rng = np.random.default_rng(20261223); I = rng.integers(0, nv, (4000, nv))
def razon(b1, b2, d):
    "por grupo: cuanto vale el mismo cambio desde la base 2 frente a la base 1"
    R = []
    for g in G:
        a, c = dat.get((b1, g, d)), dat.get((b2, g, d))
        if a is None or c is None: continue
        x, y = a[1].mean(), c[1].mean()
        if abs(x) < 1e-3: continue
        s = c[1][I].mean(1) / a[1][I].mean(1)
        R.append((g, y / x, np.percentile(s, 2.5), np.percentile(s, 97.5)))
    return R
for b2 in bases[1:]:
    for d in (1, -1, 2):
        R = razon(bases[0], b2, d)
        if len(R) < 5: continue
        v = np.array([r[1] for r in R])
        print('\n%s -> %s, cambio %+d bits: %d grupos; razon mediana %.2f, rango %.2f a %.2f' % (bases[0], b2, d, len(R), np.median(v), v.min(), v.max()))
        anchos = np.array([r[3] - r[2] for r in R])
        print('   ancho tipico del intervalo por grupo: %.2f; desviacion entre grupos: %.2f' % (np.median(anchos), v.std()))
        for g, r, lo, hi in sorted(R, key=lambda r: r[1])[:4] + sorted(R, key=lambda r: -r[1])[:3]:
            print('     %-12s %.2f [%.2f a %.2f]' % (g, r, lo, hi))
