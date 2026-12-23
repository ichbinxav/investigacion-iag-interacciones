"""Adaptador: reconocer un dígito leyendo la imagen por zonas. Incluye el modelo que predice con información parcial."""
import numpy as np, nucleo as N
from scipy.special import ndtr
from sklearn.cluster import KMeans

ZONAS = [[8 * f + c for f in (2 * i, 2 * i + 1) for c in cs] for i in range(4) for cs in ((0, 1, 2), (3, 4), (5, 6, 7))]
COSTE = np.array([len(z) for z in ZONAS]); Z = len(ZONAS); TODO = 2 ** Z - 1
PIX = [np.array([p for b in range(Z) if m >> b & 1 for p in ZONAS[b]], int) for m in range(TODO + 1)]


class Modelo:
    """Mezcla gaussiana de covarianza común. Para cada subconjunto de zonas m: pesos lineales W, término b y separación D entre centros."""
    def __init__(s, X, y, k=3, encoge=.1):
        s.k = k; s.M = []; R = []; p = []
        for c in range(10):
            km = KMeans(k, n_init=3, random_state=0).fit(X[y == c]); s.M.append(km.cluster_centers_)
            R.append(X[y == c] - km.cluster_centers_[km.labels_]); p.append(np.bincount(km.labels_, minlength=k) / len(X))
        s.M = np.concatenate(s.M); R = np.concatenate(R); S = R.T @ R / len(R); s.S = (1 - encoge) * S + encoge * np.eye(64) * np.trace(S) / 64
        s.lp = np.log(np.concatenate(p)); s.c = {}; s.D = np.zeros((TODO + 1, 10 * k, 10 * k), np.float32)
        for m in range(1, TODO + 1):
            i = PIX[m]; W = np.linalg.solve(s.S[np.ix_(i, i)], s.M[:, i].T); G = s.M[:, i] @ W; d = np.diag(G)
            s.c[m] = W, s.lp - d / 2; s.D[m] = d[:, None] + d - 2 * G
    def puntua(s, X, m):
        """Logaritmo de la probabilidad de cada centro (sin normalizar) usando solo los píxeles de m."""
        return X[:, PIX[m]] @ s.c[m][0] + s.c[m][1] if m else np.tile(s.lp, (len(X), 1))


class Digitos(N.Adaptador):
    nombre = 'digitos'
    def __init__(s, modelo, X, orden):
        s.mo, s.X, s.orden, s.t = modelo, X, orden, {}; s.ref = s.mira(TODO)[0]
    def mira(s, m):
        """Para todas las imágenes, con solo las zonas de m: respuesta, rasgos, zona que mejor separa a los dos candidatos y zona mejor contando a todos."""
        if m not in s.t:
            k = s.mo.k; n = len(s.X); i = np.arange(n); L = s.mo.puntua(s.X, m).reshape(n, 10, k); L = L - L.max((1, 2), keepdims=True); P = np.exp(L).sum(2); P /= P.sum(1, keepdims=True)
            o = np.argsort(-P, 1); a, b = o[:, 0], o[:, 1]; ce = L.argmax(2) + k * np.arange(10); ca = ce[i, a]; cb = ce[i, b]; D = s.mo.D
            l = np.log(P[i, a] / np.maximum(P[i, b], 1e-30)); d = np.maximum(D[TODO][ca, cb] - D[m][ca, cb], 1e-9); r = np.sqrt(d); q = 1 / (1 + np.exp(-l))
            cambia = q * ndtr(-(l + d / 2) / r) + (1 - q) * ndtr(-(l - d / 2) / r)          # ¿cambiará la respuesta lo que falta por leer?
            par = np.full((n, Z), -1.); todos = par.copy(); w = np.sqrt(P * P[i, a][:, None]); w[i, a] = 0; quedan = [z for z in range(Z) if not m >> z & 1]
            for z in quedan:
                E = (D[m | 1 << z] - D[m])[ca[:, None], ce]; par[:, z] = E[i, b] / COSTE[z]; todos[:, z] = (w * (1 - np.exp(-E / 8))).sum(1) / COSTE[z]   # cota de Bhattacharyya
            x = np.stack([-np.log(cambia + 1e-12), -np.log(1 - P[i, a] + 1e-12), l, par.max(1), np.log(todos.max(1) + 1e-12 if quedan else 1e-12 + 0 * l)], 1)
            s.t[m] = a, x, dict(par=par.argmax(1), todos=todos.argmax(1))
        return s.t[m]
    def inicio(s, c): return c, 0
    def zona(s, e, a): return next(z for z in s.orden if not e[1] >> z & 1) if a == 'fija' else int(s.mira(e[1])[2][a][e[0]])
    def acciones(s, e): return [(a, float(COSTE[s.zona(e, a)])) for a in ('todos', 'par', 'fija')] if e[1] != TODO else []
    def aplica(s, e, a): return e[0], e[1] | 1 << s.zona(e, a)
    def rasgos(s, e): return s.mira(e[1])[1][e[0]].tolist()
    def fallo(s, e): return float(s.mira(e[1])[0][e[0]] != s.ref[e[0]])


def orden_fijo(modelo, X, ref):
    """Orden voraz: en cada paso, la zona que más acuerdo con la respuesta completa añade por píxel."""
    m, o = 0, []; ac = lambda m: (modelo.puntua(X, m).argmax(1) // modelo.k == ref).mean()
    while len(o) < Z:
        b = ac(m); z = max((z for z in range(Z) if not m >> z & 1), key=lambda z: (ac(m | 1 << z) - b) / COSTE[z]); o.append(z); m |= 1 << z
    return o
