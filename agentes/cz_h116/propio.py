"""Piezas propias, sin importar compact_check, finite_audit ni checker.
Maquina: p[q][a] = palabra sobre x y letras. Nodo = (palabra de etiquetas u, estado q)."""
from functools import lru_cache

def hijos(regla):
    return [ord(c)-65 for c in regla if c != 'x']

class M:
    def __init__(s, p):
        s.p = [list(r) for r in p]; s.n = len(p[0]); s.m = len(p); s.memo = {}
        s.ch = [[sorted(set(hijos(r))) for r in f] for f in s.p]
    def out(s, q, w):
        "salida residual del estado q con origenes 0..|w|-1"
        if not w: return ()
        k = (q, w); r = s.memo.get(k)
        if r is None:
            t = w[1:]; r = []
            for c in s.p[q][w[0]]:
                if c == 'x': r.append(0)
                else: r.extend(i+1 for i in s.out(ord(c)-65, t))
            r = tuple(r)
            if len(w) <= 6: s.memo[k] = r
        return r

def equivalentes(p, r):
    "bisimulacion propia (union de pares) -> True o palabra testigo"
    from collections import deque
    Q = deque([(0, 0, ())]); vis = {(0, 0)}
    while Q:
        a, b, w = Q.popleft()
        for t in range(len(p[0])):
            x, y = p[a][t], r[b][t]
            if [c == 'x' for c in x] != [c == 'x' for c in y]: return w+(t, 0)
            for u, v in zip(x, y):
                if u != 'x':
                    k = (ord(u)-65, ord(v)-65)
                    if k not in vis: vis.add(k); Q.append((*k, w+(t,)))
    return True

def arbol_bfs(p):
    "primer camino a cada estado, solo etiquetas; aristas del arbol (q,a,hueco)"
    rep = {0: ()}; cola = [0]; tree = set()
    for q in cola:
        for a, r in enumerate(p[q]):
            g = 0
            for c in r:
                if c == 'x': g += 1; continue
                d = ord(c)-65
                if d not in rep: rep[d] = rep[q]+(a,); cola.append(d); tree.add((q, a, g))
    return rep, tree

def frente0(p, rep, tree):
    f = set()
    for q in range(len(p)):
        for a, r in enumerate(p[q]):
            g = 0
            for c in r:
                if c == 'x': g += 1
                elif (q, a, g) not in tree: f.add((rep[q]+(a,), ord(c)-65))
    return f

def niveles(mq, rep, tree, k):
    niv = [frente0(mq.p, rep, tree)]
    for _ in range(k):
        niv.append({(u+(a,), d) for u, q in niv[-1] for a in range(mq.n) for d in mq.ch[q][a]})
    return niv

def prefijos(palabras):
    s = set()
    for w in palabras:
        for i in range(len(w)+1): s.add(w[:i])
    return s

def cota(p, N, ids, hist):
    "comprobador propio del certificado de COTA.md, escrito desde su texto"
    mq = M(p); m = mq.m
    if m > N: return False
    rep, tree = arbol_bfs(p)
    if len(rep) != m: return False
    for w, y in hist.items():
        if mq.out(0, w) != tuple(y): return False
    T = prefijos(hist); E = [set(map(tuple, i)) for i in ids]
    for q in range(m):
        if not E[q] or any(rep[q]+t not in T for t in E[q]): return False
        for r in range(q):
            if not any(mq.out(q, t) != mq.out(r, t) for t in E[q] & E[r]): return False
    def formas(u, q): return all(mq.ch[q][a] or u+(a, 0) in T for a in range(mq.n))
    if not all(formas(rep[q], q) for q in range(m)): return False
    niv = niveles(mq, rep, tree, N-m)
    for i, F in enumerate(niv):
        for u, q in F:
            if any(u+t not in T for t in E[q]): return False
            if i < N-m and not formas(u, q): return False
    return True

def metodoH(p, N, rep, tree, palabras):
    """Condicion H (prueba en INFORME.md). Hacen falta: formas en representantes y niveles <k;
    hoja con un simbolo mas; cada nodo separado de cada representante y de cada antepasado
    de su camino que tenga otro estado."""
    mq = M(p); m = mq.m; k = N-m; T = prefijos(palabras)
    suf = {}
    for w in T:
        for i in range(len(w)): suf.setdefault(w[:i], set()).add(w[i:])
    def ap(u, q, v, r):
        A, B = suf.get(u, ()), suf.get(v, ())
        if len(A) > len(B): A, B = B, A
        return any(t in B and mq.out(q, t) != mq.out(r, t) for t in A)
    def formas(u, q): return all(u+(a, 0) in T or any(len(t) > 1 and t[0] == a for t in suf.get(u, ())) for a in range(mq.n))
    R = [(rep[q], q) for q in range(m)]
    for i in range(m):
        if not formas(*R[i]): return False
        for j in range(i):
            if not ap(*R[i], *R[j]): return False
    anc = {x: frozenset() for x in frente0(p, rep, tree)}
    for i in range(k+1):
        sig = {}
        for x, A in anc.items():
            u, q = x
            if not suf.get(u): return False
            if i < k and not formas(u, q): return False
            for y in R+list(A):
                if y[1] != q and not ap(*x, *y): return False
            if i < k:
                for a in range(mq.n):
                    for d in mq.ch[q][a]:
                        z = (u+(a,), d); sig[z] = sig.get(z, frozenset()) | A | {x}
        anc = sig
    return True
