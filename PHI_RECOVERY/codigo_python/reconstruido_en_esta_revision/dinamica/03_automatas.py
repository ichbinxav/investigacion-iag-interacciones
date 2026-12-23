"""PHI-130/132: aprender automatas. El documento uso un oraculo de equivalencia que conocia el sistema.
Aqui: L* clasico y L* con busqueda binaria del contraejemplo, y tres formas de comprobar la equivalencia:
 perfecta (hace trampa), palabras al azar (honesta, sin certificado), y metodo W con cota de estados (certificada)."""
import json, os, itertools, collections
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))

def minimo(D, F):
    """numero de clases de equivalencia (Moore) de los estados alcanzables"""
    vis = {0}; pila = [0]
    while pila:
        s = pila.pop()
        for a in (0, 1):
            if D[s][a] not in vis: vis.add(D[s][a]); pila.append(D[s][a])
    if len(vis) < len(D): return 0
    c = [int(f) for f in F]
    while True:
        firma = [(c[s], c[D[s][0]], c[D[s][1]]) for s in range(len(D))]
        ids = {f: i for i, f in enumerate(sorted(set(firma)))}; c2 = [ids[f] for f in firma]
        if len(ids) == len(set(c)): return len(ids)
        c = c2
def automata(rng, n=7):
    while True:
        D = rng.integers(0, n, (n, 2)).tolist(); F = rng.integers(0, 2, n).tolist()
        if minimo(D, F) == n: return D, F

class Sistema:
    def __init__(s, D, F): s.D, s.F, s.c, s.simb = D, F, {}, 0
    def m(s, w):
        if w not in s.c:
            q = 0
            for a in w: q = s.D[q][a]
            s.c[w] = s.F[q]; s.simb += len(w)
        return s.c[w]

def distinto(D, F, D2, F2):
    """contraejemplo mas corto entre dos automatas, o None"""
    cola = collections.deque([(0, 0, ())]); vis = {(0, 0)}
    while cola:
        p, q, w = cola.popleft()
        if F[p] != F2[q]: return w
        for a in (0, 1):
            k = (D[p][a], D2[q][a])
            if k not in vis: vis.add(k); cola.append((*k, w+(a,)))

def lstar(sis, equiv, clasico=False):
    S = [()]; E = [()]; vueltas = 0
    fila = lambda s: tuple(sis.m(s+e) for e in E)
    while True:
        while True:                                    # cerrar (y, en el clasico, hacer consistente)
            filas = {}
            for s in S: filas.setdefault(fila(s), s)
            nuevo = next((s+(a,) for s in S for a in (0, 1) if fila(s+(a,)) not in filas), None)
            if nuevo is not None: S.append(nuevo); continue
            if clasico:
                inc = next(((a,)+e for s in S for t in S if s < t and fila(s) == fila(t) for a in (0, 1) for e in E
                            if sis.m(s+(a,)+e) != sis.m(t+(a,)+e)), None)
                if inc is not None: E.append(inc); continue
            break
        acc = list(filas.values()); num = {f: i for i, f in enumerate(filas)}
        D = [[num[fila(s+(a,))] for a in (0, 1)] for s in acc]; F = [sis.m(s) for s in acc]
        vueltas += 1; w = equiv(D, F, acc, E)
        if w is None: return D, F, vueltas
        if clasico:
            S += [w[:i] for i in range(1, len(w)+1) if w[:i] not in S]; continue
        def corre(u):
            q = 0
            for a in u: q = D[q][a]
            return q
        lo, hi = 0, len(w); v0 = sis.m(acc[0]+w)       # busqueda binaria de Rivest-Schapire
        while hi-lo > 1:
            k = (lo+hi)//2
            if sis.m(acc[corre(w[:k])]+w[k:]) == v0: lo = k
            else: hi = k
        E.append(w[hi:])

def prueba(sem, modo, par=None, clasico=False, n=7):
    rng = np.random.default_rng([130, sem]); D, F = automata(rng, n); sis = Sistema(D, F)
    def perfecta(D2, F2, acc, E): return distinto(D, F, D2, F2)
    def azar(D2, F2, acc, E):
        for _ in range(par):
            w = tuple(rng.integers(0, 2, rng.integers(1, 15)).tolist()); q = 0
            for a in w: q = D2[q][a]
            if sis.m(w) != F2[q]: return w
    def metodoW(D2, F2, acc, E):
        k = len(D2)
        for d in range(par-k+2):                       # par = cota superior de estados
            for u in acc:
                for v in itertools.product((0, 1), repeat=d):
                    for e in E:
                        w = u+v+e; q = 0
                        for a in w: q = D2[q][a]
                        if sis.m(w) != F2[q]: return w
    D2, F2, v = lstar(sis, {"perfecta": perfecta, "azar": azar, "W": metodoW}[modo], clasico)
    return len(sis.c), sis.simb, v, distinto(D, F, D2, F2) is None
N = 400; out = {}
for nom, a in {"clasico + oraculo perfecto": ("perfecta", None, True), "RS + oraculo perfecto": ("perfecta", None),
               "RS + 30 palabras al azar": ("azar", 30), "RS + 100 al azar": ("azar", 100), "RS + 300 al azar": ("azar", 300),
               "RS + metodo W, cota 7 (exacta)": ("W", 7), "RS + metodo W, cota 9 (holgada)": ("W", 9), "RS + metodo W, cota 5 (falsa)": ("W", 5)}.items():
    R = np.array([prueba(s, *a) for s in range(N)])
    g = R[:, 0].reshape(10, 40).sum(1)
    out[nom] = {"consultas por automata": float(R[:, 0].mean()), "consultas en 40 automatas (min-max de 10 tandas)": [int(g.min()), int(g.max())],
                "simbolos por automata": float(R[:, 1].mean()), "preguntas de equivalencia": float(R[:, 2].mean()), "% correctos de 400": 100*float(R[:, 3].mean())}
json.dump(out, open(os.path.join(AQUI, "res_03.json"), "w"), indent=1, ensure_ascii=False)
for k, v in out.items(): print(k, v)
