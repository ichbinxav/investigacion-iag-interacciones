# Añadido tras ver los resultados: (a) poda sin redondeo, (b) prueba de riesgo con cada candidata ya en enteros, (c) preguntas por decisión
import sys, json, math, random; B = sys.argv[1]; sys.path.insert(0, B); sys.dont_write_bytecode = True
src = open('exporta.py').read().split("# --- cota inferior")[0]; exec(src)
def anda(C, x):
    t = k = 0
    while t < 250: t = C[t][2] if x[C[t][0]] <= C[t][1] else C[t][3]; k += 1
    return t - 250, k
rg = random.Random(7); U = [n for n in T if n[0] >= 0]; mal = 0
for i in range(40000):
    x = [float(rg.randrange(0, 1500 if j == 12 else 11)) if j in ENT else rg.random() * 1.5 for j in range(13)]
    if i % 2:
        for j, c, _, _ in rg.sample(U, 6): x[j] = c + rg.choice((-1, 0, 1)) * (1 if j in ENT else 10 ** rg.uniform(-9, -2))
    mal += anda(C2, x)[0] != dec(Q[N.celda(T, x)])
print('poda sin redondeo, distintas de 40000:', mal, flush=True)
ad = ad_documentos.Documentos(B + '/datos/documentos.jsonl.gz'); D, E = banco.reparto('documentos', ad)
pol = N.Politica(**d); K = []
for c in E[:400]:
    n = N.Nodo(ad, ad.inicio(c), 0, 0.0)
    while n.acc:
        K.append(anda(C2, n.x)[1]); a = pol.decide(n)
        if a is None: break
        n = n.hijo(ad, a)
print('preguntas por decisión (400 casos): media', np.mean(K), 'máx', max(K), flush=True)
casos = list(D); random.Random(0).shuffle(casos); k = int(.55 * len(casos))
ap = N.Aprendiz(ad, casos[:k], 0); S_ = [N.Nodo(ad, ad.inicio(c), 0, 0.0) for c in casos[k:]]; fam, _ = ap.familias()
ent = lambda p: N.Politica(**{**p.d, 'arboles': [[(j, math.floor(c * esc[j]) if j >= 0 else c, a, b) for j, c, a, b in t] for t in p.d['arboles']]})
def corre_ent(p, n):
    while True:
        x = n.x; n.x = tuple(math.floor(v * esc[j]) for j, v in enumerate(x)); a = p.decide(n); n.x = x
        if a is None: return n
        n = n.hijo(ad, a)
for i, p in enumerate(fam):
    g, f, _ = N.mide(ad, p, S_); pe = ent(p); h = [corre_ent(pe, n) for n in S_]; g2 = np.mean([n.g for n in h]); f2 = int(sum(n.f for n in h))
    c, c2 = N.cota(int(f.sum()), len(f), .05 / 3), N.cota(f2, len(f), .05 / 3)
    print(json.dumps(dict(candidata=i, congelada=p.d['q'] == Q, original=[int(f.sum()), round(g.mean(), 2), round(c, 5)], int16=[f2, round(float(g2), 2), round(c2, 5)])), flush=True)
    if c > .02 and c2 > .02: break
