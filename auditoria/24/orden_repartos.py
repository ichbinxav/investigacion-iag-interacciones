"""repartos.py no reinicia la lista entre semillas: el reparto de la semilla s depende de en qué semilla empezó el proceso.
Averigua, para cada línea guardada, con qué arranque se obtuvo, comparando el coste de una regla fija en el examen. Uso: orden_repartos.py APP"""
import sys, os, json, random, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(AQ + '/../../nucleo_comun'); sys.path[:0] = [R, AQ]
import banco as B, ad_votos, ad_documentos, ad_selector
nom = sys.argv[1]; ad = dict(votos=lambda: ad_votos.Votos(R + '/datos/votos.npz'), documentos=lambda: ad_documentos.Documentos(R + '/datos/documentos.jsonl.gz'), selector=lambda: ad_selector.Selector(R + '/datos/selector.jsonl.gz'))[nom](); D, E = B.reparto(nom, ad)
riv = dict(votos='k votos fijos', selector='un tamaño para todas', documentos='k primeros por enlace')[nom]
if nom == 'votos': n = np.array([len(v) for v in ad.v]); G = np.minimum(n[:, None], np.arange(1, 52))
elif nom == 'selector': G = np.array([ad.pre(i)[1][1:] for i in range(len(ad.R))])
else:
    G = []
    for i in range(len(ad.R)):
        e = (i, ()); g = [0]
        while ad.acciones(e): a, c = ad.acciones(e)[0]; g.append(g[-1] + c); e = ad.aplica(e, a)
        G.append((g[1:] + [g[-1]] * 60)[:max(len(r['tok']) for r in ad.R)])
    G = np.array(G)
ref = n if nom == 'votos' else G[:, -1]; sal = {}; L = {o['s']: o['rivales'][riv][0] for o in map(json.loads, open(f'{R}/rep_{nom}.jsonl'))}; estado = {}
for s0 in sorted(range(40), reverse=True):   # si dos arranques cuadran, gana el más cercano a la propia semilla
    T = sorted(D + E)
    for s in range(s0, 40):
        random.Random(1000 + s).shuffle(T); X = T[len(D):]
        if s in L and s not in sal and np.isclose(G[X].sum(0) / ref[X].sum(), L[s], rtol=0, atol=1e-9).any(): sal[s] = s0
print(nom, 'arranque de cada semilla:', sal, 'sin explicar:', sorted(set(L) - set(sal))); json.dump(sal, open(f'{AQ}/arranque_{nom}.json', 'w'))
