"""Rivales fuertes para la tarea de Galaxy Zoo (nucleo_comun/v2/TAREA_GALAXY_ZOO.md). No abre el examen.
Cada rival es una regla: dados los recuentos vistos (a, b, c), pedir otro voto o parar con la respuesta mas votada hasta ahora.
Se calibran SOLO con las 3.000 galaxias de calibracion; el resto de desarrollo sirve para informar y elegir entre variantes.
Uso: rivales.py  -> escribe tablas.npz y resultados.json"""
import sys, os, json, hashlib, math, time
import numpy as np
from scipy.stats import beta as Beta, norm
sys.path.insert(0, '../nucleo_comun/v2'); import gz
t0 = time.time(); ids, V = gz.carga('../nucleo_comun/datos_nuevos/galaxy_zoo/desarrollo.npz'); n = len(ids); N = V.sum(1)
ordc = np.argsort([hashlib.sha256(('calibra-v2-' + str(i)).encode()).hexdigest() for i in ids]); CAL = np.zeros(n, bool); CAL[ordc[:3000]] = True
MODO = os.environ.get('MODO', 'junto'); AJ = CAL.copy(); PRU = CAL.copy()
if MODO == 'partido': AJ = np.zeros(n, bool); AJ[ordc[:1500]] = True; PRU = np.zeros(n, bool); PRU[ordc[1500:3000]] = True      # el modelo se ajusta con una mitad y el riesgo se prueba con la otra
TM = int(N.max()); print('galaxias', n, '| calibracion', CAL.sum(), '| votos por panel: min %d mediana %d max %d' % (N.min(), np.median(N), TM), flush=True)
# trayectorias: recuento acumulado tras t votos, en el orden fijo de gz.orden
TR = np.zeros((n, TM + 1, 3), np.int16)
for g in range(n):
    v = gz.orden(ids[g], V[g]); TR[g, 1:len(v) + 1] = np.cumsum(np.eye(3, dtype=np.int16)[v], 0); TR[g, len(v) + 1:] = TR[g, len(v)]
BUENA = V == V.max(1, keepdims=True)                                   # respuestas que valen (empates incluidos)
print('trayectorias listas %.0f s' % (time.time() - t0), flush=True)
def corre(parar):
    "parar(t, a, b, c) -> bool vectorizado. Devuelve votos gastados y si falla, por galaxia. Al agotar el panel se para sin fallo."
    coste = N.copy(); fallo = np.zeros(n, bool); viva = np.ones(n, bool)
    for t in range(1, TM + 1):
        act = viva & (N > t)                                           # con t == N ya se ha visto todo: no puede fallar
        if not act.any(): break
        s = TR[act, t].astype(int); p = parar(t, s[:, 0], s[:, 1], s[:, 2])
        if p.any():
            idx = np.flatnonzero(act)[p]; r = TR[idx, t].argmax(1); coste[idx] = t; fallo[idx] = ~BUENA[idx, r]; viva[idx] = False
    return coste, fallo
cp = lambda k, m, c=.95: 1. if k >= m else float(Beta.ppf(c, k + 1, m - k))   # limite superior de Clopper-Pearson
def top2(a, b, c): s = np.sort(np.stack([a, b, c], 1), 1); return s[:, 2], s[:, 1], s[:, 0]
# ---------- modelo de votos para la parada optima: mezcla sobre una rejilla del simplex, ajustada con EM en calibracion
G = np.array([(i, j, 40 - i - j) for i in range(41) for j in range(41 - i)], float) / 40; G = np.clip(G, 1e-3, None); G /= G.sum(1, keepdims=True); LG = np.log(G)
L = V[AJ] @ LG.T; L -= L.max(1, keepdims=True); W = np.exp(L); pi = np.full(len(G), 1 / len(G))
for _ in range(300): R = W * pi; R /= R.sum(1, keepdims=True); pi = R.mean(0)
Ncal = N[AJ]; sup = np.array([(Ncal >= t).mean() for t in range(TM + 2)]); h = np.array([((Ncal == t).mean() / sup[t]) if sup[t] > 0 else 1. for t in range(TM + 1)])   # P(panel agotado en t | llega a t)
resto = {t: np.array([np.mean(Ncal[Ncal > t] - t)]) if (Ncal > t).any() else np.array([0.]) for t in range(TM + 1)}
def estados(t): a, b = np.meshgrid(np.arange(t + 1), np.arange(t + 1), indexing='ij'); m = a + b <= t; return a[m], b[m], t - a[m] - b[m]
def pfallo(t, a, b, c):
    "P(la mas votada ahora NO acaba entre las mas votadas del panel), segun el modelo; aproximacion normal de lo que falta"
    S = np.stack([a, b, c], 1).astype(float); lw = S @ LG.T + np.log(pi + 1e-300); lw -= lw.max(1, keepdims=True); w = np.exp(lw); w /= w.sum(1, keepdims=True)
    l = S.argmax(1); R = float(resto[min(t, TM)][0]); gan = np.ones((len(S), len(G)))
    for j in range(3):
        d = S[np.arange(len(S)), l][:, None] - S[:, j][:, None] + R * (G[l][:, l.shape and slice(None)][np.arange(len(S)), :, ][:, 0:0].sum() if False else (G[:, l].T - G[:, j][None]))
        var = R * (G[:, l].T + G[:, j][None] - (G[:, l].T - G[:, j][None]) ** 2) + 1e-9
        gan *= np.where((l == j)[:, None], 1., norm.cdf((d + .5) / np.sqrt(var)))
    return 1 - (w * gan).sum(1), w
def tabla_dp(lam):
    "min E[votos + lam * fallo]; devuelve para cada t una tabla booleana [a, b] = parar"
    T = {}; Vn = None
    for t in range(TM, 0, -1):
        a, b, c = estados(t); f, w = pfallo(t, a, b, c); pn = w @ G                                 # probabilidad del siguiente voto
        if Vn is None: cont = np.full(len(a), np.inf)
        else: cont = (1 - h[t]) * (1 + pn[:, 0] * Vn[a + 1, b] + pn[:, 1] * Vn[a, b + 1] + pn[:, 2] * Vn[a, b])
        para = lam * f <= cont; val = np.where(para, lam * f, cont); Vn = np.zeros((t + 2, t + 2)); Vn[a, b] = val; tb = np.zeros((t + 1, t + 1), bool); tb[a, b] = para; T[t] = tb
    return T
PF = {}
for t in range(1, TM + 1): a, b, c = estados(t); f, _ = pfallo(t, a, b, c); m = np.ones((t + 1, t + 1)); m[a, b] = f; PF[t] = m
print('modelo ajustado: %d puntos con peso > 0,001 | %.0f s' % ((pi > 1e-3).sum(), time.time() - t0), flush=True)
# ---------- familias de reglas; cada una, lista de (nombre, regla) de la mas segura a la mas barata
FAM = {}
FAM['fijo'] = [(f'k={k}', (lambda k: lambda t, a, b, c: np.full(len(a), t >= k))(k)) for k in range(TM, 0, -1)]
FAM['ventaja'] = [(f'm={m}', (lambda m: lambda t, a, b, c: (lambda x: x[0] - x[1] >= m)(top2(a, b, c)))(m)) for m in range(30, 0, -1)]
def beta_ac(th, kmin=1):
    def r(t, a, b, c): x, y, _ = top2(a, b, c); return (t >= kmin) & (Beta.cdf(.5, y + 1, x + 1) >= th)          # P(la primera gana a la segunda) con Beta(x+1, y+1)
    return r
FAM['beta'] = [(f'umbral={th}', beta_ac(th)) for th in (.9999, .999, .995, .99, .98, .97, .96, .95, .94, .93, .92, .91, .9)]
FAM['posterior'] = [(f'tau={tau}', (lambda tau: lambda t, a, b, c: PF[t][a, b] <= tau)(tau)) for tau in (1e-3, 5e-3, .01, .012, .014, .015, .016, .017, .018, .019, .02, .022, .025, .03)]
LAMS = (1000, 500, 350, 300, 270, 250, 235, 220, 205, 190, 180, 170, 160, 150)
DP = {lam: tabla_dp(lam) for lam in LAMS}; print('tablas de parada optima listas %.0f s' % (time.time() - t0), flush=True)
FAM['optima'] = [(f'lam={lam}', (lambda T: lambda t, a, b, c: T[t][a, b])(DP[lam])) for lam in LAMS]
DOS = [(f'a={x},b={y}', (lambda x, y: lambda t, a, b, c: (lambda s: np.where(s[1] + s[2] == 0, s[0] >= x, s[0] - s[1] >= y))(top2(a, b, c)))(x, y)) for x in range(1, 13) for y in range(x, 25)]
RES = {}; ELEG = {}; DES = ~CAL
def informe(c, f, m): return dict(votos=float(c[m].mean()), fallos=int(f[m].sum()), n=int(m.sum()), tasa=float(f[m].mean()), cp95=cp(int(f[m].sum()), int(m.sum())))
if MODO == 'partido': FAM = {k: FAM[k] for k in ('posterior', 'optima')}; DOS = []
for fam, L_ in FAM.items():                                             # secuencia fija: de segura a barata, se para en el primer suspenso
    mejor = None
    for nom, regla in L_:
        c, f = corre(regla); ic = informe(c, f, PRU)
        if ic['cp95'] > .02: break
        mejor = (nom, regla, c, f)
    if mejor: nom, regla, c, f = mejor; RES[fam] = dict(param=nom, calibracion=informe(c, f, PRU), desarrollo=informe(c, f, DES)); ELEG[fam] = regla
    else: RES[fam] = dict(param=None)
    print('%-10s %-16s cal: %.2f votos, %d fallos (limite %.2f%%) | resto de desarrollo: %.2f votos, fallos %.2f%% | %.0f s' % ((fam, RES[fam]['param']) + ((RES[fam]['calibracion']['votos'], RES[fam]['calibracion']['fallos'], 100 * RES[fam]['calibracion']['cp95'], RES[fam]['desarrollo']['votos'], 100 * RES[fam]['desarrollo']['tasa']) if mejor else (0, 0, 0, 0, 0)) + (time.time() - t0,)), flush=True)
# dos senales: rejilla de dos parametros, con Bonferroni
best = None; alfa = .05 / max(1, len(DOS))
for nom, regla in DOS:
    c, f = corre(regla); k = int(f[CAL].sum())
    if DOS and cp(k, 3000, 1 - alfa) <= .02 and (best is None or c[CAL].mean() < best[2][CAL].mean()): best = (nom, regla, c, f)
if best: nom, regla, c, f = best; RES['dos_senales'] = dict(param=nom, calibracion=informe(c, f, PRU), desarrollo=informe(c, f, DES)); ELEG['dos_senales'] = regla; print('dos_senales %s cal: %.2f votos, %d fallos | resto: %.2f votos, fallos %.2f%%' % (nom, c[CAL].mean(), f[CAL].sum(), c[DES].mean(), 100 * f[DES].mean()), flush=True)
RES['todo_el_panel'] = dict(votos=float(N[DES].mean())); print('pedir todo el panel: %.2f votos' % N[DES].mean())
# ---------- tablas de decision para entregar: PARAR[rival][t][a, b]
tabs = {}
for fam, regla in ELEG.items():
    for t in range(1, TM + 1):
        a, b, c = estados(t); m = np.zeros((TM + 1, TM + 1), bool); m[a, b] = regla(t, a, b, c); tabs[f'{fam}|{t}'] = np.packbits(m)
np.savez_compressed(f'tablas_{MODO}.npz', TM=TM, **tabs); json.dump(RES, open(f'resultados_{MODO}.json', 'w'), indent=1); print('guardado %.0f s' % (time.time() - t0))
