import gzip, json, hashlib, re, string, os, sys, collections, math
import numpy as np
from scipy.stats import binomtest, fisher_exact, beta
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/"
C = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/'
R = {}
for l in gzip.open(C + 'work/audit_interacciones/IX_Lanzar/questions.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l); R[d['id']] = d
def lee(p):
    out = {}
    for l in open(p):
        try: d = json.loads(l)
        except Exception: continue
        if isinstance(d, dict) and 'answer' in d and 'input' in d: out[d['id']] = d
    return out
M = {n: lee(p) for n, p in (('UMBRAL', SC + 'selector_contexto/gen_UMBRAL.jsonl'), ('FIJO', SC + 'selector_contexto/gen_FIJO.jsonl'), ('TODO', C + 'outputs/Benchmarks/Mac_Qwen/Interacciones/full.jsonl'), ('E', C + 'outputs/Benchmarks/Mac_Qwen/Interacciones/E.jsonl'),
             ('hist_I', SC + 'politicas_contexto/resultados/I.jsonl'), ('hist_D', SC + 'politicas_contexto/resultados/D.jsonl'), ('hist_prior', SC + 'politicas_contexto/resultados/prior.jsonl'), ('hist_bm25_docs', SC + 'politicas_contexto/resultados/bm25_docs.jsonl'))}
ids = json.load(open('ids400.json'))['ids']
norm = lambda a: ' '.join(re.sub(r'\b(a|an|the)\b', ' ', a.lower().translate(str.maketrans('', '', string.punctuation))).split())
G = {i: R[i]['gold'] for i in R}
def cont(g, a): g, a = norm(g), norm(a); return float(bool(g) and g in a)
def cont_pal(g, a):
    g, a = norm(g).split(), norm(a).split(); n = len(g)
    return float(n > 0 and any(a[k:k + n] == g for k in range(len(a) - n + 1)))
def f1(g, a):
    a, b = norm(a).split(), norm(g).split(); c = sum((collections.Counter(a) & collections.Counter(b)).values()); return 2 * c / (len(a) + len(b)) if (a or b) else 1.
def em(g, a): return float(norm(g) == norm(a))
def inicio(g, a): return float(bool(norm(g)) and norm(a).startswith(norm(g)))
rng = np.random.default_rng(20261223)
def ic(d): B = rng.integers(0, len(d), (5000, len(d))); return np.percentile(100 * d[B].mean(1), [2.5, 97.5])
gn = collections.Counter(norm(G[i]) for i in ids); sn = [i for i in ids if norm(G[i]) in ('yes', 'no')]; cortos = [i for i in ids if len(norm(G[i])) <= 3]
print('400: banco', collections.Counter(R[i]['domain'] for i in ids), '| soluciones si/no: %d (yes %d, no %d) | soluciones de <=3 caracteres: %d %s' % (len(sn), gn['yes'], gn['no'], len(cortos), collections.Counter(norm(G[i]) for i in cortos).most_common(8)))
def tabla(arms, ids, tit):
    print('\n== %s (%d preguntas)' % (tit, len(ids)))
    for n in arms:
        v = {k: np.array([f(G[i], M[n][i]['answer']) for i in ids]) for k, f in (('contiene', cont), ('palabras', cont_pal), ('f1', f1), ('exacta', em), ('empieza', inicio))}
        nsn = np.array([norm(G[i]) not in ('yes', 'no') for i in ids])
        print('  %-15s contiene %.1f%% | por palabras enteras %.1f%% | sin si/no (n=%d) %.1f%% | solo si/no %.1f%% | F1 %.3f | exacta %.1f%% | empieza por la solucion %.1f%% | entrada %.0f | USD/1000 %.4f'
              % (n, 100 * v['contiene'].mean(), 100 * v['palabras'].mean(), nsn.sum(), 100 * v['contiene'][nsn].mean(), 100 * v['contiene'][~nsn].mean() if (~nsn).any() else 0, v['f1'].mean(), 100 * v['exacta'].mean(), 100 * v['empieza'].mean(), np.mean([M[n][i]['input'] for i in ids]), 1000 * np.mean([(M[n][i]['input'] * 2 + M[n][i]['output'] * 8) / 1e6 for i in ids])))
    for a, b in [(x, y) for k, x in enumerate(arms) for y in arms[k + 1:]]:
        for et, f in (('contiene', cont), ('palabras', cont_pal)):
            da = np.array([f(G[i], M[a][i]['answer']) for i in ids]); db = np.array([f(G[i], M[b][i]['answer']) for i in ids]); d = da - db; g, p = int((d > 0).sum()), int((d < 0).sum())
            print('    %s - %s [%s]: %+.1f puntos [%+.1f a %+.1f] | gana %d pierde %d, signo p=%.3f' % (a, b, et, 100 * d.mean(), *ic(d), g, p, binomtest(g, g + p).pvalue if g + p else 1))
tabla(['UMBRAL', 'FIJO', 'TODO', 'E'], ids, 'Las 400')
ids2 = [i for i in ids if all(i in M[n] for n in M)]; tabla(['UMBRAL', 'FIJO', 'hist_I', 'hist_prior', 'hist_bm25_docs', 'E', 'TODO'], ids2, 'Las que tienen historicos')
# evidencia completa o no
def hace(i): s = R[i]; ix = {t: j for j, t in enumerate(s['titles'])}; return {ix[t] for t in s['support']['title'] if t in ix}
def docs_plan(i, n): return {a for a, l in R[i]['plans'][n]}
def sent_ok(i, n): s = R[i]; ix = {t: j for j, t in enumerate(s['titles'])}; need = {(ix[t], k) for t, k in zip(s['support']['title'], s['support']['sent_id']) if t in ix}; return need <= set(map(tuple, R[i]['plans'][n]))
print('\n== Acierto segun este completa la evidencia (documentos necesarios todos enviados)')
filas = []
for n, lista, dp in (('UMBRAL', ids, lambda i: set(M['UMBRAL'][i]['docs'])), ('FIJO', ids, lambda i: set(M['FIJO'][i]['docs'])), ('E', ids, lambda i: docs_plan(i, 'E')), ('hist_prior', [i for i in ids if i in M['hist_prior']], lambda i: docs_plan(i, 'prior')),
                     ('hist_bm25_docs', [i for i in ids if i in M['hist_bm25_docs']], lambda i: docs_plan(i, 'bm25_docs')), ('hist_I', [i for i in ids if i in M['hist_I']], lambda i: docs_plan(i, 'I')), ('hist_D', [i for i in ids if i in M['hist_D']], lambda i: docs_plan(i, 'D'))):
    comp = np.array([hace(i) <= dp(i) for i in lista]); a = np.array([cont(G[i], M[n][i]['answer']) for i in lista]); t = np.array([cont(G[i], M['TODO'][i]['answer']) for i in lista])
    k1, n1, k0, n0 = int(a[comp].sum()), int(comp.sum()), int(a[~comp].sum()), int((~comp).sum())
    cp = lambda k, n_: (100 * beta.ppf(.025, k, n_ - k + 1) if k > 0 else 0., 100 * beta.ppf(.975, k + 1, n_ - k) if k < n_ else 100.) if n_ else (0, 0)
    print('  %-15s completa: %d/%d = %.1f%% | incompleta: %d/%d = %.1f%% [IC95 exacto %.0f a %.0f] | Fisher p=%.3f | TODO en esas mismas: completa %.1f%%, incompleta %.1f%%'
          % (n, k1, n1, 100 * k1 / max(1, n1), k0, n0, 100 * k0 / max(1, n0), *cp(k0, n0), fisher_exact([[k1, n1 - k1], [k0, n0 - k0]])[1] if n0 and n1 else 1, 100 * t[comp].mean() if n1 else 0, 100 * t[~comp].mean() if n0 else 0))
# todas las tandas antiguas con 350-400 preguntas: evidencia completa vs no, sobre TODAS sus preguntas (no solo las 400)
print('\n== Lo mismo con todas las preguntas disponibles de cada plan antiguo (y E con las 3205)')
for n, key in (('E', 'E'), ('hist_prior', 'prior'), ('hist_bm25_docs', 'bm25_docs'), ('hist_I', 'I'), ('hist_D', 'D')):
    lista = list(M[n]); comp = np.array([hace(i) <= docs_plan(i, key) for i in lista]); a = np.array([cont(G[i], M[n][i]['answer']) for i in lista]); t = np.array([cont(G[i], M['TODO'][i]['answer']) for i in lista])
    k1, n1, k0, n0 = int(a[comp].sum()), int(comp.sum()), int(a[~comp].sum()), int((~comp).sum())
    d = a - t
    print('  %-15s n=%d | completa %d/%d = %.1f%% | incompleta %d/%d = %.1f%% | Fisher p=%.4f | ganancia sobre TODO: con evidencia completa %+.1f puntos, incompleta %+.1f puntos'
          % (n, len(lista), k1, n1, 100 * k1 / max(1, n1), k0, n0, 100 * k0 / max(1, n0), fisher_exact([[k1, n1 - k1], [k0, n0 - k0]])[1] if n0 and n1 else 1, 100 * d[comp].mean() if n1 else 0, 100 * d[~comp].mean() if n0 else 0))
same = [i for i in ids if len(M['UMBRAL'][i]['docs']) == len(R[i]['titles'])]
for i in same:
    if M['UMBRAL'][i]['answer'] != M['TODO'][i]['answer']: print('\nmismo prompt, respuesta distinta:', i, '|', repr(M['UMBRAL'][i]['answer'][:90]), '|', repr(M['TODO'][i]['answer'][:90]))
