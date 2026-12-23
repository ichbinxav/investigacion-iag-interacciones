"""Analisis POSTERIORES al protocolo."""
import sys, numpy as np
src = open('votos.py').read().split("rng = np.random.default_rng(7)")[0]; modo = sys.argv[2]; exec(src)
rng = np.random.default_rng(11); ID = np.arange(NP); O = [ID] + [rng.permutation(NP) for _ in range(5)]
def cortes(orden, fr, elige):
    """Rondas desiguales: fr = fraccion acumulada comprada al acabar cada ronda; la ultima compra lo que falte."""
    C = np.zeros((NI, 10), int); rest = V.copy(); pend = np.array(orden); n = 0
    for f in list(fr) + [1.0]:
        falta = (~(lider(C) > rest))[HI[pend]].sum(1)
        for q in pend[falta == 0]: rest[HI[q]] -= 1
        if elige: pend = pend[np.argsort(-falta, kind='stable')]; falta = -np.sort(-falta, kind='stable')
        pend = pend[falta > 0]; k = len(pend) if f == 1 else max(0, int(f * NP) - n); b, pend = pend[:k], pend[k:]; n += len(b)
        np.add.at(C, (HI[b].ravel(), HL[b].ravel()), 1); np.subtract.at(rest, HI[b].ravel(), 1)
        if not len(pend): break
    assert conserva(C).all(); return NP - n
if modo in ('rondas', 'eligiendo'):
    e = modo == 'eligiendo'
    for fr in ((.5, .625, .75, .875), (.7, .8, .87, .93), (.8, .85, .9, .95), (.85, .89, .92, .95), (.88, .91, .94, .97)):
        x = [cortes(o, fr, e) for o in O]; print(modo, fr, '5 rondas: evita por id', x[0], '| azar', x[1:], 'media', np.mean(x[1:]))
if modo == 'unoauno':
    for paso in (1,):
        for e in (False,): print('tope practico, de uno en uno desde el 60 %: evita', [cortes(o, np.arange(int(.6 * NP), NP, paso) / NP + 1e-9, e) for o in O[:3]])
if modo == 'tandas':
    def matriz(o): pos = np.empty(NP, int); pos[o] = np.arange(NP); k = np.lexsort((pos[A], I)); M = np.full((NI, V.max()), -1); j = np.concatenate([np.arange(v) for v in V]); M[I[k], j] = L[k]; return M
    def una(M, puntos, m):
        C = np.zeros((NI, 10), int); act = np.ones(NI, bool); v = np.zeros(NI, int); a = 0
        for p in puntos:
            for t in range(a, p): h = act & (M[:, t] >= 0); C[np.nonzero(h)[0], M[h, t]] += 1; v += h
            a = p; act &= lider(C) < m
        return v.sum(), 100 * conserva(C).mean(), 100 * (C.argmax(1) == ver).mean()
    for pts in ((3, 5, 8, 12, 20), (4, 7, 12, 20), (5, 10, 20), (5, 15)):
        for m in (3, 4, 5):
            q = np.array([una(matriz(o), pts, m) for o in O]); w = q[1:].mean(0); print('votos acumulados', pts, 'ventaja', m, '| por id: votos %d, conserva %.2f, acierto %.2f | azar: votos %d, conserva %.2f, acierto %.2f' % (*q[0], *w), '| por imagen %.1f' % (w[0] / NI))
    M = [matriz(o) for o in O]
    for k in (3, 5, 7, 9, 11, 15, 20): q = np.array([una(x, (k,), 99) for x in M]); w = q[1:].mean(0); print('fijo', k, 'votos | id conserva %.2f acierto %.2f | azar conserva %.2f acierto %.2f' % (*q[0, 1:], *w[1:]))
