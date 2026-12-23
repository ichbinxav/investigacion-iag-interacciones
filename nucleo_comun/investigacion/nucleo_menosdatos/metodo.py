"""Certificación de reglas de umbral con TODOS los casos. No depende de ninguna aplicación.

Una familia = (rasgo, signo, acción). Se representa por sucesos: al bajar el umbral u desde +infinito, cada caso
cambia de parada cuando u alcanza un récord de signo*rasgo; el suceso guarda ese valor y cuánto cambia el fallo."""
import math, numpy as np

def k_max(n, r, d):
    """Mayor k con P(Bin(n,r) <= k) <= d; -1 si ni k=0 vale. En logaritmos: no se desborda."""
    ac, k, l = 0.0, -1, n * math.log1p(-r)
    while k + 1 <= n:
        ac += math.exp(l)
        if ac > d: return k
        k += 1; l += math.log((n - k) / (k + 1)) + math.log(r / (1 - r)) if k < n else 0
    return k

def sucesos(V, F):
    """V[i,t]: signo*rasgo en el paso t (-inf si ahí no se puede parar). F[i,t]: fallo si se para en t. La última columna es el final."""
    n, T = V.shape; m = np.maximum.accumulate(V, 1); rec = V > np.concatenate([np.full((n, 1), -np.inf), m[:, :-1]], 1)
    i, t = np.nonzero(rec); sig = np.full(len(i), T - 1); mismo = np.flatnonzero(i[1:] == i[:-1]); sig[mismo] = t[mismo + 1]
    o = np.argsort(-V[i, t], kind='stable'); return i[o], V[i, t][o], (F[i, t] - F[i, sig])[o]

def umbral(suc, dentro, tope):
    """Menor u tal que en todos los u' >= u los fallos de los casos 'dentro' no pasan de tope. inf = referencia."""
    i, v, d = suc; m = dentro[i]; v, d = v[m], d[m]
    if tope < 0 or not len(v): return math.inf
    fin = np.append(v[1:] != v[:-1], True); c = np.cumsum(d)[fin]; w = v[fin]; malo = np.flatnonzero(c > tope + 1e-9)
    j = malo[0] if len(malo) else len(w); return w[j - 1] if j else math.inf
