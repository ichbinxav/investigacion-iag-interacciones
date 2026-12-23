"""Rasgos de cada frase y cada documento para las 3.205 preguntas (enmienda 1). Una sola pasada; guarda rasgos.npz.
No mira que documentos son necesarios salvo para guardar la etiqueta. Uso: prep.py [cpu|mps]"""
import gzip, json, math, re, sys, os, glob, hashlib, time
import numpy as np
os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', TOKENIZERS_PARALLELISM='false')
BANK = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/audit_interacciones/IX_Lanzar/questions.jsonl.gz'
SEL = '../nucleo_comun/datos/selector.jsonl.gz'
R = [json.loads(l) for l in gzip.open(BANK, 'rt', encoding='utf-8')]
T = {json.loads(l)['id']: json.loads(l) for l in gzip.open(SEL, 'rt')}
assert len(R) == 3205 and all(r['id'] in T for r in R)
t0 = time.time(); pal = lambda s: re.findall(r'[a-z0-9]+', s.lower())
PARA = set('the a an of in on at to for and or is are was were be been by with from as that this it its which who whom whose what when where how why'.split())
cont = lambda s: [w for w in pal(s) if w not in PARA]
# ---- idf sobre documentos de todo el banco (no usa etiquetas)
N = 0; df = {}
for r in R:
    for t, s in zip(r['titles'], r['sentences']):
        N += 1
        for w in set(cont(t + ' ' + ''.join(s))): df[w] = df.get(w, 0) + 1
idf = lambda w: math.log(1 + (N - df.get(w, 0) + .5) / (df.get(w, 0) + .5))
def bm25(q, docs):
    L = [len(d) for d in docs]; av = max(1e-9, sum(L) / max(1, len(L))); out = []
    for d, l in zip(docs, L):
        c = {}
        for w in d: c[w] = c.get(w, 0) + 1
        out.append(sum(idf(w) * c[w] * 2.2 / (c[w] + 1.2 * (.25 + .75 * l / av)) for w in set(q) if w in c))
    return out
def ntit(t): return re.sub(r'\s*\([^)]*\)\s*$', '', t).strip().lower()
# ---- textos a codificar
TX = []; pos = {}
def pon(s):
    if s not in pos: pos[s] = len(TX); TX.append(s)
    return pos[s]
filas = []          # por frase: (pregunta, doc, frase)
for qi, r in enumerate(R):
    pon(r['question'])
    for i, (t, ss) in enumerate(zip(r['titles'], r['sentences'])):
        pon(t)
        for j, s in enumerate(ss): pon(t + '. ' + s.strip()); filas.append((qi, i, j))
print(len(R), 'preguntas,', len(filas), 'frases,', len(TX), 'textos distintos', flush=True)
# ---- MiniLM con transformers (media de los tokens, normalizada)
import torch
from transformers import AutoTokenizer, AutoModel
MD = glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots/*'))[0]
dev = sys.argv[1] if len(sys.argv) > 1 else 'cpu'; torch.set_num_threads(2)
tok = AutoTokenizer.from_pretrained(MD, local_files_only=True); mod = AutoModel.from_pretrained(MD, local_files_only=True).eval().to(dev)
E = np.zeros((len(TX), 384), np.float32); orden = np.argsort([len(x) for x in TX]); B = 256
with torch.inference_mode():
    for a in range(0, len(TX), B):
        idx = orden[a:a + B]; x = tok([TX[i] for i in idx], padding=True, truncation=True, max_length=128, return_tensors='pt').to(dev)
        h = mod(**x).last_hidden_state; m = x['attention_mask'].unsqueeze(-1).to(h.dtype); v = (h * m).sum(1) / m.sum(1); v = torch.nn.functional.normalize(v, dim=-1)
        E[idx] = v.float().cpu().numpy()
        if a // B % 100 == 0: print('  codificados', a, 'de', len(TX), '%.0f s' % (time.time() - t0), flush=True)
assert np.isfinite(E).all()
# ---- rasgos
FD, FS, YD, YS, TD, TS_, QD, QS, DS = [], [], [], [], [], [], [], [], []
for qi, r in enumerate(R):
    t = T[r['id']]; q = cont(r['question']); qs = set(q); eq = E[pos[r['question']]]; nd = len(r['titles'])
    assert [len(x) for x in t['ts']] == [len(s) for s in r['sentences']], r['id']
    hace = {tuple(x) for x in t['hace']}; docs = [cont(ti + ' ' + ''.join(ss)) for ti, ss in zip(r['titles'], r['sentences'])]
    b = np.array(bm25(q, docs)); bn = b / b.max() if b.max() > 0 else b * 0
    dt = np.array([float(E[pos[ti]] @ eq) for ti in r['titles']])
    ds = [np.array([float(E[pos[ti + '. ' + s.strip()]] @ eq) for s in ss]) if ss else np.zeros(0) for ti, ss in zip(r['titles'], r['sentences'])]
    dd = np.array([x.max() if len(x) else -1. for x in ds]); dn = dd / dd.max() if dd.max() > 0 else dd * 0
    rb = np.argsort(np.argsort(-b, kind='stable'), kind='stable'); rd = np.argsort(np.argsort(-dd, kind='stable'), kind='stable')
    # primera pasada sin entrenar, para los rasgos de segundo salto
    p1 = (bn + dn) / 2; top = list(np.argsort(-p1, kind='stable')[:3]); nt = [ntit(x) for x in r['titles']]; low = [(ti + ' ' + ''.join(ss)).lower() for ti, ss in zip(r['titles'], r['sentences'])]
    ql = r['question'].lower()
    for i in range(nd):
        ti = set(cont(r['titles'][i])); st = len(qs & ti) / max(1, len(ti)); sti = sum(idf(w) for w in qs & ti) / max(1e-9, sum(idf(w) for w in ti))
        sents = [set(cont(s)) for s in r['sentences'][i]]
        so = [len(qs & s) / max(1, len(s)) for s in sents] or [0.]; soi = [sum(idf(w) for w in qs & s) / max(1e-9, sum(idf(w) for w in s)) for s in sents] or [0.]
        tq = float(len(nt[i]) >= 4 and nt[i] in ql)
        # segundo salto: mi titulo sale en un top-3 (que no soy yo); un titulo del top-3 sale en mi texto; cuantos documentos me nombran
        m_en = max([p1[a] for a in top if a != i and len(nt[i]) >= 4 and nt[i] in low[a]] or [0.])
        en_m = max([p1[a] for a in top if a != i and len(nt[a]) >= 4 and nt[a] in low[i]] or [0.])
        nom = sum(1 for a in range(nd) if a != i and len(nt[i]) >= 4 and nt[i] in low[a])
        base = [st, sti, max(so), max(soi), tq, i / 10., min(len(docs[i]), 300) / 300., len(sents) / 10.]            # CLAS (palabras)
        fuerte = base + [b[i], bn[i], rb[i] / 10., dd[i], dn[i], rd[i] / 10., dt[i], float(np.mean(so)), p1[i]]       # + BM25 y DENSO
        puente = fuerte + [m_en, en_m, nom / 10., float(i in top)]                                                   # + segundo salto
        FD.append(puente); YD.append(float(any(h[0] == i for h in hace))); TD.append(t['tt'][i] + sum(t['ts'][i])); QD.append(qi)
        for j, s in enumerate(sents):
            sj = r['sentences'][i][j].lower(); otro = max([p1[a] for a in range(nd) if a != i and len(nt[a]) >= 4 and nt[a] in sj] or [0.])
            FS.append(puente + [so[j], soi[j], float(ds[i][j]), j / 10., min(len(s), 40) / 40., float(j == 0), otro])
            YS.append(float((i, j) in hace)); TS_.append(t['ts'][i][j]); QS.append(qi); DS.append(i)
np.savez_compressed('rasgos.npz', FD=np.array(FD, np.float32), YD=np.array(YD, np.int8), TD=np.array(TD, np.int32), QD=np.array(QD, np.int32),
                    FS=np.array(FS, np.float32), YS=np.array(YS, np.int8), TS=np.array(TS_, np.int32), QS=np.array(QS, np.int32), DS=np.array(DS, np.int8),
                    TT=np.array([x for r in R for x in T[r['id']]['tt']], np.int32), ids=np.array([r['id'] for r in R]), dom=np.array([r['domain'] for r in R]),
                    nbase=8, nfuerte=17, npuente=21)
print('guardado rasgos.npz: docs', len(FD), 'frases', len(FS), '| positivos doc %.3f frase %.3f | %.0f s' % (np.mean(YD), np.mean(YS), time.time() - t0))
