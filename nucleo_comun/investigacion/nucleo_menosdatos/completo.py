"""Solo mitad de desarrollo. Procedimiento P* completo, con la tabla aprendida, en las particiones donde ya está medido el núcleo."""
import sys, json, math, random, time, numpy as np
R = sys.argv[2]; sys.path.insert(0, R)
import nucleo as N, banco as B, ad_votos, ad_documentos, ad_selector, metodo as M
nom = sys.argv[1]; r = B.RIESGO[nom]; t0 = time.time()
ad = dict(votos=lambda: ad_votos.Votos(R + '/datos/votos.npz'), documentos=lambda: ad_documentos.Documentos(R + '/datos/documentos.jsonl.gz'), selector=lambda: ad_selector.Selector(R + '/datos/selector.jsonl.gz'))[nom]()
D, _ = B.reparto(nom, ad); n = len(D); acc = dict(votos=['voto'], documentos=['enlace', 'siguiente'], selector=['ampliar'])[nom]
fam, cam = [], {}
for a in acc:
    L = []
    for c in D:
        x = N.Nodo(ad, ad.inicio(c), 0, 0.0); l = [x]
        while x.acc: x = x.hijo(ad, a if a in dict(x.acc) else x.acc[0][0]); x.h = {}; l.append(x)
        L.append([(y.x, y.g, y.f, y.para and bool(y.acc)) for y in l]); l = None
    T = max(map(len, L)); q = [l + [l[-1]] * (T - len(l)) for l in L]
    X = np.array([[y[0] for y in l] for l in q]); G = np.array([[y[1] for y in l] for l in q]); F = np.array([[y[2] for y in l] for l in q]); P = np.array([[y[3] for y in l] for l in q]); P[:, -1] = False
    cam[a] = X, G, F, P
    for j in range(X.shape[2]):
        for g in (1, -1): V = np.where(P, g * X[:, :, j], -np.inf); fam.append((a, j, g, V, M.sucesos(V, F)))
m = len(fam); prop = dict(votos=('voto', 0, 1), documentos=('enlace', 5, -1), selector=('ampliar', 0, 1))[nom]; ip = [f[:3] for f in fam].index(prop)
import os
sem = int(sys.argv[3]); d = list(range(n)); random.Random(sem).shuffle(d); k = int(.7 * n); A, Te = d[:k], d[k:]; b = A[:]; random.Random(sem).shuffle(b); e = len(b); q = int(.55 * e)
def coste(k, u, I): a, _, _, V, _ = fam[k]; W = V[I] >= u; t = np.where(W.any(1), W.argmax(1), V.shape[1] - 1); i = np.asarray(I); return cam[a][1][i, t], cam[a][2][i, t]
s = np.zeros(n, bool); s[b] = True; S = b[q:]; cand = []
for j, f in enumerate(fam): u = M.umbral(f[4], s, M.k_max(e, r, .0125 if j == ip else .0125 / (m - 1))); cand.append((coste(j, u, S)[0].mean(), 'regla', j, u))
ap = N.Aprendiz(ad, [D[i] for i in b[:q]], sem); RS = B.raices(ad, [D[i] for i in S]); tab, _ = ap.familias(); vista = {}
for nd, nom_d in ((.05 / 3, 'tabla con delta/3'), (.025, 'tabla con delta/2')):
    vista[nom_d] = None
    for p in tab:
        g, f, _ = N.mide(ad, p, RS)
        if f.sum() > M.k_max(len(S), r, nd): break
        vista[nom_d] = (g.mean(), p)
if vista['tabla con delta/2']: cand.append((vista['tabla con delta/2'][0], 'tabla', vista['tabla con delta/2'][1], 0))
c = min(cand, key=lambda x: x[0]); RT = B.raices(ad, [D[i] for i in Te])
def fin(c): g, f = coste(c[2], c[3], Te) if c[1] == 'regla' else N.mide(ad, c[2], RT)[:2]; return g, f
g, f = fin(c); gn, fn, _ = N.mide(ad, N.aprende(ad, [D[i] for i in A], r, semilla=sem), RT) if len(sys.argv) > 4 else (None, None, None)
o = dict(app=nom, semilla=sem, elegida=c[1], detalle=(fam[c[2]][:3], float(c[3])) if c[1] == 'regla' else None, coste=g.mean(), fallos=f.mean(), segundos=time.time() - t0)
if gn is not None: o.update(nucleo=gn.mean(), nucleo_fallos=fn.mean(), razon=B.razon(g, gn))
print(json.dumps(o, default=float, ensure_ascii=False)); open('completo.jsonl', 'a').write(json.dumps(o, default=float, ensure_ascii=False) + '\n')
