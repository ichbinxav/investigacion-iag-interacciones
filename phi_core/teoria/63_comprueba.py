"""Comprueba los teoremas de 63.md en casos pequenos. Uso: 63_comprueba.py maquinas | catalogo | azar | encoge
Mundo = tupla de N respuestas en {0..Q-1}. Maquina = arbol de n preguntas distintas; cada hoja dice una ley (mundo) o None (silencio)."""
import sys, itertools, random
from collections import Counter
def mundos(N, Q): return list(itertools.product(range(Q), repeat=N))
def maquinas():
    N, Q = 3, 2; W = mundos(N, Q); I = {w: i for i, w in enumerate(W)}
    for n in (1, 2):
        cont = Counter(); fallos = Counter()
        for p in range(N):
            resto = [[]] if n == 1 else itertools.product([x for x in range(N) if x != p], repeat=Q)
            for q in resto:
                hoja = []                                     # hoja a la que llega cada mundo
                for w in W: hoja.append(w[p] if n == 1 else w[p] * Q + w[q[w[p]]])
                for ley in itertools.product([None] + list(range(len(W))), repeat=Q ** n):
                    T = [ley[h] for h in hoja]; A = {i for i, t in enumerate(T) if t == i}; E = [i for i, t in enumerate(T) if t is not None and t != i]
                    habla = [h for h, l in enumerate(ley) if l is not None]; cuadra = [h for h in habla if hoja[ley[h]] == h]
                    cons = len(cuadra) == len(habla); im = {t for t in T if t is not None}; cont['maquinas'] += 1; cont['consistentes'] += cons
                    fallos['T1a A = {leyes de hojas que cuadran}'] += A != {ley[h] for h in cuadra}
                    fallos['T1b consistente => A = imagen'] += cons and A != im
                    fallos['T1c T(T(w)) = T(w)'] += cons and any(T[t] != t for t in im)
                    fallos['T2 alarma muda en A es muda en los enganos'] += cons and not {hoja[i] for i in E} <= {hoja[i] for i in A}
                    fallos['T3 |E| = |A|(Q^(N-n)-1), igualdad sii consistente'] += (len(E) == len(A) * (Q ** (N - n) - 1)) != cons or len(E) < len(A) * (Q ** (N - n) - 1)
                    S = [t if t is not None and T[t] == t else None for t in T]     # sello del sueno
                    fallos['T5 el sello pierde algun mundo aprendible'] += {i for i, t in enumerate(S) if t == i} != A
                    q0 = sum(t is not None and t != i for i, t in enumerate(S)); cont['sello quita enganos'] += q0 < len(E); cont['E antes'] += len(E); cont['E despues'] += q0
                    c = next((t for t in im if T[t] is not None and T[t] != t and T[T[t]] == t), None); cont['maquinas con espejismo doble (h sueña g y g sueña h)'] += c is not None
        print('n =', n, dict(cont)); print('  fallos:', dict(fallos))
def aprende(cat, N, Q, n, adapta):
    "maquina de catalogo: dice la primera ley que cuadra. Pregunta fija 0..n-1, o la que mas parte los vivos"
    A = set()
    for w in cat:
        vis = {}
        for k in range(n):
            if adapta:
                V = [c for c in cat if all(c[x] == y for x, y in vis.items())]
                x = min((x for x in range(N) if x not in vis), key=lambda x: (max(Counter(c[x] for c in V).values()), x))
            else: x = k
            vis[x] = w[x]
        if next(c for c in cat if all(c[x] == y for x, y in vis.items())) == w: A.add(w)
    return A
def catalogo():
    r = random.Random(63)
    for adapta in (False, True):
        for N, Q, n in ((4, 2, 2), (5, 2, 2), (5, 2, 3)):
            W = mundos(N, Q); c = Counter(); peor = (0, None)
            for _ in range(2500):
                cat = r.sample(W, r.randint(2, min(12, len(W) - 1))); g = r.choice([w for w in W if w not in cat]); k = r.randint(0, len(cat)); nue = cat[:k] + [g] + cat[k:]
                a, b = aprende(cat, N, Q, n, adapta), aprende(nue, N, Q, n, adapta); gana, pierde = len(b - a), len(a - b); c[gana, pierde] += 1
                if pierde > peor[0]: peor = (pierde, (cat, k, g, sorted(a - b), sorted(b - a)))
                neto = len(b) - len(a); c['neto<0'] += neto < 0; c['neto>1'] += neto > 1
            print('adapta' if adapta else 'fija', (N, Q, n), '(gana,pierde):veces', {k: v for k, v in sorted(c.items(), key=str) if v}); 
            if adapta: print('   peor:', peor)
def azar():
    "maquina con dado: el dado elige preguntas y orden del catalogo; siempre cuadra con lo visto o calla. T6: P_w(dice h) <= alcance(h)"
    r = random.Random(7); mal = 0; igual = 0; tot = 0; conf = []
    for _ in range(300):
        N, Q = 4, 2; W = mundos(N, Q); cat = r.sample(W, 8); n = r.choice((1, 2, 3)); dados = [(r.sample(range(N), n), r.sample(cat, 8)) for _ in range(24)]
        def T(d, w): return next((c for c in d[1] if all(c[x] == w[x] for x in d[0])), None)
        a = {h: sum(T(d, h) == h for d in dados) for h in cat}; conf.append(sum(a.values()) / 8 / 24)
        for w in W:
            for h, v in Counter(T(d, w) for d in dados).items():
                if h is not None and h != w: tot += 1; mal += v > a[h]; igual += v == a[h]
    print('parejas (mundo, impostora):', tot, 'violaciones:', mal, 'igualdades:', igual)
def encoge():
    "con preguntas curiosas (la que mas parte), |A| = hojas ocupadas: solo depende del conjunto. Exhaustivo: cuando una ley mas da menos frontera"
    from functools import lru_cache
    for N, n in ((3, 1), (3, 2), (4, 1), (4, 2), (4, 3)):
        W = mundos(N, 2); M = 1 << len(W); uno = [sum(1 << i for i, w in enumerate(W) if w[x]) for x in range(N)]
        @lru_cache(None)
        def hojas(S, k, vistas):
            if not S: return 0
            if k == 0: return 1
            x = min((x for x in range(N) if not vistas >> x & 1), key=lambda x: (max(bin(S & uno[x]).count('1'), bin(S & ~uno[x]).count('1')), x))
            return hojas(S & uno[x], k - 1, vistas | 1 << x) + hojas(S & ~uno[x], k - 1, vistas | 1 << x)
        F = [hojas(S, n, 0) for S in range(M)]; c = Counter(); ej = None
        for S in range(1, M):
            for i in range(len(W)):
                if not S >> i & 1:
                    d = F[S | 1 << i] - F[S]; c[d] += 1
                    if d < 0 and (ej is None or bin(S).count('1') < len(ej[0])): ej = ([W[j] for j in range(len(W)) if S >> j & 1], W[i], F[S], F[S | 1 << i])
        print('N, n =', (N, n), 'cambio de |A| al anadir una ley:', dict(sorted(c.items())), 'menor ejemplo que encoge:', ej, flush=True)
{'encoge': encoge, 'maquinas': maquinas, 'catalogo': catalogo, 'azar': azar}[sys.argv[1]]()
