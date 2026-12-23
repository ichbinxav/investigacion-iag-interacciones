"""Tablas del informe a partir de los resultados guardados (CPU, sin modelo; no abre el examen si no existe)."""
import json, numpy as np
from pathlib import Path
W = Path(__file__).resolve().parent; J = json.load(open(W / 'mps/plan.json')); g = {k: v for k, v in J['grupos'].items() if k != 'embed'}
R = {n: np.array([t[1] for t in v]) for n, v in J['plan'].items()}; z = np.load(W / 'mps/escalas.npz'); C = {n: len(z[n]) for n in z.files}
def med(p, k): a = sum((R[n] * C[n] * np.array(p[n])).sum() for n in g[k]); return a / sum((R[n] * C[n]).sum() for n in g[k])
h = json.load(open(W / 'historia.json'))
print('| ronda | medidas | candidato | cambios | suma prevista % | calibración % | validación % (IC) | bytes | aceptada |')
for x in h:
    c = next(c for c in x['candidatos'] if c['regla'] == x['elegido']); f = lambda t: round(100 * (np.exp(t) - 1), 2)
    print('|', x['ronda'], '|', x['medidos'], '|', x['elegido'], '|', len(c['cambios']), '|', f(c['suma']), '|', f(c['real']), '|', [round(v, 2) for v in x['validacion']['cambio_pct']], '|', c['bytes'], '|', x['aceptada'], '|')
D = [dict(y, r=x['ronda']) for x in h for y in x['deriva'] if y['vieja'] != y['nueva']]   # iguales = mismo reparto, leido de disco
toc = {}
for x in h:
    if x['aceptada']: toc[x['ronda']] = set(next(c for c in x['candidatos'] if c['regla'] == x['elegido'])['cambios'])
def clase(y):
    ch = set().union(*[toc.get(q, set()) for q in range(y['ronda_vieja'], y['r'])]); b = int(y['grupo'][1:3])
    return 'cambiado' if y['grupo'] in ch else 'contiguo' if any(abs(int(k[1:3]) - b) <= 1 for k in ch) else 'lejano'
print('\nderiva al volver a medir con otro reparto')
for m in ('cambiado', 'contiguo', 'lejano'):
    d = [y for y in D if clase(y) == m]
    if len(d) > 2:
        a, b, e = (np.array([y[q] for y in d]) for q in ('vieja', 'nueva', 'ee')); print(m, 'n', len(d), 'correlacion', round(float(np.corrcoef(a, b)[0, 1]), 3), 'dif media', round(float((b - a).mean()), 5), 'dif abs mediana', round(float(np.median(abs(b - a))), 5), 'ee mediano', round(float(np.median(e)), 5), 'mismo signo', int((np.sign(a) == np.sign(b)).sum()))
B = json.load(open(W / 'brazos.json'))['brazos'] if (W / 'brazos.json').exists() else {}
if B:
    ks = list(B); print('\n| grupo |', ' | '.join(ks), '|')
    for k in sorted(g): print('|', k, '|', ' | '.join(f'{med(B[q]["bits"], k):.2f}' for q in ks), '|')
    for t in ('attn', 'mlp'): print(t, {q: round(float(np.mean([med(B[q]['bits'], k) for k in g if t in k])), 3) for q in ks})
    MB = lambda q, t: sum((R[n] * (C[n] // 128) * 16 * np.array(B[q]['bits'][n])).sum() for k in g if t in k for n in g[k]) / 1e6
    print('MB', {t: {q: round(float(MB(q, t)), 2) for q in ks} for t in ('attn', 'mlp')})
    print('anchuras (% de pesos internos)', {q: {b: round(100 * float(sum((R[n] * C[n] * (np.array(B[q]['bits'][n]) == b)).sum() for k in g for n in g[k]) / sum((R[n] * C[n]).sum() for k in g for n in g[k])), 1) for b in range(2, 7)} for q in ks})
