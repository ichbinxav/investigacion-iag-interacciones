"""Analisis de las respuestas generadas, escrito ANTES de abrirlas. Acierto = la respuesta contiene la solucion
(normalizacion de la campana); coincidencia exacta como control. Coste = entrada*2 + salida*8 USD por millon."""
import gzip, json, glob, os, re, string
import numpy as np
C = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/'
norm = lambda a: ' '.join(re.sub(r'\b(a|an|the)\b', ' ', a.lower().translate(str.maketrans('', '', string.punctuation))).split())
G = {}; HACE = {}
for l in gzip.open(C + 'work/audit_interacciones/IX_Lanzar/questions.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l); G[d['id']] = d['gold']; i = {t: j for j, t in enumerate(d['titles'])}; HACE[d['id']] = {i[t] for t in d['support']['title'] if t in i}
def lee(p):
    R = {}
    for l in open(p):
        try: d = json.loads(l)
        except Exception: continue
        if isinstance(d, dict) and 'answer' in d and 'input' in d: R[d['id']] = d
    return R
M = {'UMBRAL': lee('gen_UMBRAL.jsonl'), 'FIJO': lee('gen_FIJO.jsonl')}
f = [p for p in glob.glob(C + 'outputs/Benchmarks/Mac_Qwen/Interacciones/**/full.jsonl', recursive=True)]
M['TODO'] = lee(f[0]); print('contexto completo desde la campana:', len(M['TODO']))
for n in ('I', 'D', 'prior', 'bm25_docs'):
    p = f'../politicas_contexto/resultados/{n}.jsonl'
    if os.path.exists(p): M['hist_' + n] = lee(p)
ac = lambda n, ids: np.array([float(bool(norm(G[i])) and norm(G[i]) in norm(M[n][i]['answer'])) for i in ids])
em = lambda n, ids: np.array([float(norm(G[i]) == norm(M[n][i]['answer'])) for i in ids])
co = lambda n, ids: np.array([(float(M[n][i]['input']) * 2 + float(M[n][i]['output']) * 8) / 1e6 for i in ids])
en = lambda n, ids: np.array([float(M[n][i]['input']) for i in ids])
rng = np.random.default_rng(20261223)
def tabla(nombres, ids, titulo):
    B = rng.integers(0, len(ids), (10000, len(ids))); print('\n== %s (%d preguntas)' % (titulo, len(ids)))
    print('  %-14s %8s %8s %9s %10s' % ('brazo', 'acierto', 'exacta', 'entrada', 'USD/1000'))
    for n in nombres: print('  %-14s %7.1f%% %7.1f%% %9.0f %10.4f' % (n, 100 * ac(n, ids).mean(), 100 * em(n, ids).mean(), en(n, ids).mean(), 1000 * co(n, ids).mean()))
    for a, b in [(x, y) for k, x in enumerate(nombres) for y in nombres[k + 1:]]:
        d = ac(a, ids) - ac(b, ids); c = co(a, ids); cb = co(b, ids); q = c[B].sum(1) / cb[B].sum(1) - 1
        print('  %s frente a %s: acierto %+.1f puntos [%+.1f a %+.1f] | coste %+.1f%% [%+.1f a %+.1f] | gana %d pierde %d'
              % (a, b, 100 * d.mean(), *np.percentile(100 * d[B].mean(1), [2.5, 97.5]), 100 * (c.sum() / cb.sum() - 1), *np.percentile(100 * q, [2.5, 97.5]), int((d > 0).sum()), int((d < 0).sum())))
ids = sorted(set(M['UMBRAL']) & set(M['FIJO']) & set(M['TODO']))
tabla(['UMBRAL', 'FIJO', 'TODO'], ids, 'Reglas a garantia del 2 % y contexto completo')
comp = np.array([HACE[i] <= set(M['UMBRAL'][i]['docs']) for i in ids])
print('  UMBRAL: con toda la evidencia %d preguntas, acierto %.1f%%; sin ella %d, acierto %.1f%%' % (comp.sum(), 100 * ac('UMBRAL', ids)[comp].mean() if comp.any() else 0, (~comp).sum(), 100 * ac('UMBRAL', ids)[~comp].mean() if (~comp).any() else 0))
h = [n for n in M if n.startswith('hist_')]; ids2 = sorted(set(ids).intersection(*[set(M[n]) for n in h])) if h else []
if len(ids2) >= 30: tabla(['UMBRAL', 'FIJO'] + h + ['TODO'], ids2, 'Las que ademas tienen respuestas de los planes historicos')
