"""PHI-150/153, pregunta 1: por que se falla y desde que amplitud se separan seno y cubica.
Parametros MIOS: |a| en [0,2 0,6], c en [0,1 0,3], |b| en [0,15 0,4], n=300, mitad seno y mitad cubica x-x^3/6.
Uso: 05_identificabilidad.py mapa_bic | mapa_omp | umbral | fuera"""
import json, os, sys, time
import numpy as np
from scipy.stats import norm
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from din import *
V_SEN = 0b0100111; V_CUB = 0b0101011               # bits: x, previo, sen, x3, x2, u, 1
def universo(sem, U, s, n):
    rng = np.random.default_rng([150, sem]); k = sem % 2
    while True:
        a, c, b = rng.uniform(.2, .6)*rng.choice([-1, 1]), rng.uniform(.1, .3), rng.uniform(.15, .4)*rng.choice([-1, 1])
        u = U*rng.uniform(-1, 1, n); e = s*rng.normal(size=n); x = simula(a, c, b, k, u, e)
        if np.all(np.isfinite(x)) and np.abs(x).max() < 20: return k, x, u, (a, c, b)
TRIO = 0b0001101
def clase(m, k):
    if m == (V_CUB if k else V_SEN): return "exacta"
    if (m & ~TRIO) != (V_SEN & ~TRIO): return "error fuera del trio {x, sen, x3}"
    if m == (V_SEN if k else V_CUB): return "cambia seno por cubica (o al reves)"
    return {0: "ninguno del trio", 1: "no ve la no linealidad (uno solo del trio)", 2: "otra pareja del trio (sen y x3)", 3: "pone los tres"}[bin(m & TRIO).count("1")]
def guarda(nom, v):
    p = os.path.join(AQUI, "res_05.json"); d = json.load(open(p)) if os.path.exists(p) else {}
    d[nom] = v; json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
modo = sys.argv[1]; N = 300
if modo in ("mapa_bic", "mapa_omp"):
    f = (lambda X, y: bic_exhaustivo(X, y)[0]) if modo == "mapa_bic" else omp_bic; out = {}
    for s in (0., 1e-5, 1e-3, 1e-2, 5e-2):
        for U in (.1, .2, .3, .5, 1., 2.):
            c = {}; A = []; t = time.process_time(); T = 0
            for sem in range(N):
                k, x, u, _ = universo(sem, U, s, 300); X, y = biblio(x, u); t = time.process_time(); m = f(X, y); T += time.process_time()-t
                q = clase(m, k); c[q] = c.get(q, 0)+1; A.append(np.abs(x).max())
            out[f"ruido {s:g} entrada {U:g}"] = {"|x| maximo": round(float(np.median(A)), 2), **{q: round(100*v/N, 1) for q, v in sorted(c.items())}, "ms por seleccion": round(1e3*T/N, 3)}
    guarda(modo, out)
    for k, v in out.items(): print(k, v)
elif modo == "umbral":
    # cuanto queda del seno al quitarle lo que explican x y x3, con x uniforme en [-A, A]
    def delta(A, alt=lambda x: x**3):
        z, w = np.polynomial.legendre.leggauss(80); x = A*z; w = w/2
        X = np.stack([x, alt(x)], 1); q = np.sqrt(w)[:, None]; c = np.linalg.lstsq(X*q, np.sin(x)*q[:, 0], rcond=None)[0]
        return np.sqrt(np.sum(w*(np.sin(x)-X@c)**2))
    out = {"resto rms del seno tras ajustar x y x3": {A: delta(A) for A in (.25, .5, 1, 1.5, 2, 3)},
           "resto rms del seno frente a racional x/(1+x2/6)": {A: delta(A, lambda x: x/(1+x*x/6)) for A in (.25, .5, 1, 1.5, 2, 3)},
           "ley aproximada A^5*3.19e-4": {A: 3.19e-4*A**5 for A in (.25, .5, 1, 1.5, 2, 3)}}
    tab = {}
    for n in (100, 300, 1000, 10000):
        for s in (1e-5, 1e-4, 1e-3, 1e-2, 5e-2):
            lo, hi = .01, 12.                      # b=0.25; acierto 95 % si b*delta*raiz(n)/(2 s) = 1,645
            for _ in range(60):
                A = (lo+hi)/2
                if .25*delta(A)*np.sqrt(n)/(2*s) < 1.645: lo = A
                else: hi = A
            tab[f"n={n} ruido={s:g}"] = round(hi, 2)
    out["|x| necesario para acertar el 95 % entre seno y cubica (b=0,25)"] = tab
    comp = {}; rng = np.random.default_rng(5)
    for A, s, n in ((.5, 1e-5, 300), (.4, 1e-5, 300), (.3, 1e-5, 300), (1, 1e-3, 300), (1.5, 1e-2, 300), (2, 5e-2, 300), (2, 5e-2, 3000), (3, 5e-2, 300)):
        ok = 0; M = 1000
        for r in range(M):
            x = rng.uniform(-A, A, n); y = .25*np.sin(x)+s*rng.normal(size=n); y2 = y; R = []
            for h in (np.sin(x), x**3):
                X = np.stack([x, h], 1); X = X/np.linalg.norm(X, axis=0); q = np.linalg.qr(X)[0]; e = y-q@(q.T@y); e = e-q@(q.T@e); R.append(e@e)
            ok += R[0] < R[1]
        comp[f"A={A} ruido={s:g} n={n}"] = {"teoria %": round(100*norm.cdf(.25*delta(A)*np.sqrt(n)/(2*s)), 1), "simulado %": 100*ok/M}
    out["comprobacion de la formula"] = comp
    guarda(modo, out); print(json.dumps(out, indent=1, ensure_ascii=False))
elif modo == "fuera":
    # ley bien o mal elegida: mismo error dentro, distinto fuera
    out = {}
    for met, f in (("BIC exhaustivo", lambda X, y: bic_exhaustivo(X, y)[0]), ("OMP voraz", omp_bic)):
        for U in (.2, .5):
            E = {"exacta": [], "mal": []}
            for sem in range(N):
                k, x, u, (a, c, b) = universo(sem, U, 1e-5, 300); X, y = biblio(x, u); m = f(X, y); S = [j for j in range(7) if (m >> j) & 1]
                w = np.linalg.lstsq(X[:, S], y, rcond=None)[0]; rng = np.random.default_rng([151, sem]); fila = []
                for V in (U, 1.):
                    u2 = V*rng.uniform(-1, 1, 300); x2 = simula(a, c, b, k, u2, 1e-5*rng.normal(size=300)); X2, y2 = biblio(x2, u2)
                    fila.append(np.sqrt(np.mean((X2[:, S]@w-y2)**2)))
                E["exacta" if clase(m, k) == "exacta" else "mal"].append(fila)
            out[f"{met}, entrada {U:g}, ruido 1e-5"] = {q: {"universos": len(v), "RMSE mediano mismo rango": float(np.median(np.array(v)[:, 0])), "RMSE mediano con entrada +-1": float(np.nanmedian(np.array(v)[:, 1])), "trayectorias que divergen": int(np.isnan(np.array(v)[:, 1]).sum())} for q, v in E.items() if v}
    guarda(modo, out); print(json.dumps(out, indent=1, ensure_ascii=False))
