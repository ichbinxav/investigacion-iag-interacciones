import gzip, json, hashlib, re, string, os, sys, collections, math
import numpy as np
os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', TOKENIZERS_PARALLELISM='false')
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/"
C = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/'
R = {}
for l in gzip.open(C + 'work/audit_interacciones/IX_Lanzar/questions.jsonl.gz', 'rt', encoding='utf-8'):
    d = json.loads(l); R[d['id']] = d
def lee(p):
    out = collections.OrderedDict(); n = 0
    for l in open(p):
        n += 1
        try: d = json.loads(l)
        except Exception: continue
        if isinstance(d, dict) and 'answer' in d and 'input' in d: out[d['id']] = d
    return out, n
M = {}
for n, p in (('UMBRAL', SC + 'selector_contexto/gen_UMBRAL.jsonl'), ('FIJO', SC + 'selector_contexto/gen_FIJO.jsonl'), ('TODO', C + 'outputs/Benchmarks/Mac_Qwen/Interacciones/full.jsonl'), ('E', C + 'outputs/Benchmarks/Mac_Qwen/Interacciones/E.jsonl'),
             ('hist_I', SC + 'politicas_contexto/resultados/I.jsonl'), ('hist_D', SC + 'politicas_contexto/resultados/D.jsonl'), ('hist_prior', SC + 'politicas_contexto/resultados/prior.jsonl'), ('hist_bm25_docs', SC + 'politicas_contexto/resultados/bm25_docs.jsonl')):
    M[n], nl = lee(p); print('%-15s lineas %d, respuestas %d' % (n, nl, len(M[n])))
# 1) las 400 son de medir y en el orden congelado
mitad = {i: int(hashlib.sha256(i.encode()).hexdigest(), 16) % 2 for i in R}; med = [i for i in R if mitad[i] == 1]
orden = sorted(med, key=lambda i: hashlib.sha256(('LXVIII-20261222-' + i).encode()).hexdigest())
print('UMBRAL: ids == 400 primeras de medir en orden de campana, mismo orden de lineas:', list(M['UMBRAL']) == orden[:400], '| FIJO:', list(M['FIJO']) == orden[:400], '| todas en medir:', all(mitad[i] == 1 for i in M['UMBRAL']))
todo_ord = sorted(R, key=lambda i: hashlib.sha256(('LXVIII-20261222-' + i).encode()).hexdigest()); print('orden de lineas de full.jsonl == orden de campana sobre las 3205 (tras piloto):', list(M['TODO'])[:8] == todo_ord[:8], list(M['TODO']) == todo_ord)
print('hist_I ids == 350 primeras del orden de campana:', set(M['hist_I']) == set(todo_ord[:350]), '| comunes con las 400:', len(set(M['hist_I']) & set(orden[:400])))
# 2) docs enviados == seleccion_puente.json
SEL = json.load(open(SC + 'selector_contexto/seleccion_puente.json')); print('tau', SEL['tau'], 'K', SEL['K'])
print('docs en gen == seleccion:', all(M[b][i]['docs'] == SEL['sel'][b][i] for b in ('UMBRAL', 'FIJO') for i in M[b]))
ids = orden[:400]
nd = {b: np.array([len(M[b][i]['docs']) for i in ids]) for b in ('UMBRAL', 'FIJO')}; print('docs enviados: UMBRAL media %.2f (min %d max %d), reparto %s | FIJO media %.2f reparto %s' % (nd['UMBRAL'].mean(), nd['UMBRAL'].min(), nd['UMBRAL'].max(), np.bincount(nd['UMBRAL']).tolist(), nd['FIJO'].mean(), np.bincount(nd['FIJO']).tolist()))
# 3) prompts y tokens
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained(C + 'work/mac_campaign/model', local_files_only=True, padding_side='left')
ctx = lambda s, docs: '\n'.join(s['titles'][j] + '\n' + ''.join(s['sentences'][j]) for j in sorted(docs))
def render(s, name):
    t, b = s['titles'], s['sentences']; p = sorted(set(map(tuple, s['plans'][name]))); return '\n'.join(t[j] + '\n' + ''.join(b[j][l] for a, l in p if a == j) for j in sorted(set(a for a, l in p)))
texto = lambda s, c: 'Answer the question with the shortest correct answer only.\nQuestion: ' + s['question'] + '\nContext: ' + c
prompt = lambda s, c: tok.apply_chat_template([dict(role='user', content=texto(s, c))], tokenize=False, add_generation_prompt=True)
ntok = lambda p: len(tok(p, add_special_tokens=False).input_ids)
bad = {b: 0 for b in ('UMBRAL', 'FIJO', 'TODO')}; sha_ok = 0; sha_ok2 = 0; fullplan_all = 0; base = []
for i in ids:
    s = R[i]
    for b in ('UMBRAL', 'FIJO'): bad[b] += ntok(prompt(s, ctx(s, M[b][i]['docs']))) != M[b][i]['input']
    pf = prompt(s, render(s, 'full')); pa = prompt(s, ctx(s, range(len(s['titles']))))
    sha_ok += hashlib.sha256(pf.encode()).hexdigest() == M['TODO'][i]['prompt_sha256']; sha_ok2 += hashlib.sha256(pa.encode()).hexdigest() == M['TODO'][i]['prompt_sha256']
    bad['TODO'] += ntok(pa) != M['TODO'][i]['input']; base.append(ntok(prompt(s, '')))
print('tokens de entrada re-contados distintos de los guardados:', bad, '| huella del prompt TODO == plan full de la campana: %d/400 | == prompt de gen.py con los 10 docs: %d/400' % (sha_ok, sha_ok2))
print('tokens fijos del prompt (plantilla+instruccion+pregunta, sin contexto): media %.0f' % np.mean(base))
hsha = {n: sum(hashlib.sha256(prompt(R[i], render(R[i], n[5:])).encode()).hexdigest() == M[n][i].get('prompt_sha256') for i in ids if i in M[n]) for n in M if n.startswith('hist_')}
print('huella de prompt de los historicos == plan del banco con el mismo formato:', hsha, '| E:', sum(hashlib.sha256(prompt(R[i], render(R[i], 'E')).encode()).hexdigest() == M['E'][i].get('prompt_sha256') for i in ids), '/400')
# 4) salida: misma forma de contar?
print('salida media:', {n: round(float(np.mean([M[n][i]['output'] for i in ids if i in M[n]])), 2) for n in M}, '| max:', {n: max(M[n][i]['output'] for i in ids if i in M[n]) for n in M})
# 5) UMBRAL mando los 10 documentos: debe coincidir con TODO
same = [i for i in ids if len(M['UMBRAL'][i]['docs']) == len(R[i]['titles'])]
print('preguntas en que UMBRAL manda todo:', len(same), '| misma entrada que TODO:', sum(M['UMBRAL'][i]['input'] == M['TODO'][i]['input'] for i in same), '| misma respuesta:', sum(M['UMBRAL'][i]['answer'] == M['TODO'][i]['answer'] for i in same))
json.dump(dict(ids=ids), open('ids400.json', 'w'))
