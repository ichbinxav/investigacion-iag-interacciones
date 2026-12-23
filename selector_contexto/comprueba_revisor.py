"""POSTERIOR. Compruebo por mi cuenta dos hallazgos del revisor: (1) el acierto depende de tener toda la evidencia;
(2) la politica principal E frente a nuestro UMBRAL en las 400 preguntas."""
import gzip, json, glob, os, re, string
import numpy as np
C = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/'
norm = lambda a: ' '.join(re.sub(r'\b(a|an|the)\b', ' ', a.lower().translate(str.maketrans('', '', string.punctuation))).split())
B = {}
for l in gzip.open(C + 'work/audit_interacciones/IX_Lanzar/questions.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l); i = {t: j for j, t in enumerate(d['titles'])}; d['nec'] = {i[t] for t in d['support']['title'] if t in i}; B[d['id']] = d
def lee(p):
    R = {}
    for l in open(p):
        try: d = json.loads(l)
        except Exception: continue
        if isinstance(d, dict) and 'answer' in d and 'input' in d: R[d['id']] = d
    return R
CAMP = C + 'outputs/Benchmarks/Mac_Qwen/Interacciones/'
print('archivos de la campana:', {os.path.basename(p)[:-6]: sum(1 for _ in open(p)) for p in sorted(glob.glob(CAMP + '*.jsonl'))})
M = {'UMBRAL': lee('gen_UMBRAL.jsonl'), 'FIJO': lee('gen_FIJO.jsonl'), 'TODO': lee(CAMP + 'full.jsonl')}
for n in ('E', 'bm25_docs', 'I', 'prior'):
    for p in (CAMP + n + '.jsonl', f'../politicas_contexto/resultados/{n}.jsonl'):
        if os.path.exists(p):
            r = lee(p)
            if len(r) > len(M.get(n, {})): M[n] = r
ac = lambda n, i: float(bool(norm(B[i]['gold'])) and norm(B[i]['gold']) in norm(M[n][i]['answer']))
ids = sorted(M['UMBRAL']); rng = np.random.default_rng(20261223)
def completa(n, i):
    docs = set(M[n][i]['docs']) if 'docs' in M[n][i] else {a for a, _ in B[i]['plans'][n]}
    return B[i]['nec'] <= docs
print('\n(1) Acierto segun si el contexto enviado tiene toda la evidencia; y el de TODO en esas mismas preguntas')
for n in ('bm25_docs', 'I', 'E', 'prior', 'UMBRAL', 'FIJO'):
    if n not in M: continue
    k = [i for i in ids if i in M[n]]; c = np.array([completa(n, i) for i in k]); a = np.array([ac(n, i) for i in k]); t = np.array([ac('TODO', i) for i in k]); e = np.array([float(M[n][i]['input']) for i in k])
    f = lambda m: '%3d preguntas, acierta %4.1f%% (TODO %4.1f%%, diferencia %+5.1f)' % (m.sum(), 100 * a[m].mean(), 100 * t[m].mean(), 100 * (a[m].mean() - t[m].mean())) if m.sum() else '0'
    print('  %-9s (%d comunes, %4.0f tokens) | completa: %s | incompleta: %s' % (n, len(k), e.mean(), f(c), f(~c)))
print('\n(2) Nuestro UMBRAL frente a la politica principal E')
if 'E' in M:
    k = [i for i in ids if i in M['E']]; d = np.array([ac('UMBRAL', i) - ac('E', i) for i in k]); bo = rng.integers(0, len(k), (10000, len(k)))
    print('  %d preguntas: UMBRAL %.1f%%, E %.1f%%, diferencia %+.1f [%+.1f a %+.1f]; tokens %.0f frente a %.0f'
          % (len(k), 100 * np.mean([ac('UMBRAL', i) for i in k]), 100 * np.mean([ac('E', i) for i in k]), 100 * d.mean(), *np.percentile(100 * d[bo].mean(1), [2.5, 97.5]), np.mean([M['UMBRAL'][i]['input'] for i in k]), np.mean([float(M['E'][i]['input']) for i in k])))
print('\n(3) Metrica mas estricta: en preguntas de elegir entre dos, la respuesta no puede nombrar al otro candidato antes')
def estricto(n, i):
    g = norm(B[i]['gold']); a = norm(M[n][i]['answer'])
    if not g or g not in a: return 0.
    q = B[i]['question']
    if ' or ' in q:
        ops = [norm(x) for x in re.split(r'\bor\b', q.rstrip('?').split(',')[-1])[-2:]] if ',' in q else [norm(x) for x in re.split(r'\bor\b', q.rstrip('?'))[-2:]]
        otro = [o.split()[-3:] for o in ops if g not in o and o]
        for o in otro:
            s = ' '.join(o)
            if s and s in a and a.index(s) < a.index(g): return 0.
    return 1.
for x, y in (('UMBRAL', 'TODO'), ('UMBRAL', 'FIJO')):
    d = np.array([estricto(x, i) - estricto(y, i) for i in ids]); bo = rng.integers(0, len(ids), (10000, len(ids)))
    print('  %s %.1f%%, %s %.1f%%: diferencia %+.1f [%+.1f a %+.1f]' % (x, 100 * np.mean([estricto(x, i) for i in ids]), y, 100 * np.mean([estricto(y, i) for i in ids]), 100 * d.mean(), *np.percentile(100 * d[bo].mean(1), [2.5, 97.5])))
