"""¿Quién aporta la ganancia? SOLO primer tercio, mismos dos cortes. Núcleo sin predictor (longitudes fijas, rasgos crudos) frente a la regla «mitad» y a «adaptive»."""
import sys, json, itertools, time, numpy as np
import examen as X, ad_sensores as A
MITAD = A.N.Politica(tipo='regla', rasgo=0, signo=0, umbral=1, accion='mitad')
class Crudo(A.Sensores):
    def longitudes(s, e):
        t = e[2] - 1 if e[2] else min(16, s.n - e[0] - len(e[1])); return {str(l): l for l in (1, 2, 3, 4, 6, 8, 12, 16) if l <= t}
    def rasgos(s, e):
        i = e[0] + len(e[1]); z = np.concatenate([np.zeros(A.H), s.con[max(0, e[0] - A.H):e[0]], e[1]])
        return (e[2], *s.hist(np.append(z, 0), np.array([len(z)]))[0][[0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]])
def adaptive(x, pol):
    y = []; c = 0
    while len(y) < len(x):
        i = len(y); j = min(len(x), i + pol[y[-1] if y else 0]); c += 1
        if not x[i:j].any(): y += [0] * (j - i); continue
        while j - i > 1:
            m = (i + j) // 2; c += 1
            if x[i:m].any(): j = m
            else: y += [0] * (m - i); i = m
        y.append(1)
    return c
for serie in sys.argv[1:]:
    b, t = X.bits(serie); b = b[:t]; r = dict(serie=serie, crudo=[], tipo=[], mitad=[], adaptive=[]); t0 = time.time()
    for f, g in ((.5, .75), (.75, 1)):
        k = int(f * t); c = b[:k]; e = b[:int(g * t)]; X.Sensores = A.Sensores; r['mitad'].append(X.prueba(e, k, MITAD)[0])
        X.Sensores = Crudo; Crudo.__init__.__defaults__ = A.Sensores.__init__.__defaults__
        ad = Crudo(c, c, lambda i, j: bool(c[i:j].any()), 16); pol = A.N.aprende(ad, range(0, k - 1, 16), riesgo=.01)
        r['crudo'].append(X.prueba(e, k, pol)[0]); r['tipo'].append(pol.d.get('accion', 'tabla'))
        r['adaptive'].append(adaptive(e[k:], min(itertools.product((1, 2, 3, 4, 6, 8, 10, 12, 14, 16), repeat=2), key=lambda p: adaptive(c, p))))
    print(json.dumps(dict(r, seg=round(time.time() - t0, 1))), flush=True)
