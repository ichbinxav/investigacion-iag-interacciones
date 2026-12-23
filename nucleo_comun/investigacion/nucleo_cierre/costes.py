"""Error del coste de la regla sencilla en la mitad de juicio de nucleo_limite. Mismo reparto que su mide.py; solo desarrollo."""
import sys, os, json, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(os.path.dirname(AQUI)); que = sys.argv[1]; sys.path.insert(0, BASE); os.chdir(BASE)
import banco as B, nucleo as N
ad = B.app(que); D, _ = B.reparto(que, ad); a = B.RIESGO[que]; D = np.random.default_rng(20261223).permutation(D).tolist(); A, C = D[:len(D) // 2], D[len(D) // 2:]
RA, RC = B.raices(ad, A), B.raices(ad, C); v = B.rivales(que, ad, RA, a); m = {k: N.mide(ad, p, RA)[0].mean() for k, p in v.items()}; k = min(m, key=m.get); g = N.mide(ad, v[k], RC)[0]
s = json.dumps(dict(q='coste de la regla', app=que, regla=k, n=len(g), media=g.mean(), sd=g.std(ddof=1), maximo=g.max(), error=g.std(ddof=1) / len(g) ** .5), default=float, ensure_ascii=False); print(s); open(AQUI + '/cierre.jsonl', 'a').write(s + '\n')
