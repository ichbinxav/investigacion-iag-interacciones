"""Selección de haz con certificado. Uso: python prueba.py  -> resultados.json"""
import json, math, time
import numpy as np
from scipy.stats import beta
N, LAM = 64, 10 ** .3
t0 = time.time()

def canales(rng, n, tipo):
    """Antena lineal de 64 elementos a media onda, estación en (0,0); reflectores fijos de la celda. Potencia en 64 haces ortogonales (DFT)."""
    L = {'directa': 3, 'rebotes': 5, 'disperso': 24}[tipo]; g = np.random.default_rng({'directa': 1, 'rebotes': 2, 'disperso': 3}[tipo])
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
for tipo in ('directa', 'rebotes', 'disperso'):
    rng = np.random.default_rng(100); A, _, pa = canales(rng, 1500, tipo); C, Cw, pc = canales(rng, 1500, tipo); X, Xw, px = canales(rng, 3000, tipo)
    r = {}; datos = {}
    for nom, P, q in (('cal', C, pc), ('ex', X, px)):
        o, pr = ordena(A, pa, q); p, m, s = camino(P, o); E = P.sum(1, keepdims=True); datos[nom] = dict(o=o, pr=pr, p=p, m=m, s=s, E=E, malo=LAM * m < P.max(1, keepdims=True), P=P)
    c, x = datos['cal'], datos['ex']; n = len(C)
    # rivales
    r['barrido'] = resumen(np.full(3000, 64), x['malo'])
    K = next(k for k in range(1, 65) if cp(int(c['malo'][:, k - 1].sum()), n) <= .01); r['K_fijo'] = resumen(np.full(3000, K), x['malo']); r['K_fijo']['K'] = K
    def calibra(rasgo_c, rasgo_x, extra):
        """Para cuando rasgo >= u; elige el u mas barato que cumple, recorriendo de seguro a barato y parando en el primer suspenso."""
        best = None
        for u in np.unique(np.quantile(rasgo_c, np.linspace(0, 1, 200)))[::-1]:
            st = primero(rasgo_c >= u)
            if cp(int(c['malo'][np.arange(n), st - 1].sum()), n) > .01: break
            best = u
        return resumen(primero(rasgo_x >= best) if best is not None else np.full(3000, 64), x['malo'], extra)
    sig = lambda d: np.c_[np.take_along_axis(d['pr'], d['o'], 1)[:, 1:], np.full(len(d['pr']), 1e-12)]   # lo previsto para el siguiente haz
    r['umbral_prevision'] = calibra(c['m'] / sig(c), x['m'] / sig(x), 0)
    w = Xw.argmax(1); J = (w[:, None] * 8 + np.arange(-4, 4)) % 64; r['jerarquico_8+8'] = dict(media=16.0, riesgo_pct=round(100 * float((LAM * np.take_along_axis(X, J, 1).max(1) < X.max(1)).mean()), 3))
    # nuestros
    res = lambda d: d['E'] - d['s']
    cert = lambda d: LAM * d['m'] >= res(d) - 1e-9 * d['E']
    r['certificado_orden_aprendido'] = resumen(np.minimum(primero(cert(x)), 63), x['malo'], 1)
    o0 = np.tile(np.random.default_rng(5).permutation(N), (3000, 1)); p0, m0, s0 = camino(X, o0)
    r['certificado_sin_aprender'] = resumen(np.minimum(primero(LAM * m0 >= x['E'] - s0 - 1e-9 * x['E']), 63), (LAM * m0 < X.max(1, keepdims=True)) & (np.arange(1, N + 1) < N - 1), 1)   # con 63 medidos, el que falta se conoce por resta
    ps, ms, ss = camino(X, np.argsort(-X, 1)); kmin = np.minimum(primero(LAM * ms >= x['E'] - ss - 1e-9 * x['E']), 63); r['certificado_minimo_a_posteriori'] = dict(media=round(float(kmin.mean()) + 1, 3), p95=float(np.quantile(kmin + 1, .95)))
    r['riesgo_con_energia'] = calibra(c['m'] / np.maximum(res(c), 1e-12), x['m'] / np.maximum(res(x), 1e-12), 1)
    # error acotado de medida ±0,5 dB
    e = 10 ** .05; rr = np.random.default_rng(9); M = x['p'] * 10 ** (rr.uniform(-.05, .05, x['p'].shape)); Eh = x['E'] * 10 ** (rr.uniform(-.05, .05, x['E'].shape))
    mm = np.maximum.accumulate(M, 1); st = primero(LAM * mm / e >= Eh * e - np.cumsum(M, 1) / e)
    eleg = np.array([M[i, :st[i]].argmax() for i in range(3000)]); mal = LAM * x['p'][np.arange(3000), eleg] < X.max(1) * (1 - 1e-12); cc = st + 1
    r['certificado_error_0.5dB'] = dict(media=round(float(cc.mean()), 3), p95=float(np.quantile(cc, .95)), fallos=int(mal.sum()), llega_al_barrido_pct=round(100 * float((st == 64).mean()), 1))
    # barrido compartido
    st = np.minimum(primero(cert(x)), 63); med = np.zeros((3000, N), bool)
    for i in range(3000): med[i, x['o'][i, :st[i]]] = True
    r['union_haces_certificado'] = {str(u): round(float(np.mean([med[i:i + u].any(0).sum() for i in range(0, 3000 - u + 1, u)])), 2) for u in (1, 4, 16)}
    out[tipo] = r; json.dump(out, open('resultados.json', 'w'), indent=1, ensure_ascii=False)
# comprobación exhaustiva del teorema: enteros pequeños
import itertools
mal = tot = 0
for nn in (2, 3, 4):
    for lam in (1, 2):
        for Et in range(1, 7):
            V = [v for v in itertools.product(range(Et + 1), repeat=nn) if sum(v) == Et]
            for v in V:
                for b in range(1, 2 ** nn):
                    S = [i for i in range(nn) if b >> i & 1]
                    if len(S) >= nn - 1: continue
                    comp = [z for z in V if all(z[i] == v[i] for i in S)]
                    real = any(all(lam * z[i] >= max(z) for z in comp) for i in range(nn)); teo = lam * max(v[i] for i in S) >= Et - sum(v[i] for i in S)
                    tot += 1; mal += real != teo
out['teorema_casos'] = tot; out['teorema_discrepancias'] = mal; out['segundos'] = round(time.time() - t0, 1)
json.dump(out, open('resultados.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
