"""PHI-36 (leyes y controles), variable oculta con memoria propia (reparacion con un retardo mas) y nodos avisados con un nodo oculto."""
import json, os, sys
import numpy as np
from scipy import stats
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from din import *
out = {}
# ---- PHI-36: 3 puntos ajustan una cuadratica; hacen falta mas para rechazar ----
rng = np.random.default_rng(36)
def acepta(x, tol, n):
    X = np.stack([np.ones(n), x[:n], x[:n]**2], 1); y = x[1:n+1]; w = np.linalg.lstsq(X, y, rcond=None)[0]
    return np.abs(X@w-y).max() < tol, w
ok = pred = 0
for k in range(120):
    a, b, c = rng.uniform(-.5, .5), rng.uniform(-.9, .9), (rng.uniform(-.5, .5) if k % 2 else 0.); x = [rng.uniform(-1, 1)]
    f = lambda z: a+b*z+c*z*z
    for t in range(5): x.append(f(x[-1]))
    s, w = acepta(np.array(x), 1e-9, 5); ok += s; q = rng.uniform(-1, 1, 50); pred += int((np.abs(w[0]+w[1]*q+w[2]*q*q-f(q)) < 1e-6).sum())
out["PHI-36 leyes aceptadas de 120 con 5 transiciones; predicciones buenas de 6000 (<1e-6)"] = [int(ok), pred]
r = {}
for nom, f in {"ruido puro": None, "seno grande 2 sen x": lambda z: 2*np.sin(z)+.3, "seno pequeno 0,9 sen x (|x|<0,1)": lambda z: .9*np.sin(z)}.items():
    for n, tol in ((3, 1e-9), (5, 1e-9), (5, 1e-4)):
        c = 0
        for k in range(400):
            x = [rng.uniform(-1, 1)*(.1 if "pequeno" in nom else 1)]
            for t in range(n): x.append(rng.uniform(-1, 1) if f is None else f(x[-1]))
            c += acepta(np.array(x), tol, n)[0]
        r[f"{nom}, {n} transiciones, tolerancia {tol:g}"] = 100*c/400
out["PHI-36 controles aceptados por error %"] = r
# ---- oculta con memoria: z' = 0,6 z + 0,15 x ----
r = {}
for s in (0., .01, .05):
    E = {"biblioteca del documento": [], "con sen(previo) y u previa": []}
    for sem in range(100):
        g_ = np.random.default_rng([160, sem]); n = 600; x = np.zeros(n+2); u = 1.5*g_.uniform(-1, 1, n); e = s*g_.normal(size=n); z = 0.
        for t in range(n): x[t+2] = .3*x[t+1]+.3*np.sin(x[t+1])+z+u[t]+e[t]; z = .6*z+.15*x[t+1]
        X, y = biblio(x, u); X, y = X[1:], y[1:]; Xb = np.column_stack([X, np.sin(x[1:-2]), u[:-1]]); c = 300
        for nom, M in zip(E, (X, Xb)):
            w = np.linalg.lstsq(M[:c], y[:c], rcond=None)[0]; E[nom].append(np.sqrt(np.mean((M[c:]@w-y[c:])**2)))
    r[f"ruido {s:g}"] = {k: float(f"{np.median(v):.3g}") for k, v in E.items()}
out["oculta con memoria: RMSE en datos nuevos"] = r
# ---- nodo oculto: ¿los nodos avisados son sus hijos? ----
src = open(os.path.join(AQUI, "09_redes.py")).read().split("\nout = {}")[0]; ns = {"__file__": os.path.join(AQUI, "09_redes.py")}; exec(compile(src, "redes", "exec"), ns)
vp = fp = fn = 0
for sem in range(20):
    g_ = np.random.default_rng([161, sem]); n = 640; A, x, u = ns["red"](g_, "oculto", n); x = x[:, :15]; X, nom = ns["bibq"](x[:-1]); Y = x[1:]-u[:, :15]
    X = X/np.linalg.norm(X, axis=0); Q = np.linalg.qr(X)[0]; E = np.hstack([x[:n]**3, np.vstack([np.zeros(15), x[:n-1]])]); E = E-Q@(Q.T@E); Qe = np.linalg.qr(E)[0]; k = Qe.shape[1]
    for i in range(15):
        r_ = Y[:, i]-Q@(Q.T@Y[:, i]); a = np.sum((Qe.T@r_)**2); gl = n-Q.shape[1]-k; av = stats.f.sf((a/k)/((r_@r_-a)/gl), k, gl) < .05/15; h = A[i, 15] != 0
        vp += av and h; fp += av and not h; fn += (not av) and h
out["nodo oculto, 20 redes, n=640: hijos avisados, no hijos avisados, hijos sin aviso"] = [int(vp), int(fp), int(fn)]
json.dump(out, open(os.path.join(AQUI, "res_10.json"), "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
