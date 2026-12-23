"""POSTERIOR. Fase 1 rehecha con la politica principal E (sus respuestas estan en la campana) en vez de la mejor variante."""
import gzip, json, hashlib, re, string, os
import numpy as np
C = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/'
norm = lambda a: ' '.join(re.sub(r'\b(a|an|the)\b', ' ', a.lower().translate(str.maketrans('', '', string.punctuation))).split())
G = {json.loads(l)['id']: json.loads(l)['gold'] for l in gzip.open(C + 'work/audit_interacciones/IX_Lanzar/questions.jsonl.gz', 'rt', encoding='utf-8')}
def lee(p): return {d['id']: d for d in (json.loads(l) for l in open(p)) if 'answer' in d and 'input' in d}
E = lee(C + 'outputs/Benchmarks/Mac_Qwen/Interacciones/E.jsonl'); T = lee(C + 'outputs/Benchmarks/Mac_Qwen/Interacciones/full.jsonl'); Bm = lee('../politicas_contexto/resultados/bm25_docs.jsonl')
ac = lambda M, i: float(bool(norm(G[i])) and norm(G[i]) in norm(M[i]['answer'])); co = lambda M, i: (float(M[i]['input']) * 2 + float(M[i]['output']) * 8) / 1e6
rng = np.random.default_rng(20261223)
def comp(A, Bq, ids, nom):
    d = np.array([ac(A, i) - ac(Bq, i) for i in ids]); a = np.array([co(A, i) for i in ids]); b = np.array([co(Bq, i) for i in ids]); bo = rng.integers(0, len(ids), (10000, len(ids)))
    print('  %-34s %4d preguntas: acierto %+5.1f [%+5.1f a %+5.1f] | coste %+6.1f%% [%+6.1f a %+6.1f]' % (nom, len(ids), 100 * d.mean(), *np.percentile(100 * d[bo].mean(1), [2.5, 97.5]), 100 * (a.sum() / b.sum() - 1), *np.percentile(100 * (a[bo].sum(1) / b[bo].sum(1) - 1), [2.5, 97.5])))
ids = sorted(set(E) & set(T) & set(Bm)); med = lambda i: int(hashlib.sha256(i.encode()).hexdigest(), 16) % 2 == 1
print('E: %.1f%% | BM25 dos documentos: %.1f%% | TODO: %.1f%% (%d preguntas con los tres)' % (100 * np.mean([ac(E, i) for i in ids]), 100 * np.mean([ac(Bm, i) for i in ids]), 100 * np.mean([ac(T, i) for i in ids]), len(ids)))
comp(E, Bm, ids, 'E frente a BM25'); comp(E, Bm, [i for i in ids if med(i)], 'E frente a BM25, mitad de medir'); comp(E, Bm, [i for i in ids if not med(i)], 'E frente a BM25, la otra mitad')
comp(E, T, ids, 'E frente a TODO')
todo = sorted(set(E) & set(T)); comp(E, T, todo, 'E frente a TODO, las 3.205')
