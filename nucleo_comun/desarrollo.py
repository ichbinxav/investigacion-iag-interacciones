import sys, time, random, numpy as np, nucleo as N, banco as B
nom, sem = sys.argv[1], int(sys.argv[2]); ad = B.app(nom); D, _ = B.reparto(nom, ad); random.Random(sem).shuffle(D); k = int(.7 * len(D)); A, T = D[:k], D[k:]; r = B.RIESGO[nom]
t = time.time(); det = []; p = N.aprende(ad, A, r, semilla=sem, detalle=det); t = time.time() - t; RT = B.raices(ad, T); g, f, _ = N.mide(ad, p, RT); ref = N.mide(ad, N.REFERENCIA, RT)[0]
print(f'{nom} semilla {sem}: aprende con {len(A)} en {t:.0f} s; prueba {len(T)}; elegida {p.d["tipo"]} {({x: p.d[x] for x in ("rasgo","signo","umbral","accion") if x in p.d})}')
print(f'  núcleo      coste {g.mean():8.2f}  ahorro {1-g.sum()/ref.sum():.3f}  fallos {f.mean():.4f}')
for q, pr in B.rivales(nom, ad, B.raices(ad, A), r).items():
    a, b, _ = N.mide(ad, pr, RT); print(f'  {q:20s} coste {a.mean():8.2f}  ahorro {1-a.sum()/ref.sum():.3f}  fallos {b.mean():.4f}  {pr.d.get("umbral")}  núcleo/rival %.3f [%.3f, %.3f]' % B.razon(g, a))
if nom == 'documentos':
    a = np.array([sum(ad.R[c]['tok'][j] for j in ad.R[c]['prior']) for c in T], float); b = np.array([not set(ad.R[c]['hace']) <= set(ad.R[c]['prior']) for c in T]); print(f'  selector histórico   coste {a.mean():8.2f}  ahorro {1-a.sum()/ref.sum():.3f}  fallos {b.mean():.4f}')
if len(sys.argv) > 3:
    for d in det: print('   ', d[0], *('%.4f' % x for x in d[1:]))
