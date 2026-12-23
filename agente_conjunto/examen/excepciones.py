"""Mundos del catalogo en los que 1 o 2 acciones tienen excepciones raras (del 1 al 10 % de sus transiciones).
vida(semilla, mundos=10), pensado para las semillas 0 a 9 (100 mundos). No cuenta en C1 a C3."""
import os, sys
_COMUN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'comun')
if _COMUN not in sys.path: sys.path.append(_COMUN)
import numpy as np
from mundo import M, K, A, RUIDOS, Mundo, bolsa, efectos_catalogo, valor, tarea

RAIZ, RAIZ_PLAN, VIDAS = 88317, 88318, 10
TIPOS = ('raras1', 'raras2', 'raras3', 'raras4')

class MundoRaro(Mundo):
    """efectos[a] = {variable: ley del catalogo}; raras[a] = (condicion, variable, cambio).
    condicion: ('casilla', p, v, q, w) | ('suma', (p, q, r), minimo) | ('racha',) | ('pareja', p, q, r, v)
    cambio: ('mas', d) suma d a lo que manda la ley | ('quieta',) la variable no cambia | ('fija', v) la pone en v"""
    def __init__(self, tipo, efectos, raras, eps):
        self.tipo, self.efectos, self.raras, self.eps = tipo, efectos, raras, eps; self.racha = tipo == 'raras3'
    def firma(self): return repr((self.tipo, self.efectos, sorted(self.raras.items()), self.eps))
    def tocadas(self, a): return tuple(self.efectos[a])
    def oculto0(self, r): return (-1, 0) if self.racha else None          # (ultima accion, veces seguidas, hasta 2); solo cuenta las raras
    def _salta(self, c, s, a, h):
        if c[0] == 'casilla': return s[c[1]] == c[2] and s[c[3]] == c[4]
        if c[0] == 'suma': return sum(s[i] for i in c[1]) >= c[2]
        if c[0] == 'pareja': return s[c[1]] == s[c[2]] and s[c[3]] == c[4]
        return h == (a, 2)
    def rara(self, s, a, h):
        "True si la excepcion cambia de verdad el resultado de la ley"
        if a not in self.raras: return False
        i = self.raras[a][1]
        return self.dinamica(s, a, h)[0][i] != valor(self.efectos[a][i], s)
    def dinamica(self, s, a, h):
        s2 = list(s)
        for i, l in self.efectos[a].items(): s2[i] = valor(l, s)
        if a in self.raras:
            c, i, q = self.raras[a]
            if self._salta(c, s, a, h): s2[i] = (s2[i] + q[1]) % K if q[0] == 'mas' else s[i] if q[0] == 'quieta' else q[1]
        if self.racha: h = ((a, min(2, h[1] + 1)) if h[0] == a else (a, 1)) if a in self.raras else (-1, 0)
        return tuple(s2), h

def _rareza(tipo, r):
    e = lambda n: int(r.integers(n)); p, q, w = (int(x) for x in r.choice(M, 3, replace=False))
    if tipo == 'raras1': return ('casilla', p, e(K), q, e(K)), ('mas', 1 + e(K - 1))
    if tipo == 'raras2': return ('suma', tuple(sorted((p, q, w))), 10 + e(2)), ('quieta',) if r.random() < .5 else ('mas', 1 + e(K - 1))
    if tipo == 'raras3': return ('racha',), ('quieta',) if r.random() < .5 else ('mas', 1 + e(K - 1))
    return ('pareja', p, q, w, e(K)), ('fija', e(K))

def _vale(m, r, paseos=60, pasos=20):
    n, tot = dict.fromkeys(m.raras, 0), paseos * pasos
    for _ in range(paseos):
        s, h = m.inicio(r)
        for _ in range(pasos):
            for a in m.raras: n[a] += m.rara(s, a, h)
            s, h, _ = m.paso(s, int(r.integers(A)), h, r)
    return all(.018 <= x / tot <= .085 for x in n.values()) and sum(tarea(m, r) is not None for _ in range(4)) == 4

def _mundo(tipo, r, B):
    for _ in range(400):
        E = efectos_catalogo(r, B); R = {}
        for a in sorted(int(x) for x in r.choice(A, 1 + int(r.integers(2)), replace=False)):
            c, q = _rareza(tipo, r); R[a] = (c, int(r.choice(list(E[a]))), q)
        m = MundoRaro(tipo, E, R, float(r.choice(RUIDOS)))
        if _vale(m, r): return m
    raise RuntimeError('no sale un mundo valido')

_r = np.random.default_rng(RAIZ_PLAN)
PLAN = [TIPOS[int(i) % len(TIPOS)] for i in _r.permutation(VIDAS * 10)]   # 25 mundos de cada tipo

def vida(semilla, mundos=10):
    r = np.random.default_rng([RAIZ, semilla]); B = bolsa(r); V = []
    for k in range(mundos):
        t = PLAN[(semilla * 10 + k) % len(PLAN)]; m = _mundo(t, r, B)
        V.append(dict(mundo=m, tipo=t, ajena=True, acciones_ajenas=sorted(m.raras)))
    return V
