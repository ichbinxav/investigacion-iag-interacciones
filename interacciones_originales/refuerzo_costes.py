"""Refuerzo retrospectivo mínimo de XXXVIII con costes heterogéneos.

Requiere SciPy. Solo optimiza las preguntas adicionales concordantes con un
vector candidato conocido y una transcripción dada; no el árbol de adquisición.
"""
from itertools import product
from random import Random
import numpy as np
from scipy.optimize import linprog, milp, Bounds, LinearConstraint


def demandas(y, log, f):
    d = [f + 1] * len(y)
    for a, b, respuesta in log:
        assert respuesta == int(any(y[a:b]))
        unos = [i for i in range(a, b) if y[i]]
        if not unos:
            for i in range(a, b): d[i] -= 1
        elif len(unos) == 1:
            d[unos[0]] -= 1
    return [max(0, v) for v in d]


def minimo(y, log, f, ancho, coste):
    d = demandas(y, log, f)
    preguntas = []
    # Una pregunta positiva solo puede aislar un positivo; una negativa cubre
    # ceros contiguos. Nunca se mezclan las dos clases de testigos.
    for a in range(len(y)):
        for b in range(a + 1, min(len(y), a + ancho) + 1):
            unos = [i for i in range(a, b) if y[i]]
            cubre = list(range(a, b)) if not unos else unos if len(unos) == 1 else []
            if cubre and any(d[i] for i in cubre):
                preguntas.append((a, b, cubre))
    A = np.array([[int(i in ids) for _, _, ids in preguntas] for i in range(len(y))], float)
    c = np.array([coste(a, b) for a, b, _ in preguntas], float)
    if not preguntas: return 0.0, []
    r = linprog(c, A_ub=-A, b_ub=-np.array(d, float), bounds=(0, None), method='highs')
    assert r.success, r.message
    assert np.max(abs(r.x - np.rint(r.x))) < 1e-7, 'La matriz de intervalos debería ser integral'
    elegido = [(preguntas[j][:2], int(round(v))) for j, v in enumerate(r.x) if v > .5]
    return float(r.fun), elegido


def unitario_voraz(y, log, f, ancho):
    """Regla de XXXVIII, usada aquí como comprobación del caso unitario."""
    d = demandas(y, log, f)
    total = sum(d[i] for i, bit in enumerate(y) if bit)
    for i, bit in enumerate(y):
        if bit or d[i] <= 0: continue
        b = i
        while b < min(len(y), i + ancho) and not y[b]: b += 1
        k = d[i]
        total += k
        for j in range(i, b): d[j] -= k
    return total


if __name__ == '__main__':
    rng = Random(23)
    casos = 0
    for n in range(1, 7):
        for w in range(1, min(4, n) + 1):
            for y in product((0, 1), repeat=n):
                f = rng.randrange(3)
                log = []
                for a in range(n):
                    b = min(n, a + rng.randrange(1, w + 1))
                    if rng.randrange(2): log.append((a, b, int(any(y[a:b]))))
                def cost(a, b): return 1 + (7*a + 3*b + n) % 8
                ans, q = minimo(y, log, f, w, cost)
                d = demandas(y, log, f)
                opts = [(a, b, list(range(a,b)) if not any(y[a:b]) else
                         [i for i in range(a,b) if y[i]]) for a in range(n)
                        for b in range(a+1, min(n,a+w)+1)
                        if sum(y[a:b]) <= 1]
                mat = np.array([[int(i in ids) for a,b,ids in opts] for i in range(n)], float)
                c = np.array([cost(a,b) for a,b,ids in opts], float)
                m = milp(c, integrality=np.ones(len(opts)), bounds=Bounds(0,np.inf),
                         constraints=LinearConstraint(mat,np.array(d),np.inf))
                assert m.success and abs(ans-m.fun)<1e-7, (y, w, f, ans, m.fun)
                unit, _ = minimo(y, log, f, w, lambda a,b: 1)
                assert unit == unitario_voraz(y, log, f, w)
                casos += 1
    print(f'OK: {casos} instancias, LP integral = optimización entera')
