"""Auditoría de la versión 2: piezas propias compartidas. No escribe nada fuera de v2/auditoria."""
import os, sys, json, time, math, random
sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__)); V2 = os.path.dirname(AQUI); NC = os.path.dirname(V2); os.chdir(NC)
for p in (V2, NC):
    if p not in sys.path: sys.path.insert(0, p)
import numpy as np
T0 = time.time()
SAL = os.path.join(AQUI, 'resultados.jsonl')


def guarda(**d):
    t = json.dumps(d, ensure_ascii=False, default=lambda x: x.tolist() if hasattr(x, 'tolist') else float(x) if isinstance(x, (np.floating, np.integer)) else str(x))
    print(t[:1500], flush=True)
    with open(SAL, 'a') as f: f.write(t + '\n')


# ---------------------------------------------------------------- evaluador PROPIO de una política guardada (solo usa su diccionario JSON)
def bosque(b, X):
    """Suma de los árboles guardados como listas, fila a fila, con código propio (árbol a árbol)."""
    out = np.full(len(X), float(b['base'])); fila = np.arange(len(X))
    for f, u, i, d, v, h in zip(b['f'], b['u'], b['i'], b['d'], b['v'], b['h']):
        f, u, i, d, v, h = (np.asarray(q) for q in (f, u, i, d, v, h)); k = np.zeros(len(X), np.int64)
        for _ in range(64):
            hoja = h[k].astype(bool)
            if hoja.all(): break
            k = np.where(hoja, k, np.where(X[fila, f[k]] <= u[k], i[k], d[k]))
        out += v[k]
    return out


def puntos(d, X):
    """c(x)/p(x) de una política aprendida o mixta."""
    p = 1 / (1 + np.exp(-bosque(d['p'], X))) if d.get('p') else np.full(len(X), d['p0'])
    return bosque(d['c'], X) / np.maximum(p, 1e-12)


def quiere(d, x, z, tol=1e-9):
    """¿Para en un estado de rasgos x (ya con los dos rasgos que añade el núcleo) y sorteo z? Orden lexicográfico (claves..., puntuación, z) >= (umbral..., sorteo)."""
    k = [g * x[j] for j, g in d['claves']]
    if 'c' in d: k.append(float(puntos(d, np.array([x], float))[0]))
    for a, u in zip(k, d['umbral']):
        if abs(a - u) <= tol * max(1.0, abs(u)): continue
        return a > u
    return z >= d['sorteo']


def corre(ad, d, caso, z):
    """Ejecuta la política d sobre un caso con el adaptador, paso a paso, sin usar nucleo2. -> (coste, fallo, pasos)."""
    e = ad.inicio(caso); n = 0; g = 0.0
    while True:
        acc = ad.acciones(e)
        if not acc: break
        if d['tipo'] != 'referencia' and ad.puede_parar(e):
            x = tuple(map(float, ad.rasgos(e))) + (float(n), float(acc[0][1]))
            if quiere(d, x, z): break
        a = d.get('accion'); nom = [q for q, _ in acc]; a = a if a in nom else nom[0]; g += dict(acc)[a]; e = ad.aplica(e, a); n += 1
    return g, float(ad.fallo(e) > 0), n


def para_matriz(d, X, z, P, tol=1e-9, sc=None):
    """Lo mismo sobre matrices [caso, paso, rasgo]: paso de parada (o -1)."""
    n, T, D = X.shape; K = [g * X[:, :, j] for j, g in d['claves']]
    if 'c' in d: K.append(sc if sc is not None else puntos(d, X.reshape(-1, D)).reshape(n, T))
    w = np.broadcast_to(z[:, None] >= d['sorteo'], (n, T))
    for k, u in zip(K[::-1], d['umbral'][::-1]):
        ig = np.abs(k - u) <= tol * max(1.0, abs(u)); w = ((k > u) & ~ig) | (ig & w)
    w = w & P; return np.where(w.any(1), w.argmax(1), -1)
