"""Curva de coste frente a calidad de la respuesta final, con las respuestas YA generadas
(politicas_contexto/resultados, 350 preguntas por metodo, Qwen 0,5B). No genera nada nuevo.
Calidad = la respuesta contiene la solucion. Coste = entrada*2 + salida*8 USD/M, y con cache de prefijo."""
import json, glob, os, collections
import numpy as np
D = '../politicas_contexto/resultados/'
M = {}
for p in sorted(glob.glob(D + '*.jsonl')):
    n = os.path.basename(p)[:-6]
    if n.startswith('resumen'): continue
    R = {}
    for l in open(p):
        d = json.loads(l)
        if 'input' in d and 'answer' in d: R[d['id']] = d
    if R: M[n] = R
com = set.intersection(*[set(R) for R in M.values()])
ids = sorted(com)
print(len(M), 'metodos,', len(ids), 'preguntas comunes')
def cont(d):
    v = d.get('cont', d.get('contains'))
    return float(v) if v is not None else (float(d['f1']) > 0)
Q = {n: np.array([cont(M[n][i]) for i in ids]) for n in M}
IN = {n: np.array([float(M[n][i]['input']) for i in ids]) for n in M}
OUT = {n: np.array([float(M[n][i]['output']) for i in ids]) for n in M}
hay = all('cont' in M[n][ids[0]] or 'contains' in M[n][ids[0]] for n in M)
print('campo de acierto presente:', hay, '| ejemplo full:', {k: M.get('full', M[list(M)[0]])[ids[0]].get(k) for k in ('em', 'f1')})
cost = lambda n, pe=2., ps=8.: (IN[n] * pe + OUT[n] * ps) / 1e6
rng = np.random.default_rng(20261223); B = rng.integers(0, len(ids), (10000, len(ids)))
def ic(x):
    s = x[B].mean(1); return x.mean(), np.percentile(s, 2.5), np.percentile(s, 97.5)
print('\n%-12s %7s %9s %10s %s' % ('metodo', 'calidad', 'entrada', 'USD/1000', 'calidad [IC95]'))
F = []
for n in sorted(M, key=lambda n: -Q[n].mean()):
    q = ic(Q[n]); c = cost(n).mean() * 1000
    F.append((n, Q[n].mean(), IN[n].mean(), c))
    print('%-12s %6.1f%% %9.0f %10.4f  [%.3f a %.3f]' % (n, 100 * q[0], IN[n].mean(), c, q[1], q[2]))
json.dump({n: dict(calidad=float(Q[n].mean()), entrada=float(IN[n].mean()), usd1000=float(cost(n).mean() * 1000)) for n in M}, open('curva.json', 'w'), indent=1)
