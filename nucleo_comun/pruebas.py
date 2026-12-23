"""Pruebas del núcleo sin ninguna aplicación real. Uso: ./py.sh pruebas.py basicas | ./py.sh pruebas.py riesgo SEMILLA_INICIAL CUANTAS"""
import sys, json, random, numpy as np, nucleo as N
class Moneda(N.Adaptador):
    """Ejemplo mínimo de adaptador: averiguar hacia qué lado está cargada una moneda (80 %), con 15 tiradas como mucho."""
    nombre = 'moneda'
    def __init__(s, P=.8, T=15): s.P, s.T, s.m = P, T, {}
    def tira(s, c):
        if c not in s.m: r = random.Random(c); lado = r.random() < .5; v = [1 if (r.random() < s.P) == lado else -1 for _ in range(s.T)]; s.m[c] = v, sum(v) > 0
        return s.m[c]
    def inicio(s, c): return c, 0, 0
    def acciones(s, e): return [('tirar', 1.0)] if e[1] < s.T else []
    def aplica(s, e, a): return e[0], e[1] + 1, e[2] + s.tira(e[0])[0][e[1]]
    def rasgos(s, e): return abs(e[2]), e[2]
    def fallo(s, e): return float((e[2] > 0) != s.tira(e[0])[1])        # respuesta de referencia: la de las 15 tiradas
if __name__ == '__main__' and sys.argv[1] == 'basicas':
    ad = Moneda(); p = N.aprende(ad, range(3000), .02); R = lambda: [N.Nodo(ad, ad.inicio(c), 0, 0.0) for c in range(50000, 52000)]
    g, f, _ = N.mide(ad, p, R()); print('elegida', p.d['tipo'], 'coste', g.mean(), 'fallos', f.mean())
    fam = [N.Politica(tipo='regla', rasgo=j, signo=s, umbral=float(s * c), accion='tirar') for j in range(4) for s in (1, -1) for c in range(-3, 9)]
    a = N.mide_reglas(ad, fam, R()); b = [N.mide(ad, q, R()) for q in fam]; print('evaluación rápida = evaluación paso a paso:', all((x[0] == y[0]).all() and (x[1] == y[1]).all() for x, y in zip(a, b)), len(fam))
    q = N.Politica(**json.loads(json.dumps(p.d))); e = N.Ejecutor(ad, q, .02, auditoria=0); print('guardada en JSON y ejecutada = medida:', [e.caso(c)[1] for c in range(50000, 52000)] == g.tolist())
    from scipy.stats import beta; print('cota = Clopper-Pearson de scipy:', max(abs(N.cota(k, n, d) - beta.ppf(1 - d, k + 1, n - k)) for n in (50, 700, 2500) for k in (0, 1, 7, 40) for d in (.05, .0167)) < 1e-9)
    class SinRespuesta(Moneda):                    # el ejecutor no debe mirar la respuesta salvo al auditar
        def fallo(s, e): raise RuntimeError('ha mirado la respuesta')
    N.Ejecutor(SinRespuesta(), q, .02, auditoria=0).caso(50000); print('en producción no mira la respuesta: True')
if __name__ == '__main__' and sys.argv[1] == 'riesgo':
    ad = Moneda(); VR = [N.Nodo(ad, ad.inicio(c), 0, 0.0) for c in range(10 ** 6, 10 ** 6 + 20000)]; malas = 0; L = []
    for s in range(int(sys.argv[2]), int(sys.argv[2]) + int(sys.argv[3])):
        p = N.aprende(ad, range(s * 1000, s * 1000 + 700), .05, semilla=s); g, f, _ = N.mide(ad, p, VR); L.append(f.mean()); malas += f.mean() > .05
    print(sys.argv[2], 'aprendizajes', len(L), 'incumplen el 5 % prometido', malas, 'riesgo medio', np.mean(L), 'máximo', max(L))
