# Conjunto minimo de medidas suficiente sobre unos datos, con certificado exacto.
# Exito fijado antes de medir: (1) el bucle perezoso termina con optimo probado en <30 s;
# (2) se informa del hueco voraz/optimo; (3) se informa, en datos de examen separados,
# de cuantas veces la suficiencia vista en ajuste falla (no se espera 0).
import json, time, numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds, linprog
from sklearn.datasets import load_digits, load_breast_cancer
rng = np.random.default_rng(0)
def conflictos(X, y):
    # bitmask de coordenadas en que difieren pares con distinta respuesta
    n, d = X.shape; w = (1 << np.arange(d, dtype=np.uint64)).astype(np.uint64)
    code = (X.astype(np.uint64) * w).sum(1).astype(np.uint64)
    out = []
    for i in range(n):
        m = y[i+1:] != y[i]
        out.append(code[i] ^ code[i+1:][m])
    c = np.concatenate(out)
    return c, d
def bits(c, d):
    return ((c[:, None] >> np.arange(d, dtype=np.uint64)) & np.uint64(1)).astype(np.int8)
def resuelve(c, d, K):
    A = bits(c[K], d)
    r = milp(np.ones(d), constraints=LinearConstraint(A, 1, np.inf), integrality=np.ones(d), bounds=Bounds(0, 1), options=dict(time_limit=8))
    return np.round(r.x).astype(int), r.status == 0
POP = None
def perezoso(c, d, t0):
    pc = bits(c, d).sum(1); orden = np.argsort(pc, kind='stable')
    K = list(orden[:60]); it = 0
    while True:
        it += 1; x, ok = resuelve(c, d, np.array(K))
        if not ok: return x, K, -it
        mask = np.uint64(sum(1 << int(j) for j in np.flatnonzero(x)))
        sin = np.flatnonzero((c & mask) == 0)
        if len(sin) == 0: return x, K, it
        K += list(sin[np.argsort(pc[sin], kind='stable')[:40]])
        if time.time() - t0 > 22: return x, K, -it
def voraz(c, d):
    viva = np.ones(len(c), bool); S = []
    while viva.any():
        b = bits(c[viva], d).sum(0); j = int(b.argmax()); S.append(j)
        viva &= (c & np.uint64(1 << j)) == 0
    return S
def cota_lp(c, d, K):
    A = bits(c[K], d)
    r = linprog(np.ones(d), A_ub=-A, b_ub=-np.ones(len(K)), bounds=(0, 1), method='highs')
    return r.fun
def caso(nombre, X, y):
    t0 = time.time(); idx = rng.permutation(len(y)); a, e = idx[: len(y)*2//3], idx[len(y)*2//3:]
    c, d = conflictos(X[a], y[a]); imposibles = int((c == 0).sum()); c = c[c != 0]
    x, K, it = perezoso(c, d, t0)
    S = np.flatnonzero(x); g = voraz(c, d); lp = cota_lp(c, d, np.array(K))
    # examen: tabla de ajuste indexada por x_S
    tab = {}
    for i in a: tab.setdefault(tuple(X[i, S]), set()).add(y[i])
    nuevo = choca = 0
    for i in e:
        k = tuple(X[i, S])
        if k not in tab: nuevo += 1
        elif y[i] not in tab[k]: choca += 1
    return dict(caso=nombre, pares_indistinguibles=imposibles, optimo_probado=it > 0, n_ajuste=len(a), n_examen=len(e), d=d, conflictos=int(len(c)),
                optimo=len(S), S=S.tolist(), restricciones_usadas=len(K), iteraciones=it,
                voraz=len(g), cota_lp_sobre_K=round(lp, 3), examen_patron_nuevo=nuevo,
                examen_contradice=choca, segundos=round(time.time() - t0, 2))
import sys
res = []
if sys.argv[1] == 'digitos':
    dg = load_digits(); Xd = (dg.data >= 8).astype(int); sel = np.isin(dg.target, [0, 1, 2, 3])
    r = caso('digitos 0-3 binarizados', Xd[sel], dg.target[sel])
else:
    bc = load_breast_cancer(); Xb = (bc.data > np.median(bc.data, 0)).astype(int)
    r = caso('cancer de mama, mediana', Xb, bc.target)
json.dump(r, open('res_' + sys.argv[1] + '.json', 'w'), indent=1); print(r)
