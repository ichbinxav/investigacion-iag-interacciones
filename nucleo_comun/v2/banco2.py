"""Banco de la versión 2. SOLO la mitad de desarrollo (banco.reparto(...)[0]); la de examen ni se lee.
Recorridos guardados por trozos (carpeta temporal), rivales ajustados con los mismos casos y todo el margen para cada uno, y la versión 1."""
import os, sys, json, random, time
import numpy as np
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); NC = os.path.dirname(AQUI); os.chdir(NC)
for p in (os.path.join(NC, 'revision', 'competidor'), AQUI, NC): sys.path.insert(0, p)
import nucleo as N1, banco as B, nucleo2 as N
TMP = os.environ.get('NUCLEO2_TMP', '/private/tmp/claude-501/s/666880644694/scratchpad/nucleo2')
RIESGO = B.RIESGO
PROPUESTA = dict(votos=[('voto', 0, 1)], documentos=[('enlace', 5, -1)], selector=[('ampliar', 0, 1)])   # las de investigacion/nucleo_menosdatos: conocidas por haber mirado estos datos


def desarrollo(nom):
    ad = B.app(nom); return ad, B.reparto(nom, ad)[0]


# ---------------------------------------------------------------- recorridos guardados
def _guarda(C, f):
    d = dict(nombres=json.dumps(C.nombres))
    for a in [None] + C.nombres:
        for k in 'XGFPUL': d[f'{json.dumps(a)}|{k}'] = C.cam[a][k]
    np.savez_compressed(f + '.tmp.npz', **d); os.replace(f + '.tmp.npz', f)


def _une(fs):
    Z = [np.load(f) for f in fs]; nombres = json.loads(str(Z[0]['nombres'])); assert all(json.loads(str(z['nombres'])) == nombres for z in Z), 'acciones distintas entre trozos'; cam = {}
    for a in [None] + nombres:
        q = [{k: z[f'{json.dumps(a)}|{k}'] for k in 'XGFPUL'} for z in Z]; T = max(x['G'].shape[1] for x in q); c = {}
        for k in 'XGFPU':
            P = []
            for x in q:
                v = x[k]; e = T - v.shape[1]; i = np.arange(len(v))
                if e: v = np.concatenate([v, np.repeat(v[i, x['L']][:, None], e, 1) if k != 'P' else np.zeros((len(v), e), bool)], 1)
                P.append(v)
            c[k] = np.concatenate(P)
        c['L'] = np.concatenate([x['L'] for x in q]); cam[a] = c
        if a is not None and all(c[k].shape == cam[None][k].shape and np.array_equal(c[k], cam[None][k]) for k in 'XGFPUL'): cam[a] = cam[None]
    n = len(cam[None]['L']); return N.Caminos(n=n, z=np.zeros(n), nombres=nombres, cam=cam)


def caminos(nom, ad, D, plazo=35, trozo=None):
    """Recorridos de todos los casos de desarrollo, en el orden de D. Calcula trozos durante 'plazo' segundos; None si aún faltan (volver a llamar)."""
    os.makedirs(TMP, exist_ok=True); t0 = time.time(); trozo = trozo or dict(votos=500).get(nom, 250); fs = []
    for a in range(0, len(D), trozo):
        f = f'{TMP}/cam_{nom}_{a}_{trozo}.npz'; fs.append(f)
        if not os.path.exists(f):
            if time.time() - t0 > plazo: return None
            _guarda(N.Caminos(ad, D[a:a + trozo]), f)
    return _une(fs)


def partes(D, sem, frac=.7):
    """El mismo reparto que desarrollo.py de la versión 1: ajusta con el 70 % y juzga con el 30 %. Devuelve posiciones dentro de D."""
    o = list(range(len(D))); random.Random(sem).shuffle(o); k = int(frac * len(D)); return o[:k], o[k:]


def trozo(Call, idx, sem):
    C = Call.parte(idx); r = random.Random(f'sorteo-{sem}'); C.z = np.array([r.random() for _ in idx]); return C


# ---------------------------------------------------------------- rivales
regla1 = lambda j, g, c, a: N.Politica(tipo='regla', accion=a, claves=[[j, g]], umbral=[float(g * c)], sorteo=0.0)   # la regla de la versión 1: para si g·x_j >= g·c


def ajusta(fam, CA, r, delta=.05):
    """Como banco.ajusta: de la más segura a la más barata, la última que cumple. Todos los casos de ajuste y todo el margen para esta familia."""
    ok = N.REFERENCIA
    for p in fam:
        if N.mide_caminos(p, CA)[1].sum() > N.k_max(CA.n, r, delta): break
        ok = p
    return ok


def familias(nom):
    if nom == 'votos': return {'k votos fijos': [regla1(5, 1, k, 'voto') for k in range(50, 0, -1)], 'ventaja de m votos': [regla1(0, 1, m, 'voto') for m in range(30, 0, -1)]}
    if nom == 'documentos': return {'k primeros por BM25': [regla1(11, 1, k, 'siguiente') for k in range(10, 0, -1)], 'BM25 con umbral': [regla1(0, -1, c, 'siguiente') for c in np.linspace(.01, 1, 100)],
                                    'k primeros por enlace': [regla1(11, 1, k, 'enlace') for k in range(10, 0, -1)], 'enlace con umbral': [regla1(5, -1, c, 'enlace') for c in np.linspace(.01, 1.5, 150)]}
    return {'un tamaño para todas': [regla1(0, 1, k, 'ampliar') for k in range(6, 0, -1)]}


def mide_ab(a, b, C):
    """Regla de dos rasgos del competidor (votos): ventaja a si nadie ha discrepado, b si alguien ha discrepado."""
    c = C.cam['voto']; w = c['P'] & (c['X'][:, :, 0] >= np.where(c['X'][:, :, 1] >= 1, b, a)); i = np.arange(C.n); t = np.where(w.any(1), w.argmax(1), c['L']); return c['G'][i, t], c['F'][i, t]


def dos_rasgos(CA, r, delta=.05):
    """Como su PLAN_FINAL: 15 reglas 1<=a<=b<=5, la más barata de las que pasan con delta/15."""
    ok, mejor = None, np.inf
    for a in range(1, 6):
        for b in range(a, 6):
            g, f = mide_ab(a, b, CA)
            if f.sum() <= N.k_max(CA.n, r, delta / 15) and g.mean() < mejor: ok, mejor = (a, b), g.mean()
    return ok


LAM = [160e3, 120e3, 80e3, 60e3, 45e3, 35e3, 28e3, 22e3, 18e3, 15e3, 12e3]
def d1(CA, CT, r, delta=.05, escala=1.0):
    """D1 del competidor con SU código (revision/competidor/ls.py): entrena con la primera mitad de los casos de ajuste, calibra con la otra con todo el margen."""
    import ls
    def lista(C): c = C.cam[None]; return [(c['X'][i, 1:l + 1].astype('f4'), c['G'][i, 1:l + 1], c['F'][i, 1:l + 1], True) for i, l in enumerate(c['L'])]
    L = lista(CA); h = len(L) // 2; A, K = L[:h], L[h:]; p = None; ok = None
    for lam in LAM:
        m = ls.LS(lam * escala).fit(A, p); p = m.p; g, f = m.aplica(K)
        if f.sum() > N.k_max(len(K), r, delta): break
        ok = m
    if ok is None: c = CT.cam[None]; i = np.arange(CT.n); return c['G'][i, c['L']], c['F'][i, c['L']], None
    g, f = ok.aplica(lista(CT)); return g, f, ok.lam


def v1(nom, ad, D, sem):
    """La versión 1 congelada, tal cual: aprende con los casos de ajuste y se mide en los de juicio."""
    A, T = partes(D, sem); t = time.time(); p = N1.aprende(ad, [D[i] for i in A], RIESGO[nom], semilla=sem); t = time.time() - t
    g, f, _ = N1.mide(ad, p, B.raices(ad, [D[i] for i in T])); return p, g, f, t


razon = B.razon
