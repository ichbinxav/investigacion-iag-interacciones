"""Solo mitad de desarrollo. Compara repartos de casos y de margen usando únicamente reglas de un rasgo (sin tabla aprendida)."""
import sys, json, math, random, time, numpy as np
R = sys.argv[2]; sys.path.insert(0, R)
import nucleo as N, banco as B, ad_votos, ad_documentos, ad_selector, metodo as M
nom = sys.argv[1]; r = B.RIESGO[nom]; t0 = time.time()
ad = dict(votos=lambda: ad_votos.Votos(R + '/datos/votos.npz'), documentos=lambda: ad_documentos.Documentos(R + '/datos/documentos.jsonl.gz'), selector=lambda: ad_selector.Selector(R + '/datos/selector.jsonl.gz'))[nom]()
D, _ = B.reparto(nom, ad); n = len(D); acc = dict(votos=['voto'], documentos=['enlace', 'siguiente'], selector=['ampliar'])[nom]
fam, cam = [], {}
for a in acc:
    L = []
    for c in D:
        x = N.Nodo(ad, ad.inicio(c), 0, 0.0); l = [x]
        while x.acc: x = x.hijo(ad, a if a in dict(x.acc) else x.acc[0][0]); x.h = {}; l.append(x)
        L.append([(y.x, y.g, y.f, y.para and bool(y.acc)) for y in l]); l = None
    T = max(map(len, L)); q = [l + [l[-1]] * (T - len(l)) for l in L]
    X = np.array([[y[0] for y in l] for l in q]); G = np.array([[y[1] for y in l] for l in q]); F = np.array([[y[2] for y in l] for l in q]); P = np.array([[y[3] for y in l] for l in q]); P[:, -1] = False
    cam[a] = X, G, F, P
    for j in range(X.shape[2]):
        for g in (1, -1): V = np.where(P, g * X[:, :, j], -np.inf); fam.append((a, j, g, V, M.sucesos(V, F)))
m = len(fam); prop = dict(votos=('voto', 0, 1), documentos=('enlace', 5, -1), selector=('ampliar', 0, 1))[nom]; ip = [f[:3] for f in fam].index(prop)
def aplica(k, u, I):
    a, _, _, V, _ = fam[k]; W = V[I] >= u; t = np.where(W.any(1), W.argmax(1), V.shape[1] - 1); i = np.asarray(I); return cam[a][1][i, t].mean(), cam[a][2][i, t].mean()
def mejor(pares, I): return min(((aplica(k, u, I)[0], k, u) for k, u in pares), key=lambda x: x[0])[1:]
def metodos(E, orden):                              # E: índices de casos resueltos disponibles, ya barajados
    s = np.zeros(n, bool); s[E] = True; e = len(E); k = int(.55 * e); A, S = E[:k], E[k:]; sa = np.zeros(n, bool); sa[A] = True; ss = s & ~sa; o = {}
    prom = sorted((aplica(j, M.umbral(f[4], sa, r * (len(A) + 1) - .5), A)[0], j) for j, f in enumerate(fam)); sel = [j for _, j in prom]
    tS = lambda d: M.k_max(len(S), r, d); tE = lambda d: M.k_max(e, r, d)
    o['reparto como el núcleo, sin tabla'] = mejor([(j, M.umbral(fam[j][4], ss, tS(.05 / 3))) for j in sel[:2]], S)
    o['A elige una, S con todo delta'] = (sel[0], M.umbral(fam[sel[0]][4], ss, tS(.05)))
    o['todas las familias, todos los casos'] = mejor([(j, M.umbral(f[4], s, tE(.05 / m))) for j, f in enumerate(fam)], E)
    o['mitad de delta a la propuesta, resto a las demás'] = mejor([(j, M.umbral(f[4], s, tE(.025 if j == ip else .025 / (m - 1)))) for j, f in enumerate(fam)], E)
    o['P* sin tabla (1/4 propuesta, 1/4 resto, 1/2 sin usar)'] = mejor([(j, M.umbral(f[4], s, tE(.0125 if j == ip else .0125 / (m - 1)))) for j, f in enumerate(fam)], E)
    o['solo la familia propuesta, todos los casos'] = (ip, M.umbral(fam[ip][4], s, tE(.05)))
    return o
res = dict(app=nom, desarrollo=n, familias=m, riesgo=r, segundos_carga=time.time() - t0, mismas_particiones={}, curva={})
for sem in (0, 1):                                  # las mismas particiones que desarrollo.py: ahí está medido el núcleo completo
    d = list(range(n)); random.Random(sem).shuffle(d); k = int(.7 * n); A, Te = d[:k], d[k:]; b = A[:]; random.Random(sem).shuffle(b)
    res['mismas_particiones'][sem] = {q: (*aplica(j, u, Te), fam[j][:3], float(u)) for q, (j, u) in metodos(b, None).items()}
json.dump(res, open(f'curva_{nom}.json', 'w'), indent=1, ensure_ascii=False)
for e in dict(votos=(300, 500, 900, 1800, 3600), documentos=(160, 300, 450, 700, 1100), selector=(160, 300, 450, 700, 1100))[nom]:
    ac = {}
    for s in range(20):
        d = list(range(n)); random.Random(100 + s).shuffle(d); Te = d[e:]; ref = aplica(ip, math.inf, Te)[0]
        for q, (j, u) in metodos(d[:e], None).items(): c, f = aplica(j, u, Te); ac.setdefault(q, []).append((c / ref, f, aplica(j, u, range(n))[1]))
        if time.time() - t0 > 50: break
    res['curva'][e] = {q: dict(coste_medio=float(np.mean([x[0] for x in v])), error=float(np.std([x[0] for x in v]) / len(v) ** .5), tasa=float(np.mean([x[1] for x in v])), tasa_poblacion=float(np.mean([x[2] for x in v])), incumplen_en_poblacion=int(sum(x[2] > r for x in v)), sin_ahorro=int(sum(x[0] > .999 for x in v)), rep=len(v)) for q, v in ac.items()}
    json.dump(res, open(f'curva_{nom}.json', 'w'), indent=1, ensure_ascii=False)
res['segundos'] = time.time() - t0; json.dump(res, open(f'curva_{nom}.json', 'w'), indent=1, ensure_ascii=False); print(nom, 'hecho', res['segundos'])
