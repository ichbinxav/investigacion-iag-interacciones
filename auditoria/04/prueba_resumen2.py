"Prueba de resumen2.py con datos inventados: paso 2 por tipos y control sin biblioteca (Welch). El intervalo por vidas ya lo prueba prueba_resumen.py"
import os, sys, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import resumen2 as S
random.seed(4); TI = ('a', 'b', 'c', 'd')
def crea(ef, sv=.2, sm=.4):
    R = {}
    for v in range(24):
        q = TI[v % 4]; e = random.gauss(ef[v % 4], sv)
        for k in range(12): R[q, v, k] = {m: dict(coste=200 * math.exp(-x), obs=240, seg=0., entre=0., error='') for m, x in (('nueva', 0.), ('inventora', e + random.gauss(0, sm)))}
    return R
for n, ef in (('ahorro .3 en los cuatro', (.3,) * 4), ('uno de los cuatro empeora', (.5, .5, .5, -.3)), ('sin efecto', (0.,) * 4)):
    z = [S.paso2(crea(ef), TI, 'inventora', 'nueva') for _ in range(400)]; print(n, ': pasa', sum(r['gana'] for r in z) / 400, '; sin mirar cada tipo pasaria', sum(r['ahorro'] >= .1 and r['lo'] > 0 for r in z) / 400)
g = lambda m, n: [random.gauss(m, .2) for _ in range(n)]
for d in (0., .3): z = [S.welch(g(.2 + d, 24), g(.2, 12)) for _ in range(4000)]; print('Welch, diferencia real', d, ': contiene el valor', sum(a <= d <= b for _, a, b in z) / 4000, '; entero sobre cero', sum(a > 0 for _, a, b in z) / 4000)
