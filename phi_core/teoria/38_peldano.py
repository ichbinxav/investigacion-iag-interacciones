"""38. Teorema del peldano. Uso: 38_peldano.py exhaustivo | aprende
Paso = (ini[a]->estado, nxt[p][c], lam[p][c], fin[p]); escribe len(z) letras y una mas al final."""
import sys, itertools, random, time
def paso(M, a, z):
    ini, nxt, lam, fin = M; p = ini[a]; o = []
    for c in z: o.append(lam[p][c]); p = nxt[p][c]
    o.append(fin[p]); return tuple(o)
def pliega(M, x):
    z = ()
    for a in x: z = paso(M, a, z)
    return z
# DFA parcial: (lista de dict letra->estado, conjunto de aceptadores), inicial 0
def acepta(D, z):
    e = 0
    for c in z:
        e = D[0][e].get(c)
        if e is None: return False
    return e in D[1]
def exacta(M, D):
    """R \\ {vacia} == union_a paso_a(R), decidido con todos los tamanos a la vez (subconjuntos)."""
    ini, nxt, lam, fin = M; T, F = D
    if 0 not in F: return False
    S0 = (frozenset((0, p) for p in ini), 0); vis = {S0}; cola = [S0]
    while cola:
        S, e = cola.pop(); sal = {}; ult = set()
        for it in S:
            if it == 'fin': continue
            r, p = it
            if r in F: ult.add(fin[p])
            for c, r2 in T[r].items(): sal.setdefault(lam[p][c], set()).add((r2, nxt[p][c]))
        for g in set(sal) | ult | (set(T[e]) if e is not None else set()):
            S2 = frozenset(sal.get(g, set()) | ({'fin'} if g in ult else set()))
            e2 = T[e].get(g) if e is not None else None
            if ('fin' in S2) != (e2 is not None and e2 in F): return False
            if (S2, e2) not in vis: vis.add((S2, e2)); cola.append((S2, e2))
    return True
def aprende_imagen(M, q, m, k):
    """Adivina R mirando salidas del propio programa (no cuesta observaciones); 'exacta' lo demuestra o lo tira."""
    niv = [{()}]
    for _ in range(m): niv.append({paso(M, a, z) for z in niv[-1] for a in range(q)})
    pre = {z[:i] for L in niv for z in L for i in range(len(z) + 1)}; todo = set().union(*niv)
    cols = [w for l in range(k + 1) for w in itertools.product(range(q), repeat=l)]
    firma = lambda u: tuple((u + w in todo, u + w in pre) for w in cols)
    ids = {firma(()): 0}; rep = [()]; T = []; i = 0
    while i < len(rep):
        u = rep[i]; d = {}
        if len(u) + 1 + k > m: return None
        for c in range(q):
            v = u + (c,)
            if v in pre:
                f = firma(v)
                if f not in ids: ids[f] = len(rep); rep.append(v)
                d[c] = ids[f]
        T.append(d); i += 1
    return T, {j for j, u in enumerate(rep) if u in todo}
def certifica(M, q):
    for k in (1, 2, 3):
        D = aprende_imagen(M, q, k + 6 if q < 3 else k + 5, k)
        if D and exacta(M, D): return D
    return None
def maquinas(s, G, S):
    for nx in itertools.product(range(s), repeat=s * G):
        for la in itertools.product(range(G), repeat=s * G):
            for fi in itertools.product(range(G), repeat=s):
                for ini in itertools.product(range(s), repeat=S):
                    if ini[0]: continue
                    yield ini, [nx[i*G:i*G+G] for i in range(s)], [la[i*G:i*G+G] for i in range(s)], fi
def primera(M, W, q, D, tope):
    """menor tamano con desacuerdo: menor |z|+1, z en R (R exacta)."""
    niv = {((), 0)}
    for n in range(tope):
        for z, e in niv:
            if e in D[1] and any(paso(M, a, z) != paso(W, a, z) for a in range(q)): return n + 1
        niv = {(z + (c,), e2) for z, e in niv for c, e2 in D[0][e].items()}
    return None
def aprende(datos, s, q):
    """busqueda con vuelta atras: menor paso de s estados que explica (z, a)->salida; numeracion por primer uso"""
    ini = {}; nx = {}; la = {}; fi = {}; datos = sorted(datos, key=lambda t: len(t[0]))
    def rec(i, j, p, usados):
        if i == len(datos): return True
        z, a, o = datos[i]
        if j < 0:
            if a in ini: return rec(i, 0, ini[a], usados)
            for t in range(min(usados + 1, s)):
                ini[a] = t
                if rec(i, 0, t, max(usados, t + 1)): return True
                del ini[a]
            return False
        if j == len(z):
            if p in fi: return fi[p] == o[j] and rec(i + 1, -1, 0, usados)
            fi[p] = o[j]
            if rec(i + 1, -1, 0, usados): return True
            del fi[p]; return False
        k = (p, z[j]); puse = k not in la
        if puse: la[k] = o[j]
        elif la[k] != o[j]: return False
        if k in nx: ok = rec(i, j + 1, nx[k], usados)
        else:
            ok = False
            for t in range(min(usados + 1, s)):
                nx[k] = t
                if rec(i, j + 1, t, max(usados, t + 1)): ok = True; break
                del nx[k]
        if not ok and puse: del la[k]
        return ok
    if not rec(0, -1, 0, 0): return None
    return ([ini.get(a, 0) for a in range(q)], [[nx.get((p, c), 0) for c in range(q)] for p in range(s)],
            [[la.get((p, c), 0) for c in range(q)] for p in range(s)], [fi.get(p, 0) for p in range(s)])
if __name__ == '__main__' and sys.argv[1] == 'exhaustivo':
    # G=2. S=1 o 2 letras de entrada. h con s=1,2; mundo con K=1,2 (S=1: tambien K=3 por muestreo)
    t0 = time.time()
    for S in (1, 2):
        Ws = {K: list(maquinas(K, 2, S)) for K in (1, 2)}; vist = {}; sin = 0
        for s in (1, 2):
            for M in Ws[s]:
                q = S; D = None
                for k in (1, 2, 3):
                    # imagen con S letras de entrada y 2 de escritura
                    niv = [{()}]
                    for _ in range(k + 6): niv.append({paso(M, a, z) for z in niv[-1] for a in range(S)})
                    pre = {z[:i] for L in niv for z in L for i in range(len(z)+1)}; todo = set().union(*niv)
                    cols = [w for l in range(k+1) for w in itertools.product((0, 1), repeat=l)]
                    firma = lambda u: tuple((u+w in todo, u+w in pre) for w in cols)
                    ids = {firma(()): 0}; rep = [()]; T = []; i = 0; mal = False
                    while i < len(rep):
                        u = rep[i]; d = {}
                        if len(u)+1+k > k+6: mal = True; break
                        for c in (0, 1):
                            if u+(c,) in pre:
                                f = firma(u+(c,))
                                if f not in ids: ids[f] = len(rep); rep.append(u+(c,))
                                d[c] = ids[f]
                        T.append(d); i += 1
                    if mal: continue
                    X = (T, {j for j, u in enumerate(rep) if u in todo})
                    if exacta(M, X): D = X; break
                if D is None: sin += 1; continue
                r = len(D[0])
                for K in (1, 2):
                    if time.time() - t0 > 34: break
                    N = r * (K + s); b = vist.setdefault((s, K, r), [N, 0, 0, 0])
                    L = Ws[K] if len(Ws[K]) * S < 3000 and s * K < 4 else random.Random(1).sample(Ws[K], 40)
                    for W in L:
                        n = primera(M, W, S, D, min(N + 3, 14)); b[2] += 1
                        if n: b[1] = max(b[1], n); b[3] += n > N
        print('letras entrada', S, 'programas sin imagen certificada', sin)
        for k in sorted(vist): print('  s,K,r', k, 'cota %d  peor real %d  pares %d  violaciones %d' % tuple(vist[k]))
    print('seg', round(time.time() - t0, 1))
if __name__ == '__main__' and sys.argv[1] == 'aprende':
    ac = lambda f: (lambda x: tuple(f(x[:i+1]) for i in range(len(x))))
    MU = {'ordena': lambda x: tuple(sorted(x)), 'ordena al reves': lambda x: tuple(sorted(x))[::-1], 'invierte': lambda x: tuple(x)[::-1],
          'maximo hasta aqui': ac(max), 'suma modulo q': None}
    R = random.Random(0)
    for q in (2, 3):
        for nom, f in MU.items():
            g = f or ac(lambda y: sum(y) % q); t0 = time.time(); obs = {}
            def mira(x):
                x = tuple(x)
                if x not in obs: obs[x] = g(x)
                return obs[x]
            h = None
            for n in range(1, 5):
                for x in itertools.product(range(q), repeat=n): mira(x)
                d = list({(obs.get(x[:-1], ()), x[-1], o) for x, o in obs.items()})
                for s in range(1, 7):
                    h = aprende(d, s, q)
                    if h: break
                    if time.time() - t0 > 6: break
                if not h: break
                D = certifica(h, q)
                if D is None: continue
                r = len(D[0]); K = s; N = r * (K + s); ant = len(obs); rep = {(): ()}; niv = {(): ()}; falla = None; tot = 0
                for l in range(N):          # examen dirigido: un representante por cada z de R
                    sig = {}
                    for z, x in niv.items():
                        for a in range(q):
                            o = mira(x + (a,)); tot += 1
                            if o != paso(h, a, z): falla = l + 1; break
                            sig.setdefault(o, x + (a,))
                        if falla or len(obs) > 6000: break
                    if falla or len(obs) > 6000: break
                    niv = sig
                if falla: continue
                break
            if not h: print(q, nom, 'NO: sin paso pequeno', round(time.time()-t0, 1)); continue
            if D is None: print(q, nom, 'ley de', s, 'estados SIN certificado', round(time.time()-t0, 1)); continue
            gr = [[R.randrange(q) for _ in range(60)] for _ in range(200)]
            print(q, nom, '| tamanos para aprender', n, '| s', s, 'r', r, 'N', N, '| completo', len(obs) <= 6000, '| observaciones', len(obs),
                  '| todas serian', sum(q**i for i in range(1, N+1)), '| aciertos a tamano 60: %d/200' % sum(pliega(h, x) == g(x) for x in gr), '| seg', round(time.time()-t0, 1))
if __name__ == '__main__' and sys.argv[1] == 'tarde':
    # entrada de una sola letra: cuanto pueden tardar en separarse dos programas pequenos (sin pedir imagen certificada)
    t0 = time.time(); R = random.Random(3); TOPE = 48
    for s, G, m in ((1, 2, None), (2, 2, None), (3, 2, 9000), (2, 3, 9000)):
        if m is None: L = list(maquinas(s, G, 1))
        else: L = [([0], [[R.randrange(s) for _ in range(G)] for _ in range(s)], [[R.randrange(G) for _ in range(G)] for _ in range(s)], [R.randrange(G) for _ in range(s)]) for _ in range(m)]
        tr = []
        for M in L:
            z = (); t = []
            for _ in range(TOPE): z = paso(M, 0, z); t.append(z)
            tr.append((t, M))
        tr.sort(key=lambda t: t[0]); peor = 0
        for (a, A), (b, B) in zip(tr, tr[1:]):
            n = next((i + 1 for i in range(TOPE) if a[i] != b[i]), 0)
            if n > peor: peor, par = n, (A, B)
        print('estados', s, 'letras', G, 'programas', len(L), 'primer desacuerdo mas tardio', peor, par, 'seg', round(time.time() - t0, 1), flush=True)
if __name__ == '__main__' and sys.argv[1] == 'cola':
    # construccion del teorema 2: una maquina de cola de fases (saca 1, mete hasta m-1) como paso de una sola pasada, entrada de una letra
    def transductor(regla, q0, m):
        # celda 0 = fase; celda = letra de la cola, '.', o (control, letra o '.', pendientes por meter)
        def T(z):
            if not z: return (('fase', 1),)
            f = z[0][1]; o = [('fase', (f + 1) % m)]; lleva = None; ctl = (q0, ())
            for c in z[1:]:
                viva, letra, cc = c
                if cc: ctl = cc
                if f == 0 and viva and lleva is None: lleva = letra; viva = False
                o.append((viva, letra, None))
            q, pend = ctl
            if f == 0: q, pend = regla(q, lleva)
            if f and pend: o.append((True, pend[0], (q, pend[1:])))
            else: o.append((False, '.', (q, pend)))
            return tuple(o)
        return T
    R = random.Random(0); mal = 0; pasos = 0
    for _ in range(200):
        tab = {(q, a): (R.randrange(3), tuple(R.choice('xy') for _ in range(R.randrange(4)))) for q in range(3) for a in ('x', 'y', None)}
        regla = lambda q, a: tab[q, a]; T = transductor(regla, 0, 4); z = (); q = 0; cola = []
        for t in range(120):
            z = T(z)
            if t and t % 4 == 0:      # el paso t+1 leyo fase 0 cuando t%4==0
                a = cola.pop(0) if cola else None; q, p = regla(q, a); cola += p
            if t % 4 == 3 and t > 4:
                pasos += 1; mal += [c[1] for c in z[1:] if c[0]] != cola or z[-1][2][0] != q
    print('maquinas de cola 200, configuraciones comparadas', pasos, 'fallos', mal)
