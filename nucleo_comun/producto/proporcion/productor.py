"""Lado del proveedor: fabrica certificados. Puede usar coma flotante y equivocarse: el verificador lo recalcula con enteros."""
import hashlib, hmac, json
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, hstack, identity
import verificador as V
def sella(d): return json.dumps(d, separators=(',', ':')).encode()
def problema(**k): return sella(dict(formato='basta-problema/1', **k))
def obligaciones(p, resp, x):
    """a[j,i], b[j] con lo leído en x (dict). Lo no leído cuenta con su aporte máximo."""
    n = p['n']; d = p['dominio']; dom = [d] * n if type(d[0]) is int else d; R, C, A, b = [], [], [], []
    for j, (I, W, t, pos) in enumerate(V.filas(p, resp)):
        base = 0
        for i, w in zip(I, W):
            w = w if pos else -w; lo, hi = dom[i]; peor = min(w * lo, w * hi); base += peor; a = w * x[i] - peor if i in x else abs(w) * (hi - lo)
            if a: R.append(j); C.append(i); A.append(a)
        b.append((t if pos else 1 - t) - base)
    return coo_matrix((A, (R, C)), (len(b), n), dtype=float).tocsr(), np.array(b, float)
def suelo(p, resp, x, den=10**9):
    a, b = obligaciones(p, resp, x); n = p['n']; c = np.array([p['costes']] * n if type(p['costes']) is int else p['costes'], float); m = len(b)
    esc = max(1.0, abs(a).max()); r = linprog(np.r_[-b / esc, np.ones(n)], A_ub=hstack([a.T / esc, -identity(n)]).tocsr(), b_ub=c, bounds=(0, None), method='highs')
    den = int(min(den * esc, 2**52)); y = [[j, int(v / esc * den)] for j, v in enumerate(r.x[:m]) if v / esc * den >= 1]
    A = a.tocsc(); carga = [0] * n; dual = 0                      # L exacto, con enteros
    for j, v in y:
        dual += int(b[j]) * v
        for k in range(a.indptr[j], a.indptr[j + 1]): carga[a.indices[k]] += int(a.data[k]) * v
    dual -= sum(max(0, s - int(ci) * den) for s, ci in zip(carga, c))
    return dict(den=den, y=y, L=max(0, -(-dual // den)))
def certifica(pb, resp, leido, **mas):
    p = json.loads(pb); return sella(dict(formato='basta-certificado/1', problema_sha256=hashlib.sha256(pb).hexdigest(), respuesta=resp, leido=[[int(i), int(v)] for i, v in leido], suelo=suelo(p, resp, dict(leido)), **mas))
def merkle(x, clave):
    n = len(x); sal = [hmac.new(clave, str(i).encode(), 'sha256').hexdigest()[:32] for i in range(n)]; N = 1
    while N < n: N *= 2
    niv = [[V.sha(b'h' + f'{i}|{int(x[i])}|{sal[i]}'.encode()) if i < n else bytes(32) for i in range(N)]]
    while len(niv[-1]) > 1: u = niv[-1]; niv.append([V.sha(b'n' + u[i] + u[i + 1]) for i in range(0, len(u), 2)])
    def prueba(i): return [sal[i], [u[(i >> k) ^ 1].hex() for k, u in enumerate(niv[:-1])]]
    return niv[-1][0].hex(), prueba
def lee_ventanas(x, w, k, derecha=True):
    n = len(x); visto = {}; r = ''
    for s in range(n - w + 1):
        u = sum(visto.get(i, 0) for i in range(s, s + w)); c = sum(i in visto for i in range(s, s + w)) - u
        for i in (range(s + w - 1, s - 1, -1) if derecha else range(s, s + w)):
            if u >= k or c >= w - k + 1: break
            if i not in visto: visto[i] = int(x[i]); u += visto[i]; c += 1 - visto[i]
        r += '1' if u >= k else '0'
    return r, list(visto.items())
def lee_argmax(x, W, b, hi, orden=None):
    """Para cuando la clase líder gana en el peor caso. orden=None: lee el píxel más dudoso entre el líder y su rival más cercano."""
    K, n = W.shape; vis = []; libre = np.ones(n, bool); suma = b.astype(np.int64).copy(); dif = W[:, None, :] - W[None, :, :]
    peor = np.minimum(dif, 0) * hi; q = 0
    while True:
        c = int(np.argmax(suma + (np.maximum(W, 0) + np.minimum(W, 0))[:, libre].sum(1) * hi // 2)); m = suma[c] - suma + peor[c][:, libre].sum(1); m[:c] -= 1; m[c] = 1 << 60
        if m.min() >= 0: return c, vis
        if orden is None: i = int(np.argmax(np.where(libre, abs(dif[c, int(m.argmin())]), -1)))
        else: i = int(orden[q]); q += 1
        libre[i] = False; vis.append((i, int(x[i]))); suma += W[:, i] * int(x[i])
