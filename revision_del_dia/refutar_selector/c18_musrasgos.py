import json, math, re, hashlib, numpy as np, time
from tokenizers import Tokenizer
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/"
t0 = time.time(); z = np.load(SC + 'selector_contexto/rasgos_musique.npz'); FD = z['FD']; ids = list(z['ids']); TD = z['TD']; want = set(ids); R = {}
for l in open(SC + 'nucleo_comun/datos_nuevos/musique/desarrollo.jsonl'):
    d = json.loads(l)
    if d['id'] in want: R[d['id']] = dict(q=d['question'], P=[(p['title'], p['paragraph_text']) for p in d['paragraphs']])
R = [R[i] for i in ids]
STOP = set('the a an of in on at to for and or is are was were be been by with from as that this it its which who whom whose what when where how why'.split())
tk = lambda s: [w for w in re.findall(r'[a-z0-9]+', s.lower()) if w not in STOP]
sp = lambda t: [x for x in re.split(r'(?<=[.!?])\s+', t.strip()) if x] or ['']
D = [[tk(t + ' ' + ' '.join(sp(x))) for t, x in r['P']] for r in R]; N = 0; df = {}
for docs in D:
    for d in docs:
        N += 1
        for w in set(d): df[w] = df.get(w, 0) + 1
idf = lambda w: math.log(1 + (N - df.get(w, 0) + .5) / (df.get(w, 0) + .5)); nt = lambda t: re.sub(r'\s*\([^)]*\)\s*$', '', t).strip().lower()
c8, c9, c4, c19, c7 = [], [], [], [], []
for r, docs in zip(R, D):
    q = set(tk(r['q'])); L = [len(d) for d in docs]; av = sum(L) / len(L); b = []
    for d, l in zip(docs, L):
        c = {}
        for w in d: c[w] = c.get(w, 0) + 1
        b.append(sum(idf(w) * c[w] * 2.2 / (c[w] + 1.2 * (.25 + .75 * l / av)) for w in q if w in c))
    b = np.array(b); c8 += b.tolist(); c9 += (b / b.max() if b.max() > 0 else b * 0).tolist(); n = [nt(t) for t, x in r['P']]; low = [(t + ' ' + ' '.join(sp(x))).lower() for t, x in r['P']]; ql = r['q'].lower()
    for i in range(len(docs)): c4.append(float(len(n[i]) >= 4 and n[i] in ql)); c19.append(sum(1 for a in range(len(docs)) if a != i and len(n[i]) >= 4 and n[i] in low[a]) / 10.); c7.append(len(sp(r['P'][i][1])) / 10.)
for k, c in ((8, c8), (9, c9), (4, c4), (19, c19), (7, c7)): print('MuSiQue columna %d: diferencia maxima %.2e' % (k, np.abs(np.array(c, np.float32) - FD[:, k]).max()))
QT = Tokenizer.from_file('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/tokenizer.json'); ini = np.r_[0, np.cumsum(np.bincount(z['QD']))]; bad = 0
for qi in range(0, 3000, 30):
    t = [len(e.ids) for e in QT.encode_batch([a + '\n' + b + '\n' for a, b in R[qi]['P']])]; bad += t != TD[ini[qi]:ini[qi + 1]].tolist()
print('tokens por parrafo recontados en 100 preguntas: distintas %d | %.0f s' % (bad, time.time() - t0))
