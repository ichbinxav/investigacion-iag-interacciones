"""Problema 02. Comprobacion EXHAUSTIVA de los teoremas con q preguntas de respuesta 0/1.
Un universo es una funcion h en {0..2^q-1}: h responde a la pregunta i con su bit i. Una clase T es un subconjunto (mascara).
Recorre TODOS los pares A dentro de T (A = lo que dice la memoria, T = todo lo posible): 3^(2^q) pares. Uso: 02_exhaustivo.py [q=4]"""
import sys, time, numpy as np
from numba import njit
q = int(sys.argv[1]) if len(sys.argv) > 1 else 4; H = 1 << q
@njit
def base(q, H):
    F = 1 << H; uno = np.zeros(q, np.int64)          # uno[i] = funciones que responden 1 a la pregunta i
    for i in range(q):
        for h in range(H):
            if h >> i & 1: uno[i] |= 1 << h
    tern = np.zeros(F, np.int64); D = np.zeros(F, np.int8); n = np.zeros(F, np.int8)
    p = np.ones(H + 1, np.int64)
    for h in range(H): p[h + 1] = 3 * p[h]
    for T in range(1, F):
        l = 0
        while not T >> l & 1: l += 1
        tern[T] = tern[T & (T - 1)] + p[l]; n[T] = n[T & (T - 1)] + 1
        if n[T] == 1: continue
        b = 99
        for i in range(q):
            x, y = T & uno[i], T & ~uno[i]
            if x and y: b = min(b, 1 + max(D[x], D[y]))
        D[T] = b
    ag = np.zeros((H, 1 << q), np.int64)              # ag[h,Q] = funciones iguales a h en las preguntas Q
    for h in range(H):
        for Q in range(1 << q):
            for g in range(H):
                if (g ^ h) & Q == 0: ag[h, Q] |= 1 << g
    return uno, tern, D, n, ag
@njit
def pares(q, H, uno, tern, D, n, ag):
    F = 1 << H; N = 3 ** H
    R = np.zeros(N, np.int8); C = np.zeros(N, np.int8)      # R optimo sin error sobre A;  C sello maximo
    GA = np.zeros(N, np.int8); GW = np.zeros(N, np.int8)    # rival: bayes codicioso (coste si la memoria acierta / peor caso)
    PA = np.zeros(N, np.int8); PW = np.zeros(N, np.int8)    # PRECINTO
    s = np.zeros(20, np.int64); hist = np.zeros((6, 6, 6), np.int64); dif = np.zeros((3, 13), np.int64); suma = np.zeros((3, 13), np.int64); ej = np.zeros(2, np.int64)
    pop = np.zeros(1 << q, np.int64)
    for Q in range(1, 1 << q): pop[Q] = pop[Q >> 1] + (Q & 1)
    ce = np.zeros(H, np.int64); cq = np.zeros(H, np.int64)
    for T in range(1, F):
        for h in range(H):
            if T >> h & 1:
                b = 99; bq = 0
                for Q in range(1 << q):
                    if pop[Q] < b and ag[h, Q] & T == 1 << h: b = pop[Q]; bq = Q
                ce[h] = b; cq[h] = bq
        A = 0
        while True:
            z = tern[A] + tern[T]
            if n[T] > 1:
                if A:
                    l = 0
                    while not A >> l & 1: l += 1
                    r = A & (A - 1); C[z] = max(ce[l], C[tern[r] + tern[T]] if r else 0)
                # ---- optimo, rival y precinto comparten recorrido de preguntas
                bo = 99; bg = 1e18; ig = -1; bp = 1e18; ip = -1
                for i in range(q):
                    x, y = T & uno[i], T & ~uno[i]
                    if not (x and y): continue
                    a, c = A & uno[i], A & ~uno[i]
                    if A: bo = min(bo, 1 + max(R[tern[a] + tern[x]] if a else 0, R[tern[c] + tern[y]] if c else 0))
                    # rival: la memoria vale el 90% de la masa a priori
                    w1 = (.9 * n[a] / n[A] if A else 0.) + .1 * (n[x]) / n[T]; w0 = (.9 * n[c] / n[A] if A else 0.) + .1 * n[y] / n[T]
                    v = w1 * w1 + w0 * w0
                    if v < bg - 1e-12: bg = v; ig = i
                    # precinto
                    if n[A] == 1:
                        l = 0
                        while not A >> l & 1: l += 1
                        if not cq[l] >> i & 1: continue
                        v = max(n[x] if a else 0, n[y] if c else 0)
                    elif A == 0:
                        v = 1000. * max(D[x], D[y]) + max(n[x], n[y])
                    else:
                        if not (a and c): continue
                        v = 1000. * max(D[a], D[c]) + max(n[x], n[y])
                    if v < bp: bp = v; ip = i
                if A: R[z] = bo
                for w in range(2):
                    i = ig if w == 0 else ip; x, y = T & uno[i], T & ~uno[i]; a, c = A & uno[i], A & ~uno[i]; u, v2 = tern[a] + tern[x], tern[c] + tern[y]
                    if w == 0: GW[z] = 1 + max(GW[u], GW[v2]); GA[z] = 1 + max(GA[u] if a else 0, GA[v2] if c else 0) if A else 0
                    else: PW[z] = 1 + max(PW[u], PW[v2]); PA[z] = 1 + max(PA[u] if a else 0, PA[v2] if c else 0) if A else 0
            if A and n[T] > 1:
                s[0] += 1; B = T & ~A
                if B:
                    s[1] += 1; e = (D[A] + 1) + (D[B] + 1) - (D[T] + 1)
                    if e < 0: s[2] += 1                                   # viola T1
                    if e == 0: s[3] += 1                                  # T1 exacto
                    m = max(D[A], D[B])
                    if D[T] - m > 1: s[4] += 1                            # 1 bit compartido, 1 bit por pregunta, y ahorra MAS de 1
                    if D[T] == m: s[5] += 1                               # saber el tipo no ahorra nada en el peor caso
                lo = max(D[A], C[z]); hi = D[A] + C[z]
                if R[z] < lo or R[z] > hi: s[6] += 1                       # viola T3
                if R[z] == lo: s[7] += 1
                if R[z] == hi: s[8] += 1
                if R[z] >= D[T]: s[9] += 1                                 # memoria comprobada no ahorra NADA
                if PA[z] > hi: s[10] += 1
                if D[A] < D[T]: s[11] += 1
                if D[A] < D[T] and R[z] >= D[T]: s[12] += 1
                if A != T:
                    s[13] += 1
                    dif[0, R[z]] += 1; dif[1, GA[z]] += 1; dif[2, PA[z]] += 1; suma[0, D[T]] += 1; suma[1, GW[z]] += 1; suma[2, PW[z]] += 1
                    if GA[z] > R[z]: s[14] += 1
                    if PA[z] > R[z]: s[15] += 1
                    if PA[z] < GA[z]: s[16] += 1
                    if PA[z] > GA[z]: s[17] += 1
                hist[D[A], C[z], R[z]] += 1
            if A == T: break
            A = (A - T) & T                                               # siguiente subconjunto de T, en orden creciente
    return s, hist, dif, suma
t = time.time(); b = base(q, H); s, hist, dif, suma = pares(q, H, *b)
n = ['pares (A,T)', 'particiones en 2 tipos', 'VIOLACIONES T1', 'T1 con igualdad', 'ahorro > bits/capacidad', 'saber el tipo no ahorra', 'VIOLACIONES T3', 'R = cota baja', 'R = cota alta', 'comprobada no ahorra nada', 'PRECINTO pasa de D_A+sello', 'saber A (creyendolo) ahorra', ' ...pero comprobandolo no', 'pares A distinto de T', 'rival peor que optimo', 'PRECINTO peor que optimo', 'PRECINTO mejor que rival', 'PRECINTO peor que rival']
print(f'q={q} preguntas, {H} funciones, {time.time() - t:.0f} s')
for a, v in zip(n, s): print(f'  {a:32s}{v:>12d}')
N = s[13]
for m, d, w in zip(['optimo / solo', 'rival bayes', 'PRECINTO'], dif, suma): print(f'  {m:14s} coste medio si la memoria acierta {np.dot(d, range(13)) / N:.4f}   peor caso global medio {np.dot(w, range(13)) / N:.4f}   max {np.nonzero(w)[0].max()}')
print('  (D_A, sello) -> reparto de R:'); 
for a in range(6):
    for c in range(6):
        if hist[a, c].sum(): print('   ', a, c, {r: int(x) for r, x in enumerate(hist[a, c]) if x})
