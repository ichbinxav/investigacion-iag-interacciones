"""Uso: mide.py moneda|votos|selector|documentos. Solo la mitad de desarrollo de banco.py; la de examen no se toca."""
import sys, os, json, itertools, numpy as np
from math import lgamma
import techo as K
AQUI = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(os.path.dirname(AQUI)); que = sys.argv[1]
def guarda(**d): print(json.dumps(d, default=float, ensure_ascii=False), flush=True); open(AQUI + '/medidas.jsonl', 'a').write(json.dumps(d, default=float, ensure_ascii=False) + '\n')
def suelo(L, lam, a, n, M, d):                     # L[k] = min de la clase de la media de min(G,M)+lam[k]F
    """(suelo sin margen, suelo certificado con confianza 1-2d)"""
    c = np.log(1 / d) / n; return max(0, (L - lam * a).max()), M * K.abajo(min(1, max(0, (L - lam * K.tope_fallos(a, c)).max()) / M), c)
orac = lambda G, F, lam: np.array([(G + l * F).min(1).mean() for l in lam])
if que == 'moneda':
    T, P, a = 5, .8, .1; X = np.array(list(itertools.product((1, -1), repeat=T))); D = np.hstack([np.zeros((32, 1), int), X.cumsum(1)]); s = X.sum(1)
    w = .5 * P ** (X > 0).sum(1) * (1 - P) ** (X < 0).sum(1); w = w + w[::-1]; G = np.tile(np.arange(T + 1.), (32, 1)); F = ((D > 0) != (s > 0)[:, None]).astype(float)
    S = np.array([[2 ** t + int(''.join('1' if x > 0 else '0' for x in r[:t]) or '0', 2) for t in range(T + 1)] for r in X]); lam = np.r_[0, np.geomspace(.5, 500, 60)]
    V = (K.lagrange(G, F, S, lam, w) - lam * a).max(); O = (np.array([w @ (G + l * F).min(1) for l in lam]) - lam * a).max(); rng = np.random.default_rng(0)
    for n in (50, 200, 1000):
        R = []
        for _ in range(400):
            i = rng.choice(32, n, p=w); L = K.lagrange(G, F, S, lam, np.bincount(i, minlength=32) / n); R.append(suelo(L, lam, a, n, T, .025))
        R = np.array(R); guarda(que=que, n=n, optimo=V, oraculo=O, sin_margen_media=R[:, 0].mean(), certificado_media=R[:, 1].mean(), veces_suelo_sobre_optimo=int((R[:, 1] > V + 1e-9).sum()), de=400)
    sys.exit()
sys.path.insert(0, BASE); os.chdir(BASE); import banco as B, nucleo as N
ad = B.app(que); D, _ = B.reparto(que, ad); a = B.RIESGO[que]; D = np.random.default_rng(20261223).permutation(D).tolist(); A, C = D[:len(D) // 2], D[len(D) // 2:]
RA, RC = B.raices(ad, A), B.raices(ad, C); viejas = B.rivales(que, ad, RA, a); m = {k: N.mide(ad, p, RA)[0].mean() for k, p in viejas.items()}; r = min(m, key=m.get); regla = viejas[r]
g, f, _ = N.mide(ad, regla, RC); M = 2 * m[r]; ref = N.mide(ad, N.REFERENCIA, RC)[0]; M = float(round(M)) if que == 'votos' else M
guarda(que=que, regla=r, umbral=regla.d.get('umbral'), coste_en_eleccion=m[r], coste=g.mean(), fallos=f.mean(), casos=len(C), M=M, referencia=ref.mean())
def informa(clase, L, lam, n, coste):
    p, c = suelo(L, lam, a, n, M, .025); guarda(que=que, clase=clase, n=n, suelo_sin_margen=p, suelo_certificado=c, techo_sin_margen=1 - p / coste, techo_certificado=1 - c / coste)
if que == 'votos':
    J = np.array([np.bincount(ad.v[i], minlength=10) for i in C]); nn = J.sum(1); gana = J == J.max(1, keepdims=True); T = int(M); lam = np.r_[0, np.geomspace(1, 3000, 60)]
    Go = np.tile(np.minimum(np.arange(65.), M), (len(C), 1)); Fo = np.zeros((len(C), 65))
    for r_, i in enumerate(C):
        c = np.vstack([np.zeros(10, int), np.eye(10, dtype=int)[ad.v[i]].cumsum(0)]); fa = ~gana[r_][c.argmax(1)]; Fo[r_, :len(fa)] = fa
    informa('oraculo', orac(Go, Fo, lam), lam, len(C), g.mean())
    for n in (100, 300, 1000, len(C)):
        for lib in (False, True): informa('recuentos' + (' con respuesta libre' if lib else ''), K.simetrico(J[:n], T, lam, lib), lam, n, g.mean())
if que == 'selector':
    lam = np.r_[0, np.geomspace(100, 1e6, 80)]; G = np.array([ad.pre(i)[1] for i in C], float); F = np.array([[float(ad.fallo((i, t))) for t in range(7)] for i in C]); Gm = np.minimum(G, M)
    print('por tamano', G.mean(0).round(1), F.sum(0)); X = np.array([[ad.rasgos((i, t)) for t in range(7)] for i in C])
    for n in (100, 300, len(C)): informa('oraculo', orac(Gm[:n], F[:n], lam), lam, n, g.mean())
    def historia(cel):
        S = np.zeros(cel.shape, int)
        for t in range(cel.shape[1]): S[:, t] = np.unique(np.column_stack([S[:, t - 1] if t else np.zeros(len(cel), int), cel[:, t]]), axis=0, return_inverse=True)[1].ravel()
        return S
    c1 = np.zeros(F.shape, int); c2 = X[:, :, 7].astype(int) * 2 + (X[:, :, 9] > .9); c3 = c2 * 100 + X[:, :, 3].astype(int)
    for nom, c in (('un tamano para todas (mezclas)', c1), ('tipo de pregunta y cita pendiente', c2), ('lo mismo y numero de documentos', c3)): informa(nom, K.lagrange(Gm, F, historia(c), lam), lam, len(C), g.mean())
if que == 'documentos':
    E = np.array([sum(ad.R[i]['tok'][j] for j in ad.R[i]['hace']) for i in C], float); lam = np.r_[0, np.geomspace(100, 1e6, 80)]; G = np.column_stack([np.zeros(len(C)), np.minimum(E, M)]); F = np.tile([1., 0.], (len(C), 1))
    for n in (100, 300, len(C)): informa('oraculo (solo la evidencia)', orac(G[:n], F[:n], lam), lam, n, g.mean())
