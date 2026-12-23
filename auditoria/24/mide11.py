"""Mide el núcleo 1.1. Uso: py.sh mide11.py APP dev|rep SEMILLA...   (añade líneas a APP_dev.jsonl o APP_rep.jsonl)
dev: 70/30 dentro de la mitad de desarrollo; rep: los mismos repartos al azar que nucleo_comun/repartos.py, cuyos resultados de la versión 1 y los rivales ya están guardados."""
import sys, os, json, random, time, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(AQ + '/../../nucleo_comun'); sys.path[:0] = [R, AQ]
import nucleo as N, nucleo11 as M, banco as B, ad_votos, ad_documentos, ad_selector
nom, modo = sys.argv[1:3]; r = B.RIESGO[nom]; PROP = dict(votos=(0, 1, 'voto'), documentos=(5, -1, 'enlace'), selector=(0, 1, 'ampliar'))[nom]
ad = dict(votos=lambda: ad_votos.Votos(R + '/datos/votos.npz'), documentos=lambda: ad_documentos.Documentos(R + '/datos/documentos.jsonl.gz'), selector=lambda: ad_selector.Selector(R + '/datos/selector.jsonl.gz'))[nom]()
VAR = {'completo': dict(propuesta=PROP), 'sin propuesta': {}, 'mitad propuesta': dict(reparto=(.15, .2, .5, .15), propuesta=PROP), 'sin dos rasgos': dict(reparto=(.5, 0, .25, .25), propuesta=PROP)}
for sem in map(int, sys.argv[3:]):
    t0 = time.time(); D, E = B.reparto(nom, ad)
    if modo == 'dev': random.Random(sem).shuffle(D); k = int(.7 * len(D)); A, T = D[:k], D[k:]
    else:
        Z = sorted(D + E)
        for q in range(json.load(open(f'{AQ}/arranque_{nom}.json'))[str(sem)], sem + 1): random.Random(1000 + q).shuffle(Z)   # repartos.py encadena las barajas
        A, T = Z[:len(D)], Z[len(D):]
    W = M.Taller(ad, A, r, sem); RT = M.raices(ad, T); ref = sum(len(ad.v[c]) for c in T) if nom == 'votos' else N.mide(ad, N.REFERENCIA, RT)[0].sum(); o = dict(app=nom, s=sem)
    def dato(p): g, f, _ = N.mide(ad, p, RT); return g.sum() / ref, f.mean()
    for v, a in VAR.items(): c = W.elige(**a); o[v] = (*dato(c[2]), c[1])
    o['propuesta con todo delta'] = dato(W.elige(reparto=(0, 0, 1, 0), propuesta=PROP)[2]); o['segundos'] = time.time() - t0
    with open(f'{AQ}/{nom}_{modo}.jsonl', 'a') as h: h.write(json.dumps(o, default=float, ensure_ascii=False) + '\n')
    print(json.dumps(o, default=lambda x: round(float(x), 4), ensure_ascii=False), flush=True)
