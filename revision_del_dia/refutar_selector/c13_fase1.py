import gzip, json, glob, os, re, string, collections
import numpy as np
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/"
C = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/'
norm = lambda a: ' '.join(re.sub(r'\b(a|an|the)\b', ' ', a.lower().translate(str.maketrans('', '', string.punctuation))).split())
R = {}
for l in gzip.open(C + 'work/audit_interacciones/IX_Lanzar/questions.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l); R[d['id']] = d
G = {i: R[i]['gold'] for i in R}
def lee(p):
    out = {}
    for l in open(p):
        try: d = json.loads(l)
        except Exception: continue
        if isinstance(d, dict) and 'answer' in d and 'input' in d: out[d['id']] = d
    return out
M = {os.path.basename(p)[:-6]: lee(p) for p in sorted(glob.glob(SC + 'politicas_contexto/resultados/*.jsonl')) if not os.path.basename(p).startswith('resumen')}
M = {n: v for n, v in M.items() if v}; M['full'] = lee(C + 'outputs/Benchmarks/Mac_Qwen/Interacciones/full.jsonl'); Ecamp = lee(C + 'outputs/Benchmarks/Mac_Qwen/Interacciones/E.jsonl')
ids = sorted(set.intersection(*[set(v) for v in M.values()])); print(len(M), 'metodos,', len(ids), 'preguntas comunes'); M['E(campana)'] = Ecamp
ac = {n: np.array([float(bool(norm(G[i])) and norm(G[i]) in norm(M[n][i]['answer'])) for i in ids]) for n in M}
I = {n: np.array([float(M[n][i]['input']) for i in ids]) for n in M}; co = {n: np.array([(M[n][i]['input'] * 2 + M[n][i]['output'] * 8) / 1e6 for i in ids]) for n in M}
for n in sorted(M, key=lambda n: -ac[n].mean()): print('  %-12s %5.1f%% entrada %5.0f USD/1000 %.4f' % (n, 100 * ac[n].mean(), I[n].mean(), 1000 * co[n].mean()))
sel = [n for n in M if n in 'ABCDEFGHIJKL' or n in ('prior', 'crossfit')]; print('variantes del selector:', len(sel), sorted(sel), '| rango acierto %.1f a %.1f | entrada %.0f a %.0f | USD %.2f a %.2f' % (100 * min(ac[n].mean() for n in sel), 100 * max(ac[n].mean() for n in sel), min(I[n].mean() for n in sel), max(I[n].mean() for n in sel), 1000 * min(co[n].mean() for n in sel), 1000 * max(co[n].mean() for n in sel)))
rng = np.random.default_rng(20261223); B = rng.integers(0, len(ids), (10000, len(ids)))
for a in ('I', 'D', 'prior', 'E(campana)'):
    for b in ('bm25_docs', 'full'):
        d = ac[a] - ac[b]; c = co[a] - co[b]
        print('  %-11s frente a %-9s: %+.1f pts [%+.1f a %+.1f] | coste %+.1f%% [%+.1f a %+.1f] | gana %d pierde %d' % (a, b, 100 * d.mean(), *np.percentile(100 * d[B].mean(1), [2.5, 97.5]), 100 * c.mean() / co[b].mean(), *(100 * np.percentile(c[B].mean(1), [2.5, 97.5]) / co[b].mean()), (d > 0).sum(), (d < 0).sum()))
# preguntas de comparacion: la respuesta nombra a los dos candidatos?
ids4 = json.load(open('ids400.json'))['ids']; A = {'UMBRAL': lee(SC + 'selector_contexto/gen_UMBRAL.jsonl'), 'FIJO': lee(SC + 'selector_contexto/gen_FIJO.jsonl'), 'TODO': M['full'], 'E': Ecamp}
comp = []
for i in ids4:
    m = re.search(r',\s*([^,?]+?)\s+or\s+([^,?]+?)\s*\?\s*$', R[i]['question'])
    if m and norm(G[i]) in (norm(m.group(1)), norm(m.group(2))): comp.append((i, norm(m.group(1)), norm(m.group(2))))
print('\npreguntas de comparacion "X or Y?" con la solucion igual a un candidato: %d de 400' % len(comp))
for n in A:
    ok = [(i, x, y) for i, x, y in comp if norm(G[i]) in norm(A[n][i]['answer'])]; ambos = [1 for i, x, y in ok if x in norm(A[n][i]['answer']) and y in norm(A[n][i]['answer'])]
    tot = sum(norm(G[i]) in norm(A[n][i]['answer']) for i in ids4)
    print('  %-7s aciertos en comparacion %d/%d (%.0f%%; al azar seria 50%%) | de ellos la respuesta nombra a LOS DOS candidatos: %d | aciertos totales %d -> quitando los dudosos %.1f%%' % (n, len(ok), len(comp), 100 * len(ok) / max(1, len(comp)), len(ambos), tot, 100 * (tot - len(ambos)) / 400))
