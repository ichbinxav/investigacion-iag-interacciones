"""CZ_B: SEPARADORES (Cognition Zero H95). Pieza opcional. Mundos sin estado con 4 a 12 mandos de un bit y salidas de dos valores.
Busca conceptos intermedios de un bit: F(A, B) = g(h(A), B). Existe exactamente cuando, al fijar A, quedan como mucho DOS funciones
distintas del resto (demostrado en el documento maestro, H95). h es el concepto inventado; se repite hacia dentro (h y g se parten otra vez).

DE DONDE SALE CADA PARTE (original: COGNITION_ZERO_H91_H99.zip, archivo COGNITION_ZERO_H91_H99/structure.py)
 - _activas, _quita ........ de `active_vars` y `project`. Cambio: el original exige la tabla entera; aqui hay casillas sin ver (-1).
 - _resuelve ............... de `Discover.solve`: mismo orden (quitar mandos que no pintan, parar con 2 o menos, probar todos los subconjuntos,
                             contar funciones residuales, estimar la longitud, quedarse con los 2 mejores, repetir en h y en g, sustituir).
                             Cambio: 'filas iguales' pasa a 'filas compatibles' (no se contradicen en ninguna casilla vista por las dos). Las
                             filas se reparten en dos clases solo cuando estan obligadas; las dudosas quedan sin decidir.
 - estimacion .............. la misma del original en bits en vez de bytes: 2^|A| + 2^(|B|+1).
 - _valor .................. de `decode` (interprete aparte que recorre el programa); aqui el programa es un arbol y no bytes.
 NO se porta la biblioteca de conceptos entre mundos (`library`, `canonical`): contando lo que ocupa, pierde (auditoria/12, fallo grave 1).
 NUEVO (no es del original): tablas incompletas, exigir casillas sobrantes antes de aceptar un separador o quitar un mando, medir el fallo
 con media tabla contra la otra media, y la probabilidad honrada del contrato.
LIMITES: sin ruido (solo voto entre repeticiones de la misma entrada); sin estado; un separador es UN bit."""
import itertools, math, time
import numpy as np
def _activas(arr, n): return [i for i in range(n) if _pinta(arr, i)]
def _pinta(arr, i): a, b = np.take(arr, 0, axis=i), np.take(arr, 1, axis=i); return bool(np.any((a >= 0) & (b >= 0) & (a != b)))
def _sobra(arr, i, n):
    "nuevo: un mando solo se quita si hay bastantes parejas vistas (iguales salvo en el) que digan que no pinta"
    a, b = np.take(arr, 0, axis=i), np.take(arr, 1, axis=i); return int(((a >= 0) & (b >= 0)).sum()) >= min(24, 3 * (1 << (n - 1)) // 4)
def _quita(arr, i): a, b = np.take(arr, 0, axis=i), np.take(arr, 1, axis=i); return np.where(a >= 0, a, b)
def _sust(t, hijos): return hijos[t[1]] if t[0] == 'x' else ('lut', t[1], tuple(_sust(c, hijos) for c in t[2]))
def _coste(t): return 0 if t[0] == 'x' else len(t[1]) + sum(_coste(c) for c in t[2])
def _valor(t, X):
    "valor del arbol en cada fila de X; -1 = no se sabe"
    if t[0] == 'x': return X[:, t[1]].astype(np.int64)
    i = np.zeros(len(X), np.int64); mal = np.zeros(len(X), bool)
    for c in t[2]: v = _valor(c, X); mal |= v < 0; i = i * 2 + np.maximum(v, 0)
    return np.where(mal, -1, t[1][i])
def _texto(t): return f'u{t[1]}' if t[0] == 'x' else 'T' + ''.join('?' if v < 0 else str(int(v)) for v in t[1]) + '(' + ','.join(_texto(c) for c in t[2]) + ')'
class _Busca:
    def __init__(s, fin, haz=2): s.fin, s.haz, s.memo, s.pruebas = fin, haz, {}, 0
    def resuelve(s, v, n):
        k = (n, v.tobytes())
        if k not in s.memo: s.memo[k] = s._resuelve(v, n)
        return s.memo[k]
    def _resuelve(s, v, n):
        hojas = [('x', i) for i in range(n)]; mejor = ('lut', v, tuple(hojas)); arr = v.reshape((2,) * n); queda = list(range(n))
        for i in reversed(range(n)):           # mandos que no cambian nada en lo visto: fuera (de uno en uno, que al juntar se rellenan casillas)
            if not _pinta(arr, i) and _sobra(arr, i, len(queda)): arr = _quita(arr, i); queda.remove(i)
        if len(queda) < n: return _sust(s.resuelve(np.ascontiguousarray(arr).reshape(-1), len(queda)), [hojas[i] for i in queda]) if queda else ('lut', arr.reshape(-1), ())
        if n <= 2: return mejor
        C = []
        for k in range(2, n):
            if (1 << k) + (1 << (n - k + 1)) >= (1 << n): continue
            for A in itertools.combinations(range(n), k):
                if time.process_time() > s.fin: break
                B = tuple(i for i in range(n) if i not in A); a = arr.transpose(A + B).reshape(1 << k, -1); ob = a >= 0; cnt = ob.sum(1); s.pruebas += 1
                c0 = a[int(cnt.argmax())]; x0 = (ob & (c0 >= 0) & (a != c0)).any(1)
                if not x0.any(): continue
                c1 = a[int(np.where(x0, cnt, -1).argmax())]; ok = True
                for _ in range(6):
                    x0 = (ob & (c0 >= 0) & (a != c0)).any(1); x1 = (ob & (c1 >= 0) & (a != c1)).any(1)        # x0: choca con la clase 0, luego es de la 1
                    if (x0 & x1).any(): ok = False; break                                                      # una tercera funcion residual: no hay separador de un bit
                    N = []
                    for S in (x1, x0):
                        u0 = ((a == 0) & S[:, None]).any(0); u1 = ((a == 1) & S[:, None]).any(0)
                        if (u0 & u1).any(): ok = False; break
                        N.append(np.where(u1, 1, np.where(u0, 0, -1)).astype(np.int8))
                    if not ok: break
                    igual = np.array_equal(N[0], c0) and np.array_equal(N[1], c1); c0, c1 = N
                    if igual: break
                if not ok: continue
                h = np.where(x0, 1, np.where(x1, 0, -1)).astype(np.int8); g = np.concatenate((c0, c1)); sobra = int(ob.sum() - (h >= 0).sum() - (g >= 0).sum())
                if sobra < n: continue          # nuevo: sin casillas sobrantes que lo confirmen, un separador puede salir por casualidad
                C.append(((1 << k) + (1 << (n - k + 1)), -sobra, A, B, h, g))
        C.sort(key=lambda z: z[:3])
        for _, _, A, B, h, g in C[:s.haz]:
            t = _sust(s.resuelve(g, len(B) + 1), [_sust(s.resuelve(h, len(A)), [hojas[i] for i in A])] + [hojas[i] for i in B])
            if _coste(t) < _coste(mejor): mejor = t
        return mejor
class _Cabeza:
    "un arbol para una salida, con su fallo medido y lo que dice cuando cae en una casilla sin ver"
    def __init__(s, t, X, y, vals, k, e=0.):
        s.t, s.vals = t, vals; p = _valor(t, X); sabe = p >= 0; s.e = max(e, float((np.sum(p[sabe] != y[sabe]) + 1.) / (sabe.sum() + 3.))); s.p1 = float((y.sum() + 1.) / (len(y) + 2.))
        s.bits = _coste(t) + sum(len(n[2]) * math.log2(k + 1) for n in s._nodos(t)); s.estructura = any(n[0] == 'lut' and len(n[2]) < k for n in s._nodos(t)) and _coste(t) < (1 << k)
    def _nodos(s, t): return [t] + [m for c in t[2] for m in s._nodos(c)] if t[0] == 'lut' else []
    def reparto(s, u):
        "probabilidad de que salga vals[1] (el valor alto)"
        p = int(_valor(s.t, np.array([u], np.int64))[0]); return s.p1 if p < 0 else (1 - s.e if p == 1 else s.e)
    def pred(s, u): return s.vals[int(s.reparto(u) >= .5)] if len(s.vals) > 1 else s.vals[0]
    def lp(s, u, o):
        q = s.reparto(u) if len(s.vals) > 1 else 0.; P = {s.vals[0]: 1 - q}
        if len(s.vals) > 1: P[s.vals[1]] = q
        if o in P: return math.log(max(1e-9, P[o] * .98))
        d = min(abs(o - v) for v in s.vals); return math.log(.02 / (2 * d * (d + 1)))           # valor nunca visto: el 2 % repartido, cayendo con la distancia
class Modelo:
    def __init__(s, cab): s.cab = cab; s.bits = float(sum(c.bits for c in cab))
    def inicia(s, o): return None
    def avanza(s, z, u, o): return None
    def predice(s, z, u): return tuple(c.pred(u) for c in s.cab)
    def logp(s, z, u, o): return max(-30., sum(c.lp(u, int(x)) for c, x in zip(s.cab, o)))
    def texto(s): return '; '.join(f'y{j}={c.vals}[{_texto(c.t)}]' for j, c in enumerate(s.cab))
class Separadores:
    nombre = 'separadores'
    def aplica(s, forma): return 4 <= len(forma['entrada']) <= 12 and all(e and a == 0 and b == 1 for a, b, e in forma['entrada']) and len(forma['salida']) > 0 and all(t == 'entero' for t in forma['salida'])
    def ajusta(s, historia, forma, memoria, segundos):
        fin = time.process_time() + .8 * segundos; P = [(u, o) for e in historia for u, o in e[1:]]; k = len(forma['entrada'])
        if len(P) < 12: return []
        X = np.array([u for u, _ in P], np.int64); Y = np.array([o for _, o in P], np.int64); ix = X @ (1 << np.arange(k - 1, -1, -1)); cab = []; b = _Busca(fin); mitad = (ix * 2654435761 >> 7) % 2 == 0     # reparto fijo de las ENTRADAS en dos mitades
        def tabla(y, q): c1 = np.bincount(ix[q], y[q], 1 << k); c0 = np.bincount(ix[q], 1 - y[q], 1 << k); return np.where(c1 > c0, 1, np.where(c0 > c1, 0, -1)).astype(np.int8)
        for j in range(Y.shape[1]):
            vals = sorted(set(Y[:, j].tolist()))
            if len(vals) > 2: return []
            y = (Y[:, j] == vals[-1]).astype(np.int64) if len(vals) > 1 else np.zeros(len(Y), np.int64); b.fin = time.process_time() + (fin - time.process_time()) / (Y.shape[1] - j); t = b.resuelve(tabla(y, np.ones(len(y), bool)), k); mal = tot = 0
            for q in (mitad, ~mitad):       # nuevo: el fallo se mide aprendiendo con media tabla y prediciendo entradas que no vio (si no, presume de un acierto que no tiene)
                if q.sum() < 6 or (~q).sum() < 6: continue
                p = _valor(b.resuelve(tabla(y, q), k), X[~q]); p = np.where(p < 0, int(y[q].mean() >= .5), p); mal += int((p != y[~q]).sum()); tot += int((~q).sum())
            cab.append(_Cabeza(t, X, y, vals, k, (mal + 1.) / (tot + 3.) / 2))      # entre 2: con toda la tabla falla menos que con media
        return [Modelo(cab)] if any(c.estructura for c in cab) else []
LENGUAJES = [Separadores()]
