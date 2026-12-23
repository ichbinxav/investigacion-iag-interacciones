"""Fase 1 del selector de contexto: coste a igual garantia, sin generar ninguna respuesta.
Carga las 3.205 preguntas, parte en calibrar/medir por hash del identificador, entrena el rival
sencillo en la mitad de calibrar, y para cada metodo calibra el umbral por conformal en esa mitad
y lo comprueba en la otra. Salida: tokens enviados y fallos reales por garantia prometida."""
import gzip, json, hashlib, math, re, sys
import numpy as np

D = '../nucleo_comun/datos/selector.jsonl.gz'
R = [json.loads(l) for l in gzip.open(D, 'rt')]
mitad = np.array([int(hashlib.sha256(r['id'].encode()).hexdigest(), 16) % 2 for r in R])
CAL, MED = np.flatnonzero(mitad == 0), np.flatnonzero(mitad == 1)
pal = lambda s: set(re.findall(r'[a-z0-9]+', s.lower()))
PARA = pal('the a an of in on at to for and or is are was were be been by with from as that this it its which who whom whose what when where how why')

# ---------- documento de frases y idf
N = len(R); df = {}
for r in R:
    for d in r['tx']:
        for w in pal(d) - PARA: df[w] = df.get(w, 0) + 1
IDF = {w: math.log(1 + (N - c + .5) / (c + .5)) for w, c in df.items()}
idf = lambda w: IDF.get(w, math.log(1 + (N + .5) / .5))

def piezas(r):
    "una fila por frase: (doc, frase, tokens que cuesta enviarla, es necesaria)"
    hace = {tuple(x) for x in r['hace']}
    return [(i, j, r['ts'][i][j], (i, j) in hace) for i in range(len(r['tx'])) for j in range(len(r['ts'][i]))]

def frases(r, i):
    t = r['tx'][i]; p = re.split(r'(?<=[.!?])\s+', t); n = len(r['ts'][i])
    return (p + [''] * n)[:n]

def rasgos(r):
    "rasgos de cada frase: solapamiento con la pregunta (crudo y con idf), titulo en la pregunta, posiciones y longitud"
    q = pal(r['q']) - PARA; X = []
    for i in range(len(r['tx'])):
        ti = pal(r['t'][i]) - PARA; fs = frases(r, i)
        st = len(q & ti) / max(1, len(ti)); sti = sum(idf(w) for w in q & ti) / max(1e-9, sum(idf(w) for w in ti))
        for j, f in enumerate(fs):
            fw = pal(f) - PARA
            s = len(q & fw) / max(1, len(fw)); si = sum(idf(w) for w in q & fw) / max(1e-9, sum(idf(w) for w in fw))
            X.append([1., st, sti, s, si, float(st > .5), i / 10., j / 10., min(len(fw), 40) / 40., float(j == 0)])
    return np.array(X)

def bm25(r):
    "BM25 por documento (k1=1,2 b=0,75), mismo valor para todas las frases del documento"
    q = pal(r['q']) - PARA; L = [sum(r['ts'][i]) for i in range(len(r['tx']))]; av = max(1e-9, sum(L) / len(L)); S = []
    for i in range(len(r['tx'])):
        w = [x for x in re.findall(r'[a-z0-9]+', r['tx'][i].lower()) if x not in PARA]; c = {}
        for x in w: c[x] = c.get(x, 0) + 1
        s = sum(idf(t) * c.get(t, 0) * 2.2 / (c.get(t, 0) + 1.2 * (.25 + .75 * L[i] / av)) for t in q); S.append(s)
    return np.array([S[i] for i in range(len(r['tx'])) for _ in r['ts'][i]])

print('preparando rasgos...', flush=True)
XS = [rasgos(r) for r in R]; PZ = [piezas(r) for r in R]; BM = [bm25(r) for r in R]
Y = [np.array([p[3] for p in z], float) for z in PZ]
TOK = [np.array([p[2] for p in z], float) for z in PZ]
TIT = [np.array([r['tt'][p[0]] for p in z], float) for z, r in zip(PZ, R)]
DOC = [np.array([p[0] for p in z]) for z in PZ]

# ---------- rival fuerte: regresion logistica, entrenada solo en la mitad de calibrar
Xtr = np.vstack([XS[i] for i in CAL]); ytr = np.concatenate([Y[i] for i in CAL])
mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9; mu[0], sd[0] = 0, 1
Z = (Xtr - mu) / sd; w = np.zeros(Z.shape[1]); pw = ytr.mean()
for it in range(400):
    p = 1 / (1 + np.exp(-Z @ w)); g = Z.T @ (p - ytr) / len(ytr) + 1e-4 * w
    H = Z.T @ (Z * (p * (1 - p))[:, None]) / len(ytr) + 1e-4 * np.eye(Z.shape[1])
    w -= np.linalg.solve(H, g)
print('rival entrenado; positivos %.3f' % pw, 'pesos', np.round(w, 2).tolist(), flush=True)
CL = [((x - mu) / sd) @ w for x in XS]

# ---------- planes historicos del selector (I, F, E, H, prior, full)
ESC = ('I', 'F', 'E', 'H', 'prior', 'full')
def plan_tokens(r, z, sel):
    "tokens de enviar el conjunto de frases sel: titulo de cada documento tocado + sus frases"
    docs = {i for i, _ in sel}; t = sum(r['tt'][i] for i in docs)
    pos = {(p[0], p[1]): p[2] for p in z}
    return t + sum(pos.get(tuple(x), 0) for x in sel)

def mide_planes():
    out = {}
    for k, nom in enumerate(ESC):
        for grp, idxs in (('cal', CAL), ('med', MED)):
            tk = 0; ok = 0
            for i in idxs:
                r = R[i]; sel = [tuple(x) for x in r['planes'][k]] if k < len(r['planes']) else None
                if sel is None: continue
                tk += plan_tokens(r, PZ[i], sel); ok += set(map(tuple, r['hace'])) <= set(sel)
            out[nom, grp] = (tk, ok, len(idxs))
    return out

print('midiendo planes historicos...', flush=True)
PL = mide_planes()
for nom in ESC:
    a = PL.get((nom, 'med'))
    if a: print('  plan %-6s medir: %8d tokens, evidencia completa %4d/%d' % (nom, *a), flush=True)
json.dump({f'{a}|{b}': v for (a, b), v in PL.items()}, open('planes.json', 'w'))
