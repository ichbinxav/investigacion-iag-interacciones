"""Elige tamaño de grupo en calibración y evalúa coste completo después.

No conoce las respuestas de evaluación al elegir la política. Datos XXXV.
"""
import csv
import json
from pathlib import Path
from integra_xxxviii import ensayo, train

ROOT = Path(__file__).resolve().parents[1]
def etiquetas(nombre):
    p = ROOT / 'interacciones_recuperadas' / 'XXXV' / 'datos' / f'{nombre}.csv'
    if not p.exists(): p = Path(__file__).with_name(f'datos_{nombre}.csv')
    vals = [float(r[-1]) for r in list(csv.reader(p.open()))[1:]]
    t = len(vals)//3
    u = sorted(vals[:t])[int(t*.95)]
    return [int(v>u) for v in vals[:t]], [int(v>u) for v in vals[t:]]

def bloques(x): return [x[i:i+128] for i in range(0,len(x),128)]

def evalua(x, modelo, coste, grupo):
    a = [ensayo(block,modelo,coste,grupo=grupo) for block in bloques(x)]
    return sum(v['total'] for v in a),sum(v['inicial'] for v in a)

def con_una_inversion(x, modelo, coste, grupo):
    total = 0
    detectadas = 0
    for block in bloques(x):
        previo = ensayo(block,modelo,coste,grupo=grupo)
        fallo = ensayo(block,modelo,coste,grupo=grupo,flip=len(previo['log_inicial'])//2)
        total += fallo['total']
        detectadas += fallo['recuperacion']
    return total, detectadas

if __name__ == '__main__':
    modelo=train([])
    tr,te=etiquetas('concrete')
    for nombre,coste in [('unidad',lambda a,b:1),
                         ('longitud',lambda a,b:1+.5*(b-a-1)),
                         ('salto_largo',lambda a,b:1 if b-a<=8 else 4)]:
        # Conjunto de políticas fijado antes de evaluar el tercio final.
        opciones=[None]+list(range(1,17))
        cal={str(g):evalua(tr,modelo,coste,g)[0] for g in opciones}
        elegido=min(opciones,key=lambda g:(cal[str(g)],-1 if g is None else g))
        ev={str(g):evalua(te,modelo,coste,g) for g in (None,8,16,elegido)}
        fallos={str(g):con_una_inversion(te,modelo,coste,g) for g in (None,elegido)}
        print(json.dumps(dict(modelo=nombre, elegida=elegido,
             coste_calibracion=cal[str(elegido)],
             evaluacion={k:dict(total=v[0],inicial=v[1]) for k,v in ev.items()},
             una_inversion_por_bloque={k:dict(total=v[0],detectadas=v[1]) for k,v in fallos.items()})))
