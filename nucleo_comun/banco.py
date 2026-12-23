"""Reparto, rivales y medidas. Los rivales se ajustan con la misma prueba de riesgo y con TODOS los casos de desarrollo."""
import hashlib, sys, random, numpy as np, nucleo as N
import ad_votos, ad_documentos, ad_selector
RIESGO = dict(votos=.01, documentos=.02, selector=.02)
def app(nombre): return dict(votos=lambda: ad_votos.Votos('datos/votos.npz'), documentos=lambda: ad_documentos.Documentos('datos/documentos.jsonl.gz'), selector=lambda: ad_selector.Selector('datos/selector.jsonl.gz'))[nombre]()
def reparto(nombre, ad):
    ids = [f'img:{i}' for i in range(10000)] if nombre == 'votos' else [r['id'] for r in ad.R]
    h = [int(hashlib.sha256(('nucleo-comun-20261223-' + i).encode()).hexdigest(), 16) % 2 for i in ids]
    return [i for i, x in enumerate(h) if x == 0], [i for i, x in enumerate(h) if x == 1]
def raices(ad, casos): return [N.Nodo(ad, ad.inicio(c), 0, 0.0) for c in casos]
def ajusta(ad, familia, R, riesgo):                # de la más segura a la más barata; la última que cumple
    ok = N.REFERENCIA
    for p, (g, f, _) in zip(familia, N.mide_reglas(ad, familia, R)):
        if N.cota(int(f.sum()), len(f), .05) > riesgo: break
        ok = p
    return ok
regla = lambda j, g, c, a: N.Politica(tipo='regla', rasgo=j, signo=g, umbral=float(g * c), accion=a)
def rivales(nombre, ad, R, riesgo):
    if nombre == 'votos': fam = {'k votos fijos': [regla(5, 1, k, 'voto') for k in range(50, 0, -1)], 'ventaja de m votos': [regla(0, 1, m, 'voto') for m in range(30, 0, -1)]}
    elif nombre == 'documentos': fam = {'k primeros por BM25': [regla(11, 1, k, 'siguiente') for k in range(10, 0, -1)], 'BM25 con umbral': [regla(0, -1, c, 'siguiente') for c in np.linspace(.01, 1, 100)],
                                        'k primeros por enlace': [regla(11, 1, k, 'enlace') for k in range(10, 0, -1)], 'enlace con umbral': [regla(5, -1, c, 'enlace') for c in np.linspace(.01, 1.5, 150)]}
    else: fam = {'un tamaño para todas': [regla(0, 1, k, 'ampliar') for k in range(6, 0, -1)]}
    return {k: ajusta(ad, v, R, riesgo) for k, v in fam.items()}
def razon(a, b, n=4000, s=0):                      # cociente de costes emparejado con intervalo del 95 %
    i = np.random.default_rng(s).integers(0, len(a), (n, len(a))); q = a[i].sum(1) / b[i].sum(1); return a.sum() / b.sum(), *np.quantile(q, [.025, .975])
