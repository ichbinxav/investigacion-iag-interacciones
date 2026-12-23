"""PHI-139/145: Henon y campo de 32 nodos (ecuaciones dadas en el documento) y PHI-136/138 (parametros mios)."""
import json, os
import numpy as np
from sklearn.kernel_ridge import KernelRidge
AQUI = os.path.dirname(os.path.abspath(__file__)); out = {}
np.seterr(all="ignore")   # en este Mac cada producto de matrices da un aviso falso (comprobado: 2000 de 2000, diferencia 3,6e-15)
import warnings; warnings.filterwarnings("ignore")
def henon(n, rng, s=0., quema=100):
    while True:
        x = [*rng.uniform(-.3, .3, 2)]
        for t in range(n+quema): x.append(1-1.4*x[-1]**2+.3*x[-2]+s*rng.normal())
        if np.abs(x).max() < 3: return np.array(x[quema+2-2:])
bib = lambda x, y: np.stack([np.ones_like(x), x, y, x*x, x*y, y*y], 1)
VER = np.array([1, 0, .3, -1.4, 0, 0])
def horizonte(w, x0, x1, tope=400, tol=.1):
    a = [x0, x1]; b = [x0, x1]
    for t in range(tope):
        a.append(1-1.4*a[-1]**2+.3*a[-2]); x, y = b[-1], b[-2]
        b.append(w[0]+w[1]*x+w[2]*y+w[3]*x*x+w[4]*x*y+w[5]*y*y)
        if not abs(a[-1]-b[-1]) < tol: return t+1
    return tope
r = {}
for s in (0, 1e-6, 1e-4, 1e-2):
    for n in (6, 20, 100, 500):
        E, Hz, S = [], [], []
        for k in range(60):
            rng = np.random.default_rng([139, k]); x = henon(n+1, rng, s); X = bib(x[1:-1], x[:-2]); y = x[2:]
            w = np.linalg.lstsq(X, y, rcond=None)[0]; z = henon(1000, rng)
            E.append(np.sqrt(np.mean((bib(z[1:-1], z[:-2])@w-z[2:])**2))); Hz.append(horizonte(w, z[0], z[1]))
            S.append(np.abs(w-VER).max())
        r[f"ruido {s:g}, n={n}"] = {"RMSE a un paso mediana [min,max]": [float(np.median(E)), float(np.min(E)), float(np.max(E))],
                                    "pasos utiles prediciendo solo": float(np.median(Hz)), "peor error de coeficiente": float(np.median(S))}
out["henon minimos cuadrados 6 terminos"] = r
# rival sin ley: regresion de nucleo con dos retardos
r = {}
for s in (0, 1e-2):
    for n in (20, 100, 500):
        E = []
        for k in range(15):
            rng = np.random.default_rng([139, k]); x = henon(n+1, rng, s); z = henon(1000, rng); best = None
            Z, Y = np.stack([x[1:-1], x[:-2]], 1), x[2:]; c = max(4, int(.8*len(Y)))
            for g in (.1, .3, 1, 3):
                for al in (1e-10, 1e-7, 1e-4, 1e-2):
                    e = np.mean((KernelRidge(alpha=al, kernel="rbf", gamma=g).fit(Z[:c], Y[:c]).predict(Z[c:])-Y[c:])**2)
                    if best is None or e < best[0]: best = (e, g, al)
            m = KernelRidge(alpha=best[2], kernel="rbf", gamma=best[1]).fit(Z, Y)
            E.append(np.sqrt(np.mean((m.predict(np.stack([z[1:-1], z[:-2]], 1))-z[2:])**2)))
        r[f"ruido {s:g}, n={n}"] = float(np.median(E))
out["henon rival sin ley (nucleo, 2 retardos): RMSE a un paso"] = r
# error de coeficiente 0,35 -> 0,349247
x = henon(20000, np.random.default_rng(0)); sd = x.std()
out["cambio 0.349247: ruido que lo explica segun n (error tipico = 0.000753)"] = {n: float(.000753*sd*np.sqrt(n)) for n in (20, 50, 100, 200)}

# --------- campo -----------
def campo(u): return .78*u+.15*(np.roll(u, 1)+np.roll(u, -1))-.08*u*u
r = {}; E = []; W = []; t_const = []; cond = {}
for k in range(200):
    rng = np.random.default_rng([140, k]); u = rng.uniform(0, 1.5, 32); v = campo(u)
    w = np.linalg.lstsq(np.stack([u, np.roll(u, 1)+np.roll(u, -1), u*u], 1), v, rcond=None)[0]
    z = rng.uniform(0, 1.5, (50, 32)); p = w[0]*z+w[1]*(np.roll(z, 1, 1)+np.roll(z, -1, 1))+w[2]*z*z
    E.append(np.sqrt(np.mean((p-np.array([campo(q) for q in z]))**2))); W.append(np.abs(w-[.78, .15, -.08]).max())
    q = u; e = []
    for t in range(400):
        e.append(np.sqrt(np.mean((q-1)**2)))
        if k < 20 and t in (0, 10, 50, 100, 200, 400-1):
            A = np.stack([q, np.roll(q, 1)+np.roll(q, -1), q*q], 1); cond.setdefault(t, []).append(np.linalg.cond(A/np.linalg.norm(A, axis=0)))
        q = campo(q)
    t_const.append([next((t for t in range(400) if e[t] < tol), 400) for tol in (1e-2, 1e-4, 1e-8)])
r["una sola foto (32 ecuaciones, 3 incognitas): RMSE mediana [min,max]"] = [float(np.median(E)), float(np.min(E)), float(np.max(E))]
r["peor error de coeficiente"] = float(np.max(W))
r["pasos hasta que el campo solo es la constante 1 (error<1e-2,1e-4,1e-8)"] = np.median(t_const, 0).tolist()
r["numero de condicion si la foto se toma en el paso t"] = {t: float(np.median(c)) for t, c in cond.items()}
# vecinos sin dar: cada nodo contra los 32 + su cuadrado, estados iniciales libres
def descubre(nfotos, s, k, poda):
    """OMP con BIC; con poda=True, OMP largo y despues quitar terminos uno a uno (adelante-atras)"""
    rng = np.random.default_rng([141, k]); U = rng.uniform(0, 1.5, (nfotos, 32)); V = np.array([campo(q) for q in U])+s*rng.normal(size=(nfotos, 32))
    ok = 0; esc = np.hstack([U-U.mean(0), U**2-(U**2).mean(0)]); esc = esc/np.linalg.norm(esc, axis=0); n = nfotos
    G = esc.T@esc
    bic = lambda S, y, g: n*np.log(max((y@y-g[S]@np.linalg.solve(G[np.ix_(S, S)], g[S]))/n, 1e-13))+len(S)*np.log(64*n) if S else n*np.log(y@y/n)
    for i in range(32):
        y = V[:, i]-V[:, i].mean(); g = esc.T@y; S = []; best = (bic([], y, g), [])
        for _ in range(min(16 if poda else 8, n-3)):
            c = np.abs(g-(G[:, S]@np.linalg.solve(G[np.ix_(S, S)], g[S]) if S else 0)); c[S] = 0; S = S+[int(np.argmax(c))]
            b = bic(S, y, g)
            if b < best[0]: best = (b, S)
        if poda:
            if n > 80: S = list(range(64))                  # hay datos de sobra: empezar con todos los terminos
            while len(S) > 1:
                b, S = min((bic([z for z in S if z != q], y, g), [z for z in S if z != q]) for q in S)
                if b < best[0]: best = (b, S)
        ok += sorted(best[1]) == sorted([i, (i-1) % 32, (i+1) % 32, 32+i])
    return ok/32
for poda in (False, True):
    r["vecinos NO dados: % de nodos con estructura exacta, "+("OMP con marcha atras" if poda else "OMP simple")] = {f"ruido {s:g}": {n: 100*float(np.mean([descubre(n, s, k, poda) for k in range(4)])) for n in (15, 20, 30, 50, 100, 200)} for s in (0, .01, .05)}
out["campo"] = r

# --------- PHI-136: 200 pasos autonomos en sistemas estables ----------
def genera(rng, ord_):
    while True:
        a = rng.uniform(-.8, .8, ord_); q = rng.uniform(-.3, .3); b = rng.uniform(-.5, .5)
        if np.abs(np.roots(np.r_[1, -a])).max() > .95: continue
        x = [*rng.uniform(-1, 1, ord_)]
        for t in range(400):
            x.append(b+np.dot(a, x[-1:-1-ord_:-1])+q*x[-1]**2)
            if abs(x[-1]) > 5: break
        if np.abs(x).max() < 5: return a, q, b
def paso(a, q, b, h): return b+np.dot(a, h[-1:-1-len(a):-1])+q*h[-1]**2
R = []
for k in range(60):
    rng = np.random.default_rng([136, k]); o = 1+k % 3; a, q, b = genera(rng, o); s = 1e-3
    filas, ys = [], []
    for e in range(10):                                     # diez trayectorias cortas de aprendizaje
        h = [*rng.uniform(-1, 1, o)]
        for t in range(20):
            n_ = paso(a, q, b, h)+s*rng.normal()
            if abs(n_) > 5: break
            filas.append([1, *h[-1:-1-o:-1], h[-1]**2]); ys.append(n_); h.append(n_)
    w = np.linalg.lstsq(np.array(filas), np.array(ys), rcond=None)[0]
    h = [*rng.uniform(-1, 1, o)]; p = list(h)
    for t in range(200):
        h.append(paso(a, q, b, h)); p.append(w[0]+np.dot(w[1:-1], p[-1:-1-o:-1])+w[-1]*p[-1]**2)
        if abs(h[-1]) > 5: break
    h, p = np.array(h[o:]), np.array(p[o:]); z = b/(1-a.sum())
    R.append([np.sqrt(np.mean((h-p)**2))/np.sqrt(np.mean(h**2)), np.sqrt(np.mean((h-h[-1])**2))/np.sqrt(np.mean(h**2)),
              np.mean(np.abs(h-h[-1]) < 1e-3*max(1e-9, np.sqrt(np.mean(h**2))))])
R = np.array(R)
out["PHI-136 estables, 200 pasos solos (ruido 1e-3, mio)"] = {"error relativo mediano de la ley %": 100*float(np.median(R[:, 0])),
   "error relativo mediano de decir siempre el punto fijo %": 100*float(np.median(R[:, 1])), "fraccion mediana de los 200 pasos ya quietos (<0,1%)": float(np.median(R[:, 2]))}
json.dump(out, open(os.path.join(AQUI, "res_04.json"), "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
