"""Comparacion pareada, pregunta a pregunta, con las respuestas ya generadas. No genera nada.
Acierto = la respuesta contiene la solucion (misma normalizacion que la campana)."""
import gzip, json, glob, os, re, string, sys
import numpy as np
BANK = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/audit_interacciones/IX_Lanzar/questions.jsonl.gz'
norm = lambda a: ' '.join(re.sub(r'\b(a|an|the)\b', ' ', a.lower().translate(str.maketrans('', '', string.punctuation))).split())
G = {}
for l in gzip.open(BANK, 'rt', encoding='utf-8'):
    d = json.loads(l); G[d['id']] = d.get('answer', d.get('gold', ''))
print(len(G), 'respuestas correctas cargadas')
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
# el brazo de contexto completo esta en la campana, no en esta carpeta
CAMP = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/outputs/Benchmarks/Mac_Qwen/Interacciones'
for p in glob.glob(CAMP + '/**/*full*.jsonl', recursive=True) + glob.glob(CAMP + '/**/*.jsonl', recursive=True)[:0]:
    R = {}
    for l in open(p):
        try: d = json.loads(l)
        except Exception: continue
        if isinstance(d, dict) and 'input' in d and 'answer' in d: R[d['id']] = d
    if R and 'full' not in M: M['full'] = R; print('brazo completo desde', os.path.basename(p), len(R))
ids = sorted(set.intersection(*[set(R) for R in M.values()]) & set(G))
print(len(M), 'metodos,', len(ids), 'preguntas comunes')
ac = lambda n: np.array([1. if norm(G[i]) and norm(G[i]) in norm(M[n][i]['answer']) else 0. for i in ids])
IN = lambda n: np.array([float(M[n][i]['input']) for i in ids])
OU = lambda n: np.array([float(M[n][i]['output']) for i in ids])
Q = {n: ac(n) for n in M}; I = {n: IN(n) for n in M}; O = {n: OU(n) for n in M}
rng = np.random.default_rng(20261223); B = rng.integers(0, len(ids), (10000, len(ids)))
cost = lambda n, pe=2., ps=8.: (I[n] * pe + O[n] * ps) / 1e6
print('\n%-11s %8s %9s %10s' % ('metodo', 'acierto', 'entrada', 'USD/1000'))
for n in sorted(M, key=lambda n: -Q[n].mean()):
    print('%-11s %7.1f%% %9.0f %10.4f' % (n, 100 * Q[n].mean(), I[n].mean(), cost(n).mean() * 1000))
def comp(a, b):
    d = Q[a] - Q[b]; s = d[B].mean(1)
    c = cost(a) - cost(b); cs = c[B].mean(1)
    g = int(((Q[a] > Q[b])).sum()); p = int(((Q[a] < Q[b])).sum())
    return ('%+.1f pts [%+.1f a %+.1f]' % (100 * d.mean(), np.percentile(s, 2.5) * 100, np.percentile(s, 97.5) * 100),
            '%+.1f%% coste [%+.1f a %+.1f]' % (100 * c.mean() / cost(b).mean(), 100 * np.percentile(cs, 2.5) / cost(b).mean(), 100 * np.percentile(cs, 97.5) / cost(b).mean()),
            'gana %d pierde %d' % (g, p))
print()
mejor_bm = max([n for n in M if 'bm25' in n or 'tfidf' in n or 'rrf' in n], key=lambda n: Q[n].mean())
print('mejor rival de recuperacion:', mejor_bm)
for a in ('I', 'D', 'E', 'prior'):
    if a in M:
        for b in (mejor_bm, 'full'):
            if b in M: print('  %-6s frente a %-10s %s | %s | %s' % (a, b, *comp(a, b)))
