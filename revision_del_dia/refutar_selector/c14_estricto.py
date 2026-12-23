import gzip, json, re, string, collections
import numpy as np
from scipy.stats import binomtest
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
A = {'UMBRAL': lee(SC + 'selector_contexto/gen_UMBRAL.jsonl'), 'FIJO': lee(SC + 'selector_contexto/gen_FIJO.jsonl'), 'TODO': lee(C + 'outputs/Benchmarks/Mac_Qwen/Interacciones/full.jsonl'), 'E': lee(C + 'outputs/Benchmarks/Mac_Qwen/Interacciones/E.jsonl')}
ids = json.load(open('ids400.json'))['ids']; cand = {}
for i in ids:
    m = re.search(r',\s*([^,?]+?)\s+or\s+([^,?]+?)\s*\?\s*$', R[i]['question'])
    if m and norm(G[i]) in (norm(m.group(1)), norm(m.group(2))): cand[i] = (norm(m.group(1)), norm(m.group(2)))
def estricto(n, i):
    g, a = norm(G[i]), norm(A[n][i]['answer'])
    if not g or g not in a: return 0.
    if i in cand:
        otro = [c for c in cand[i] if c != g]
        if otro and otro[0] in a: return float(a.find(g) < a.find(otro[0]))      # nombra a los dos: vale si la solucion va primero
    return 1.
laxo = lambda n, i: float(bool(norm(G[i])) and norm(G[i]) in norm(A[n][i]['answer']))
rng = np.random.default_rng(1); B = rng.integers(0, 400, (5000, 400)); esc = np.array([i in cand for i in ids])
print('comparacion: %d | resto: %d' % (esc.sum(), (~esc).sum()))
for n in A:
    l = np.array([laxo(n, i) for i in ids]); e = np.array([estricto(n, i) for i in ids])
    print('  %-7s contiene %.1f%% | estricto (si nombra a los dos, la solucion va primero) %.1f%% | solo comparacion: laxo %.1f%% estricto %.1f%% | sin comparacion (n=%d): %.1f%%' % (n, 100 * l.mean(), 100 * e.mean(), 100 * l[esc].mean(), 100 * e[esc].mean(), (~esc).sum(), 100 * l[~esc].mean()))
for a, b in (('UMBRAL', 'FIJO'), ('UMBRAL', 'TODO'), ('FIJO', 'TODO'), ('UMBRAL', 'E')):
    for et, f, mask in (('estricto', estricto, np.ones(400, bool)), ('sin comparacion', laxo, ~esc), ('solo comparacion estricto', estricto, esc)):
        d = np.array([f(a, i) - f(b, i) for i in ids]); dm = d[mask]; Bm = rng.integers(0, len(dm), (5000, len(dm))); g, p = int((dm > 0).sum()), int((dm < 0).sum())
        print('    %s - %s [%s, n=%d]: %+.1f puntos [%+.1f a %+.1f] | gana %d pierde %d p=%.3f' % (a, b, et, mask.sum(), 100 * dm.mean(), *np.percentile(100 * dm[Bm].mean(1), [2.5, 97.5]), g, p, binomtest(g, g + p).pvalue if g + p else 1))
# ejemplos
k = 0
for i in ids:
    if i in cand and laxo('UMBRAL', i) and not estricto('UMBRAL', i) and k < 4: k += 1; print('  ej.:', R[i]['question'][:110], '| sol:', G[i], '| resp:', A['UMBRAL'][i]['answer'][:110].replace('\n', ' '))
# por banco
for d_ in ('hot', 'wiki'):
    m = np.array([R[i]['domain'] == d_ for i in ids]); print('  banco %s n=%d:' % (d_, m.sum()), ' '.join('%s %.1f%%' % (n, 100 * np.array([laxo(n, i) for i in ids])[m].mean()) for n in A))
