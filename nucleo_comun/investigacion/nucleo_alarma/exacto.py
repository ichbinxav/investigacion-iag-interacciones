"""Cotas, CUSUM optimo por cadena de Markov y comprobacion exhaustiva pequena."""
import json, math, itertools, numpy as np
from scipy.sparse import coo_matrix, identity
from scipy.sparse.linalg import splu
from detector import Alarma
out = {}
def kl(a, b): return (a*math.log(a/b) if a else 0) + ((1-a)*math.log((1-a)/(1-b)) if a < 1 else 0)
# 1. teorema 1, todas las secuencias de 12 casos con auditoria aleatoria adaptativa incluida como arbol
def esperanza(N, r, A, p, baja, alta, umb):
    d0 = Alarma(r, A, veces=(1.5, 2, 3), baja=baja, alta=alta, umbral=umb); est = {(tuple(d0.R), d0.tasa): (1.0, 0.0)}; tot = 0.; res = []
    for n in range(1, N+1):
        nu = {}
        for (R, a), (w, _) in est.items():
            for f, q in ((None, 1-a), (1, a*p), (0, a*(1-p))):
                if q == 0: continue
                d = Alarma(r, A, veces=(1.5, 2, 3), baja=baja, alta=alta, umbral=umb); d.R = list(R); d.tasa = a
                if d.caso(f): tot += w*q
                k = (tuple(round(x, 10) for x in d.R), d.tasa); nu[k] = (nu.get(k, (0, 0))[0] + w*q, 0)
        est = nu; res.append(tot/(n/A))
    return max(res)
out['T1_max_E_avisos_entre_cota'] = {str(k): esperanza(*k) for k in [(12,.2,5,.2,1,1,None),(9,.2,5,.2,.3,.9,3),(9,.2,5,.1,.3,.9,3),(12,.1,8,.1,1,1,None)]}
# 2. detector actual
def viejo(r, q):
    o = []
    for k in (.1, .2, .4, .7):
        u, v = math.log(1+k*(1-r)/r), math.log(1-k); g = q*u+(1-q)*v; th = None
        if g < 0:                                       # E[exp(th*Z)] = 1, th>0
            lo, hi = 1e-9, 1.0
            while q*math.exp(hi*u)+(1-q)*math.exp(hi*v) < 1: hi *= 2
            for _ in range(200):
                m = (lo+hi)/2
                if q*math.exp(m*u)+(1-q)*math.exp(m*v) < 1: lo = m
                else: hi = m
            th = lo
        o.append(dict(k=k, riesgo_de_equilibrio=-v/(u-v), veces=-v/(u-v)/r, deriva=g, theta=th))
    return o
for r in (.01, .02):
    for c in (2, 3, 3.4424 if r == .01 else 13.45): 
        o = viejo(r, c*r); P = sum(20**-x['theta'] for x in o) if all(x['theta'] for x in o) else 1
        out[f'viejo r={r} x{c}'] = dict(cota_prob_avisar_alguna_vez=min(1, P), apuestas=o)
# 3. minimo: cota demostrada (mediana) y CUSUM optimo
def cota_mediana(A, D):                                 # menor m con kl(1/2, m/A) <= m D
    m = 1
    while m < A/2 and kl(.5, m/A) > m*D: m += 1
    return m
def cusum(h, r, q, fino=20):
    u, d = math.log(q/r), -math.log((1-q)/(1-r)); e = d/fino; U = round(u/e); n = max(1, math.ceil(h/e)); s = np.arange(n); I = identity(n, format='csc'); z = []
    for p in (r, q):
        b = np.maximum(s-fino, 0); a = s+U; ok = a < n
        M = coo_matrix((np.r_[np.full(n, 1-p), np.full(ok.sum(), p)], (np.r_[s, s[ok]], np.r_[b, a[ok]])), shape=(n, n)).tocsc()
        z.append(splu((I-M).tocsc()).solve(np.ones(n))[0])
    return z
for r in (.01, .02):
    for c in (2, 3):
        q = c*r; D = kl(q, r); f = dict(KL=D, vida5pct_media_minima=math.log(20)/D)
        for A in (5000, 100000):
            lo, hi = 0., math.log(A)+1
            for _ in range(14):
                m = (lo+hi)/2; lo, hi = (lo, m) if cusum(m, r, q)[0] >= A else (m, hi)
            z = cusum(hi, r, q); T2 = min((math.log(A*5)+math.log(k))/g for k in (1.5,2,3,5,10) if (g := q*math.log(k)+(1-q)*math.log((1-k*r)/(1-r))) > 0)
            f[f'A={A} auditorias'] = dict(mediana_minima_demostrada=cota_mediana(A, D), cusum_optimo_retraso_peor=z[1], cusum_ARL=z[0], techo_demostrado_nuevo=T2)
        out[f'minimo r={r} x{c}'] = f
json.dump(out, open('exacto.json', 'w'), indent=1); print(json.dumps(out, indent=0))
