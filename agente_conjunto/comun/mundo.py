"""Contrato comun: mundos, contabilidad y generador PUBLICO (solo leyes del catalogo).
Estado visible: M=5 variables de K=5 valores. A=6 acciones. Todo se ve menos lo que un mundo decida ocultar."""
import itertools as it, numpy as np
M, K, A = 5, 5, 6
# ---------- catalogo publico: 71 bases x 5 desplazamientos = 355 leyes ----------
BASES = [('lin', a, i) for i in range(M) for a in range(1, K)] + \
        [(o, i, j) for i, j in it.combinations(range(M), 2) for o in ('suma', 'resta', 'max', 'min', 'prod')] + [('cte', 0, 0)]
LEYES = [b + (c,) for b in BASES for c in range(K)]
def valor(ley, s):
    o, i, j, c = ley
    if o == 'lin': v = i * s[j]
    elif o == 'cte': v = 0
    else:
        x, y = s[i], s[j]
        v = x + y if o == 'suma' else x - y if o == 'resta' else max(x, y) if o == 'max' else min(x, y) if o == 'min' else x * y
    return int((v + c) % K)

class Mundo:
    """Subclases: tocadas(a) -> variables que la accion puede cambiar; dinamica(s,a,h) -> (s2,h2) SIN ruido; oculto0(r) -> h inicial.
    h es lo no visible: debe ser hashable (None si no hay). El ruido lo pone esta clase."""
    eps = 0.0
    def oculto0(self, r): return None
    def tocadas(self, a): raise NotImplementedError
    def dinamica(self, s, a, h): raise NotImplementedError
    def inicio(self, r): return tuple(int(v) for v in r.integers(K, size=M)), self.oculto0(r)
    def paso(self, s, a, h, r):
        "devuelve (s con ruido, h, s sin ruido). El ruido cambia el estado de verdad: lo que se ve es lo que hay"
        limpio, h2 = self.dinamica(s, a, h); limpio = tuple(int(v) for v in limpio); s2 = list(limpio)
        for i in self.tocadas(a):
            if r.random() < self.eps: s2[i] = int(r.integers(K))
        return tuple(s2), h2, limpio

class MundoCatalogo(Mundo):
    def __init__(self, efectos, eps): self.efectos, self.eps = efectos, eps      # efectos[a] = {variable: ley}
    def tocadas(self, a): return tuple(self.efectos[a])
    def dinamica(self, s, a, h):
        s2 = list(s)
        for i, l in self.efectos[a].items(): s2[i] = valor(l, s)
        return tuple(s2), h

RUIDOS = (0.0, 0.05, 0.10, 0.15)
def bolsa(r, n=8): return [LEYES[int(q)] for q in r.choice(len(LEYES) - K, n, replace=False)]       # leyes que se repiten en una vida
def efectos_catalogo(r, leyes, p=0.6):
    "cada accion toca 1 o 2 variables; cada ley sale de la bolsa de la vida con prob. p y si no es nueva"
    E = []
    for a in range(A):
        e = {}
        for i in r.choice(M, 1 + int(r.random() < .4), replace=False):
            for _ in range(50):
                l = leyes[int(r.integers(len(leyes)))] if r.random() < p else LEYES[int(r.integers(len(LEYES)))]
                if not (l[0] == 'lin' and l[1] == 1 and l[2] == i and l[3] == 0): break                  # evita la accion que no hace nada
            e[int(i)] = l
        E.append(e)
    return E
def vida(semilla, mundos=10):
    "GENERADOR PUBLICO: todo dentro del catalogo. Sirve para desarrollo y para medir falsas alarmas"
    r = np.random.default_rng([7001, semilla]); B = bolsa(r)
    return [dict(mundo=MundoCatalogo(efectos_catalogo(r, B), float(r.choice(RUIDOS))), tipo='catalogo', ajena=False, acciones_ajenas=[]) for _ in range(mundos)]

# ---------- objetivos: alcanzables sin ruido, con el camino minimo conocido ----------
def alcance(m, s, h, obj, tope):
    "pasos minimos sin ruido hasta cumplir obj, o None si hacen falta mas de tope"
    ok = lambda x: all(x[i] == v for i, v in obj)
    if ok(s): return 0
    vis, capa = {(s, h)}, [(s, h)]
    for d in range(1, tope + 1):
        nueva = []
        for s1, h1 in capa:
            for a in range(A):
                q = m.dinamica(s1, a, h1); q = (tuple(int(v) for v in q[0]), q[1])
                if q not in vis:
                    if ok(q[0]): return d
                    vis.add(q); nueva.append(q)
        capa = nueva
        if not capa: return None
    return None
def tarea(m, r, intentos=60):
    "(inicio, oculto, objetivo de 3 variables, minimo). El minimo buscado se sortea entre 2 y 5; se queda con la mas larga hallada si no sale"
    meta, mejor = int(r.integers(2, 6)), None
    for _ in range(intentos):
        s0, h0 = m.inicio(r); s, h = s0, h0
        for _ in range(meta + int(r.integers(0, 4))):
            s, h = m.dinamica(s, int(r.integers(A)), h); s = tuple(int(v) for v in s)
        vs = sorted(int(v) for v in r.choice(M, 3, replace=False)); obj = tuple((i, s[i]) for i in vs)
        d = alcance(m, s0, h0, obj, meta)
        if d is None or d < 2: continue
        if d == meta: return s0, h0, obj, d
        if mejor is None or d > mejor[3]: mejor = (s0, h0, obj, d)
    return mejor
