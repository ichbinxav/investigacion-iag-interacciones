import sys, json, numpy as np
z = np.load(sys.argv[1]); A, I, L, T = (z[k] for k in 'AILT'); NP, NI = 2571, 10000
HI = I.reshape(NP, 200); HL = L.reshape(NP, 200); assert (A.reshape(NP, 200) == np.arange(NP)[:, None]).all()
ver = np.zeros(NI, int); ver[I] = T; TOT = np.zeros((NI, 10), int); np.add.at(TOT, (I, L), 1); V = TOT.sum(1); G = TOT.argmax(1); mx = TOT.max(1); EMP = (TOT == mx[:, None]).sum(1) > 1
conserva = lambda C: TOT[np.arange(NI), C.argmax(1)] == mx      # en los 4 empates vale cualquiera de los ganadores
def lider(C): s = np.partition(C, 8, axis=1); return s[:, 9] - s[:, 8]
def certeza(orden, rondas, elige=False):
    C = np.zeros((NI, 10), int); rest = V.copy(); pend = list(orden); tam = int(np.ceil(NP / rondas)); comprados = 0; r = 0
    while pend:
        dec = lider(C) > rest; p = np.array(pend); faltan = (~dec[HI[p]]).sum(1); p2 = p[faltan > 0]
        for q in p[faltan == 0]: rest[HI[q]] -= 1
        if not len(p2): break
        if elige: p2 = p2[np.argsort(-faltan[faltan > 0], kind='stable')]
        b, pend = p2[:tam], p2[tam:].tolist(); np.add.at(C, (HI[b].ravel(), HL[b].ravel()), 1); np.subtract.at(rest, HI[b].ravel(), 1); comprados += len(b); r += 1
    assert conserva(C).all(); return comprados, r
rng = np.random.default_rng(7); ID = np.arange(NP); AZ = [rng.permutation(NP) for _ in range(100)]; S = {}
f = lambda n: f'{n:7.1f} encargos, evita {NP-n:6.1f} ({100*(NP-n)/NP:5.2f} %), {1.5*(NP-n):7.2f} USD'
for nom, el in (('A', False), ('A2', True)):
    for R in (5, 10, 20, 50):
        a, ra = certeza(ID, R, el); x = np.array([certeza(o, R, el)[0] for o in AZ[:100 if R == 5 else 10]]); S[f'{nom}.{R}'] = dict(id=a, rondas=ra, azar=x.tolist())
        print(nom, R, 'rondas | por id', f(a), '| azar media', f(x.mean()), 'min-max evitados', NP - x.max(), NP - x.min(), flush=True)
print('\nB. corte fijo de participantes (orden por id | azar, media de 20)')
for K in (2414, 2368, 2200, 2057, 1800, 1500, 1285, 1000, 771, 514, 257):
    q = []
    for o in [ID] + AZ[:20]: C = np.zeros((NI, 10), int); np.add.at(C, (HI[o[:K]].ravel(), HL[o[:K]].ravel()), 1); q.append((conserva(C).mean(), (C.argmax(1) == ver).mean(), C.sum(1).min()))
    q = np.array(q); S[f'B.{K}'] = q.tolist(); print(f'  {K}: ahorra {100*(1-K/NP):.1f} % | conserva {100*q[0,0]:.2f} | {100*q[1:,0].mean():.2f} %  acierto oficial {100*q[0,1]:.2f}  votos minimos por imagen {int(q[0,2])}')
print('acierto oficial con todos los votos', 100 * (G == ver).mean(), 'empates', int(EMP.sum()))
# votos por imagen en un orden dado
def matriz(o):
    pos = np.empty(NP, int); pos[o] = np.arange(NP); k = np.lexsort((pos[A], I)); M = np.full((NI, V.max()), -1); j = np.concatenate([np.arange(v) for v in V]); M[I[k], j] = L[k]; return M
def recorre(M):
    n = M.shape[1]; C = np.zeros((NI, 10), int); lid = np.zeros((n + 1, NI), int); gan = np.zeros((n + 1, NI), int)
    for t in range(n):
        h = M[:, t] >= 0; C[np.nonzero(h)[0], M[h, t]] += 1; lid[t + 1] = lider(C); gan[t + 1] = C.argmax(1)
    return lid, gan
mit = rng.permutation(NI); H = [mit[:5000], mit[5000:]]; ok = lambda gan, t: TOT[np.arange(NI), gan[t, np.arange(NI)]] == mx
R = {k: [] for k in 'CDE'}
for o in [ID] + AZ[:20]:
    lid, gan = recorre(matriz(o)); n = lid.shape[0] - 1; tt = np.arange(n + 1)[:, None]
    para = lambda cond: np.where(cond.any(0), cond.argmax(0), V)
    tc = para(lid > V[None] - tt); assert ok(gan, tc).all(); R['C'].append((tc.sum(), 1.0, (gan[tc, np.arange(NI)] == ver).mean()))
    for let, fam in (('D', [np.minimum(para((lid >= m) & (tt <= V[None])), V) for m in range(1, 40)]), ('E', [np.minimum(k, V) for k in range(1, 52)])):
        g = v = ac = 0; el = []
        for a, b in (H, H[::-1]):
            j = next(j for j, t in enumerate(fam) if ok(gan, t)[a].mean() >= .995); t = fam[j]; el.append(j + 1); v += t[b].sum(); g += ok(gan, t)[b].sum(); ac += (gan[t, np.arange(NI)] == ver)[b].sum()
        R[let].append((v, g / NI, ac / NI, *el))
print('\nReparto imagen a imagen (orden por id | 20 al azar)')
for k, q in R.items():
    q = np.array(q, float); S[k] = q.tolist(); w = q[1:].mean(0); print(' ', k, *(f'votos {x[0]:.0f} ({100*(1-x[0]/V.sum()):.1f} % menos) = {x[0]/200:.0f} encargos, conserva {100*x[1]:.2f} %, acierto oficial {100*x[2]:.2f} %' for x in (q[0], w)), 'parametros', q[0, 3:], sep=' | ')
json.dump(S, open('resultados.json', 'w'), default=float)
