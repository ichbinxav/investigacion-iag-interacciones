"""Agrupar consultas que comparten lecturas. Coste de un lote = peso de la union de sus bloques; como mucho B consultas por lote."""
import numpy as np, networkx as nx
np.seterr(all="ignore")   # Accelerate da avisos falsos en matmul; prueba.py c coteja con enteros

def coste(S, w, lotes): return float(sum(w[S[l].any(0)].sum() for l in lotes))

# ---------- cotas inferiores (certificado) ----------
def cota_bloque(S, w, B): return float((w * np.ceil(S.sum(0) / B)).sum())

def cota_consulta(S, w, B):
    """Suma de precios y_j factibles: ninguna agrupacion valida paga menos por la consulta j."""
    X = S.astype(float); O = (X*w) @ X.T; p = np.diag(O).copy(); np.fill_diagonal(O, 0)
    if B == 1: return float(p.sum())
    O = -np.sort(-O, axis=1)[:, :B-1]; s = O.sum(1); y = p / B
    for t in range(1, B): y = np.maximum(y, p*(1/t + 1/(t+1)) - (p+s)/(t*(t+1)))
    return float(y.sum())

# ---------- algoritmos ----------
def fusiona(S, w, B, lotes):
    """Une lotes mientras quepan y compartan algo. Nunca sube el coste."""
    lotes = [list(l) for l in lotes]; U = [S[l].any(0) for l in lotes]
    while len(lotes) > 1:
        M = np.array(U, float); n = np.array([len(l) for l in lotes]); G = (M*w) @ M.T
        G[(n[:, None]+n) > B] = 0; np.fill_diagonal(G, 0)
        i, j = np.unravel_index(G.argmax(), G.shape)
        if G[i, j] <= 0: break
        i, j = min(i, j), max(i, j); lotes[i] += lotes[j]; U[i] = U[i] | U[j]; del lotes[j], U[j]
    return lotes

def empareja(S, w, B):
    """Emparejamiento de peso maximo."""
    n = len(S)
    if B == 1: return [[i] for i in range(n)]
    X = S.astype(float); O = (X*w) @ X.T; g = nx.Graph(); g.add_nodes_from(range(n))
    g.add_weighted_edges_from((i, j, O[i, j]) for i in range(n) for j in range(i) if O[i, j] > 0)
    m = nx.max_weight_matching(g); u = {v for e in m for v in e}
    return [list(e) for e in m] + [[i] for i in range(n) if i not in u]

def corta(S, w, B, orden):
    """Mejor particion en tramos de <= B consultas consecutivas del orden dado (programacion dinamica)."""
    n = len(S); f = [0.]+[np.inf]*n; a = [0]*(n+1)
    for i in range(n):
        u = np.zeros(S.shape[1], bool)
        for k in range(1, min(B, n-i)+1):
            u |= S[orden[i+k-1]]; c = f[i] + w[u].sum()
            if c < f[i+k]: f[i+k] = c; a[i+k] = i
    r = []; i = n
    while i: r.append([int(x) for x in orden[a[i]:i]]); i = a[i]
    return r[::-1]

def orden_natural(S):
    """Orden lexicografico de las filas: deja contiguos prefijos y ventanas iguales."""
    return np.lexsort(S.T[::-1].astype(int))

def voraz(S, w, B):
    """Rival habitual."""
    mejor = None
    for sem in (0, 1):
        quedan = list(range(len(S))); r = []
        while quedan:
            p = [w[S[j]].sum() for j in quedan]; j = quedan.pop(int(np.argmax(p)) if sem else 0); l = [j]; u = S[j].copy()
            while quedan and len(l) < B:
                Q = S[quedan]; nuevo = (Q & ~u) @ w; comun = (Q & u) @ w
                k = int(np.lexsort((-comun, nuevo))[0]); j = quedan.pop(k); l.append(j); u |= S[j]
            r.append(l)
        if mejor is None or coste(S, w, r) < coste(S, w, mejor): mejor = r
    return mejor

def planifica(S, w, B):
    """Devuelve lotes, coste y cota inferior. Conserva las garantias de las dos ramas."""
    c = [fusiona(S, w, B, empareja(S, w, B)), fusiona(S, w, B, corta(S, w, B, orden_natural(S)))]
    l = min(c, key=lambda l: coste(S, w, l))
    return l, coste(S, w, l), max(cota_bloque(S, w, B), cota_consulta(S, w, B))

def exacto(S, w, B):
    n = len(S); N = 1 << n; c = np.full(N, np.inf); c[0] = 0; f = [np.inf]*N; f[0] = 0.
    gr = [m for m in range(1, N) if bin(m).count('1') <= B]
    for m in gr: c[m] = w[S[[i for i in range(n) if m >> i & 1]].any(0)].sum()
    por = [[m for m in gr if m & -m == 1 << i] for i in range(n)]
    for m in range(1, N):
        i = (m & -m).bit_length()-1
        f[m] = min(c[g]+f[m ^ g] for g in por[i] if g & m == g)
    return float(f[N-1])
