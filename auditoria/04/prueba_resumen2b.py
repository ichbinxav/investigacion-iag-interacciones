"Prueba de resumen.py: cobertura del intervalo, 24 vidas, errores, maquinas de nombre nuevo y ficheros incompletos"
import os, sys, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import resumen2 as S
random.seed(4)
def crea(n, b, sv=.2, sm=.4, err=0.):
    R = {}
    for v in range(n):
        e = random.gauss(b, sv)
        for k in range(12): R['cerca', v, k] = {m: dict(coste=(c := 200 * math.exp(-x)), obs=240, seg=0., entre=0., error='') for m, x in (('nueva', 0.), ('inventora', e + random.gauss(0, sm)))}; R['cerca', v, k]['nueva'].update(dict(coste=960., error='tope') if random.random() < err else {})
    return R
for n in (3, 12, 24):
    c = [S.compara(crea(n, .3), 'cerca', 'inventora', 'nueva') for _ in range(1000)]; d = [S.compara(crea(n, 0.), 'cerca', 'inventora', 'nueva')['gana'] for _ in range(1000)]
    print(n, 'vidas: el intervalo contiene el valor', sum(r['lo'] <= 1 - math.exp(-.3) <= r['hi'] for r in c) / 1000, '; gana sin efecto', sum(d) / 1000)
r = S.compara(crea(24, 0., err=.1), 'cerca', 'inventora', 'nueva'); print('sin efecto y 10 % de errores del rival: ahorro', round(r['ahorro'], 3), 'empates', r['empates'], 'gana', r['gana'])
R = crea(24, 0., err=.1); z = [math.log(x['nueva']['coste'] / x['inventora']['coste']) for x in R.values()]; print('lo mismo como lo cuenta util/resumen.py (960 al rival): ahorro', round(1 - math.exp(-sum(z) / len(z)), 3))
