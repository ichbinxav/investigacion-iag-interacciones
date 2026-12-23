"""Comprueba T1 en TODOS los mundos 1-locales de 2 bits y 2 mandos (1296) y TODOS los conjuntos de datos sacados de estados alcanzables.
Cuenta ademas cuantas frases ciertas en todas las leyes vivas no sabe demostrar el metodo punto a punto (T5)."""
import numpy as np, itertools, sys
F1 = sorted({tuple(g) for g in [(0,0,0,0),(1,1,1,1),(0,0,1,1),(1,1,0,0),(0,1,0,1),(1,0,1,0)]})  # 1-locales sobre los estados 0..3
M = [tuple(2*f[x]+g[x] for x in range(4)) for f in F1 for g in F1]                               # un mando
W = np.array([a+b for a in M for b in M])                                                      # mundo: 8 casillas (mando*4+estado)
def alcanza(w):
    R = {0}; P = [0]
    while P:
        x = P.pop()
        for a in (0, 4):
            y = int(w[a+x])
            if y not in R: R.add(y); P.append(y)
    return frozenset(R)
R = [alcanza(w) for w in W]; masc = np.array([sum(1 << x for x in r) for r in R])
firma = {}; con = np.zeros(len(W), int)                                                         # conducta = tabla restringida a lo alcanzable
for i, (w, r) in enumerate(zip(W, R)): con[i] = firma.setdefault((r, tuple(int(w[a+x]) for a in (0, 4) for x in sorted(r))), len(firma))
vistos = set(); n = mal = cerr = implic = prob = falso = 0; ej = None
for i, w in enumerate(W):
    cas = [a+x for a in (0, 4) for x in sorted(R[i])]
    for k in range(len(cas)+1):
        for D in itertools.combinations(cas, k):
            c = (D, tuple(int(w[j]) for j in D))
            if c in vistos: continue
            vistos.add(c); n += 1
            V = W[(W[:, list(D)] == np.array(c[1])).all(1)] if D else W
            idx = np.flatnonzero((W[:, list(D)] == np.array(c[1])).all(1)) if D else np.arange(len(W))
            pos = [set(V[:, j].tolist()) for j in range(8)]
            una = len(set(con[idx])) == 1
            for h in {int(q) for q in idx[:3]} | {i}:                                                # vale con cualquier ley viva h
                cer = all(len(pos[a+x]) == 1 for a in (0, 4) for x in R[h]); mal += cer != una
            cerr += una
            Rp = {0}; P = [0]
            while P:
                x = P.pop()
                for y in pos[x] | pos[4+x]:
                    if y not in Rp: Rp.add(y); P.append(y)
            mr = int(np.bitwise_or.reduce(masc[idx])); mp = sum(1 << x for x in Rp)
            for phi in range(1, 15, 2):                                                       # frases 'nunca se sale de phi', no triviales
                s = mr & ~phi == 0; p = mp & ~phi == 0
                implic += s; prob += p; falso += p and not s
                if s and not p and ej is None: ej = (c, phi, sorted(Rp))
print('datos distintos', n, '| desacuerdos con T1', mal, '| datos que cierran la conducta', cerr)
print('frases implicadas', implic, '| demostradas punto a punto', prob, '| demostradas y falsas', falso); print('ejemplo sin demostrar (casillas mando*4+estado, respuestas), phi, posibles:', ej)
