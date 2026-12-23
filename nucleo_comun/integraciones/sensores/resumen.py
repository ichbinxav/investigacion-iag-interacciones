"""Repite el examen con las políticas guardadas, lo comprueba por una vía independiente y lo compara con los rivales. Escribe RESULTADO.json."""
import ast, csv, hashlib, itertools, json, os, sys
import numpy as np
import examen as X
from ad_sensores import N, Sensores
V = sys.argv[1]; XX = os.path.join(X.DATOS, '..'); rng = np.random.default_rng(0)


def deduce(log, resp, desde, hasta):
    """Reconstruye solo con las preguntas y sus respuestas: lógica pura, sin el adaptador."""
    z = np.zeros(hasta + 1, bool); si = []
    for (i, j), r in zip(log, resp):
        if r: si.append((i, j))
        else: z[i:j] = True
    y = np.full(hasta, -1); y[z[:-1]] = 0
    for i, j in si:
        p = np.flatnonzero(~z[i:j]); assert len(p)
        if len(p) == 1: y[i + p[0]] = 1
    return y[desde:]


def rival(x, pol):
    """«first»/«adaptive» de prueba.py, anotando la posición de cada pregunta."""
    y = []; pos = []
    def ask(i, j): pos.append(i); return bool(x[i:j].any())
    while len(y) < len(x):
        i = len(y); j = min(len(x), i + pol[y[-1] if y else 0])
        if not ask(i, j): y += [0] * (j - i); continue
        while j - i > 1:
            m = (i + j) // 2
            if ask(i, m): j = m
            else: y += [0] * (m - i); i = m
        y.append(1)
    assert np.array_equal(y, x); return pos


res = {r['data']: r for r in csv.DictReader(open(XX + '/resultados.csv'))}; RIV = ['dorfman', 'split', 'first', 'adaptive', 'split2']; filas = []; boot = 0
for s in X.SERIES:
    b, t = X.bits(s); g = json.load(open(f'{X.AQUI}/{V}/{s}.json')); pol = N.Politica(**json.load(open(f'{X.AQUI}/{V}/politica_{s}.json')))
    n = len(b); con = np.concatenate([b[:t], np.full(n - t, -1)]); o = X.Oraculo(b, t, n); ad = Sensores(b[:t], con, o); i = t
    while i < n: x = pol.corre(ad, N.Nodo(ad, ad.inicio(i), 0, 0.0, False), False).e[1]; con[i:i + len(x)] = x; i += len(x)
    assert len(o.log) == g['nucleo'] and all(1 <= j - i <= 16 and t <= i and j <= n for i, j in o.log)
    assert np.array_equal(deduce(o.log, [b[i:j].any() for i, j in o.log], t, n), b[t:])
    r = res[s]; ri = {k: int(r[k]) for k in RIV}; pos = rival(b[t:], (int(r['after0']), int(r['after1']))); assert len(pos) == ri['adaptive'] and int(r['n']) == n - t and int(r['positive']) == b[t:].sum()
    B = 336 if n - t > 3000 else 100; k = (n - t) // B; h = lambda p: np.bincount(np.minimum(np.array(p) // B, k - 1), minlength=k)
    d = h([i - t for i, _ in o.log]) - h(pos); bs = d[rng.integers(0, k, (4000, k))].sum(1); boot = boot + bs; mejor = min(ri, key=ri.get)
    filas.append(dict(serie=s, n=n - t, unos=int(b[t:].sum()), nucleo=g['nucleo'], referencia_una_a_una=g['siempre_una'], regla_fija_mitad=g['siempre_mitad'], minimo=int(r['lower']), **ri, mejor_rival=mejor, dif_mejor=g['nucleo'] - ri[mejor], dif_adaptive=g['nucleo'] - ri['adaptive'], ic95_dif_adaptive=np.percentile(bs, [2.5, 97.5]).round().tolist(), politica=g['politica'], accion=g['accion']))
    print({k: v for k, v in filas[-1].items()}, flush=True)
T = {k: sum(f[k] for f in filas) for k in ['n', 'unos', 'nucleo', 'referencia_una_a_una', 'regla_fija_mitad', 'minimo', *RIV, 'dif_mejor', 'dif_adaptive']}
src = open(X.AQUI + '/ad_sensores.py').read(); ver = 'gana' if T['nucleo'] < 19773 else 'empata' if T['nucleo'] <= 19773 * 1.03 else 'pierde'
sha = hashlib.sha256(open(X.AQUI + '/../../nucleo.py', 'rb').read()).hexdigest()
out = dict(aplicacion='sensores', version=V, veredicto=ver, total=T, ic95_dif_adaptive_total=np.percentile(boot, [2.5, 97.5]).round().tolist(), nota_ic='remuestreo de bloques seguidos (336 posiciones; 100 en series cortas) con las políticas fijas', exacto=True, preguntas_legales=True,
    series=filas, lineas_adaptador=sum(bool(l.strip()) and not l.strip().startswith('#') for l in src.splitlines()), sentencias_adaptador=sum(isinstance(n, ast.stmt) for n in ast.walk(ast.parse(src))), sha256_nucleo=sha, nucleo_sin_tocar=sha.startswith('e2578030f4050058'))
json.dump(out, open(X.AQUI + '/RESULTADO.json', 'w'), indent=1, ensure_ascii=False); print({k: v for k, v in out.items() if k != 'series'})
