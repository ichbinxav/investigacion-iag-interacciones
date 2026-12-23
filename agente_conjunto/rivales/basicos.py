"""Suelo: azar. Muestra la interfaz que debe cumplir todo agente."""
import numpy as np
class Azar:
    def __init__(self, semilla=0, **o): self.r = np.random.default_rng([1, semilla])
    def nuevo_mundo(self, info): self.info = info
    def explora(self, env):
        env.reset()
        while env.quedan() > 0: env.step(int(self.r.integers(self.info['A'])))
    def informe(self): return {a: dict(estado='no_se', detalle='') for a in range(self.info['A'])}   # catalogo | ajena | no_se
    def nuevo_episodio(self, s): pass
    def predice(self, s, a): return list(s)                # valor por variable, o None si se abstiene
    def observa(self, s, a, s2): pass
    def actua(self, s, objetivo, quedan): return int(self.r.integers(self.info['A']))
    def fin_mundo(self): pass
class Oraculo(Azar):
    "TECHO, no competidor: conoce la dinamica sin ruido y lo oculto. Busca por anchura con el estado real"
    ES_ORACULO = True
    def explora(self, env): pass
    def informe(self): return {a: dict(estado='no_se', detalle='oraculo') for a in range(self.info['A'])}
    def actua(self, s, objetivo, quedan):
        m, A = self.mundo, self.info['A']; ok = lambda x: all(x[i] == v for i, v in objetivo)
        vis, capa = {(s, self.oculto)}, [((s, self.oculto), None)]
        for _ in range(quedan):
            nueva = []
            for (s1, h1), a0 in capa:
                for a in range(A):
                    q = m.dinamica(s1, a, h1); q = (tuple(int(v) for v in q[0]), q[1])
                    if q not in vis:
                        b = a if a0 is None else a0
                        if ok(q[0]): return b
                        vis.add(q); nueva.append((q, b))
            capa = nueva
            if not capa: break
        return int(self.r.integers(A))
