"""Rasgos por parrafo para 3.000 preguntas de MuSiQue (enmienda 2). Mismos rasgos por documento que prep.py.
Uso: prep_musique.py [cpu|mps]"""
import json, math, re, sys, os, glob, hashlib, time
import numpy as np
os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', TOKENIZERS_PARALLELISM='false')
F = '../nucleo_comun/datos_nuevos/musique/desarrollo.jsonl'
hh = lambda i: hashlib.sha256(('ENMIENDA2-' + i).encode()).hexdigest()
R = [json.loads(l) for l in open(F)]; R = [r for r in R if r.get('answerable', True)]; R.sort(key=lambda r: hh(r['id'])); R = R[:3000]
t0 = time.time(); pal = lambda s: re.findall(r'[a-z0-9]+', s.lower())
PARA = set('the a an of in on at to for and or is are was were be been by with from as that this it its which who whom whose what when where how why'.split())
cont = lambda s: [w for w in pal(s) if w not in PARA]
for r in R:
    r['titles'] = [p['title'] for p in r['paragraphs']]; r['sentences'] = [[x for x in re.split(r'(?<=[.!?])\s+', p['paragraph_text'].strip()) if x] or [''] for p in r['paragraphs']]
    r['hace'] = {k for k, p in enumerate(r['paragraphs']) if p['is_supporting']}
N = 0; df = {}
for r in R:
    for t, s in zip(r['titles'], r['sentences']):
        N += 1
        for w in set(cont(t + ' ' + ' '.join(s))): df[w] = df.get(w, 0) + 1
idf = lambda w: math.log(1 + (N - df.get(w, 0) + .5) / (df.get(w, 0) + .5))
def bm25(q, docs):
    L = [len(d) for d in docs]; av = max(1e-9, sum(L) / max(1, len(L))); out = []
    for d, l in zip(docs, L):
        c = {}
        for w in d: c[w] = c.get(w, 0) + 1
        out.append(sum(idf(w) * c[w] * 2.2 / (c[w] + 1.2 * (.25 + .75 * l / av)) for w in set(q) if w in c))
    return out
def ntit(t): return re.sub(r'\s*\([^)]*\)\s*$', '', t).strip().lower()
TX = []; pos = {}
def pon(s):
    if s not in pos: pos[s] = len(TX); TX.append(s)
    return pos[s]
for r in R:
    pon(r['question'])
    for t, ss in zip(r['titles'], r['sentences']):
        pon(t)
        for s in ss: pon(t + '. ' + s.strip())
print(len(R), 'preguntas,', sum(len(r['titles']) for r in R), 'parrafos,', len(TX), 'textos', flush=True)
import torch
from transformers import AutoTokenizer, AutoModel
from tokenizers import Tokenizer
MD = glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots/*'))[0]
dev = sys.argv[1] if len(sys.argv) > 1 else 'cpu'; torch.set_num_threads(2)
tok = AutoTokenizer.from_pretrained(MD, local_files_only=True); mod = AutoModel.from_pretrained(MD, local_files_only=True).eval().to(dev)
E = np.zeros((len(TX), 384), np.float32); orden = np.argsort([len(x) for x in TX]); B = 256
with torch.inference_mode():
    for a in range(0, len(TX), B):
        idx = orden[a:a + B]; x = tok([TX[i] for i in idx], padding=True, truncation=True, max_length=128, return_tensors='pt').to(dev)
        h = mod(**x).last_hidden_state; m = x['attention_mask'].unsqueeze(-1).to(h.dtype); v = torch.nn.functional.normalize((h * m).sum(1) / m.sum(1), dim=-1); E[idx] = v.float().cpu().numpy()
        if a // B % 100 == 0: print('  codificados', a, 'de', len(TX), '%.0f s' % (time.time() - t0), flush=True)
assert np.isfinite(E).all()
QT = Tokenizer.from_file('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/tokenizer.json')
FD, YD, TD, QD = [], [], [], []
for qi, r in enumerate(R):
    q = cont(r['question']); qs = set(q); eq = E[pos[r['question']]]; nd = len(r['titles'])
    docs = [cont(ti + ' ' + ' '.join(ss)) for ti, ss in zip(r['titles'], r['sentences'])]
    b = np.array(bm25(q, docs)); bn = b / b.max() if b.max() > 0 else b * 0
    dt = np.array([float(E[pos[ti]] @ eq) for ti in r['titles']])
    ds = [np.array([float(E[pos[ti + '. ' + s.strip()]] @ eq) for s in ss]) for ti, ss in zip(r['titles'], r['sentences'])]
    dd = np.array([x.max() for x in ds]); dn = dd / dd.max() if dd.max() > 0 else dd * 0
    rb = np.argsort(np.argsort(-b, kind='stable'), kind='stable'); rd = np.argsort(np.argsort(-dd, kind='stable'), kind='stable')
    p1 = (bn + dn) / 2; top = list(np.argsort(-p1, kind='stable')[:3]); nt = [ntit(x) for x in r['titles']]; low = [(ti + ' ' + ' '.join(ss)).lower() for ti, ss in zip(r['titles'], r['sentences'])]
    ql = r['question'].lower()
    tk = [len(e.ids) for e in QT.encode_batch([p['title'] + '\n' + p['paragraph_text'] + '\n' for p in r['paragraphs']])]
    for i in range(nd):
        ti = set(cont(r['titles'][i])); st = len(qs & ti) / max(1, len(ti)); sti = sum(idf(w) for w in qs & ti) / max(1e-9, sum(idf(w) for w in ti))
        sents = [set(cont(s)) for s in r['sentences'][i]]
        so = [len(qs & s) / max(1, len(s)) for s in sents] or [0.]; soi = [sum(idf(w) for w in qs & s) / max(1e-9, sum(idf(w) for w in s)) for s in sents] or [0.]
        tq = float(len(nt[i]) >= 4 and nt[i] in ql)
        m_en = max([p1[a] for a in top if a != i and len(nt[i]) >= 4 and nt[i] in low[a]] or [0.])
        en_m = max([p1[a] for a in top if a != i and len(nt[a]) >= 4 and nt[a] in low[i]] or [0.])
        nom = sum(1 for a in range(nd) if a != i and len(nt[i]) >= 4 and nt[i] in low[a])
        base = [st, sti, max(so), max(soi), tq, i / 10., min(len(docs[i]), 300) / 300., len(sents) / 10.]
        fuerte = base + [b[i], bn[i], rb[i] / 10., dd[i], dn[i], rd[i] / 10., dt[i], float(np.mean(so)), p1[i]]
        FD.append(fuerte + [m_en, en_m, nom / 10., float(i in top)]); YD.append(float(i in r['hace'])); TD.append(tk[i]); QD.append(qi)
# grupos: preguntas que comparten algun parrafo necesario (para remuestrear juntas)
pad = list(range(len(R))); 
def raiz(x):
    while pad[x] != x: pad[x] = pad[pad[x]]; x = pad[x]
    return x
visto = {}
for qi, r in enumerate(R):
    for k in r['hace']:
        c = hashlib.sha1((r['paragraphs'][k]['title'] + '|' + r['paragraphs'][k]['paragraph_text']).encode()).hexdigest()
        if c in visto: pad[raiz(qi)] = raiz(visto[c])
        else: visto[c] = qi
grp = np.array([raiz(i) for i in range(len(R))])
np.savez_compressed('rasgos_musique.npz', FD=np.array(FD, np.float32), YD=np.array(YD, np.int8), TD=np.array(TD, np.int32), QD=np.array(QD, np.int32), ids=np.array([r['id'] for r in R]),
                    grp=grp, saltos=np.array([len(r['question_decomposition']) for r in R], np.int8), nbase=8, nfuerte=17, npuente=21)
print('guardado: parrafos', len(FD), '| necesarios por pregunta %.2f | grupos %d | %.0f s' % (sum(YD) / len(R), len(set(grp.tolist())), time.time() - t0))
