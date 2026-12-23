"""PHI-146/149: redes de 16 nodos, 3 entradas por nodo (1440 = 30*16*3), biblioteca cuadratica completa (153 terminos).
Mis elecciones: x_i' = a_i x_i + b_i x_i^2 + suma w_ij x_j (o la variante) + entrada conocida + ruido 1e-4.
Variantes: dentro de la biblioteca; acoplo tanh o seno (fuera); un nodo oculto."""
import json, os, sys, time
import numpy as np
from scipy import stats
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from din import np as _n
D = 16; IJ = [(i, j) for i in range(D) for j in range(i, D)]
def red(rng, var, n, U=.6, s=1e-4):
    A = np.zeros((D, D))
    for i in range(D):
        for j in rng.choice([k for k in range(D) if k != i], 3, replace=False): A[i, j] = rng.uniform(.1, .25)*rng.choice([-1, 1])
    a = rng.uniform(.2, .5, D)*rng.choice([-1, 1], D); b = rng.uniform(-.2, .2, D); x = np.zeros((n+1, D)); u = U*rng.uniform(-1, 1, (n, D))
    f = {"dentro": lambda x: x, "tanh": lambda x: np.tanh(2*x)/2, "seno": np.sin, "oculto": lambda x: x}[var]
    for t in range(n): x[t+1] = a*x[t]+b*x[t]**2+A@f(x[t])+u[t]+s*rng.normal(size=D)
    return A, x, u
def bibq(x):
    X = np.stack([x[:, i] for i in range(x.shape[1])]+[x[:, i]*x[:, j] for i in range(x.shape[1]) for j in range(i, x.shape[1])]+[np.ones(len(x))], 1)
    return X, [(i,) for i in range(x.shape[1])]+[(i, j) for i in range(x.shape[1]) for j in range(i, x.shape[1])]+[()]
def omp(G, g, yy, n, p, tope, gam=2.):
    """voraz + marcha atras con BIC extendido (penaliza el numero de candidatos)"""
    bic = lambda S: n*np.log(max((yy-(g[S]@np.linalg.solve(G[np.ix_(S, S)], g[S]) if S else 0))/n, 1e-26))+len(S)*(np.log(n)+gam*np.log(p))
    S = []; best = (bic([]), [])
    for _ in range(tope):
        c = np.abs(g-(G[:, S]@np.linalg.solve(G[np.ix_(S, S)], g[S]) if S else 0)); c[S] = 0; S = S+[int(np.argmax(c))]; b = bic(S)
        if b < best[0]: best = (b, S)
    while len(S) > 1:
        b, S = min((bic([z for z in S if z != q]), [z for z in S if z != q]) for q in S)
        if b < best[0]: best = (b, S)
    return best[1]
def evalua(var, n, sem, metodo):
    rng = np.random.default_rng([146, sem]); A, x, u = red(rng, var, n+200); ver = D if var != "oculto" else D-1
    x = x[:, :ver]; X, nom = bibq(x[:-1]); Y = x[1:]-u[:, :ver]; esc = np.linalg.norm(X[:n], axis=0); Xn = X/esc; Xa, Xt = Xn[:n], Xn[n:]
    G = Xa.T@Xa; vp = fp = fn = 0; err = []; av = []; t = time.process_time(); p = X.shape[1]
    if metodo == "MC completo" and n > p+20: Gi = np.linalg.inv(G)
    for i in range(ver):
        y = Y[:n, i]; g = Xa.T@y
        if metodo == "voraz": S = omp(G, g, y@y, n, p, min(14, n//4))
        else:
            w = Gi@g; r = y-Xa@w; s2 = r@r/(n-p); S = [int(k) for k in np.flatnonzero(np.abs(w)/np.sqrt(s2*np.diag(Gi)) > stats.t.isf(.005/p/D, n-p))]
        w = np.linalg.lstsq(Xa[:, S], y, rcond=None)[0] if S else np.zeros(0); r = y-Xa[:, S]@w; err.append(Xt[:, S]@w-Y[n:, i])
        pad = {k for q in S for k in nom[q] if k != i}; real = {k for k in range(ver) if A[i, k] != 0}
        vp += len(pad & real); fp += len(pad-real); fn += len(real-pad)
        # aviso: ¿explican el residuo cubos y retardos? (prueba F con correccion por 16 nodos)
        E = np.hstack([x[:n]**3, np.vstack([np.zeros(ver), x[:n-1]])]); Q0 = np.linalg.qr(np.hstack([Xa[:, S], np.ones((n, 1))]))[0]; E = E-Q0@(Q0.T@E); Qe = np.linalg.qr(E)[0]
        k = Qe.shape[1]; a = np.sum((Qe.T@r)**2); r0 = r-Q0@(Q0.T@r); gl = n-Q0.shape[1]-k; av.append(stats.f.sf((a/k)/max((r0@r0-a)/gl, 1e-300), k, gl) if gl > 5 else 1.)
    return vp, fp, fn, np.sqrt(np.mean(np.array(err)**2)), np.mean(np.array(av) < .05/ver), min(av) < .05/ver, time.process_time()-t
out = {}
for var in ("dentro", "tanh", "seno", "oculto"):
    for n in ((40, 80, 160, 320, 640) if var == "dentro" else (320, 640)):
        for met in ("voraz", "MC completo"):
            if met == "MC completo" and n < 200: continue
            M = 6 if var != "dentro" or n < 640 else 10; R = np.array([evalua(var, n, s, met) for s in range(M)], float); vp, fp, fn = R[:, :3].sum(0)
            out[f"{var} | n={n} | {met}"] = v = {"aristas halladas %": round(100*vp/(vp+fn), 1), "aristas falsas por red": round(fp/M, 2), "RMSE mediano": float(f"{np.median(R[:, 3]):.3g}"),
                "nodos con aviso %": round(100*R[:, 4].mean(), 1), "redes con aviso %": round(100*R[:, 5].mean(), 1), "s por red": round(float(np.median(R[:, 6])), 3)}
            print(f"{var:7s} n={n:<4d} {met:12s}", *v.values(), flush=True)
json.dump(out, open(os.path.join(AQUI, "res_09.json"), "w"), indent=1, ensure_ascii=False)
