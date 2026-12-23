"""analiza.py: junta curvas_*.npz (validación cruzada, desarrollo) y separa orden y parada. Guarda analisis.jsonl."""
import signal; signal.alarm(0)
import os, sys, json, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); NC = os.path.dirname(os.path.dirname(AQ)); sys.dont_write_bytecode = True; sys.path.insert(0, NC); os.chdir(NC)
import banco as B, nucleo as N
from scipy.stats import beta
f = open(AQ + '/analisis.jsonl', 'w'); A = .02
def di(**d): s = json.dumps(d, ensure_ascii=False, default=lambda x: x.tolist() if isinstance(x, np.ndarray) else round(float(x), 4)); print(s, flush=True); f.write(s + '\n'); f.flush()
Z = {}
for r in ('R0', 'R1', 'R2'):
    P = [f'{AQ}/curvas_{r}_{g}.npz' for g in range(4)]
    if all(map(os.path.exists, P)): L = [np.load(p) for p in P]; Z[r] = {k: np.concatenate([l[k] for l in L]) for k in L[0].files}
D = Z['R0']['D']; assert all((z['D'] == D).all() for z in Z.values()); ev = Z['R0']['evid']; n = len(D); ad = B.app('documentos'); S = set(B.reparto('documentos', ad)[0]); assert set(D.tolist()) == S and n == len(S)
brazo = {}
G = np.zeros((n, 11)); F = np.zeros((n, 11)); Q = np.zeros((n, 11)); T0 = np.zeros((n, 11))     # rival: enlace con umbral, tal cual en banco.py
for r, i in enumerate(D):
    m = N.Nodo(ad, ad.inicio(int(i)), 0, 0.); t = 0
    while m.acc: G[r, t], F[r, t], Q[r, t] = m.g, m.f, m.x[5]; m = m.hijo(ad, 'enlace'); t += 1
    G[r, t:] = m.g; F[r, t:] = 0; Q[r, t:] = -1
brazo['rival: enlace con umbral'] = (G, F, Q, np.linspace(.01, 1.5, 150))
for r, z in Z.items():
    for o in ('enlace', 'aprendido'): g, h, q = (z[f'{o}_{k}'].copy() for k in 'GFQ'); q[g >= g[:, -1:] - 1e-9] = -1; brazo[f'{o} + parada {r}'] = (g, h, q, np.geomspace(3e-4, .5, 120))
def aplica(b, u): G, F, Q, _ = b; t = (Q <= u).argmax(1); i = np.arange(len(t)); return G[i, t], F[i, t]
H = np.array([sum(ad.R[i]['tok'][j] for j in ad.R[i]['prior']) for i in D], float); HF = np.array([not set(ad.R[i]['hace']) <= set(ad.R[i]['prior']) for i in D]); todo = G[:, -1]
di(que='base', n=n, referencia=todo.mean(), solo_evidencia=ev.mean(), historico=H.mean(), fallos_historico=HF.sum())
def oraculo(G, F, a):                              # clarividente en un orden: coste si se para justo a tiempo y lo que ahorra fallar en a·n casos
    c = G[np.arange(n), (F == 0).argmax(1)]; k = int(a * n); return c.mean(), (c.sum() - np.sort(c)[::-1][:k].sum()) / n
tab = {k: [aplica(b, u) for u in b[3]] for k, b in brazo.items()}
CG = {k: np.array([x[0] for x in v]) for k, v in tab.items()}; CF = {k: np.array([x[1] for x in v]) for k, v in tab.items()}
def elige(k, I, d=.05):
    fl = CF[k][:, I].sum(1); ok = beta.ppf(1 - d, fl + 1, len(I) - fl) <= A; j = len(ok) if ok.all() else int((~ok).argmax()); return j - 1
rng = np.random.default_rng(99); par = [(p[:n // 2], p[n // 2:]) for p in (rng.permutation(n) for _ in range(200))]; R = {}
for k in brazo:
    g, h, *_ = brazo[k]; c0, c2 = oraculo(g, h, A); W = np.array([(CG[k][j][t].mean(), CF[k][j][t].mean(), H[t].mean()) if (j := elige(k, a)) >= 0 else (todo[t].mean(), 0, H[t].mean()) for a, t in par]); R[k] = W
    fr = {}
    for a in (.005, .01, .014, .02): v = np.flatnonzero(CF[k].mean(1) <= a); fr[a] = CG[k][v].mean(1).min() if len(v) else None
    j = max(elige(k, np.arange(n)), 0); t = (brazo[k][2] <= brazo[k][3][j]).argmax(1); i = np.arange(n); T = (h == 0).argmax(1); d = g[i, t] - g[i, T]
    di(que='brazo', brazo=k, orden_pierde=c0 - ev.mean(), oraculo_parada=c0, oraculo_con_2pc=c2, coste=W[:, 0].mean(), ahorro=1 - W[:, 0].mean() / todo.mean(), fallos=W[:, 1].mean(), veces_sobre_2pc=(W[:, 1] > A).mean(), frontera_a_igual_tasa=fr, u=brazo[k][3][j], coste_u=g[i, t].mean(), fallos_u=h[i, t].mean(), de_mas=np.maximum(d, 0).mean(), de_menos=np.maximum(-d, 0).mean(), leidos=t.mean())
k0 = 'rival: enlace con umbral'; j0 = elige(k0, np.arange(n))
for k in list(brazo)[1:]: j = elige(k, np.arange(n)); q = R[k][:, 0] / R[k0][:, 0]; di(que='frente al rival', brazo=k, razon_media_200=q.mean(), p5=np.quantile(q, .05), p95=np.quantile(q, .95), razon_bootstrap=B.razon(CG[k][j], CG[k0][j0]), frente_historico=B.razon(CG[k][j], H))
def w(p, c, P, a):                                 # mínimo de E[c(1-p); seguir] con E[p; parar] <= a (mochila continua)
    v = c * (1 - p); o = np.argsort(-(v / np.maximum(p, 1e-12))); g = np.cumsum(p[o]) / n; x = np.clip((a - np.r_[0, g[:-1]]) / np.maximum(p[o] / n, 1e-15), 0, 1); return (v.sum() - (v[o] * x).sum()) / n
for k, (g, h, q, _) in list(brazo.items())[1:]:    # suelo del teorema 3 con las probabilidades del modelo como si fueran exactas
    s = 0
    for t in range(1, 10): m = g[:, t] < g[:, -1] - 1e-9; s += w(np.clip(q[m, t], 0, 1), g[m, t + 1] - g[m, t], None, A)
    di(que='suelo teorema 3 (modelo)', brazo=k, suelo_de_mas=s, calibracion={str(t): (q[:, t][q[:, t] >= 0].mean(), h[:, t][q[:, t] >= 0].mean()) for t in (1, 2, 3, 4)})
# por procedencia y por tipo de pregunta, con los umbrales de arriba (descriptivo)
wi = np.array([ad.R[i]['id'].startswith('wiki') for i in D]); nh = np.array([len(ad.R[i]['hace']) for i in D])
for nom, m in (('2Wiki', wi), ('HotpotQA', ~wi), ('dos documentos', nh == 2), ('mas de dos', nh > 2)):
    di(que='grupo', grupo=nom, n=int(m.sum()), evidencia=ev[m].mean(), historico=H[m].mean(), fallos_historico=int(HF[m].sum()), **{k: [round(float(CG[k][elige(k, np.arange(n))][m].mean()), 1), int(CF[k][elige(k, np.arange(n))][m].sum())] for k in brazo})
