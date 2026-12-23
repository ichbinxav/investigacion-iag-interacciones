"""52. Catalogo en arbol que se reorganiza solo. Leyes = filas de una tabla T[ley, pregunta] con valores 0..k-1 (k<=8).
De cada grupo se guarda S = que respuestas da alguna de sus leyes a cada pregunta (una mascara de bits)."""
import numpy as np
class Catalogo:
    def __init__(s, T, orden=None):
        s.T = T; s.N, s.m = T.shape; s.hijos = {}; s.padre = {}; s.S = {i: (1 << T[i]).astype(np.uint8) for i in range(s.N)}; s.sig = s.N
        s.raiz = s._mitades(list(range(s.N)) if orden is None else list(orden)); s.padre[s.raiz] = None
    def nodo(s, H):
        g = s.sig; s.sig += 1; s.hijos[g] = list(H); s.S[g] = np.bitwise_or.reduce([s.S[h] for h in H])
        for h in H: s.padre[h] = g
        return g
    def _mitades(s, L): return L[0] if len(L) == 1 else s.nodo([s._mitades(L[:len(L) // 2]), s._mitades(L[len(L) // 2:])])
    def busca(s, x, y, tope=0):
        "todas las leyes con <= tope fallos en los datos. Devuelve leyes, grupos examinados y casillas leidas"
        b = (1 << np.asarray(y)).astype(np.uint8); P = [s.raiz]; R = []; c = l = 0
        while P:
            g = P.pop(); f = np.flatnonzero((s.S[g][x] & b) == 0); c += 1
            if len(f) > tope: l += int(f[tope]) + 1; continue
            l += len(x)
            if g < s.N: R.append(g)
            else: P += s.hijos[g]
        return R, c, l
    def vivos(s, S, X, B): return ((S[X] & B) != 0).all(1)                    # en que problemas pasa el grupo
    def gira(s, X, Y, umbral=0.):
        "un barrido de giros ((a,b),c)->((a,c),b) juzgados en problemas ya vividos; cada giro solo cambia un grupo"
        B = (1 << Y).astype(np.uint8); n = 0
        for g in list(s.hijos):
            p = s.padre.get(g)
            if p is None or len(s.hijos[g]) != 2 or len(s.hijos[p]) != 2: continue
            c = [h for h in s.hijos[p] if h != g][0]; a, b = s.hijos[g]; v = s.vivos(s.S[g], X, B).mean()
            o = [(v - s.vivos(s.S[i] | s.S[c], X, B).mean(), i, j) for i, j in ((a, b), (b, a))]; d, i, j = max(o)
            if d > umbral: s.hijos[g] = [i, c]; s.S[g] = s.S[i] | s.S[c]; s.padre[c] = g; s.hijos[p] = [g, j]; s.padre[j] = p; n += 1
        return n
    def aplana(s, X, Y):
        "quita el grupo que no se paga: el que pasa mas de 1-1/k de las veces que pasa su padre (k = sus hijos)"
        B = (1 << Y).astype(np.uint8); n = 0
        for g in sorted(s.hijos):
            p = s.padre.get(g); 
            if p is None: continue
            k = len(s.hijos[g]); vp = s.vivos(s.S[p], X, B).mean()
            if vp + k * s.vivos(s.S[g], X, B).mean() > k * vp:
                s.hijos[p].remove(g); s.hijos[p] += s.hijos[g]
                for h in s.hijos[g]: s.padre[h] = p
                del s.hijos[g], s.S[g], s.padre[g]; n += 1
        return n
def por_parecido(T, r):
    "orden de las leyes partiendo en dos por parecido, una y otra vez; no usa ningun problema"
    def parte(L):
        if len(L) < 3: return list(L)
        A = T[L]; a = A[r.integers(len(L))]; a = A[(A != a).sum(1).argmax()]; b = A[(A != a).sum(1).argmax()]
        d = (A != a).sum(1) - (A != b).sum(1); o = np.argsort(d, kind='stable'); h = len(L) // 2; return parte(L[o[:h]]) + parte(L[o[h:]])
    return parte(np.arange(len(T)))
