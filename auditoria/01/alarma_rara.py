"""Complemento de la alarma del agente conjunto para excepciones raras (POSTERIOR al examen; no cambia sus cifras).
La alarma original solo contempla leyes que fallan al menos el 15 % de las veces ('libre' en piezas/base.py). Aqui se anade la
hipotesis 'ley del catalogo + fallo extra pequeno' (2 a 12 %), con el ruido comun a todo el mundo, y el MISMO previo (.03) y
umbral (3) que la alarma original. Uso: from alarma_rara import con_raras; Clase = con_raras(Conjunto) (tambien vale Clasico).
Necesita piezas/ en sys.path."""
import math, numpy as np
from base import QE, LF, K, LN, lse, sospecha, Catalogo, tocadas, S, A, CAT
QX = np.array([.02, .03, .05, .08, .12]); RHO, UMBRAL = .03, 3.
def rara(C):
    "C = {(accion, variable): Catalogo} -> {(accion, variable): log-razon 'fallo raro' frente a 'catalogo', con el previo dentro}"
    q = list(C)
    if not q: return {}
    p = QE[None] * (1 - QX[:, None]); lp, lq = np.log(p), np.log((1 - p) / (K - 1)); M0, M1 = {}, {}
    for t in q:
        k = np.sort(C[t].k)[::-1][:6]; n = C[t].n
        M0[t] = lse(k[:, None] * np.log(QE) + (n - k)[:, None] * LF, 0) - LN
        M1[t] = lse(np.concatenate([x * lp + (n - x) * lq for x in k]), 0) - LN - math.log(len(QX))
    s = sum(M0.values()); pr = math.log(RHO / (1 - RHO))
    return {t: lse(s - M0[t] + M1[t]) - lse(s) + pr for t in q}
def con_raras(Base):
    class ConRaras(Base):
        def informe(self):
            d = super().informe(); C = {}
            for a in range(A):
                F = self.D.de(a) if hasattr(self.D, 'de') else (lambda T: T[T[:, 3] == a])(self.D.todo())
                for i in tocadas(F): C[a, i] = Catalogo(F, i)
            for (a, i), r in rara(C).items():
                if r > UMBRAL and d[a]['estado'] != 'ajena': d[a] = dict(estado='ajena', detalle=f'{r:.1f} v{i} excepcion rara: la ley falla mas que el ruido del mundo')
            return d
    return ConRaras
