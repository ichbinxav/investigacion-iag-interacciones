import gzip, json, hashlib, numpy as np, collections, sys
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/"
BANK = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/audit_interacciones/IX_Lanzar/questions.jsonl.gz'
R = [json.loads(l) for l in gzip.open(BANK, 'rt', encoding='utf-8')]
print('banco', len(R), 'claves', sorted(R[0].keys()))
r = R[0]; print({k: (v if not isinstance(v, (list, dict)) else (type(v).__name__, len(v))) for k, v in r.items()})
print('support', r['support']); print('titles', r['titles'])
T = {}
for l in gzip.open(SC + 'nucleo_comun/datos/selector.jsonl.gz', 'rt'):
    d = json.loads(l); T[d['id']] = d
t = T[r['id']]; print('selector claves', sorted(t.keys())); print('hace', t['hace'], 'planes n', len(t.get('planes', [])))
z = np.load(SC + 'selector_contexto/rasgos.npz')
ids = z['ids']; dom = z['dom']; FD = z['FD']; YD = z['YD'].astype(int); QD = z['QD']
assert [r['id'] for r in R] == list(ids)
print('ids unicos', len(set(ids)), 'dom', collections.Counter(dom.tolist()))
nd = np.bincount(QD); print('docs por pregunta', collections.Counter(nd.tolist()))
# etiqueta: coincide hace (selector) con support (banco)?
dif = 0; nsup = collections.Counter()
for r in R:
    i = {t_: j for j, t_ in enumerate(r['titles'])}
    a = {i[t_] for t_ in r['support']['title'] if t_ in i}; b = {h[0] for h in T[r['id']]['hace']}
    dif += a != b; nsup[len(b)] += 1
    if len(set(r['titles'])) != len(r['titles']): dif += 0
print('preguntas con etiqueta distinta banco/selector:', dif, '| n docs necesarios', dict(nsup))
h = [int(hashlib.sha256(i.encode()).hexdigest(), 16) for i in ids]
mitad = np.array([x % 2 for x in h]); sub = np.array([(x >> 8) % 3 for x in h])
ENT = (mitad == 0) & (sub < 2); CONF = (mitad == 0) & (sub == 2); MED = mitad == 1
print('ENT CONF MED', ENT.sum(), CONF.sum(), MED.sum(), 'solapes', (ENT & CONF).sum(), (ENT & MED).sum(), (CONF & MED).sum())
doc = np.arange(len(QD)) - np.r_[0, np.cumsum(nd)][QD]
assert np.allclose(FD[:, 5], doc / 10.)
for d in ('hot', 'wiki'):
    m = (dom == d)[QD]
    print(d, 'tasa de necesario por posicion:', ' '.join('%d:%.3f' % (p, YD[m & (doc == p)].mean()) for p in range(10)))
    for nom, M in (('ENT', ENT), ('MED', MED)):
        mm = m & M[QD]; print('   ', nom, ' '.join('%.3f' % YD[mm & (doc == p)].mean() for p in range(10)))
# preguntas repetidas / texto de pregunta repetido entre repartos
qs = collections.defaultdict(set)
for r, a in zip(R, np.where(MED, 'MED', np.where(ENT, 'ENT', 'CONF'))): qs[r['question'].strip().lower()].add(a)
print('textos de pregunta distintos', len(qs), '| en mas de un reparto', sum(len(v) > 1 for v in qs.values()))
# documentos necesarios compartidos entre repartos
dd = collections.defaultdict(set)
for r, a in zip(R, np.where(MED, 'MED', np.where(ENT, 'ENT', 'CONF'))):
    for h_ in {x[0] for x in T[r['id']]['hace']}: dd[r['titles'][h_]].add((a, r['id']))
med_q = set(); 
for tname, v in dd.items():
    if {'MED'} < {a for a, _ in v}: med_q |= {i for a, i in v if a == 'MED'}
print('preguntas de MED que comparten titulo necesario con ENT/CONF:', len(med_q), 'de', MED.sum())
