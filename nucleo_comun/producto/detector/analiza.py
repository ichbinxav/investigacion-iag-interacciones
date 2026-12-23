import json, csv, subprocess, sys, numpy as np, genera
from detector import *
R = [json.loads(l) for l in open('examen.jsonl')]
def gr(t): return [x for x in R if t in ('TODOS', x['tipo'])]
for t in list(genera.TIPOS)+['TODOS']:
    g = gr(t); cand = [sum(w for h, w in x['peso'].items() if h != 'resto') for x in g]
    prec = {h: round(sum(x['por_patron'][h] for x in g)/max(1e-9, sum(x['peso'][h] for x in g)), 2) for h in g[0]['peso']}
    print(t, 'error de contar candidatos (puntos) medio', round(100*np.mean([abs(c-x['verdad']) for c, x in zip(cand, g)]), 1), 'max', round(100*max(abs(c-x['verdad']) for c, x in zip(cand, g)), 1),
      '| ECM patr/rival', round(np.mean([x['ecm'] for x in g])/np.mean([x['ecm_rival'] for x in g]), 2), '| parte evitable de cada patrón', prec)
g = gr('decisiones'); v = sum(x['votos'] for x in g)
print('votos: leído 100 %, parar a tiempo deja', round(100*(1-sum(x['peso'][EXACTO] for x in g)/v), 1), '%, suelo', round(100*sum(x['suelo_votos'] for x in g)/v, 1), '%')
print('remedios que compensan de verdad por registro', np.mean([(x['por_patron']['repetido'] > 0)+(x['por_patron']['sin_cambio'] > 0) for x in R]).round(2), 'recomendados', np.mean([x['recs'] for x in R]).round(2))
# gemelos: mismo registro, verdad distinta
o = []
for s in (0., 1.):
    genera.TIPOS['sensores']['sello'] = s; o.append(genera.genera('sensores', 5, dias=15))
f = o[0][0]; c = {x[0]: x[6] for x in f if x[2] != 'uso' and x[1] < 14}; C = sum(c.values())
print('gemelos: ¿registros idénticos?', o[0][0] == o[1][0], ' evitable:', [round(sum(c[i]*v[i] for i in c)/C, 3) for _, v in o])
# recorrido completo del programa por línea de órdenes
f, v = genera.genera('servicio', 77, dias=15)
with open('ejemplo_registro.csv', 'w', newline='') as h: w = csv.writer(h); w.writerow('id dia tipo clave entrada salida coste'.split()); w.writerows(f)
def orden(*a): print(subprocess.run([sys.executable, 'detector.py', *a], capture_output=True, text=True).stdout)
orden('candidatos', 'ejemplo_registro.csv', 'ejemplo_muestra.csv')
m = list(csv.DictReader(open('ejemplo_muestra.csv')))
for r in m: r['evitable'] = v[r['id']]
with open('ejemplo_muestra.csv', 'w', newline='') as h: w = csv.DictWriter(h, m[0].keys()); w.writeheader(); w.writerows(m)
orden('estima', 'ejemplo_registro.csv', 'ejemplo_muestra.csv')
c = {x[0]: x[6] for x in f if x[2] != 'uso' and x[1] < 14}; print('verdad del ejemplo', round(100*sum(c[i]*v[i] for i in c)/sum(c.values()), 2), '%')
