"""Integra el LP residual en el decodificador original XXXVIII.

Usa solo desarrollo. Las consultas son simuladas a partir del vector almacenado.
"""
import csv
import json
import sys
from itertools import product
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / 'interacciones_recuperadas' / 'XXXVIII'
if ORIGINAL.exists():
    sys.path.insert(0, str(ORIGINAL))
    from core import decode, train, complete
else:
    from core_xxxviii import decode, train, complete
from refuerzo_costes import minimo


def decodifica_grupo(n, ask, grupo):
    """Localiza el primer positivo por bisección tras un OR de grupo."""
    y = []
    while len(y) < n:
        i = len(y)
        j = min(n, i + grupo)
        if not ask(i, j):
            y.extend([0] * (j-i))
            continue
        while j-i > 1:
            m = (i+j)//2
            if ask(i,m): j=m
            else:
                y.extend([0]*(m-i)); i=m
        y.append(1)
    return y


def ensayo(x, model, coste, flip=None, ponderado=True, grupo=None):
    log = []
    def ask(a, b):
        z = int(any(x[a:b])) ^ (len(log) == flip)
        log.append((a, b, z))
        return z
    def descubrir():
        return decode(len(x), ask, model) if grupo is None else decodifica_grupo(len(x), ask, grupo)
    y = descubrir()
    inicial = list(log)
    if ponderado:
        _, sol = minimo(y, inicial, 1, 16, coste)
        refuerzos = [(a, b, int(any(y[a:b]))) for (a, b), multiplicidad in sol
                      for _ in range(multiplicidad)]
    else:
        refuerzos = list(complete(y, inicial, 1))
    recuperacion = False
    for a, b, z in refuerzos:
        if ask(a, b) != z:
            recuperacion = True
            # Tras la primera discrepancia, el único error permitido se agotó.
            y = descubrir()
            break
    assert y == list(x), (x, y, flip)
    return dict(inicial=sum(coste(a,b) for a,b,_ in inicial),
                refuerzo=sum(coste(a,b) for a,b,_ in log[len(inicial):]),
                total=sum(coste(a,b) for a,b,_ in log),
                consultas=len(log), recuperacion=recuperacion,
                log_inicial=inicial)


def bloques():
    # Mismo umbral del primer tercio y orden de XXXV; no se ha reajustado.
    p = ROOT / 'interacciones_recuperadas' / 'XXXV' / 'datos' / 'concrete.csv'
    if not p.exists(): p = Path(__file__).with_name('datos_concrete.csv')
    valores = [float(r[-1]) for r in list(csv.reader(p.open()))[1:]]
    t = len(valores)//3
    umbral = sorted(valores[:t])[int(t*.95)]
    y = [int(v > umbral) for v in valores[t:]]
    return [y[i:i+128] for i in range(0,len(y),128)],umbral


def autocontrol():
    m = train([])
    cases = 0
    for n in range(1, 7):
        for x in product((0,1), repeat=n):
            for grupo in (None, 2, 4):
                a = ensayo(x, m, lambda i,j: 1, grupo=grupo)
                for f in range(len(a['log_inicial'])):
                    z = ensayo(x, m, lambda i,j: 1, flip=f, grupo=grupo)
                    assert z['recuperacion']
                    cases += 1
    print(json.dumps(dict(autocontrol_inversiones=cases, ok=True)))


if __name__ == '__main__':
    if '--autocontrol' in sys.argv:
        autocontrol()
        sys.exit()
    rows, threshold = bloques()
    model = train([])
    print(json.dumps(dict(fuente='concrete, XXXV', bloques=len(rows), bits=sum(map(len,rows)),
                          positivos=sum(map(sum,rows)), umbral=threshold)))
    for nombre, coste in [('unidad', lambda a,b: 1),
                          ('longitud', lambda a,b: 1 + .5*(b-a-1)),
                          ('inicio', lambda a,b: 1 + .05*(b-a-1)),
                          ('salto_largo', lambda a,b: 1 if b-a<=8 else 4)]:
        acc = dict(original=0., ponderado=0., doble=0., triple=0.,
                   original_flip=0., ponderado_flip=0., detecciones_original=0,
                   detecciones_ponderado=0)
        for x in rows:
            a = ensayo(x, model, coste, ponderado=False)
            b = ensayo(x, model, coste, ponderado=True)
            acc['original'] += a['total'];acc['ponderado'] += b['total']
            acc['doble'] += 2*a['inicial'];acc['triple'] += 3*a['inicial']
            # Misma inversión de respuesta lógica inicial para ambos.
            f = len(a['log_inicial'])//2
            z = ensayo(x, model, coste, flip=f, ponderado=False)
            w = ensayo(x, model, coste, flip=f, ponderado=True)
            acc['original_flip'] += z['total'];acc['ponderado_flip'] += w['total']
            acc['detecciones_original'] += z['recuperacion']
            acc['detecciones_ponderado'] += w['recuperacion']
        print(json.dumps(dict(modelo=nombre, **acc)))
