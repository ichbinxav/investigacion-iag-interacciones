"""Analisis POSTERIOR al examen (no previsto): remuestreo por tramos de 16 ventanas seguidas, y recuento de medidas."""
import json, numpy as np, collections
E = json.load(open('examen.json')); n = {k: np.array(v) for k, v in E['nll'].items()}; p = lambda z: round(100 * (np.exp(z) - 1), 2)
for a, b in (('rondas', 'sencillo'), ('rondas', 'una_pasada_medida')):
    d = (n[a] - n[b]).reshape(-1, 16).mean(1); r = np.random.default_rng(7); q = d[r.integers(0, len(d), (20000, len(d)))].mean(1); print(a, b, 'tramos de 16:', p(d.mean()), [p(z) for z in np.quantile(q, [.025, .975])])
print('retorno del exceso de perplejidad sobre el original: partida->rondas', round(100 * (E['brazos']['partida']['ppl'] - E['brazos']['rondas']['ppl']) / (E['brazos']['partida']['ppl'] - E['brazos']['original']['ppl']), 1), '%; en perdida', round(100 * (n['partida'] - n['rondas']).mean() / (n['partida'] - n['original']).mean(), 1), '%')
c = collections.Counter()
for l in open('mediciones.jsonl'):
    x = json.loads(l); e = x['etiqueta']; c[(x['particion'], 'control' if e.startswith(('control', 'una_', 'partida')) else 'ronda ' + e[:2])] += 1
print(dict(c))
h = json.load(open('historia.json'))
for x in h:
    for k in x['candidatos']:
        if k['regla'] == x['elegido'] and k['cambios']: print(x['ronda'], x['aceptada'], round(k['suma'], 4), round(k['real'], 4), k['cambios'])
C = json.load(open('controles.json'))['planes']; print({k: round(v['real'] / v['suma'], 2) for k, v in C.items()})
