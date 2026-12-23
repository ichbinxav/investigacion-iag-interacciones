"""Auditoria 08. Elegir experimentos por desacuerdo (phi/dinamica/06_experimentos.py) contra la secuencia fija, con ruido en la MEDIDA y en el sistema.
Usa el programa original tal cual y le anade tres estrategias:
 8 = empieza 6 pasos con la secuencia fija (el original empieza al azar) y sigue con desacuerdo a 2 pasos
 9 = como 8, y el desacuerdo se divide por (1+palanca): descuenta lo que la ley rival absorberia al reajustarse, sumando los dos pasos
10 = como 9 pero empezando al azar
Semillas de eleccion: base 400000. Semillas de examen: base 500000 (se miran una vez, despues de elegir).
Uso: desacuerdo_mejorado.py elige|examen  medida(0/1) rango ruido [estrategias]"""
import os, sys, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
AQUI = os.path.dirname(os.path.abspath(__file__)); DIN = os.path.join(AQUI, '..', '..', 'phi', 'dinamica'); sys.path.insert(0, DIN)
ruta = os.path.join(DIN, '06_experimentos.py'); src = open(ruta).read()
def cambia(a, b):
    global src; assert src.count(a) == 1, a; src = src.replace(a, b)
cambia("activo = 4 <= est <= 6 and t >= 6", "activo = (4 <= est <= 6 or est >= 8) and t >= 6")
cambia("elif est == 7: u = U*sec[t % len(sec)]", "elif 7 <= est <= 9: u = U*sec[t % len(sec)]")
cambia("            elif est == 5:\n", """            elif est >= 9:
                for k in range(21):
                    q = -U+k*U/10; d = 0.
                    for m, l in ((i, j), (j, i)):            # m = supuesta verdadera, l = rival que se reajusta
                        f[0] = ox; f[1] = op; f[2] = g(l, ox); f[3] = q; z = ley(W[m], m, ox, op)+W[m, 3]*q
                        d += (z-W[l] @ f)**2/(1+f @ resuelve(G[l], f))
                        f[0] = z; f[1] = ox; f[2] = g(l, z); f[3] = 0.
                        d += (ley(W[m], m, z, ox)-W[l] @ f)**2/(1+f @ resuelve(G[l], f))
                    if d > mejor: mejor = d; u = q
            elif est == 5 or est == 8:
""")
ns = {'__file__': ruta, '__name__': 'original'}; exec(compile(src, ruta, 'exec'), ns)
NOM = {**dict(enumerate(ns['DIN'])), 8: 'arranque fijo + desacuerdo 2 pasos', 9: 'arranque fijo + desacuerdo con reajuste', 10: 'arranque al azar + desacuerdo con reajuste'}
if __name__ == '__main__':
    modo, med, R, pr = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]); ES = [int(x) for x in sys.argv[5].split(',')]
    if len(sys.argv) > 6: ns['SEC'] = np.array(json.load(open(sys.argv[6]))); print('secuencia fija: la elegida con ruido de medida')
    base, M = {'repite': (0, 600), 'elige': (400000, 1500), 'examen': (500000, 2000)}[modo]; O = {}
    print(f"{modo}: ruido en {'la medida' if med else 'el sistema'}, rango {R:g}, ruido {100*pr:g} %, {M} universos; acierto con N=10,20,40,80,160,320")
    for e in ES: O[e] = ns['tanda']('din', e, R, pr, med, M=M, base=base)[0]; print(f'  {NOM[e]:42s}', [round(100*float(x), 1) for x in O[e].mean(0)], flush=True)
    for e in ES[1:]:
        d = O[e]-O[ES[0]]; print(f'  {NOM[e]:42s} menos {NOM[ES[0]]}:', [f'{100*x:+.1f}+-{196*s/np.sqrt(M):.1f}' for x, s in zip(d.mean(0), d.std(0, ddof=1))])
