import sys, random, numpy as np, nucleo as N, banco as B, collections
ad = B.app('documentos'); D, _ = B.reparto('documentos', ad); random.Random(0).shuffle(D); k = int(.7 * len(D)); A, T = D[:k], D[k:]
ap = N.Aprendiz(ad, A, 0); RT = B.raices(ad, T); ref = N.mide(ad, N.REFERENCIA, RT)[0].sum()
for lam, _, q in ap.q[::2]:
    g, f, _ = N.mide(ad, ap.tabla(q), RT); g2, f2, _ = N.mide(ad, ap.tabla(q), ap.raices); print(f'tabla {lam:10.0f} ahorro {1-g.sum()/ref:.3f} fallos {f.mean():.4f} | en aprendizaje {f2.mean():.4f}')
g, f, _ = N.mide(ad, B.regla(3, -1, 0, 'enlace'), RT); print('hasta agotar enlaces', 1 - g.sum() / ref, f.mean())
c = collections.Counter(); ej = []
for i in A:
    e = ad.inicio(i)
    while (x := ad.cand(e)[1]): e = ad.aplica(e, 'enlace')
    if ad.fallo(e):
        r = ad.R[i]; fal = [r['t'][j] for j in r['hace'] if j not in e[1]]; c[len(fal), len(r['hace']), len(e[1])] += 1; ej.append((r['q'][:110], [r['t'][j] for j in r['hace']], [r['t'][j] for j in e[1]]))
print(sum(c.values()) / len(A), c.most_common(8)); [print(x) for x in ej[:14]]
