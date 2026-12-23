import gzip, json, hashlib, re, string, numpy as np, glob, os
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/"
C = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/'
T = [json.loads(l) for l in gzip.open(SC + 'nucleo_comun/datos/selector.jsonl.gz', 'rt')]
ESC = ('I', 'F', 'E', 'H', 'prior', 'full'); mit = np.array([int(hashlib.sha256(r['id'].encode()).hexdigest(), 16) % 2 for r in T])
R = {}
for l in gzip.open(C + 'work/audit_interacciones/IX_Lanzar/questions.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l); R[d['id']] = d
# planes del selector.jsonl == planes del banco con ese nombre?
igual = {n: sum(sorted(map(tuple, r['planes'][k])) == sorted(set(map(tuple, R[r['id']]['plans'][n]))) for r in T) for k, n in enumerate(ESC)}; print('planes de selector.jsonl iguales a los del banco:', igual)
print('plan      | medir: tokens (%% del total) evidencia completa (fallos %%)')
for k, n in enumerate(ESC):
    tk = 0; ok = 0; tot = 0; nq = 0
    for r, m in zip(T, mit):
        if m != 1: continue
        sel = set(map(tuple, r['planes'][k])); docs = {i for i, _ in sel}; tk += sum(r['tt'][i] for i in docs) + sum(r['ts'][i][j] for i, j in sel); ok += set(map(tuple, r['hace'])) <= sel; tot += sum(r['tt']) + sum(map(sum, r['ts'])); nq += 1
    print('  %-6s %8d (%.1f%%) %d/%d (%.2f%%)' % (n, tk, 100 * tk / tot, ok, nq, 100 * (1 - ok / nq)))
print(json.load(open(SC + 'selector_contexto/planes.json')))
# fase 1 por mitades
norm = lambda a: ' '.join(re.sub(r'\b(a|an|the)\b', ' ', a.lower().translate(str.maketrans('', '', string.punctuation))).split())
def lee(p): return {json.loads(l)['id']: json.loads(l) for l in open(p)}
M = {n: lee(SC + 'politicas_contexto/resultados/%s.jsonl' % n) for n in ('I', 'D', 'prior', 'bm25_docs', 'F', 'H')}; M['full'] = lee(C + 'outputs/Benchmarks/Mac_Qwen/Interacciones/full.jsonl'); M['E'] = lee(C + 'outputs/Benchmarks/Mac_Qwen/Interacciones/E.jsonl')
ids = sorted(set.intersection(*[set(v) for v in M.values()])); half = np.array([int(hashlib.sha256(i.encode()).hexdigest(), 16) % 2 for i in ids]); ac = {n: np.array([float(norm(R[i]['gold']) in norm(M[n][i]['answer'])) for i in ids]) for n in M}
rng = np.random.default_rng(0)
for hv, et in ((0, 'mitad de calibrar'), (1, 'mitad de medir')):
    m = half == hv; print('%s (n=%d): ' % (et, m.sum()) + ' | '.join('%s %.1f%%' % (n, 100 * ac[n][m].mean()) for n in M))
    for a in ('I', 'E'):
        d = (ac[a] - ac['bm25_docs'])[m]; B = rng.integers(0, len(d), (5000, len(d))); print('    %s - bm25_docs: %+.1f puntos [%+.1f a %+.1f]' % (a, 100 * d.mean(), *np.percentile(100 * d[B].mean(1), [2.5, 97.5])))
