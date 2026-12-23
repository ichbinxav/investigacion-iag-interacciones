import sys, json, time, numpy as np, nucleo as N, banco as B
nom = sys.argv[1]; ad = B.app(nom); D, E = B.reparto(nom, ad); r = B.RIESGO[nom]; t = time.time(); p = N.aprende(ad, D, r, semilla=0); t = time.time() - t
R = B.raices(ad, E); g, f, _ = N.mide(ad, p, R); ref = N.mide(ad, N.REFERENCIA, R)[0]; o = dict(app=nom, desarrollo=len(D), examen=len(E), segundos=t, politica=p.d['tipo'], regla={k: p.d[k] for k in ('rasgo', 'signo', 'umbral', 'accion') if k in p.d}, referencia=ref.mean(), nucleo=dict(coste=g.mean(), ahorro=1 - g.sum() / ref.sum(), fallos=int(f.sum()), tasa=f.mean()))
o['rivales'] = {}
for q, pr in B.rivales(nom, ad, B.raices(ad, D), r).items(): a, b, _ = N.mide(ad, pr, R); o['rivales'][q] = dict(coste=a.mean(), ahorro=1 - a.sum() / ref.sum(), fallos=int(b.sum()), tasa=b.mean(), umbral=pr.d.get('umbral'), nucleo_entre_rival=B.razon(g, a))
if nom == 'documentos': a = np.array([sum(ad.R[c]['tok'][j] for j in ad.R[c]['prior']) for c in E], float); b = np.array([not set(ad.R[c]['hace']) <= set(ad.R[c]['prior']) for c in E]); o['historico'] = dict(coste=a.mean(), ahorro=1 - a.sum() / ref.sum(), fallos=int(b.sum()), nucleo_entre_rival=B.razon(g, a))
json.dump(p.d, open(f'politica_{nom}.json', 'w')); json.dump(o, open(f'examen_{nom}.json', 'w'), indent=1, ensure_ascii=False, default=float); print(json.dumps(o, ensure_ascii=False, default=lambda x: round(float(x), 4)))
