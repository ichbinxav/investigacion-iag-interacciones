"""Pregunta 4: si la ley verdadera no esta en la biblioteca {x, previo, sen x, x3, x2, u, 1}, ¿avisa?
Se elige siempre por BIC exhaustivo con n=300 (100 semillas por ley). Se miden error y tres avisos baratos.
Uso: 08_fuera_biblioteca.py ruido amplitud_de_entrada"""
import json, os, sys, time
import numpy as np
from scipy import stats
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from din import *
LEYES = {   # nombre: (dentro de la biblioteca, funcion(x, h, u, t, z) -> x siguiente sin ruido). h = historia
 "DENTRO seno":            (1, lambda x, p, q, u, t, z: .3*x+.2*p+.5*np.sin(x)+u),
 "DENTRO cubica":          (1, lambda x, p, q, u, t, z: .6*x+.2*p-.06*x**3+u),
 "tanh(2x)":               (0, lambda x, p, q, u, t, z: .3*x+.2*p+.5*np.tanh(2*x)+u),
 "racional x/(1+x2)":      (0, lambda x, p, q, u, t, z: .3*x+.2*p+.8*x/(1+x*x)+u),
 "valor absoluto":         (0, lambda x, p, q, u, t, z: .3*x+.2*p+.3*abs(x)+u),
 "coseno rapido cos(3x)":  (0, lambda x, p, q, u, t, z: .3*x+.2*p+.2*np.cos(3*x)+u),
 "retardo 3":              (0, lambda x, p, q, u, t, z: .3*x+.2*p+.3*np.sin(x)+.2*q+u),
 "oculta con memoria":     (0, lambda x, p, q, u, t, z: .3*x+.3*np.sin(x)+z+u),
 "producto x*u":           (0, lambda x, p, q, u, t, z: .3*x+.2*p+.3*np.sin(x)+u+.15*x*u),
 "coeficiente que deriva": (0, lambda x, p, q, u, t, z: (.2+.3*t/300)*x+.2*p+.3*np.sin(x)+u)}
def serie(f, n, U, s, rng):
    x = np.zeros(n+3); u = U*rng.uniform(-1, 1, n); e = s*rng.normal(size=n); z = 0.
    for t in range(n):
        x[t+3] = f(x[t+2], x[t+1], x[t], u[t], t, z)+e[t]; z = .6*z+.15*x[t+2]
    return x, u
def matriz(x, u): return biblio(x[1:], u)
def nucleo(Z, y, gammas=(.1, .3, 1.)):
    """regresion de nucleo con alfa por validacion cruzada generalizada"""
    m, d = Z.mean(0), Z.std(0)+1e-12; A = (Z-m)/d; D = ((A[:, None]-A[None])**2).sum(2); best = None; yc = y-y.mean()
    for g_ in gammas:
        w, V = np.linalg.eigh(np.exp(-g_*D)); w = np.maximum(w, 0); c = V.T@yc
        for al in 10.**np.arange(-8, 2):
            f = al/(w+al); gcv = np.mean((f*c)**2)/np.mean(f)**2
            if best is None or gcv < best[0]: best = (gcv, g_, V@(c/(w+al)))
    return lambda Q: np.exp(-best[1]*((((Q-m)/d)[:, None]-A[None])**2).sum(2))@best[2]+y.mean()
def extra(x, u):
    p, q, r, r2 = x[2:-1], x[1:-2], x[:-3], np.r_[0, x[:-4]]; k = np.abs(p).max()
    return np.stack([np.polynomial.legendre.Legendre.basis(j)(p/k) for j in range(1, 9)]+[q, q*q, q**3, p*q, p*p*q, p*u, q*u, u*u, r, r2, r*p, np.linspace(-1, 1, len(p)), np.linspace(-1, 1, len(p))*p], 1)
if __name__ == "__main__":
    s = float(sys.argv[1]); U0 = float(sys.argv[2]); M = 100; out = {}; T = {"bic": [], "white": [], "F": [], "nucleo": []}
    for nom, (dentro, f) in LEYES.items():
        R = []
        for sem in range(M):
            rng = np.random.default_rng([157, sem]); x, u = serie(f, 300, U0, s, rng); X, y = matriz(x, u); n = len(y)
            t = time.process_time(); m = bic_exhaustivo(X, y)[0]; S = [j for j in range(7) if (m >> j) & 1]; w = np.linalg.lstsq(X[:, S], y, rcond=None)[0]; r = y-X[:, S]@w; T["bic"].append(time.process_time()-t)
            # aviso 1: residuo con memoria (Ljung-Box, 10 retardos)
            t = time.process_time(); z = r-r.mean(); ac = np.array([z[k:]@z[:-k] for k in range(1, 11)])/(z@z); p1 = stats.chi2.sf(n*(n+2)*np.sum(ac**2/(n-np.arange(1, 11))), 10); T["white"].append(time.process_time()-t)
            # aviso 2: el residuo se explica con un diccionario mas ancho (prueba F)
            t = time.process_time(); Q0 = np.linalg.qr(X[:, S])[0]; E = extra(x, u); E = E-Q0@(Q0.T@E); E = E/np.linalg.norm(E, axis=0)
            U_, sv, _ = np.linalg.svd(E, full_matrices=False); Qe = U_[:, sv > 1e-8*sv[0]]; k = Qe.shape[1]; a = np.sum((Qe.T@r)**2); b = r@r-a
            p2 = stats.f.sf((a/k)/(b/(n-len(S)-k)), k, n-len(S)-k); T["F"].append(time.process_time()-t)
            # aviso 3: un modelo sin ley predice mejor en el ultimo tercio
            t = time.process_time(); Z = np.stack([x[2:-1], x[1:-2], x[:-3], u], 1); c = 200
            wc = np.linalg.lstsq(X[:c, S], y[:c], rcond=None)[0]; e1 = (y[c:]-X[c:, S]@wc)**2; pk = nucleo(Z[:c], y[:c]); e2 = (y[c:]-pk(Z[c:]))**2
            d = e1-e2; p3 = stats.t.sf(d.mean()/(d.std(ddof=1)/np.sqrt(len(d))), len(d)-1); T["nucleo"].append(time.process_time()-t)
            # error de un paso en datos nuevos: mismo rango y doble rango
            fila = []
            for V in (U0, 2*U0):
                x2, u2 = serie(f, 200, V, s, np.random.default_rng([158, sem])); X2, _ = matriz(x2, u2); Z2 = np.stack([x2[2:-1], x2[1:-2], x2[:-3], u2], 1)
                ver = x2[3:]                       # incluye el ruido: 1,0 es lo mejor posible
                fila += [np.sqrt(np.mean((X2[:, S]@w-ver)**2))/s, np.sqrt(np.mean((pk(Z2)-ver)**2))/s]
            R.append([p1 < .05/3, p2 < .05/3, p3 < .05/3, min(p1, p2, p3) < .05/3, len(S)]+fila+[np.std(r)/np.std(y)])
        R = np.array(R, float); a = R[:, :4].mean(0)*100
        out[nom] = {"terminos elegidos": float(np.median(R[:, 4])), "residuo / señal %": round(100*float(np.median(R[:, 9])), 2),
           "error/ruido ley, mismo rango": round(float(np.median(R[:, 5])), 2), "error/ruido sin ley, mismo rango": round(float(np.median(R[:, 6])), 2),
           "error/ruido ley, doble rango": round(float(np.nanmedian(R[:, 7])), 2), "error/ruido sin ley, doble rango": round(float(np.nanmedian(R[:, 8])), 2),
           "avisa % (memoria, diccionario ancho, nucleo, alguno)": [round(float(q), 1) for q in a]}
        print(f"{nom:24s}", *out[nom].values())
    p = os.path.join(AQUI, "res_08.json"); d = json.load(open(p)) if os.path.exists(p) else {}
    d[f"ruido {s:g}, entrada {U0:g}"] = out; d[f"ms por caso, ruido {s:g}, entrada {U0:g} (elegir ley, memoria, diccionario, nucleo)"] = [round(1e3*float(np.median(v)), 3) for v in T.values()]
    json.dump(d, open(p, "w"), indent=1, ensure_ascii=False); print({k: round(1e3*float(np.median(v)), 3) for k, v in T.items()})
