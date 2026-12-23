import json, hashlib, numpy as np, collections, time, pickle
SC = "/Users/xavimartinezcontero/Library/Application Support/Claude/scratch-workspaces/ad246413-3b45-4d2e-a0b7-d16754450972/affbb7eb-a80a-41d0-b800-56ee458664fb/scratch-2026-12-22-bc9e4d/"
t0 = time.time(); R = []
for l in open(SC + 'nucleo_comun/datos_nuevos/musique/desarrollo.jsonl'):
    d = json.loads(l)
    R.append(dict(id=d['id'], q=d['question'], ans=d.get('answerable', None), nd=len(d['question_decomposition']), sup=[int(p['is_supporting']) for p in d['paragraphs']],
                  ph=[hashlib.sha1((p['title'] + '|' + p['paragraph_text']).encode()).hexdigest()[:16] for p in d['paragraphs']], idx=[p.get('idx') for p in d['paragraphs']]))
print('desarrollo.jsonl:', len(R), 'preguntas | answerable', collections.Counter(r['ans'] for r in R), '| ids unicos', len({r['id'] for r in R}), '| %.0f s' % (time.time() - t0))
print('saltos en todo desarrollo:', sorted(collections.Counter(r['nd'] for r in R).items()), '| prefijo del id:', collections.Counter(r['id'].split('_')[0] for r in R).most_common(8))
hh = lambda i: hashlib.sha256(('ENMIENDA2-' + i).encode()).hexdigest()
S = sorted([r for r in R if r['ans'] is not False], key=lambda r: hh(r['id']))[:3000]
z = np.load(SC + 'selector_contexto/rasgos_musique.npz'); ids = z['ids']; Y = z['YD'].astype(int); Q = z['QD']; grp = z['grp']
print('las 3.000 primeras por SHA-256 coinciden y en el mismo orden:', [r['id'] for r in S] == list(ids))
print('etiquetas coinciden con is_supporting:', np.concatenate([r['sup'] for r in S]).tolist() == Y.tolist(), '| saltos coinciden:', [r['nd'] for r in S] == z['saltos'].tolist())
print('orden de parrafos == idx original:', all(r['idx'] == list(range(len(r['idx']))) for r in S))
par = np.array([int(hh(r['id']), 16) % 2 for r in S]); print('paridad: medir', (par == 1).sum(), 'aprender', (par == 0).sum())
apr = sorted(np.flatnonzero(par == 0), key=lambda i: hh(S[i]['id'])); print('aprender ya esta en orden de hash (entrenar = las 1000 primeras):', apr == list(np.flatnonzero(par == 0)))
ENT = set(apr[:1000]); CONF = set(apr[1000:1500]); MED = set(np.flatnonzero(par == 1).tolist()); print('entrenar', len(ENT), 'calibrar', len(CONF), 'medir', len(MED), 'sin usar', 3000 - len(ENT) - len(CONF) - len(MED))
# grupos por parrafo necesario compartido (propio)
pad = list(range(3000))
def raiz(x):
    while pad[x] != x: pad[x] = pad[pad[x]]; x = pad[x]
    return x
visto = {}
for qi, r in enumerate(S):
    for k, s in enumerate(r['sup']):
        if s:
            c = r['ph'][k]
            if c in visto: pad[raiz(qi)] = raiz(visto[c])
            else: visto[c] = qi
g2 = np.array([raiz(i) for i in range(3000)])
# misma particion que grp?
a = collections.defaultdict(set); b = collections.defaultdict(set)
for i in range(3000): a[grp[i]].add(i); b[g2[i]].add(i)
print('grupos guardados', len(a), 'mios', len(b), 'misma particion:', sorted(map(sorted, a.values())) == sorted(map(sorted, b.values())))
gm = grp[sorted(MED)]; tam = np.array(sorted(collections.Counter(gm.tolist()).values(), reverse=True)); print('grupos en medir:', len(tam), 'tamanos mayores', tam[:10].tolist(), '| preguntas en grupos de 1:', (tam == 1).sum(), '| mayor grupo = %.1f%% de medir' % (100 * tam[0] / len(MED)))
# medir que comparten parrafo necesario con entrenar/calibrar
supE = {r['ph'][k] for i in ENT for r in [S[i]] for k, s in enumerate(r['sup']) if s}; supC = {r['ph'][k] for i in CONF for r in [S[i]] for k, s in enumerate(r['sup']) if s}
nE = sum(any(s and S[i]['ph'][k] in supE for k, s in enumerate(S[i]['sup'])) for i in MED); nC = sum(any(s and S[i]['ph'][k] in supC for k, s in enumerate(S[i]['sup'])) for i in MED)
print('preguntas de medir con algun parrafo necesario que tambien es necesario en entrenar: %d (%.1f%%) | en calibrar: %d (%.1f%%)' % (nE, 100 * nE / len(MED), nC, 100 * nC / len(MED)))
qt = collections.defaultdict(set)
for i, r in enumerate(S): qt[r['q'].strip().lower()].add('M' if i in MED else 'E' if i in ENT else 'C' if i in CONF else 'X')
print('textos de pregunta repetidos entre repartos:', sum(len(v) > 1 for v in qt.values()), 'de', len(qt))
# cualquier parrafo (no solo necesario) compartido: tamano del componente si se usaran todos
allp = collections.Counter(h for r in S for h in r['ph']); print('parrafos distintos', len(allp), 'de', sum(allp.values()), '| parrafos que salen en >1 pregunta: %.1f%%' % (100 * sum(v > 1 for v in allp.values()) / len(allp)))
TD = z['TD'].astype(float); med = np.zeros(3000, bool); med[sorted(MED)] = True
print('tokens de lo necesario / total en medir: %.1f%%' % (100 * TD[(Y == 1) & med[Q]].sum() / TD[med[Q]].sum()), '| necesarios por pregunta %.2f' % (Y.sum() / 3000), '| saltos en las 3000', np.bincount(z['saltos'])[2:].tolist())
pickle.dump(dict(par=par, ENT=sorted(ENT), CONF=sorted(CONF), MED=sorted(MED)), open('mus_split.pkl', 'wb'))
