"""Selección de haz con certificado. Uso: python prueba2.py  -> resultados2.json"""
import json, math, time
import numpy as np
from scipy.stats import beta
N, LAM = 64, 10 ** .3
t0 = time.time()

def canales(rng, n, tipo, celda=0):
    """Antena lineal de 64 elementos a media onda, estación en (0,0); reflectores fijos de la celda. Potencia en 64 haces ortogonales (DFT)."""
    L = {'directa': 3, 'rebotes': 5, 'disperso': 24}[tipo]; g = np.random.default_rng({'directa': 1, 'rebotes': 2, 'disperso': 3}[tipo] + 1000 * celda)
    R = np.c_[g.uniform(10, 100, L), g.uniform(-80, 80, L)]; gan = g.exponential(1, L)          # la celda es la misma en ajuste y examen
    pos = np.c_[rng.uniform(20, 120, n), rng.uniform(-80, 80, n)]
    d = np.linalg.norm(pos[:, None] - R[None], axis=2); amp = np.sqrt(gan) / (d + np.linalg.norm(R, axis=1)) * 10 ** (rng.normal(0, 4, (n, L)) / 20)
    ang = np.broadcast_to(np.arctan2(R[:, 1], R[:, 0]), (n, L))
    if tipo == 'directa':
        r = np.linalg.norm(pos, axis=1); amp = np.c_[3 / r * 10 ** (rng.normal(0, 3, n) / 20), amp]; ang = np.c_[np.arctan2(pos[:, 1], pos[:, 0]), ang]
    a = amp * np.exp(2j * np.pi * rng.random(amp.shape)); k = np.arange(N)
    h = np.einsum('nl,nlk->nk', a, np.exp(1j * np.pi * np.sin(ang)[:, :, None] * k))
    P = np.abs(np.fft.fft(h, axis=1)) ** 2 / N                                                   # Parseval: suma de haces = ||h||^2
    return P, np.abs(np.fft.fft(h[:, :8], axis=1)) ** 2 / 8, pos + rng.normal(0, 5, pos.shape)    # haces, 8 anchos (8 elementos), posición con error

def cp(f, n): return 1.0 if f >= n else beta.ppf(.95, f + 1, n - f)

def ordena(P, pos, q, k=30):
    """Potencia prevista = media de los k vecinos de ajuste. Devuelve orden y predicción."""
    pr = np.empty((len(q), N))
    for i in range(0, len(q), 500):
        D = ((q[i:i + 500, None] - pos[None]) ** 2).sum(2); v = np.argpartition(D, k, 1)[:, :k]; pr[i:i + 500] = P[v].mean(1)
    return np.argsort(-pr, 1), pr

def camino(P, o):
    p = np.take_along_axis(P, o, 1); return p, np.maximum.accumulate(p, 1), np.cumsum(p, 1)

def resumen(paso, malo, extra=0):
    """paso = haces medidos (1..64)."""
    f = malo[np.arange(len(paso)), paso - 1]; c = paso + extra
    return dict(media=round(float(c.mean()), 3), p95=float(np.quantile(c, .95)), fallos=int(f.sum()), riesgo_pct=round(100 * float(f.mean()), 3))

def primero(ok): ok = ok.copy(); ok[:, -1] = True; return ok.argmax(1) + 1

out = {}
def prepara(A, pa, P, q):
    o, pr = ordena(A, pa, q); p, m, s = camino(P, o); E = P.sum(1, keepdims=True); res = np.maximum(E - s, 1e-12)
    sg = np.c_[np.take_along_axis(pr, o, 1)[:, 1:], np.full(len(P), 1e-12)]
    return dict(m=m, malo=LAM * m < P.max(1, keepdims=True), prev=m / sg, ener=m / res, cert=LAM * m >= E - s - 1e-9 * E)
def ajusta(c, r):
    best = np.inf
    for u in np.unique(np.quantile(c[r], np.linspace(0, 1, 200)))[::-1]:
        st = primero(c[r] >= u)
        if cp(int(c['malo'][np.arange(len(st)), st - 1].sum()), len(st)) > .01: break
        best = u
    return best
def todo(c, x):
    n = len(x['m']); K = next(k for k in range(1, 65) if cp(int(c['malo'][:, k - 1].sum()), len(c['m'])) <= .01)
    ex = x['malo'].copy(); ex[:, 62] = False
    return {'K_fijo': resumen(np.full(n, K), x['malo']), 'umbral_prevision': resumen(primero(x['prev'] >= ajusta(c, 'prev')), x['malo']),
            'riesgo_con_energia': resumen(primero(x['ener'] >= ajusta(c, 'ener')), x['malo'], 1), 'certificado': resumen(np.minimum(primero(x['cert']), 63), ex, 1)}
for tipo in ('directa', 'rebotes', 'disperso'):
    rng = np.random.default_rng(200); A, _, pa = canales(rng, 1500, tipo); C, _, pc = canales(rng, 1500, tipo); c = prepara(A, pa, C, pc); out[tipo] = {'cambia_celda': {}, 'difusa_pct': {}}
    for celda in (1, 2, 3):
        X, _, px = canales(rng, 1500, tipo, celda); out[tipo]['cambia_celda'][celda] = todo(c, prepara(A, pa, X, px))
    X, _, px = canales(rng, 1500, tipo)
    for d in (0, .5, 1, 2, 4):
        dif = lambda P: P + rng.exponential(1, P.shape) / N * d * P.sum(1, keepdims=True)
        A2, C2, X2 = dif(A), dif(C), dif(X); out[tipo]['difusa_pct'][int(100 * d)] = todo(prepara(A2, pa, C2, pc), prepara(A2, pa, X2, px))
    json.dump(out, open('resultados2.json', 'w'), indent=1)
for t in out:
    for g in out[t]:
        for k, v in out[t][g].items(): print(t, g, k, {a: (b['media'], b['riesgo_pct']) for a, b in v.items()})
print(round(time.time() - t0, 1), 's')
