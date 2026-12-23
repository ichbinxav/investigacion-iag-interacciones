"""58. Profundidad: comprobacion exhaustiva (aritmetica entera, sin redondeos).
kappa(f)  = menor |T| tal que los mandos x_T dicen algo de la salida (orden visible).
Formula tropical (T1): kappa(G(h_1..h_m)) = min_{K: G_K != 0} sum_{j en K} kappa(h_j), bloques disjuntos.
Regla del producto (T3): Inf_i(f) = Inf_i(h_j) * Piv_j(G) con intermedios binarios.
T2: kappa <= rho = sum_i Inf_i / Var.
Uso: python 58_exhaustivo.py [casos] [semilla]"""
import sys, itertools, math
import numpy as np
from fractions import Fraction as Fr

def subconjuntos(n, k): return itertools.combinations(range(n), k)

def kappa_tabla(tab, ny):
    "tab: array entero con forma (a_1..a_n), valores 0..ny-1. Devuelve el orden visible (inf si constante)."
    n = tab.ndim; N = tab.size
    oh = (tab[..., None] == np.arange(ny)).astype(np.int64)
    marg = oh.reshape(-1, ny).sum(0)
    if (marg == N).any(): return math.inf
    for k in range(1, n + 1):
        for T in subconjuntos(n, k):
            otros = tuple(i for i in range(n) if i not in T)
            c = oh.sum(axis=otros) if otros else oh
            celdas = int(np.prod([tab.shape[i] for i in T]))
            if (c * celdas != marg).any(): return k
    return math.inf

def influencias(tab, ny):
    "Inf_i = P[f(x) != f(x con el mando i resorteado)], exacto; Var = P[f(x) != f(x')] con x' independiente"
    n = tab.ndim; N = tab.size; inf = []
    for i in range(n):
        a = tab.shape[i]; t = np.moveaxis(tab, i, 0)
        d = sum(int((t[p] != t[q]).sum()) for p in range(a) for q in range(a))
        inf.append(Fr(d, N * a))
    c = np.bincount(tab.ravel(), minlength=ny)
    var = 1 - Fr(int((c * c).sum()), N * N)
    return inf, var

# ---------- formulas de lectura unica
class Hoja:
    def __init__(s, i, a): s.i, s.a, s.hojas = i, a, [i]
class Puerta:
    def __init__(s, hijos, G, b, nombre): s.h, s.G, s.b, s.nombre = hijos, G, b, nombre; s.hojas = [i for h in hijos for i in h.hojas]

def evalua(nodo, X):
    if isinstance(nodo, Hoja): return X[nodo.i]
    v = [evalua(h, X) for h in nodo.h]
    return nodo.G[tuple(v)]

def tabla(nodo, tamanos):
    X = np.indices(tamanos)
    return evalua(nodo, X)

def reparto(nodo, tamanos):
    "cuentas enteras de la salida del nodo (sobre las combinaciones de sus hojas)"
    sub = [tamanos[i] for i in nodo.hojas]
    if isinstance(nodo, Hoja): return np.ones(nodo.a, np.int64)
    t = tabla_local(nodo, tamanos)
    return np.bincount(t.ravel(), minlength=nodo.b).astype(np.int64)

def tabla_local(nodo, tamanos):
    idx = {i: k for k, i in enumerate(nodo.hojas)}
    X = np.indices([tamanos[i] for i in nodo.hojas])
    def ev(n):
        if isinstance(n, Hoja): return X[idx[n.i]]
        return n.G[tuple(ev(h) for h in n.h)]
    return ev(nodo)

def soporte_ES(G, b, cuentas):
    "conjuntos K no vacios con componente de Efron-Stein G_K != 0 bajo el producto de repartos 'cuentas' (enteros)"
    m = G.ndim; W = np.ones(G.shape, object)
    for j, c in enumerate(cuentas):
        sh = [1] * m; sh[j] = len(c); W = W * np.array(c, object).reshape(sh)
    Ns = [int(sum(c)) for c in cuentas]; NT = math.prod(Ns)
    oh = [(G == y).astype(object) * W for y in range(b)]
    def condE(L):  # N_total * E[1{G=y} | h_L], como array con forma completa (difundido)
        res = []
        for y in range(b):
            otros = tuple(j for j in range(m) if j not in L)
            s = oh[y].sum(axis=otros, keepdims=True) if otros else oh[y]
            NL = math.prod(Ns[j] for j in L)
            # dividir por el peso de h_L: E = s / W_L ; multiplicado por NT -> s * NT / W_L ; W_L = prod c_j(h_j) j en L
            WL = np.ones(s.shape, object)
            for j in L:
                sh = [1] * m; sh[j] = len(cuentas[j]); WL = WL * np.array(cuentas[j], object).reshape(sh)
            with np.errstate(all='ignore'):
                q = np.empty(s.shape, object)
                for ix in np.ndindex(s.shape):
                    q[ix] = Fr(s[ix] * NL, WL[ix]) if WL[ix] != 0 else Fr(0)
            res.append(q)
        return res
    cache = {}
    sop = []
    for k in range(1, m + 1):
        for K in subconjuntos(m, k):
            tot = [np.zeros([G.shape[j] if j in K else 1 for j in range(m)], object) for _ in range(b)]
            for r in range(k + 1):
                for L in itertools.combinations(K, r):
                    L = tuple(sorted(L))
                    if L not in cache: cache[L] = condE(L)
                    sg = (-1) ** (k - r)
                    for y in range(b):
                        tot[y] = tot[y] + sg * cache[L][y]
            # solo cuenta donde h_K tiene probabilidad positiva
            nz = False
            for ix in np.ndindex(tot[0].shape):
                if all(cuentas[j][ix[j]] > 0 for j in K) and any(tot[y][ix] != 0 for y in range(b)): nz = True; break
            if nz: sop.append(K)
    return sop

def kappa_formula(nodo, tamanos):
    if isinstance(nodo, Hoja): return 1
    ks = [kappa_formula(h, tamanos) for h in nodo.h]
    cu = [list(reparto(h, tamanos)) for h in nodo.h]
    sop = soporte_ES(nodo.G, nodo.b, cu)
    return min((sum(ks[j] for j in K) for K in sop), default=math.inf)

def azar_formula(r, n, tamanos, b_inter, b_raiz, p_anula=.45):
    "arbol de lectura unica con n hojas; algunas puertas son sumas modulo b (anulan), el resto tablas al azar"
    nodos = [Hoja(i, tamanos[i]) for i in range(n)]
    while len(nodos) > 1:
        m = min(len(nodos), int(r.integers(2, 4)))
        idx = sorted(r.choice(len(nodos), m, replace=False), reverse=True)
        hijos = [nodos.pop(i) for i in idx]
        b = b_raiz if not nodos else int(r.choice(b_inter))
        forma = [h.a if isinstance(h, Hoja) else h.b for h in hijos]
        if r.random() < p_anula:
            G = (np.indices(forma).sum(0)) % b; nom = f'suma%{b}'
        else:
            G = r.integers(0, b, forma); nom = 'tabla'
        nodos.append(Puerta(hijos, G, b, nom))
    return nodos[0]

def corre(casos, semilla, b_inter, etiqueta):
    r = np.random.default_rng(semilla); iguales = dif = cota_rota = 0; ejemplo = None; rho_ok = 0; inf_ok = inf_tot = 0; prof = {}
    for c in range(casos):
        n = int(r.integers(2, 7)); tam = [int(r.choice([2, 3])) for _ in range(n)]
        if np.prod(tam) > 400: tam = [2] * n
        f = azar_formula(r, n, tam, b_inter, int(r.choice([2, 3])))
        t = tabla(f, tam); ny = f.b if isinstance(f, Puerta) else f.a
        kb = kappa_tabla(t, ny); kf = kappa_formula(f, tam)
        cota_rota += (kf > kb)
        if kb == kf: iguales += 1
        else:
            dif += 1
            if ejemplo is None: ejemplo = (n, tam, kb, kf, describe(f))
        prof[kb] = prof.get(kb, 0) + 1
        inf, var = influencias(t, ny)
        if var > 0:
            rho = sum(inf) / var
            rho_ok += (kb <= rho)
        else: rho_ok += 1
        if b_inter == [2]:
            pr = producto(f, tam)
            for i in range(n):
                inf_tot += 1; inf_ok += (pr[i] == inf[i])
    print(f'[{etiqueta}] casos {casos}: formula tropical = fuerza bruta en {iguales}, distinta en {dif}; kappa<=rho en {rho_ok}/{casos}; reparto de kappa {dict(sorted(prof.items(), key=lambda z: str(z[0])))}; formula por ENCIMA del real (romperia la cota) en {cota_rota}')
    if b_inter == [2]: print(f'[{etiqueta}] regla del producto de influencias exacta en {inf_ok}/{inf_tot} mandos')
    if ejemplo: print(f'[{etiqueta}] primer caso distinto: n={ejemplo[0]} tamanos={ejemplo[1]} kappa real={ejemplo[2]} formula={ejemplo[3]}\n   {ejemplo[4]}')

def describe(nodo):
    if isinstance(nodo, Hoja): return f'x{nodo.i}'
    g = nodo.nombre if nodo.nombre != 'tabla' else 'T' + ''.join(map(str, nodo.G.ravel()))
    return f'{g}({", ".join(describe(h) for h in nodo.h)})'

def piv(G, j, cuentas):
    "P[G cambia al cambiar el argumento j binario], con los demas argumentos al azar segun sus repartos"
    m = G.ndim; t = np.moveaxis(G, j, -1); d = (t[..., 0] != t[..., 1])
    otros = [c for k, c in enumerate(cuentas) if k != j]
    W = np.ones(d.shape, object)
    for k, c in enumerate(otros):
        sh = [1] * (m - 1); sh[k] = len(c); W = W * np.array(c, object).reshape(sh)
    return Fr(int((d * W).sum()), int(W.sum()))

def producto(nodo, tam):
    "Inf_i segun la regla del producto, recursiva"
    if isinstance(nodo, Hoja): return {nodo.i: Fr(nodo.a - 1, nodo.a)}
    cu = [list(reparto(h, tam)) for h in nodo.h]; res = {}
    for j, h in enumerate(nodo.h):
        sub = producto(h, tam)
        if isinstance(h, Hoja):
            # hijo hoja con alfabeto posiblemente 3: la regla general es P[G cambia al resortear ese argumento]
            t = np.moveaxis(nodo.G, j, -1); a = h.a
            otros = [c for k, c in enumerate(cu) if k != j]
            W = np.ones(t.shape[:-1], object)
            for k, c in enumerate(otros):
                sh = [1] * (nodo.G.ndim - 1); sh[k] = len(c); W = W * np.array(c, object).reshape(sh)
            d = sum((t[..., p] != t[..., q]).astype(object) * W for p in range(a) for q in range(a))
            res[h.i] = Fr(int(d.sum()), int(W.sum()) * a * a)
        else:
            pj = piv(nodo.G, j, cu)
            for i, v in sub.items(): res[i] = v * pj
    return res

if __name__ == '__main__':
    casos = int(sys.argv[1]) if len(sys.argv) > 1 else 300; sem = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    corre(casos, sem, [2], 'intermedios binarios')
    corre(casos, sem + 1, [2, 3], 'intermedios de 2 o 3 valores')
