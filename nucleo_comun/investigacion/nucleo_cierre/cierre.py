"""Cuentas del cierre. Uso: cierre.py progresiva|alarma . Guarda segun sale en cierre.jsonl. Nada usa datos reales."""
import sys, json, math, time, numpy as np
from functools import lru_cache
from scipy.stats import binom
def pon(**d): s = json.dumps(d, default=float, ensure_ascii=False); print(s, flush=True); open('cierre.jsonl', 'a').write(s + '\n')
A = np.array([0, .2, .4, .6, .8]); W = np.full(5, .2)           # apuestas a, pesos; fijados antes de calcular
def kmax_bin(n, r, d): k = int(binom.ppf(d, n, r)); return k if binom.cdf(k, n, r) <= d else k - 1
def cap(n, S, r):                                               # sum_a w_a a^S / (1-r(1-a))^n
    with np.errstate(divide='ignore'): la = np.log(A)
    return sum(w * math.exp((S * l if S else 0) - n * math.log1p(-r * (1 - a))) if (S == 0 or a > 0) else 0 for w, a, l in zip(W, A, la))
def kmax_cap(n, r, d):
    k = -1
    while cap(n, k + 1, r) >= 1 / d: k += 1
    return k
t0 = time.time()
if sys.argv[1] == 'progresiva':
    # adversario optimo: elige en cada caso el riesgo de la politica (rejilla) viendo el pasado; gana si se acepta y la media de riesgos > r
    for r10, d, T in ((2, .2, 10), (3, .1, 10), (1, .3, 12)):
        r = r10 / 10
        ac = {(t, s): cap(t, s, r) >= 1 / d for t in range(T + 1) for s in range(t + 1)}
        kb = kmax_bin(T, r, d)
        @lru_cache(None)
        def V(t, s, q):                                         # aceptacion en CUALQUIER momento
            if t and ac[t, s] and q > r10 * t: return 1.
            if t == T: return 0.
            return max(x / 10 * V(t + 1, s + 1, q + x) + (1 - x / 10) * V(t + 1, s, q + x) for x in range(11))
        @lru_cache(None)
        def B(t, s, q):                                         # prueba binomial corriente al final
            if t == T: return float(s <= kb and q > r10 * T)
            return max(x / 10 * B(t + 1, s + 1, q + x) + (1 - x / 10) * B(t + 1, s, q + x) for x in range(11))
        pon(q='adversario exacto', r=r, d=d, T=T, capital_en_cualquier_momento=V(0, 0, 0), binomial_al_final=B(0, 0, 0), binomial_nivel_nominal=binom.cdf(kb, T, r))
    for r in (.01, .02):
        for d in (.05, .025):
            for R in (0, r / 4, r / 2):
                o = {}
                for nom, f in (('binomial', kmax_bin), ('capital', kmax_cap)):
                    n = 50
                    while True:                                 # primer n (paso 1 %) con potencia >= 0,8
                        if binom.cdf(f(n, r, d), n, R) >= .8 and f(n, r, d) >= 0: break
                        n = max(n + 1, int(n * 1.01))
                    o[nom] = n
                # parada en cualquier momento: P(cruzar antes de n)>=0,8 y media de casos
                P = np.zeros(200); P[0] = 1; tot = m = 0.; n = 0; k = -1; n8 = None
                while tot < .999 and n < 20000:
                    n += 1; Q = P * (1 - R); Q[1:] += P[:-1] * R
                    while cap(n, k + 1, r) >= 1 / d: k += 1
                    if k >= 0: x = Q[:k + 1].sum(); Q[:k + 1] = 0; tot += x; m += n * x
                    P = Q
                    if n8 is None and tot >= .8: n8 = n
                pon(q='casos de prueba, potencia 0,8 (rejilla 1 %)', r=r, d=d, R=R, **o, parando_n80=n8, parando_media=m / tot, s=time.time() - t0)
if sys.argv[1] == 'alarma':
    sys.path.insert(0, '../nucleo_alarma'); from simula import corre
    th, r, rho, N, Am = .0035, .01, .03, 100000, 2e6; rng = np.random.default_rng(1)
    dos = {2000: .3625, 5000: .0760, 10000: .0327, 20000: .01414}
    def det(D, b, alta, u, n, g): return np.isfinite(corre('sr', r, th, rho, 0, n, D, g, A=Am, baja=b, alta=max(alta, b), umb=u * Am)[0]).mean()
    def gasto(b, alta, u, n, g):
        T, a = corre('sr', r, th, th, 0, n, N, g, A=Am, baja=b, alta=max(alta, b), umb=u * Am); return a.sum() / np.minimum(T, N).sum(), np.isfinite(T).mean()
    for D in map(int, sys.argv[2:3]):
        for meta in map(float, sys.argv[3:]):
            mejor = None
            for alta in (.5, 1.):
                for u in (.001, .003, .01, .03):
                    lo, hi = .001, 1.
                    for _ in range(8):
                        m = math.sqrt(lo * hi); lo, hi = (lo, m) if det(D, m, alta, u, 800, rng) >= meta else (m, hi)
                    if hi > .9: continue
                    c = gasto(hi, alta, u, 30, rng)[0]
                    if mejor is None or c < mejor[0]: mejor = (c, hi, alta, u)
            if mejor is None: pon(q='alarma', D=D, meta=meta, nada=True); continue
            _, b, alta, u = mejor; g = np.random.default_rng(777)   # semilla nueva para juzgar
            c, fa = gasto(b, alta, u, 200, g); dd = det(D, b, alta, u, 4000, g)
            fr = np.isfinite(corre('sr', r, r, r, 0, 400, N, g, A=Am, baja=b, alta=max(alta, b), umb=u * Am)[0]).mean()
            pon(q='alarma ajustada a D', D=D, meta=meta, baja=b, alta=alta, umbral=u, gasto=c, detecta_desde_R0=dd, avisos_con_riesgo_r=fr, dos_ritmos_cota=dos[D], detecta_si_2pct=np.isfinite(corre('sr', r, th, .02, 0, 2000, D, g, A=Am, baja=b, alta=max(alta, b), umb=u * Am)[0]).mean(), s=time.time() - t0)
