"""26. Buscar la analogia en datos que YA se tienen (sin experimentos propios), con ruido y con cualquier numero de letras.
Uso: 26_analogia.py precio | fuerza | biblioteca | nodos | haz | maquina semilla"""
import sys, os, heapq, itertools as it, math, time, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def orden(eps):
    """en que orden conviene casar las letras: cada vez, la que atasca a mas episodios. Devuelve [(letra, tramos nuevos (episodio, desde, hasta) legibles con las letras ya casadas)]"""
    pos = [0] * len(eps); hechas = set(); R = [(None, [])]
    while True:
        at = {}
        for e, (_, L) in enumerate(eps):
            i = pos[e]
            while pos[e] < len(L) and L[pos[e]][0] in hechas: pos[e] += 1
            if pos[e] > i: R[-1][1].append((e, i, pos[e]))
            if pos[e] < len(L): at[L[pos[e]][0]] = at.get(L[pos[e]][0], 0) + 1
        if not at: return R
        a = max(at, key=lambda x: (at[x], -x)); hechas.add(a); R.append((a, []))
def analogias(T, i0, moore, eps, k, cuantas=1, tope=4000, haz=0):
    """eps = [(o0, [(letra, o), ...])]. Casa las letras de una en una y lee de cada episodio todo lo legible con las ya casadas.
    Error = observaciones que ninguna lectura de salidas arregla; nunca baja al anadir datos, asi que la primera completa es la mejor.
    haz > 0: en vez de eso guarda solo los 'haz' mejores por piso (coste fijo, sin garantia de que sea la mejor).
    Devuelve ([(error, h: nueva->vieja)], nodos, garantia)"""
    R = orden(eps); c0 = {}; c = nod = 0; S = []; e0 = 0
    def ve(cu, cel, o): v = cu.setdefault(cel, {}); m = max(v.values(), default=0); v[o] = v.get(o, 0) + 1; return 1 - (v[o] > m)
    for o0, _ in eps: e0 += ve(c0, i0 if moore else (i0, None), o0)
    def hijos(n):
        err, mj, _, st, h, cu = n; a, tr = R[1 - mj]
        for x in range(k):
            if x in h.values(): continue
            h2 = {**h, a: x}; s2 = list(st); u2 = {p: dict(q) for p, q in cu.items()}; e2 = err
            for e, i, j in tr:
                s = s2[e]; L = eps[e][1]
                for t in range(i, j): y = h2[L[t][0]]; q = T[s][y]; e2 += ve(u2, q if moore else (s, y), L[t][1]); s = q
                s2[e] = s
            yield e2, mj - 1, x, s2, h2, u2
    cola = [(e0, 0, 0, [i0] * len(eps), {}, c0)]; n = len(R) - 1
    if haz:
        for _ in range(n): cola = [x for q in cola for x in hijos(q)]; nod += len(cola); cola.sort(key=lambda x: x[0]); cola = cola[:haz]
        return [(q[0], q[4]) for q in cola[:cuantas]], nod, False
    while cola and nod < tope and len(S) < cuantas:
        q = heapq.heappop(cola)
        if -q[1] == n: S.append((q[0], q[4])); continue
        for x in hijos(q): c += 1; nod += 1; heapq.heappush(cola, x[:2] + (c,) + x[3:])
    return S, nod, len(S) == cuantas or not cola
def completa(h, k): l = [x for x in range(k) if x not in h.values()]; return [h[a] if a in h else l.pop(0) for a in range(k)]
# ------------------------------------------------------------------ mundos de prueba propios
def mundo(r, n, k, m):
    while True:
        T = r.integers(0, n, (n, k)); sal = r.permutation(np.arange(n) % m); v = {0}; c = [0]
        for s in c:
            for x in T[s]:
                if int(x) not in v: v.add(int(x)); c.append(int(x))
        if len(v) == n: return T.tolist(), sal.tolist()
def datos(r, T, sal, k, m, L, ru=0., nm=2):
    E = []; f = lambda s: int(sal[s]) if r.random() >= ru else int(r.integers(nm))
    for _ in range(m):
        s = 0; e = []; o = f(0)
        for a in r.integers(0, k, L): s = T[s][a]; e.append((int(a), f(s)))
        E.append((o, e))
    return E
def corre(T, s, w):
    R = [s]
    for a in w: s = T[s][a]; R.append(s)
    return R
def precio(k=5, n=5, m=2, L=8, mundos=12):
    "antes de tocar B: Sum_g (1-p_g)^e. Despues: analogias falsas que de verdad sobreviven"
    r = np.random.default_rng(1); P = list(it.permutations(range(k))); Es = [1, 2, 3, 5, 8]; pre = np.zeros(5); med = np.zeros(5); viol = 0
    for _ in range(mundos):
        T, sal = mundo(r, n, k, m); mal = []
        for g in P:                                   # falsa = alguna palabra desmiente que la salida sea funcion del estado de A
            v = {(0, 0)}; c = [(0, 0)]; f = {}; falsa = False
            for s, t in c:
                falsa |= f.setdefault(s, sal[t]) != sal[t]
                for a in range(k):
                    z = (T[s][a], T[t][g[a]])
                    if z not in v: v.add(z); c.append(z)
            if falsa: mal.append(g)
        def desmiente(ws, g):
            f = {}; return any(f.setdefault(s, sal[t]) != sal[t] for w in ws for s, t in zip(corre(T, 0, w), corre(T, 0, [g[a] for a in w])))
        W = r.integers(0, k, (150, L)).tolist(); p = np.array([np.mean([desmiente([w], g) for w in W]) for g in mal]) if mal else np.zeros(0)
        x = np.array([((1 - p) ** e).sum() for e in Es]); y = np.array([np.mean([sum(not desmiente(r.integers(0, k, (e, L)).tolist(), g) for g in mal) for _ in range(6)]) for e in Es]); pre += x; med += y
    print('episodios          ', Es); print('falsas previstas <=', (pre / mundos).round(2)); print('falsas medidas     ', (med / mundos).round(2))
def nodos(HAZ=0):
    r = np.random.default_rng(2)
    for k in (4, 6, 8, 10, 12):
        for ru in (0., .05):
            if ru and not HAZ and k > 8: continue
            R = []
            for _ in range(8):
                T, sal = mundo(r, 6, k, 3); p = r.permutation(k); B = [[f[p[u]] for u in range(k)] for f in T]; t = time.perf_counter(); S, nod, ok = analogias(T, 0, True, datos(r, B, sal, k, 8, 12, ru, 3), k, 1, 4000, HAZ); dt = time.perf_counter() - t
                if not S: R.append((nod, 0., dt)); continue
                h = completa(S[0][1], k); C = [[f[h[u]] for u in range(k)] for f in T]; W = r.integers(0, k, (100, 12)).tolist(); R.append((nod, np.mean([np.array([sal[s] for s in corre(B, 0, w)]) == np.array([sal[s] for s in corre(C, 0, w)]) for w in W]), dt))
            R = np.array(R); print(f'letras {k:2d} ruido {ru:.2f} | k! = {math.factorial(k)} | nodos mediana {np.median(R[:, 0]):.0f} max {R[:, 0].max():.0f} | acierto {R[:, 1].mean():.3f} | s {R[:, 2].mean():.3f}', flush=True)
def fuerza():
    "la mejor analogia contra probar las k! con ruido: el error minimo tiene que coincidir siempre"
    r = np.random.default_rng(3); n = 0
    for i in range(60):
        k = 4 + i % 2; T, _ = mundo(r, 4, k, 2); T2, sal = mundo(r, 4, k, 2); D = datos(r, T if i % 3 else T2, sal, k, 5, 8, .1); S, _, ok = analogias(T, 0, True, D, k, 1, 10 ** 6); m = 99
        for p in it.permutations(range(k)):
            f = {}
            for o0, L in D:
                for s, o in zip(corre(T, 0, [p[a] for a, _ in L]), [o0] + [o for _, o in L]): f.setdefault(s, []).append(o)
            m = min(m, sum(len(v) - max(v.count(x) for x in v) for v in f.values()))
        assert ok and S[0][0] == m; n += 1
    print('casos', n, 'discrepancias 0')
def biblioteca(k=7, n=6, m=3, vidas=12):
    "sin reloj: 6 mundos viejos, uno es el nuevo disfrazado, ruido 5%. Elige fuente por menor error y predice con ella"
    r = np.random.default_rng(4)
    for e in (2, 4, 8, 16):
        a = []; fu = []; er = []
        for _ in range(vidas):
            LIB = [mundo(r, n, k, m) for _ in range(6)]; i = int(r.integers(6)); T, sal = LIB[i]; p = r.permutation(k); q = r.permutation(m); B = [[f[p[u]] for u in range(k)] for f in T]; sB = [int(q[x]) for x in sal]
            D = datos(r, B, sB, k, e, 12, .05, m); R = sorted((analogias(t, 0, True, D, k, 1, haz=40)[0][0] + (j,) for j, (t, _) in enumerate(LIB)), key=lambda x: x[0]); err, h, j = R[0]; er.append((min(x[0] for x in R if x[2] == i), min(x[0] for x in R if x[2] != i)))
            h = completa(h, k); f = {}
            for o0, L in D:
                for s, o in zip(corre(LIB[j][0], 0, [h[u] for u, _ in L]), [o0] + [o for _, o in L]): f.setdefault(s, []).append(o)
            f = {s: max(set(v), key=v.count) for s, v in f.items()}; W = r.integers(0, k, (60, 12)).tolist(); fu.append(j == i)
            a.append(np.mean([f.get(s, 0) == sB[t] for w in W for s, t in zip(corre(LIB[j][0], 0, [h[u] for u in w])[1:], corre(B, 0, w)[1:])]))
        print(f'episodios {e:2d} ({12 * e} pasos) | fuente correcta {np.mean(fu):.2f} | acierto {np.mean(a):.3f} | error de la buena {np.mean([x[0] for x in er]):.1f}, de la mejor ajena {np.mean([x[1] for x in er]):.1f}', flush=True)
# ------------------------------------------------------------------ enchufe en el lenguaje 'automatas' (sin tocar su archivo)
def con_analogia():
    from lenguajes.automatas import Automatas, _Cod
    class A(Automatas):
        nombre = 'automatas'
        def ajusta(s, E, forma, memoria, seg):
            E2 = [e for e in E if len(e) > 1]; lib = memoria.get('maquinas', [])
            if not E2 or not lib: return super().ajusta(E, forma, memoria, seg)
            cod = _Cod(E2, forma); U = cod.U; n = sum(len(e) for e in E2); D = [(e[0][1], [(int(cod.sim(u)), o) for u, o in e[1:]]) for e in E2]; C = []; fin = time.perf_counter() + .3 * seg
            for T, i0, moore, k in lib:
                if k != U or U <= 4 or time.perf_counter() > fin: continue        # con 4 letras o menos ya lo prueba todo
                for err, h in analogias(T.tolist(), i0, moore, D, U, 1, haz=40)[0]: C.append((err, len(C), (T[:, completa(h, U)], i0, moore, U)))
            m2 = {**memoria, 'maquinas': [c[2] for c in sorted(C, key=lambda c: c[:2])[:3]] + list(lib)}
            R = super().ajusta(E, forma, m2, seg); memoria.update({q: v for q, v in m2.items() if q != 'maquinas'}); return R
    return Automatas, A
def maquina(sem, eps=(8,)):
    Aut, Ana = con_analogia(); r = np.random.default_rng(sem); k, n, m = 7, 6, 3; forma = {'entrada': [(0, k - 1, True)], 'salida': ['entero']}
    LIB = [mundo(r, n, k, m) for _ in range(6)]; Ts = [(np.array(T), 0, True, k) for T, _ in LIB]; p = r.permutation(k); q = r.permutation(m); T, sal = LIB[int(r.integers(6))]; B = [[f[p[u]] for u in range(k)] for f in T]; sB = [int(q[x]) for x in sal]; ajeno = [t for t in Ts if t[0].tolist() != T]
    W = datos(r, B, sB, k, 40, 12); 
    for e in eps:
        H = [[(None, (o0,))] + [((a,), (o,)) for a, o in L] for o0, L in datos(r, B, sB, k, e, 12, .05, m)]; fila = []
        for cl, lib in ((Aut, Ts), (Ana, Ts), (Ana, ajeno)):
            M = cl().ajusta(H, forma, {'maquinas': list(lib)}, 1.5)[0]; ok = []
            for o0, L in W:
                z = M.inicia((o0,))
                for a, o in L: ok.append(M.predice(z, (a,))[0] == o); z = M.avanza(z, (a,), (o,))
            fila.append(round(float(np.mean(ok)), 3)); print('   parcial, semilla', sem, 'episodios', e, fila, flush=True)
        print('semilla', sem, 'episodios', e, '| memoria de hoy, con analogia, analogia con biblioteca ajena:', fila, flush=True)
if __name__ == '__main__': {'precio': precio, 'biblioteca': biblioteca, 'fuerza': fuerza, 'nodos': nodos, 'haz': lambda: nodos(40), 'maquina': lambda: maquina(int(sys.argv[2]))}[sys.argv[1]]()
