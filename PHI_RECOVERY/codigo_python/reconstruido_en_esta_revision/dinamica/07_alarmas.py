"""Pregunta 2: que permite decir «0 de 400» y falsas alarmas medidas de detectores sencillos.
Sistema x' = 0,4x + c x_previo + 0,3 sen x + u + ruido; u uniforme en +-1; c pasa de 0,15 a 0,35 (0,35 es del documento, 0,15 es mio).
La ley se aprende con n muestras; despues se vigila el residuo dividido por su desviacion estimada."""
import json, os, sys, time
import numpy as np, numba as nb
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from din import np as _np                          # activa el silencio de avisos falsos
@nb.njit
def prueba(e, u, n, T0, T1, det, k, h, c0, c1):
    """aprende con n pasos, vigila T0 pasos sin cambio y luego T1 con cambio. det 0: |z|>h; det 1: CUSUM(k,h) por los dos lados.
    Devuelve primera alarma sin cambio (o T0+1), numero de alarmas (reiniciando) y retraso tras el cambio (T1+1 = no avisa)"""
    N = n+T0+T1; x = 0.; p = 0.; X = np.empty((n, 4)); Y = np.empty(n)
    w = np.zeros(4); s = 1.; a = 0.; b = 0.; prim = T0+1; cuantas = 0; ret = T1+1
    for t in range(N):
        c = c0 if t < n+T0 else c1
        f = np.array([x, p, np.sin(x), u[t]]); y = .4*x+c*p+.3*np.sin(x)+u[t]+e[t]
        if t < n: X[t] = f; Y[t] = y
        if t == n-1:
            Q, R = np.linalg.qr(X); w = np.linalg.solve(R, Q.T @ Y); r = Y-X @ w; s = np.sqrt((r @ r)/(n-4))
        if t >= n:
            z = (y-w @ f)/s
            if det == 0: al = abs(z) > h
            else:
                a = max(0., a+z-k); b = max(0., b-z-k); al = a > h or b > h
            if al:
                a = 0.; b = 0.
                if t < n+T0:
                    cuantas += 1
                    if prim > T0: prim = t-n+1
                else: ret = t-n-T0+1; break
        if t == n+T0-1: a = 0.; b = 0.
        p = x; x = y
    return prim, cuantas, ret
def ruido(rng, tipo, s, N):
    if tipo == "normal": return s*rng.normal(size=N)
    if tipo == "colas (t3)": return s*rng.standard_t(3, N)/np.sqrt(3)
    z = rng.normal(size=N); e = np.empty(N); e[0] = z[0]
    for t in range(1, N): e[t] = .3*e[t-1]+np.sqrt(1-.09)*z[t]
    return s*e
def tanda(det, k, h, tipo, s, n, M=1000, T0=400, T1=200, c1=.35, base=0):
    R = []
    for m in range(M):
        rng = np.random.default_rng([139, base+m]); N = n+T0+T1
        R.append(prueba(ruido(rng, tipo, s, N), rng.uniform(-1, 1, N), n, T0, T1, det, k, h, .15, c1))
    return np.array(R)
DET = [("3 sigmas", 0, 0, 3.), ("4 sigmas", 0, 0, 4.), ("5 sigmas", 0, 0, 5.), ("CUSUM k=0,5 h=5", 1, .5, 5.), ("CUSUM k=0,5 h=8", 1, .5, 8.), ("CUSUM k=0,5 h=12", 1, .5, 12.)]
def guarda(nom, v):
    p = os.path.join(AQUI, "res_07.json"); d = json.load(open(p)) if os.path.exists(p) else {}
    d[nom] = v; json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
out = {}
if sys.argv[1] == "tabla":
    for tipo in ("normal", "colas (t3)", "correlado 0,3"):
        for s in (1e-5, .01, .05):
            for n in ((100, 1000) if tipo == "normal" else (1000,)):
                for nom, det, k, h in DET:
                    R = tanda(det, k, h, tipo, s, n, M=400); r = R[:, 2]
                    out[f"{tipo} | ruido {s:g} | aprende con {n} | {nom}"] = v = {
                      "pruebas de 400 pasos con alguna falsa alarma %": round(100*float((R[:, 1] > 0).mean()), 1),
                      "falsas alarmas por 1000 pasos": round(float(R[:, 1].sum()/(400*len(R))*1000), 3),
                      "retraso mediano, p95, max": [float(np.median(r)), float(np.percentile(r, 95)), int(r.max())], "no avisa en 200 pasos %": round(100*float((r > 200).mean()), 1)}
                    print(f"{tipo:14s} s={s:<6g} n={n:<5d} {nom:18s}", *v.values())
    guarda("tabla", out)
if sys.argv[1] == "cotas":
    # con que frecuencia un detector malo pasa la prueba «0 de 400» del documento
    for nom, det, k, h in DET:
        R = tanda(det, k, h, "normal", .01, 1000, M=1500, T1=1); tasa = R[:, 1].sum()/(400*len(R))
        out[nom] = {"una falsa alarma cada (pasos)": round(1/tasa, 0) if tasa else None, "pasa la prueba 0 de 400 el % de las veces": round(100*float((R[:, 1] == 0).mean()), 1)}
    guarda("que detectores pasan la prueba 0 de 400", out); print(json.dumps(out, indent=1, ensure_ascii=False))
if sys.argv[1] == "igualados":
    # umbral ajustado para la MISMA tasa de falsas alarmas (5 % de las pruebas de 400 pasos), con semillas aparte, y retraso despues
    for tipo in ("normal", "colas (t3)"):
        for s in (.01, .05, .1):
            for nom, det, k in (("umbral |z|", 0, 0.), ("CUSUM k=0,5", 1, .5), ("CUSUM k=0,25", 1, .25)):
                lo, hi = 1., 60.
                for _ in range(9):
                    h = (lo+hi)/2; fa = (tanda(det, k, h, tipo, s, 300, M=250, T1=1, base=50000)[:, 1] > 0).mean()
                    if fa > .05: lo = h
                    else: hi = h
                R = tanda(det, k, hi, tipo, s, 300, M=500); r = R[:, 2]
                out[f"{tipo} | ruido {s:g} | {nom}"] = v = {"umbral": round(hi, 2), "falsa alarma en 400 pasos %": round(100*float((R[:, 1] > 0).mean()), 1),
                   "retraso mediano, p95": [float(np.median(r)), float(np.percentile(r, 95))], "no avisa en 200 pasos %": round(100*float((r > 200).mean()), 1)}
                print(f"{tipo:12s} s={s:<5g} {nom:14s}", *v.values())
    guarda("igualados a 5 % de falsas alarmas por 400 pasos", out)
