"""python 48_comprueba.py certificados | cota | quien | alarma | paseo | phi | phi_mas (elige|azar) (0..3) (vigila|no) | phi_auto"""
import sys, os, random, itertools as it, importlib.util
D = os.path.dirname(os.path.abspath(__file__))
def carga(f, n):
    s = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
A = carga(os.path.join(D, '48_apuesta.py'), 'ap48')
def inv(p): q = [0] * len(p); [q.__setitem__(y, x) for x, y in enumerate(p)]; return tuple(q)
def parejas(L, sola):
    if not L: yield []; return
    a, R = L[0], L[1:]
    if sola: yield from ([(a, a)] + m for m in parejas(R, sola))
    for b in R: yield from ([(a, b)] + m for m in parejas([c for c in R if c != b], sola))
def certificados():
    "mundo en que ningun mando hace nada: menos flechas que hay que ver para estar seguro, a lo bruto, contra la formula"
    for n, k in ((3, 2), (4, 2), (5, 2), (3, 4), (4, 3), (4, 4)):
        P = list(it.permutations(range(n))); I = tuple(range(n)); r = {}
        for clase in ('permutacion', 'sola', 'dos', 'sabida'):
            if k % 2 and clase in ('dos', 'sabida'): continue
            dif = set()
            if clase == 'permutacion': dif = {sum(1 << x for x in range(n) if p[x] != x) << n * a for p in P[1:] for a in range(k)}
            else:
                for m in ([[(i, i + 1) for i in range(0, k, 2)]] if clase == 'sabida' else parejas(list(range(k)), clase == 'sola')):
                    for a, b in m:                       # basta cambiar una pareja: las demas siguen quietas
                        for p in P[1:]:
                            if a == b and inv(p) != p: continue
                            d = sum(1 << x for x in range(n) if p[x] != x); dif.add(d << n * a | d << n * b)
            dif = [d for d in dif if not any(e != d and e & d == e for e in dif)]
            r[clase] = min(bin(s).count('1') for s in range(1 << n * k) if all(s & d for d in dif))
        print(n, k, 'de', n * k, r, '| formulas: permutacion/sola', (n - 1) * k, 'sabida', (n - 1) * k // 2, 'dos >=', n * k - n - k * (k - 1) // 2, flush=True)
def errores(T, k, orden):
    p = A.Apuesta(); nada = 0; mal = {b: 0 for b in range(k)}; pasos = []
    for y, b in orden:
        x, c, a = p.elige(y, b); pasos.append((y, b, c, x != T[b][y], {q for q, _ in p.expertos(y, b)})); p.mira(y, b, T[b][y])
    return pasos
def cota():
    "teorema 4, cada sumando por separado y para TODA pareja sigma"
    R = random.Random(48); N = 0; ap = [0, 0]
    def prueba(T, n, k, orden, S):
        nonlocal N
        P = errores(T, k, orden)
        for m in S:
            s = {}; [s.update({a: b, b: a}) for a, b in m]; g = {(y, b) for b in range(k) for y in range(n) if T[s[b]][T[b][y]] == y}; Dd = n * k - len(g); So = sum(s[b] == b and T[b][y] == y for y, b in g)
            dorm = sum(e for y, b, c, e, X in P if s[b] not in X); assert 2 * dorm <= n * k + Dd + So, (T, orden, m)
            for b in range(k):
                Eb = sum(any(T[s[b]][x] == y and T[b][y] != x for x in range(n)) for y in range(n)); w = sum(e for y, q, c, e, X in P if q == b and s[b] in X)
                assert w <= k * (Eb + 1), (T, orden, m); ap[0] = max(ap[0], w / (k * (Eb + 1)))
            ap[1] = max(ap[1], 2 * dorm / (n * k + Dd + So)); N += 1
    S = list(parejas([0, 1], True)); F = list(it.product(range(2), repeat=2))
    for T in it.product(F, repeat=2):
        for o in it.permutations([(y, b) for y in range(2) for b in range(2)]): prueba(T, 2, 2, o, S)
    F = list(it.product(range(3), repeat=3)); base = [(y, b) for y in range(3) for b in range(2)]
    for T in it.product(F, repeat=2):
        for _ in range(12): o = base[:]; R.shuffle(o); prueba(T, 3, 2, o, S)
    for _ in range(1500):
        n, k = R.choice(((6, 3), (8, 4), (12, 4))); T = []
        for b in range(k): T.append(list(inv(T[-1])) if b % 2 else R.sample(range(n), n))
        for _ in range(R.choice((0, 0, 1, 3, 10))): T[R.randrange(k)][R.randrange(n)] = R.randrange(n)
        o = [(y, b) for y in range(n) for b in range(k)]; R.shuffle(o); prueba(T, n, k, o, list(parejas(list(range(k)), True)))
    print('comprobaciones', N, 'fallos 0. Lo mas cerca de la cota: despierto %.2f dormido %.2f' % tuple(ap))
def mundo(R, n, k, tipo, roto=0.):
    T = []
    for b in range(k):
        if tipo == 'pares': T.append(list(inv(T[-1])) if b % 2 else R.sample(range(n), n))
        elif tipo == 'permutaciones': T.append(R.sample(range(n), n))
        elif tipo == 'sin vuelta': T.append([R.randrange(n) for _ in range(n)])
        elif tipo == 'muertos': T.append(list(range(n)) if b > 1 else [(y + 1 - 2 * b) % n for y in range(n)])
    for t in T:
        for y in range(n):
            if R.random() < roto: t[y] = R.randrange(n)
    q = list(range(k)); R.shuffle(q); return [T[i] for i in q]
def paseo():
    "errores totales de prediccion en un paseo al azar de 4000 pasos, 60 estados y 6 mandos; media de 10 mundos"
    n, k = 60, 6
    for tipo, roto in (('pares', 0), ('pares', .02), ('pares', .05), ('pares', .2), ('permutaciones', 0), ('sin vuelta', 0), ('muertos', 0)):
        r = []
        for sem in range(10):
            R = random.Random(sem); T = mundo(R, n, k, tipo, roto); p = A.Apuesta(); y = 0; e = [0, 0]
            for _ in range(4000):
                b = R.randrange(k); x, c, a = p.elige(y, b); z = T[b][y]; e[0] += x != z; e[1] += (c != 'vista') and y != z; p.mira(y, b, z); y = z
            r.append((*e, len(p.v)))
        m = [sum(q) / 10 for q in zip(*r)]; print('%-14s roto %.2f | apostando %.1f  tabla sola %.1f  flechas vistas %.1f | mundos en que apostar gana: %d, pierde: %d' % (tipo, roto, *m, sum(q[0] < q[1] for q in r), sum(q[0] > q[1] for q in r)), flush=True)
class U:
    tol = 0
    def __init__(s, T): s.T = T; s.forma = dict(entrada=[(0, len(T) - 1, True)], salida=['entero']); s.y = 0
    def reset(s): s.y = 0; return (0,)
    def step(s, u): s.y = s.T[u[0]][s.y]; return (s.y,)
    def limpio(s, u): return (s.T[u[0]][s.y],)
def phi(con_auto=False):
    N = carga(os.path.join(D, '..', 'nucleo.py'), 'nucleo48'); au = carga(os.path.join(D, '..', 'lenguajes', 'automatas.py'), 'auto48').LENGUAJES if con_auto else []
    for tipo, roto in (('pares', 0), ('pares', .1), ('sin vuelta', 0)):
        for nom, L in ([('automatas', au), ('automatas+vuelta', au + [A.Vuelta()])] if con_auto else [('tabla', [A.Vuelta(False)]), ('vuelta', [A.Vuelta()])]):
            for obs in ((150,) if con_auto else (75, 150, 300)):
                r = [N.examina(U(mundo(random.Random(sem), 30, 4, tipo, roto)), N.PhiCore(L, semilla=sem, seg=.5), n=obs) for sem in range(1 if con_auto else 10)]
                print('%-11s roto %.1f obs %d %-17s acierto %.3f fiable %d/%d' % (tipo, roto, obs, nom, sum(q['acierto'] for q in r) / len(r), sum(q['estado'] == 'fiable' for q in r), len(r)), r[0]['lenguaje'], flush=True)
def phi_mas(elige=True, cuales=(0, 1, 2, 3), vigila=True):
    "misma prueba con 60 semillas NUEVAS (100-159) y 300 o 150 observaciones; diferencia emparejada vuelta - tabla"
    N = carga(os.path.join(D, '..', 'nucleo.py'), 'nucleo48')
    for tipo, roto in [(('pares', 0), ('pares', .1), ('sin vuelta', 0), ('permutaciones', 0))[i] for i in cuales]:
        for obs in (150, 300):
            r = [[N.examina(U(mundo(random.Random(sem), 30, 4, tipo, roto)), N.PhiCore([A.Vuelta(c)], semilla=sem, seg=.5, elige=elige, vigila=vigila), n=obs)['acierto'] for c in (False, True)] for sem in range(100, 160)]
            d = [b - a for a, b in r]; m = sum(d) / 60; print('%-13s roto %.1f obs %d tabla %.3f vuelta %.3f dif %+.3f +- %.3f (error tipico)' % (tipo, roto, obs, sum(a for a, _ in r) / 60, sum(b for _, b in r) / 60, m, (sum((x - m) ** 2 for x in d) / 59 / 60) ** .5), flush=True)
def alarma():
    "vigilar solo donde la ley dice que sabe (flecha ya vista). 40 mundos de pares (semillas 200-239), 300 observaciones, quietos o que cambian enteros en la 151"
    N = carga(os.path.join(D, '..', 'nucleo.py'), 'nucleo48')
    class Prudente(N.PhiCore):
        def _vigila(s, u, o):
            if s.estado == 'fiable' and s.ley.p.elige(s.zs[0], u)[1] != 'vista': return
            super()._vigila(u, o)
    class Cambia(U):
        def __init__(s, T, T2, c): super().__init__(T); s.T2, s.c, s.i = T2, c, 0
        def reset(s): s.i += 1; return super().reset()
        def step(s, u):
            s.i += 1
            if s.i == s.c: s.T = s.T2
            return super().step(u)
    for cambia in (False, True):
        for nom, K in (('nucleo', N.PhiCore), ('prudente', Prudente)):
            fal = det = 0; ac = []; ret = []
            for sem in range(200, 240):
                R = random.Random(sem); w = Cambia(mundo(R, 30, 4, 'pares'), mundo(R, 30, 4, 'pares'), 151 if cambia else 10 ** 9); r = N.examina(w, K([A.Vuelta()], semilla=sem, seg=.5), n=300); a = r['avisos']
                f = [x for x in a if not cambia or x < 151]; d = [x for x in a if cambia and x >= 151]; fal += bool(f); det += bool(d); ac.append(r['acierto']); ret += [d[0] - 150] if d else []
            print('cambia' if cambia else 'quieto', '%-9s mundos con falsa alarma %d/40' % (nom, fal), 'avisa tras el cambio %d/40, retraso medio %s' % (det, round(sum(ret) / max(1, len(ret)), 1)) if cambia else '', 'acierto final %.3f' % (sum(ac) / 40), flush=True)
def quien():
    "teorema 3: averiguar quien deshace a quien viendo todo desde puntos al azar, y luego una flecha por pareja"
    for n, k in ((100, 6), (1000, 6), (1000, 20)):
        r = []
        for sem in range(10):
            R = random.Random(sem); T = mundo(R, n, k, 'pares'); v = set(); viva = {(a, b) for a in range(k) for b in range(k) if a != b}; m = 0
            while len(viva) > k:
                x = R.randrange(n); m += 1
                for a in range(k):
                    v.add((x, a)); y = T[a][x]
                    for b in range(k): v.add((y, b)); viva -= {(a, b)} if T[b][y] != x else set()
            for a, b in viva:
                assert all(T[b][T[a][x]] == x for x in range(n))
                if a < b: v |= {(x, a) for x in range(n) if (x, a) not in v and (T[a][x], b) not in v}
            r.append((len(v), m))
        print('n %d k %d: flechas %.1f de %d (mitad %d); puntos %.1f' % (n, k, sum(q[0] for q in r) / 10, n * k, n * k // 2, sum(q[1] for q in r) / 10), flush=True)
if __name__ == '__main__': {'certificados': certificados, 'cota': cota, 'paseo': paseo, 'phi': phi, 'alarma': alarma, 'quien': quien, 'phi_mas': lambda: phi_mas(sys.argv[2] == 'elige', [int(sys.argv[3])], sys.argv[4] == 'vigila'), 'phi_auto': lambda: phi(True)}[sys.argv[1]]()
