import json, numpy as np, sys
D_ = {(x['app'], x['D']): x for x in map(json.loads, open('disenos.jsonl')) if 'app' in x}
rng = np.random.default_rng(20261223); sal = open('simulacion.jsonl', 'w')
def flujo(F, d, cambio=None):
    """Monitor de dos ritmos sobre el vector de fallos. Devuelve (caso del aviso o -1, auditorias)."""
    m, n1, k1, n2, k2 = (d[k] for k in ('m', 'n1', 'k1', 'n2', 'k2')); B = len(F) // m
    c = np.arange(B) * m + rng.integers(0, m, B); f = np.flatnonzero(F[c]); A = np.zeros(len(F), bool); A[c] = 1; S = np.r_[0, np.cumsum(F)]
    for i, b in enumerate(f):
        if i + 1 >= k1 and b - f[i + 1 - k1] < n1:
            s = c[b]; e = min(s + 1 + n2, len(F)); A[s + 1:e] = 1
            if S[e] - S[s + 1] >= k2: return e - 1, A[:e].sum() / e
    return -1, A.mean()
for app, D in (('votos', 2000), ('votos', 5000), ('votos', 10000)):
    x = D_[app, D]; d = x['doble']; o = dict(app=app, D=D, diseno=d)
    z = [flujo(rng.random(100000) < x['theta'], d) for _ in range(300)]; o['auditorias_por_caso'] = np.mean([b for a, b in z]); o['avisos_en_marcha_buena'] = sum(a >= 0 for a, b in z)
    o['falsas_alarmas_en_el_limite_r'] = sum(flujo(rng.random(100000) < x['r'], d)[0] >= 0 for _ in range(300)); o['de'] = 300; ok = []; ya = 0
    for _ in range(1000):
        nu = 20000 + rng.integers(0, d['m']); a, _ = flujo(np.r_[rng.random(nu) < x['theta'], rng.random(D) < x['rho']], d)
        if 0 <= a < nu: ya += 1; continue
        ok.append(a >= 0)
    o['detecta_en_D'] = np.mean(ok); o['repeticiones'] = len(ok); s = json.dumps(o, default=float); print(s, flush=True); sal.write(s + '\n'); sal.flush()
# senal gratis: se disena con A y se juzga con B (desarrollo)
z = np.load('casos_dev.npz'); esp, ac, mi = z['esp'], z['ac'], z['mitad']; from auditoria import *
yA = [(esp[(mi == 0), 0] > 3).mean(), (esp[(mi == 0) & (ac < .9), 0] > 3).mean()]; N, al, be, r, rho, D = 100000, .05, .1, .01, .03, 2000; mejor = None
for g in (50, 100, 200, 400):
    for w in (20, 40, 60, 100, 200):
        n2 = D - w - g + 1; k2 = minimo_k(n2, r, al * g / N); pw = binom.sf(k2 - 1, n2, rho)
        for k in range(1, w):
            p = binom.sf(k - 1, w, yA[1]) * pw
            if p < 1 - be: break
            co = binom.sf(k - 1, w, yA[0]) * n2 / g
            if mejor is None or co < mejor[0]: mejor = (co, g, w, k, n2, k2, p)
co, g, w, k, n2, k2, p = mejor; o = dict(prueba='senal gratis', tasas_A=yA, g=g, w=w, k=k, n2=n2, k2=k2, auditorias_por_caso_previstas=co, potencia_prevista=p)
B = np.flatnonzero(mi == 1); H = np.flatnonzero((mi == 1) & (ac < .9)); disp = tot = 0; det = []; av = []
def dispara(s): S = np.r_[0, np.cumsum(s)]; t = np.arange(g, len(s) + 1, g); t = t[t >= w]; return t[S[t] - S[t - w] >= k]
for _ in range(300): s = esp[rng.choice(B, 100000), 0] > 3; disp += len(dispara(s)); tot += 100000
for _ in range(1000):
    i = np.r_[rng.choice(B, 1000 + rng.integers(0, g)), rng.choice(H, 3000)]; nu = len(i) - 3000; t = dispara(esp[i, 0] > 3); t = t[t > nu]; det.append(t[0] - nu if len(t) else 9999); av.append(esp[i[t[0]:t[0] + n2], 3].sum() >= k2 if len(t) else False)
o.update(disparos_falsos=disp, casos_buenos=tot, retraso_disparo_mediana=np.median(det), p99=np.quantile(det, .99), rafaga_confirma=np.mean(av), fallo_dificiles_B=esp[H, 3].mean())
# reparto por estratos: votos=3 / votos>3, elegido en A y juzgado en B (coste x varianza relativo a auditar parejo)
c = esp[:, 2]; e = (esp[:, 0] > 3).astype(int); q = lambda t, x: np.array([x[(mi == t) & (e == j)].mean() for j in (0, 1)]); wt = lambda t: np.array([(e[mi == t] == j).mean() for j in (0, 1)])
hA = np.array([(esp[(mi == 0) & (e == j), 3].sum() + .5) / (((mi == 0) & (e == j)).sum() + 1) for j in (0, 1)]); pi = np.sqrt(hA / q(0, c)); pi /= pi.max(); W, h, cc = wt(1), q(1, esp[:, 3]), q(1, c)
o.update(estratos=dict(fallo_A=hA, fallo_B=h, coste=cc, prob=pi, coste_por_varianza_B=(W * cc * pi).sum() * (W * h / pi).sum() / ((W * cc).sum() * (W * h).sum())))
s = json.dumps(o, default=lambda x: x.tolist()); print(s); sal.write(s + '\n')
