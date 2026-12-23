"""64: masa critica del arranque. Partes: exacto | xor | listo | certifica | cuarto | estructura   (python 64_arranque.py parte)"""
import sys, itertools, math, random
import numpy as np
from math import comb

def camino(s, t, d, A):
    "W(s,t): P(|cierre|>=t) exacta si componer es inyectivo: para todo m en [s,t-1], aciertos en A(m) pruebas >= m-s+1"
    K = t - s; p = np.zeros(K + 1); p[0] = 1.; hechas = 0  # p[h] = prob de llevar h aciertos (tope K) y seguir vivo
    for m in range(s, t):
        n = A(m) - hechas; hechas = A(m); b = np.zeros(max(n, K) + 1); q = (1 - d) ** n
        for j in range(n + 1): b[j] = q; q *= (n - j) / (j + 1) * d / (1 - d)
        cola = np.cumsum(b[::-1])[::-1]                    # sin restas: vale para probabilidades minusculas
        z = np.convolve(p, b[:K + 1])[:K + 1]; z[K] = sum(p[h] * cola[K - h] for h in range(K + 1))
        z[:m - s + 1] = 0.; p = z                          # con m piezas y solo m-s aciertos se apaga
    return p[-1] if K else 1.

def cota(M, s, t, d, A):
    "log2 de C(M,s) C(A(t-1),t-s) d^t"
    k = t - s
    return -1e9 if A(t - 1) < k else math.log2(comb(M, s)) + math.log2(comb(A(t - 1), k)) + t * math.log2(d)

def cierre(S, F, tabla):
    L = list(S); en = set(L); i = 0
    while i < len(L):
        for j in range(i + 1):
            for c in tabla(L[i], L[j]):
                if c in F and c not in en: en.add(c); L.append(c)
        i += 1
    return L

def exacto():
    "todas las familias F de un universo de M elementos, todas las semillas; teorema 1 y 2 frente a la probabilidad exacta"
    rnd = random.Random(64); casos = mal1 = mal2 = 0; justo = 9.
    for M, nt in ((5, 12), (6, 8), (7, 4), (8, 2)):
        for q in range(nt):
            if M == 8 and q == 0: T = [[a ^ b for b in range(8)] for a in range(8)]
            else:
                T = [[0] * M for _ in range(M)]
                for a in range(M):
                    for b in range(a + 1): T[a][b] = T[b][a] = rnd.randrange(M)
            tab = lambda a, b: (T[a][b],); A = lambda m: m * (m + 1) // 2
            tam = {}                                      # (S,F) -> cierre
            for f in range(1 << M):
                F = [x for x in range(M) if f >> x & 1]; Fs = set(F)
                for s in range(1, min(4, len(F)) + 1):
                    for S in itertools.combinations(F, s): tam[S, f] = len(cierre(S, Fs, tab))
            for d in (.05, .15, .4):
                pf = [d ** bin(f).count('1') * (1 - d) ** (M - bin(f).count('1')) for f in range(1 << M)]
                for s in (1, 2, 3):
                    for t in range(s + 1, M + 1):
                        ex = {f for (S, f), c in tam.items() if len(S) == s and c >= t}
                        P = sum(pf[f] for f in ex); B = 2 ** cota(M, s, t, d, A); casos += 1
                        mal1 += P > B + 1e-12
                        w = camino(s, t, d, A)
                        for S in itertools.combinations(range(M), s):
                            c = sum(pf[f] for f in range(1 << M) if tam.get((S, f), 0) >= t) / d ** s
                            mal2 += c > w + 1e-9; casos += 1
    print('casos', casos, 'violaciones T1', mal1, 'T2', mal2)

def familia(r, n, d):
    F = r.random(1 << n) < d; F[0] = False; return F
def crece(S, F, tope):
    L = np.array(S); en = np.zeros(len(F), bool); en[L] = True; i = 0; L = list(S)
    while i < len(L) and len(L) < tope:
        c = np.array(L[:i], dtype=np.int64) ^ L[i]; c = c[F[c] & ~en[c]] if i else c
        for x in c: en[x] = True; L.append(int(x))
        i += 1
    return L

def xor():
    "semilla al azar en F_2^n con F al azar: fraccion que se enciende, frente a la formula exacta del camino"
    r = np.random.default_rng(64); A = lambda m: m * (m - 1) // 2
    for n, d in ((18, 1 / 64), (20, 1 / 128)):
        sc = 1 / (2 * d); t = int(4 / d); print('n', n, 'd', d, 'masa critica 1/(2d) =', sc)
        for x in (.5, .75, 1., 1.25, 1.5, 2.):
            s = int(x * sc); h = 0; fin = []
            for _ in range(200):
                if _ % 20 == 0: F = familia(r, n, d); I = np.flatnonzero(F)
                L = crece(r.choice(I, s, replace=False).tolist(), F, t); h += len(L) >= t
                if len(L) < t: fin.append(len(L))
            print(f'  s={s:4d} ({x:.2f} sc) enciende {h/200:.3f}  formula {camino(s, t, d, A):.3f}  tamano si se apaga {np.mean(fin) if fin else 0:.0f}')

def listo():
    "semilla elegida viendo F: codicioso; suelo del teorema 1"
    r = np.random.default_rng(65); A = lambda m: m * (m - 1) // 2
    for n, d in ((14, 1 / 16), (16, 1 / 32), (18, 1 / 64), (20, 1 / 128)):
        M = 1 << n; suelo = 0; tt = int(4 / d)              # P(existe semilla) <= C(M,s) d^s W(s,t), para cualquier t<=4/d
        for s in range(1, 60):
            w = min(camino(s, t, d, A) for t in (tt // 4, tt // 3, tt // 2))
            if w > 0 and math.log2(comb(M, s)) + s * math.log2(d) + math.log2(w) > -7: break
            suelo = s
        g = []
        for _ in range(3):
            F = familia(r, n, d); I = np.flatnonzero(F); S = [int(r.choice(I))]; L = S[:]
            while len(L) < 4 / d:
                en = np.zeros(M, bool); en[L] = True; C = I[~en[I]]
                v = np.zeros(len(C), int)
                for a in L: z = C ^ a; v += F[z] & ~en[z]
                y = int(C[np.argmax(v)]); S.append(y); L = crece(L + [y], F, int(4 / d))
            g.append(len(S))
        print(f'n={n} d=1/{int(1/d)} N~{int(M*d)}: suelo demostrado s>{suelo}, codicioso {g}, al azar ~{1/(2*d):.0f}')

def certifica():
    "funciones booleanas de 4 entradas (65536); piezas Y, O, XOR, NO; minima semilla exacta y cota del azar"
    V = [sum(1 << i for i in range(16) if i >> k & 1) for k in range(4)]; U = 65535
    ops = lambda a, b: (U ^ a,) if a == b else (a & b, a | b, a ^ b)
    A = lambda m: 3 * m * (m - 1) // 2 + m
    af = {(U * c) ^ (V[0] * (m & 1)) ^ (V[1] * (m >> 1 & 1)) ^ (V[2] * (m >> 2 & 1)) ^ (V[3] * (m >> 3)) for m in range(16) for c in (0, 1)}
    si = {sum(1 << i for i in range(16) if w >> bin(i).count('1') & 1) for w in range(32)}
    ma = {x for x in range(65536) if all(not (x >> i & 1) or x >> (i | 1 << k) & 1 for i in range(16) for k in range(4))}
    r = random.Random(3); az = set(r.sample(range(65536), 32))
    for nom, F in (('afines', af), ('simetricas', si), ('monotonas', ma), ('azar de 32', az)):
        N = len(F); d = N / 65536; FL = sorted(F); sm = None
        G = [x for x in FL if len(cierre([y for y in FL if y != x], F, ops)) < N]  # toda semilla completa contiene G
        for e in range(5):
            S = next((S for S in itertools.combinations([x for x in FL if x not in G], e) if len(cierre(G + list(S), F, ops)) == N), None)
            if S is not None: sm = len(G) + e; break
        c = min(cota(65536, sm, t, d, A) for t in range(sm + 1, N + 1)) if sm < N else 0
        print(nom, 'N', N, 'irremplazables', len(G), 'semilla minima exacta', sm, 'log2 cota de que el azar lo haga', round(c, 1), flush=True)

def cuarto():
    "regla del cuarto: en la primera ronda (todas las parejas de s piezas) salen H nuevas; se encendera si H > s/4"
    r = np.random.default_rng(66); D = []
    for q in range(1200):
        d = float(np.exp(r.uniform(np.log(1 / 128), np.log(1 / 24)))) if q % 20 == 0 else d
        if q % 20 == 0: F = familia(r, 18, d); I = np.flatnonzero(F)
        s = int(r.uniform(.6, 1.9) / (2 * d)); S = r.choice(I, s, replace=False); en = np.zeros(1 << 18, bool); en[S] = True
        H = len({int(x) for i in range(s) for x in (S[:i] ^ S[i])[F[S[:i] ^ S[i]] & ~en[S[:i] ^ S[i]]]})
        D.append((H / s, len(crece(S.tolist(), F, int(3 / d))) >= int(3 / d)))
    D = np.array(D); print('casos', len(D), 'se encienden', D[:, 1].mean().round(3))
    for u in (0, .125, .2, .25, .3, .35, .5, 1): print(f'  umbral H/s>{u}: acierto {((D[:,0]>u)==D[:,1]).mean():.3f}')
    for a, b in ((0, .15), (.15, .25), (.25, .35), (.35, .5), (.5, 9)):
        m = (D[:, 0] > a) & (D[:, 0] <= b); print(f'  H/s en ({a},{b}]: n={m.sum()} enciende {D[m,1].mean():.3f}')
def estructura():
    "la regla del cuarto fuera de su hipotesis: familias con estructura, solo con XOR y NO o con Y,O,XOR,NO; semillas al azar"
    V = [sum(1 << i for i in range(16) if i >> k & 1) for k in range(4)]; U = 65535; r = random.Random(67)
    si = {sum(1 << i for i in range(16) if w >> bin(i).count('1') & 1) for w in range(32)}
    ma = {x for x in range(65536) if all(not (x >> i & 1) or x >> (i | 1 << k) & 1 for i in range(16) for k in range(4))}
    af = {(U * c) ^ (V[0] * (m & 1)) ^ (V[1] * (m >> 1 & 1)) ^ (V[2] * (m >> 2 & 1)) ^ (V[3] * (m >> 3)) for m in range(16) for c in (0, 1)}
    todo = lambda a, b: (U ^ a,) if a == b else (a & b, a | b, a ^ b)
    yo = lambda a, b: (a & b, a | b); solox = lambda a, b: (a ^ b,)
    for nom, F, ops in (('afines todo', af, todo), ('afines solo XOR', af, solox), ('simetricas todo', si, todo), ('simetricas Y/O', si, yo), ('monotonas Y/O', ma, yo)):
        FL = sorted(F)
        for s in (2, 3, 4, 6, 8):
            c = [0, 0, 0, 0]
            for _ in range(100):
                S = r.sample(FL, s); H = len({x for i in range(s) for j in range(i + 1) for x in ops(S[i], S[j]) if x in F and x not in S})
                c[2 * (H > s / 4) + (len(cierre(S, F, ops)) >= .5 * len(F))] += 1
            print(f'{nom:16s} s={s} dice-no/no {c[0]:3d} dice-no/si {c[1]:3d} dice-si/no {c[2]:3d} dice-si/si {c[3]:3d}')
if __name__ == '__main__': globals()[sys.argv[1]]()
