"""Recalcular desde el banco crudo los rasgos que no necesitan el modelo denso, y ver el efecto de calcular el idf solo con entrenar."""
import gzip, json, math, re, hashlib, numpy as np, time
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/"
BANK = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/audit_interacciones/IX_Lanzar/questions.jsonl.gz'
t0 = time.time(); R = [json.loads(l) for l in gzip.open(BANK, 'rt', encoding='utf-8')]; z = np.load(SC + 'selector_contexto/rasgos.npz'); FD = z['FD']; ids = z['ids']
h = [int(hashlib.sha256(i.encode()).hexdigest(), 16) for i in ids]; mitad = np.array([x % 2 for x in h]); sub = np.array([(x >> 8) % 3 for x in h]); ENT = (mitad == 0) & (sub < 2); MED = mitad == 1
STOP = set('the a an of in on at to for and or is are was were be been by with from as that this it its which who whom whose what when where how why'.split())
tk = lambda s: [w for w in re.findall(r'[a-z0-9]+', s.lower()) if w not in STOP]
docs_all = [[tk(t + ' ' + ''.join(s)) for t, s in zip(r['titles'], r['sentences'])] for r in R]
def mk_idf(sel):
    N = 0; df = {}
    for qi in sel:
        for d in docs_all[qi]:
            N += 1
            for w in set(d): df[w] = df.get(w, 0) + 1
    return lambda w: math.log(1 + (N - df.get(w, 0) + .5) / (df.get(w, 0) + .5))
def bm(q, docs, idf):
    L = [len(d) for d in docs]; av = max(1e-9, sum(L) / max(1, len(L))); out = []
    for d, l in zip(docs, L):
        c = {}
        for w in d: c[w] = c.get(w, 0) + 1
        out.append(sum(idf(w) * c[w] * 2.2 / (c[w] + 1.2 * (.25 + .75 * l / av)) for w in set(q) if w in c))
    return np.array(out)
idfA = mk_idf(range(len(R))); idfE = mk_idf(np.flatnonzero(ENT)); nt = lambda t: re.sub(r'\s*\([^)]*\)\s*$', '', t).strip().lower()
cols = {k: [] for k in ('st', 'tq', 'len', 'nfr', 'bm', 'bmn', 'nom', 'bmE', 'pos')}; spear = []; top2 = []
for qi, r in enumerate(R):
    q = tk(r['question']); qs = set(q); docs = docs_all[qi]; b = bm(q, docs, idfA); bE = bm(q, docs, idfE); ql = r['question'].lower(); low = [(t + ' ' + ''.join(s)).lower() for t, s in zip(r['titles'], r['sentences'])]; n = [nt(t) for t in r['titles']]
    for i in range(len(docs)):
        ti = set(tk(r['titles'][i])); cols['st'].append(len(qs & ti) / max(1, len(ti))); cols['tq'].append(float(len(n[i]) >= 4 and n[i] in ql)); cols['len'].append(min(len(docs[i]), 300) / 300.); cols['nfr'].append(len(r['sentences'][i]) / 10.)
        cols['bm'].append(b[i]); cols['bmn'].append(b[i] / b.max() if b.max() > 0 else 0.); cols['nom'].append(sum(1 for a in range(len(docs)) if a != i and len(n[i]) >= 4 and n[i] in low[a]) / 10.); cols['bmE'].append(bE[i] / bE.max() if bE.max() > 0 else 0.); cols['pos'].append(i / 10.)
    if MED[qi] and len(docs) > 2:
        ra = np.argsort(np.argsort(-b, kind='stable')); rb = np.argsort(np.argsort(-bE, kind='stable')); spear.append(np.corrcoef(ra, rb)[0, 1]); top2.append(set(np.argsort(-b, kind='stable')[:2]) == set(np.argsort(-bE, kind='stable')[:2]))
for k, c in (('st', 0), ('tq', 4), ('pos', 5), ('len', 6), ('nfr', 7), ('bm', 8), ('bmn', 9), ('nom', 19)):
    print('columna %2d (%s): diferencia maxima con rasgos.npz %.2e' % (c, k, np.abs(np.array(cols[k], np.float32) - FD[:, c]).max()))
print('idf solo con entrenar frente a idf con todo el banco (preguntas de medir): correlacion de puestos media %.4f, mismos 2 primeros en %.1f%% de las preguntas, cambio maximo de BM25 normalizado %.3f | %.0f s' % (np.mean(spear), 100 * np.mean(top2), np.abs(np.array(cols['bmE']) - np.array(cols['bmn'])).max(), time.time() - t0))
# frases sin espacio inicial: palabras pegadas por ''.join
peg = sum(1 for r in R for s in r['sentences'] for a, b_ in zip(s, s[1:]) if a and b_ and a[-1].isalnum() and b_[0].isalnum()); tot = sum(max(0, len(s) - 1) for r in R for s in r['sentences'])
print('uniones de frases que pegan dos palabras (sin espacio ni puntuacion): %d de %d' % (peg, tot))
