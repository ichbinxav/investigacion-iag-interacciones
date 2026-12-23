import sys, json, random, numpy as np, nucleo as N, banco as B
nom, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); ad = B.app(nom); D, E = B.reparto(nom, ad); T = sorted(D + E); r = B.RIESGO[nom]
for s in range(a, b):
    random.Random(1000 + s).shuffle(T); k = len(D); p = N.aprende(ad, T[:k], r, semilla=s); R = B.raices(ad, T[k:]); g, f, _ = N.mide(ad, p, R); ref = N.mide(ad, N.REFERENCIA, R)[0].sum()
    o = dict(app=nom, s=s, tipo=p.d['tipo'], ahorro=1 - g.sum() / ref, tasa=f.mean(), rivales={q: (N.mide(ad, pr, R)[0].sum() / ref, N.mide(ad, pr, R)[1].mean()) for q, pr in B.rivales(nom, ad, B.raices(ad, T[:k]), r).items()})
    print(json.dumps(o, default=float), flush=True)
