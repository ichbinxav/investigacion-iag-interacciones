"""Adaptador SENSORES: reconstruir bits exactos preguntando solo «¿hay algún uno en i…j−1?» (1 a 16 seguidas, coste 1)."""
import os, sys
import numpy as np
from sklearn.linear_model import LogisticRegression
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import nucleo as N

R, H = np.arange(16), 820


class Sensores(N.Adaptador):
    """Caso = posición donde empieza un tramo. Estado = (inicio, bits ya resueltos del tramo, k): si k > 0, hay un uno seguro en las k siguientes.

    con: bits conocidos ANTES de cada tramo (solo se lee a la izquierda del inicio). hay(i, j): la única vía para saber algo nuevo."""
    nombre, exacto = 'sensores', True

    def __init__(s, primer_tercio, con, hay, largo=32):
        s.con, s.hay, s.n, s.largo, s.m = con, hay, len(con), largo, {}
        b = primer_tercio; c = b - b.mean(); ac = {l: (c[l:] * c[:-l]).mean() for l in range(10, min(200, len(b) // 3))}
        p = max(ac, key=ac.get); s.p = p, max((l for l in ac if abs(l - p) > 3), key=ac.get)     # dos periodos aparentes (día, semana…)
        z = np.concatenate([np.zeros(H), b]); X = s.hist(z, np.arange(H, len(z))); X = np.vstack([X, X[:1] * 0 + 1, X[:1] * 0])
        s.mod = LogisticRegression(C=3, max_iter=2000).fit(X, np.concatenate([b, [1, 0]]))      # dos filas inventadas: siempre hay ambas clases

    def hist(s, z, i):
        """Resumen del pasado de cada posición i de z (solo usa z[<i])."""
        a = np.concatenate([[0], np.cumsum(z)]); u = np.maximum.accumulate(np.where(z > 0, np.arange(len(z)), -1)); u = np.concatenate([[-1], u])[i]
        F = [z[i - 1], z[i - 2], z[i - 3], *[np.sqrt((a[i] - a[i - w]) / w) for w in (8, 32, 128)], np.log(np.minimum(i - u, 200)) / 5]
        for p in s.p: F += [z[i - p], (a[i - p + 3] - a[i - p - 2]) / 5, sum(z[i - k * p] for k in (1, 2, 3, 4)) / 4]
        return np.column_stack(F)

    def nada(s, e):
        """nada[m] = probabilidad estimada de que no haya unos en las m siguientes (m = 0…16)."""
        i = e[0] + len(e[1])
        if i not in s.m:
            z = np.concatenate([np.zeros(H), s.con[max(0, e[0] - H):e[0]], e[1], np.zeros(16)]); assert z.min() >= 0
            s.m[i] = np.concatenate([[1], np.cumprod(1 - s.mod.predict_proba(s.hist(z, len(z) - 16 + R))[:, 1])])
        return s.m[i]

    def mitad(s, e):
        """Longitud que deja el sí y el no más igualados, según el resumen del pasado."""
        q = s.nada(e); k = e[2]; t = k - 1 if k else min(16, s.n - e[0] - len(e[1]))
        v = (q[1:t + 1] - (q[k] if k else 0)) / (1 - q[k] if k else 1); return int(np.abs(v - .5).argmin()) + 1, t

    def inicio(s, c): return c, (), 0
    def unidades(s, e): return len(e[1])
    def puede_parar(s, e): return not e[2] and len(e[1]) >= min(s.largo, s.n - e[0])
    def fallo(s, e): return 0.0
    def longitudes(s, e):
        m, t = s.mitad(e); d = {}
        for a, l in (('una', 1), ('mitad', m), ('menos', m - 1), ('mas', m + 1), ('corta', m // 2), ('larga', 2 * m)):
            if 1 <= l <= t: d[a] = l
        return d
    def acciones(s, e): return [] if s.puede_parar(e) else [(a, 1.0) for a in s.longitudes(e)]
    def aplica(s, e, a):
        l = s.longitudes(e)[a]; c, b, k = e; i = c + len(b)
        if s.hay(i, i + l): k = l
        else: b += (0,) * l; k = max(0, k - l)
        return (c, b + (1,), 0) if k == 1 else (c, b, k)                   # un uno acorralado no necesita pregunta
    def rasgos(s, e):
        if s.puede_parar(e): return (0.0,) * 6
        q = s.nada(e); m, t = s.mitad(e); return e[2], m, t, 1 - q[1], q[4], q[16]
