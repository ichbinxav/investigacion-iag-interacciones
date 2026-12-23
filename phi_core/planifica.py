"""PLANIFICA: usar la ley aprendida para conseguir algo, no solo para predecir. Vale para cualquier modelo del contrato, entero o real.
 planifica(modelo, estado, forma, meta, horizonte, segundos) -> entradas.   actua(mundo, maquina, meta, pasos) -> que paso
 meta(salida) -> coste >= 0; 0 = conseguido. 'segundos' es tiempo de procesador.
 1 arbol: anchura sin repetir estados (optimo si el espacio cabe); si no cabe, primero lo que parece mas cerca de la meta
 2 rondas: muestreo que se concentra en los mejores planes (entropia cruzada), si hay mandos reales o demasiadas entradas
 3 al actuar: replanifica, corrige la ley con lo que acaba de vivir. Si la maquina no se fia, lleva a la vez sus tres mejores leyes, sigue en cada paso a la que mejor acierta y vuelve a pensar"""
import copy, heapq, itertools, marshal, math, time
import numpy as np
MAXU = 64                                              # entradas distintas que se prueban una a una
reloj = time.process_time
NUEVA = itertools.count()
def _liso(z, n=0):
    "cualquier estado, hecho tuplas y numeros"
    if z is None or isinstance(z, (bool, int, float, str, bytes)): return z
    if n > 8: raise ValueError
    if isinstance(z, np.generic): return z.item()
    if isinstance(z, np.ndarray): return z.shape, z.tobytes() if z.dtype != object else _liso(z.tolist(), n + 1)
    if isinstance(z, (tuple, list)): return tuple(_liso(x, n + 1) for x in z)
    if isinstance(z, dict): return tuple(sorted((repr(_liso(k, n + 1)), _liso(v, n + 1)) for k, v in z.items()))
    if isinstance(z, (set, frozenset)): return tuple(sorted(repr(_liso(x, n + 1)) for x in z))
    return type(z).__name__, _liso({**{k: getattr(z, k) for k in getattr(z, '__slots__', ()) if hasattr(z, k)}, **getattr(z, '__dict__', {})}, n + 1)
def clave(z):
    "huella de un estado, sea lo que sea. Si no hay manera, una distinta cada vez (no se reconocen repetidos)"
    try: return marshal.dumps(z, 2)
    except Exception: pass
    try: return marshal.dumps(_liso(z), 2)
    except Exception: return ('?', next(NUEVA))
def _plano(z, v):
    "numeros sueltos de un estado (None si hay algo que no es numero)"
    if isinstance(z, (int, float, np.number)): v.append(float(z)); return v
    if isinstance(z, np.ndarray): v.extend(map(float, z.ravel())); return v
    if isinstance(z, (tuple, list)):
        for x in z:
            if _plano(x, v) is None: return None
        return v
    return None
def _coste(meta, o):
    try: c = float(meta(o))
    except Exception: return 1e9
    return min(1e9, max(0., c)) if c == c else 1e9
def _azar(r, forma): return tuple(int(r.integers(a, b + 1)) if e else float(r.uniform(a, b)) for a, b, e in forma['entrada'])
class Sim:
    """imagina con una ley. Guarda lo vivido y corrige con ello.
    entero: si desde un sitio pasa otra cosa, y mas veces de lo que explica el ruido que la propia ley declara, se cree lo vivido.
    real: ajusta el fallo reciente como desvio fijo, o desvio + algo proporcional a la entrada, solo si compensa (criterio BIC)"""
    def __init__(s, modelo, forma, meta, corrige=True):
        s.m, s.f, s.meta, s.corrige = modelo, forma, meta, corrige; s.ent = all(t == 'entero' for t in forma['salida']); s.vivo = {}; s.res = []; s.fallo = None; s.copia = None; s.n = 0
        E = forma['entrada']; s.me = [(a + b) / 2. for a, b, _ in E]; s.an = [max(1e-12, (b - a) / 2.) for a, b, _ in E]
    def avanza(s, z, u, o):
        if s.copia is None: k = clave(z); y = copy.deepcopy(z); r = s.m.avanza(y, u, o); s.copia = clave(y) != k or r is y; return r       # hay modelos que cambian el estado que se les da
        return s.m.avanza(copy.deepcopy(z) if s.copia else z, u, o)
    def _x(s, u): return [1.] + [(a - b) / c for a, b, c in zip(u, s.me, s.an)]
    def predice(s, z, u):
        o = tuple(s.m.predice(z, u))
        if s.ent:
            c = s.vivo.get((clave(z), u)) if s.vivo else None
            if c and c[0]:
                q = max(c[0], key=c[0].get)
                if c[0][q] > c[1]: return q
        elif s.fallo is not None: x = s._x(u); o = tuple(a + sum(w * v for w, v in zip(W, x)) if t == 'real' else a for a, W, t in zip(o, s.fallo, s.f['salida']))
        return o
    def certeza(s, z, u):
        "log probabilidad que la ley da a su propia prediccion"
        try: return float(s.m.logp(z, u, tuple(s.m.predice(z, u))))
        except Exception: return -30.
    def paso(s, z, u):
        s.n += 1
        try: o = s.predice(z, u); return o, s.avanza(z, u, o), _coste(s.meta, o)
        except Exception: return None, z, 1e9
    def _aprende(s, z, u, o, l):
        p = tuple(s.m.predice(z, u))
        if s.ent:
            a = s.certeza(z, u); c = s.vivo.setdefault((clave(z), u), [{}, 0. if a < -.7 else 6.8 + 3 * min(0., a), 3.])      # [pruebas a favor de cada otra salida, cuantas hacen falta, peso de la ultima]
            if o != p: c[2] = max(.5, a - l); c[0][o] = c[0].get(o, 0.) + c[2]
            else: c[1] += c[2]
            return
        s.res = (s.res + [(s._x(u), [float(x) - float(y) for x, y in zip(o, p)])])[-20:]; n = len(s.res)
        if n < 3: return
        X = np.array([x for x, _ in s.res]); R = np.array([y for _, y in s.res]); d = X.shape[1]; W = np.zeros((R.shape[1], d)); e = 1e-9 * (1 + np.abs(R).max()) ** 2
        for j in range(R.shape[1]):
            m = n * math.log((R[:, j] ** 2).mean() + e)
            for k in (1, d):
                if n >= k + 2:
                    w = np.linalg.solve(X[:, :k].T @ X[:, :k] + .05 * np.eye(k), X[:, :k].T @ R[:, j]); b = n * math.log(((R[:, j] - X[:, :k] @ w) ** 2).mean() + e) + 2 * k * math.log(n)
                    if b < m: m = b; W[j] = 0.; W[j, :k] = w
        s.fallo = W.tolist() if W.any() else None
    def sigue(s, z, u, o):
        "lo que ha pasado de verdad. Devuelve (estado, log probabilidad que le daba la ley)"
        try: l = float(s.m.logp(z, u, o)); l = max(-30., l) if l == l else -30.
        except Exception: l = -30.
        if s.corrige:
            try: s._aprende(z, u, o, l)
            except Exception: pass
        try: return s.avanza(z, u, o), l
        except Exception: return z, l
    def ve(s, z, U):
        c = []
        for u in U: o, z, x = s.paso(z, u); c.append(x)
        return c
def _nota(c, mantener=False):
    "nota de un plan (menos es mejor): negativa si llega, y mas cuanto antes. Devuelve (nota, donde cortarlo)"
    if mantener: return sum(c) / len(c), len(c)
    k = min(range(len(c)), key=c.__getitem__)
    return (-1. + k / (len(c) + 1), k + 1) if c[k] <= 0 else (c[k] + .02 * min(1e9, sum(c) / len(c)), k + 1)
def _arbol(sim, z0, U, H, T, discreto, r, tope=400000):
    "devuelve (nota, plan, agotado). agotado = ha visto todo lo alcanzable y la meta no esta"
    fin = reloj() + T; ent = discreto; paso = None; prof = [0]; pad = [-1]; ue = [None]; Z = [z0]; O = [None]; cs = [1e9]; A = [(0, 0)]; B = []; hecho = set(); corte = False; mejor = (1e9, 0); dif = []; esc = 1.; it = 0
    def camino(i):
        p = []
        while pad[i] >= 0: p.append(ue[i]); i = pad[i]
        return p[::-1]
    if not ent:                                          # real: dos estados son 'el mismo' si caen en la misma celda; la celda sale de unos paseos de tanteo
        def num(z, o, a):
            v = _plano(z, []); return v if v is not None and 0 < len(v) <= 8 else [float(x) for x in o] + ([float(x) - float(y) for x, y in zip(o, a)] if a else [0.] * len(o))
        V = []
        for _ in range(8):
            z, a = z0, None; u = U[int(r.integers(len(U)))]
            for _ in range(min(H, 25)):
                if r.random() < .3: u = U[int(r.integers(len(U)))]
                o, z, _c = sim.paso(z, u)
                if o is None: break
                V.append(num(z, o, a)); a = o
        try: paso = np.maximum(np.ptp(np.array(V), 0) / 25., 1e-9)
        except Exception: return 1e9, [], False
        def k_de(z, o, a):
            v = num(z, o, a); return tuple(int(math.floor(min(1e9, max(-1e9, x / p)))) for x, p in zip(v, paso)) if len(v) == len(paso) else clave(z)
    else: hecho.add(clave(z0))
    while (A or B) and len(Z) < tope:
        it += 1
        if it % 16 == 0 and reloj() > fin: corte = True; break
        ancho = (len(Z) < 1500 or reloj() < fin - .6 * T) if ent else it % 2       # entero: anchura mientras quepa; luego (o alternando, si es real) lo que parece mas cerca
        i = heapq.heappop(A if (ancho and A) or not B else B)[1]
        if Z[i] is None: continue
        z, a = Z[i], O[i]; Z[i] = None
        if prof[i] >= H: corte = True; continue
        for u in U:
            o, y, c = sim.paso(z, u)
            if o is None: continue
            k = clave(y) if ent else k_de(y, o, a)
            if c > 0 and k in hecho: continue
            hecho.add(k); j = len(Z); Z.append(y); O.append(o); pad.append(i); ue.append(u); prof.append(prof[i] + 1); cs.append(c)
            if c <= 0: return -1. + prof[j] / (H + 1), camino(j), False
            if i and len(dif) < 400 and c != cs[i]: dif.append(abs(c - cs[i])); esc = sorted(dif)[len(dif) // 2] if len(dif) % 20 == 1 else esc
            if c < mejor[0]: mejor = (c, j)
            heapq.heappush(A, (prof[j], j)); heapq.heappush(B, (prof[j] + 1.5 * c / esc, j))      # coste medido en 'pasos que faltan', como un A*
    return mejor[0], camino(mejor[1]), not A and not corte and len(Z) < tope
def _frontera(sim, z0, c0, U, H, visto, guia, r, tope=5000):
    "camino a lo que nunca se ha probado (estado, entrada), eligiendo por lo cerca que queda de aqui y de la meta; si todo esta probado, lo menos probado de aqui. guia[u]: cuanto suele cambiar el coste con u"
    Q = [(z0, [], c0)]; hecho = {clave(z0)}; F = []; dif = []
    for z, p, c in Q:
        k = clave(z); n = [x for x in U if not visto.get((k, x))]
        if n: g, a, x = min((guia.get(x, 0.), r.random(), x) for x in n); F.append((len(p), c + g, a, p + [x]))
        if len(p) + 1 < H and len(Q) < tope:
            for u in U:
                o, y, d = sim.paso(z, u); q = clave(y)
                if o is not None and q not in hecho:
                    hecho.add(q); Q.append((y, p + [u], d))
                    if d != c: dif.append(abs(d - c))
    if not F: k = clave(z0); return [min((visto.get((k, x), 0), r.random(), x) for x in U)[2]]
    e = float(np.median(dif)) if dif else 1.; return min(F, key=lambda f: (f[0] + f[1] / e, f[2]))[3]
def _rondas(sim, z0, forma, H, T, r, semillas=(), mantener=False, N=48):
    "entropia cruzada: muestra planes, se queda con los mejores y vuelve a muestrear cerca. Mandos enteros de pocas opciones: probabilidades; el resto: campana"
    fin = reloj() + T; E = forma['entrada']; d = len(E); lo = np.array([e[0] for e in E], float); hi = np.array([e[1] for e in E], float); en = np.array([bool(e[2]) for e in E]); cat = [bool(e[2]) and e[1] - e[0] < 12 for e in E]
    M = np.tile((lo + hi) / 2, (H, 1)); S = np.tile((hi - lo) / 2 + 1e-12, (H, 1)); P = [np.full((H, int(E[j][1] - E[j][0]) + 1), 1. / (int(E[j][1] - E[j][0]) + 1)) if cat[j] else None for j in range(d)]; mejor = (1e18, []); elite = []; quieto = 0
    def rell(p): X = np.array([[float(x) for x in u] for u in p[:H]]).reshape(-1, d); return np.vstack([X, np.tile(X[-1] if len(X) else (lo + hi) / 2, (H - len(X), 1))])
    def tuplas(X): return [tuple(int(x) if e else float(x) for x, e in zip(f, en)) for f in X]
    sem = [rell(p) for p in semillas if len(p)] + [np.tile(x, (H, 1)) for x in (lo, hi, (lo + hi) / 2)]
    if semillas and len(semillas[0]): M = sem[0].copy(); S *= .5
    for ronda in range(1000):
        L = []
        for n in range(N):
            if ronda == 0 and n < len(sem): X = sem[n]
            else:
                b = 1 if H == 1 or n % 2 else int(r.integers(2, max(3, H // 3 + 1))); q = -(-H // b); g = np.repeat(r.normal(size=(q, d)), b, 0)[:H]; X = M + S * g      # la mitad de los planes mantiene cada entrada varios pasos
                for j in range(d):
                    if cat[j]: X[:, j] = lo[j] + np.minimum((np.cumsum(P[j], 1) < np.repeat(r.random(q), b)[:H, None]).sum(1), P[j].shape[1] - 1)
            X = np.where(en, np.rint(X), X); X = np.clip(X, lo, hi); t = tuplas(X); v, k = _nota(sim.ve(z0, t), mantener); L.append((v, len(L), X))
            if v < mejor[0] - 1e-12: mejor = (v, t[:k]); quieto = -1
            if reloj() > fin: return mejor
        L += [(v, N + i, X) for i, (v, _, X) in enumerate(elite[:3])]; L.sort(key=lambda x: x[:2]); elite = L[:8]; Q = np.array([x[2] for x in elite]); M = .8 * Q.mean(0) + .2 * M; S = .8 * Q.std(0) + .2 * S * .7 + 1e-9 * (hi - lo)
        for j in range(d):
            if cat[j]: F = np.stack([(Q[:, :, j] == lo[j] + v).mean(0) for v in range(P[j].shape[1])], 1); P[j] = .7 * F + .28 * P[j] + .02 / P[j].shape[1]
        quieto += 1
        if (mejor[0] < 0 and quieto >= 4 and not mantener) or quieto >= 12: break
    return mejor
def _entradas(forma, r):
    "todas las entradas si son pocas; si no, extremos, medios y algunas al azar. Devuelve (lista, son todas?)"
    E = forma['entrada']; n = 1
    for a, b, e in E: n *= (b - a + 1) if e else 10 ** 9
    if n <= MAXU: return list(itertools.product(*[range(int(a), int(b) + 1) for a, b, _ in E])), True
    N = [sorted({int(a), int((a + b) // 2), int(b)}) if e else [float(a), (a + b) / 2., float(b)] for a, b, e in E]
    if 3 ** len(E) <= 27: return list(itertools.product(*N)) + ([_azar(r, forma) for _ in range(6)] if any(e[2] for e in E) else []), False
    return [_azar(r, forma) for _ in range(12)] + [tuple(q[int(r.integers(len(q)))] for q in N) for _ in range(12)], False
def _plan(sim, z, forma, H, T, previo=None, r=None, mantener=False, arbol=True, rondas=True):
    "devuelve (nota, plan, agotado)"
    r = r or np.random.default_rng(0); t0 = reloj(); H = max(1, int(H)); U, todas = _entradas(forma, r); disc = todas and sim.ent; m = (1e18, [], False)
    def pon(x):
        nonlocal m
        if x[1] and (x[0] < m[0] or not m[1]): m = (x[0], x[1], False)
    if previo: v, k = _nota(sim.ve(z, previo[:H]), mantener); pon((v, previo[:k])); T *= .3 if v < 0 and not mantener else 1.       # si el plan de antes sigue valiendo, solo se pule
    if arbol and not mantener:
        if disc or m[0] >= 0:
            x = _arbol(sim, z, U, H, T * (.8 if disc else .35), disc, r); pon(x)
            if disc and (x[0] < 0 or x[2]): return x
    if rondas:
        h = 1
        while m[0] >= 0 and not disc and h < min(H, 9) and not mantener:         # primero planes cortos: si se puede en un paso, no gastar mas
            pon(_rondas(sim, z, forma, h, T * .1, r)); h *= 3
        q = max(.02, T - (reloj() - t0)); h = min(H, max(25, len(m[1]))) if m[0] >= 0 else len(m[1]); pon(_rondas(sim, z, forma, h, q, r, [m[1]] if m[1] else [], mantener))
    return m
def planifica(modelo, estado, forma, meta, horizonte=25, segundos=.5, previo=None, mantener=False, semilla=0):
    "entradas que, segun la ley, llevan a meta(salida) = 0 cuanto antes; si no se puede, las que mas se acercan. mantener=True: coste medio mas bajo en todo el horizonte"
    return _plan(Sim(modelo, forma, meta), estado, forma, horizonte, segundos, previo, np.random.default_rng(semilla), mantener)[1]
def _leyes(maquina, corrige, forma, meta, duda):
    "[(peso, ley imaginable)], se fia?. Acepta la maquina entera o un modelo suelto"
    if not hasattr(maquina, 'C'): return [[1., Sim(maquina, forma, meta, corrige)]], True
    ok = maquina.estado == 'fiable'; C = [c for c in maquina.C if c[3] is not None] or list(maquina.C)
    if not C: return [], False
    if ok or not duda: C = C[:1]
    return [[max(.05, c[0]), Sim(c[1], forma, meta, corrige)] for c in C[:3]], ok
def actua(mundo, maquina, meta, pasos=50, segundos=.2, horizonte=None, mantener=False, corrige=True, duda=True, aprende=True, semilla=0):
    """empieza un episodio, ejecuta y replanifica en cada paso (si es entero y todo sale como decia el plan, sigue con el).
    corrige: arregla la ley con lo vivido. duda: si la maquina no se fia, o su ley empieza a fallar, lleva tres leyes y reparte la creencia segun aciertan. aprende: si no se fia, vuelve a pensar con lo vivido (gasta maquina.seg por lenguaje)"""
    forma = maquina.forma if hasattr(maquina, 'forma') else mundo.forma; r = np.random.default_rng([9, semilla]); o = tuple(mundo.reset()); eps = [(None, o)]; ent = all(t == 'entero' for t in forma['salida']); U, todas = _entradas(forma, r); costes = [_coste(meta, o)]; hist = []; plan = []; visto = None; replanes = pensado = 0; cus = 0.; prox = 8
    def arranca():
        L, ok = _leyes(maquina, corrige, forma, meta, duda); Z = []
        for l in L:
            z = l[1].m.inicia(eps[0][1])
            for u, q in eps[1:]: z, _ = l[1].sigue(z, u, q)
            Z.append(z)
        return L, Z, ok
    L, Z, fiado = arranca(); fiado0 = fiado; piensa = aprende and hasattr(maquina, 'piensa')
    if hasattr(maquina, 'E'): maquina.E.append(eps); maquina.z = None              # lo que se vive aqui tambien sirve para aprender; el nucleo empezara otro episodio
    while len(hist) < pasos and (mantener or costes[-1] > 0):
        t = len(hist); quedan = pasos - t; H = min(quedan, horizonte or (quedan if not mantener else 15)); i = max(range(len(L)), key=lambda j: L[j][0]) if L else 0; u = None
        if L and not (plan and ent and todas and esperado == o and not mantener):
            replanes += 1; _, plan, imposible = _plan(L[i][1], Z[i], forma, H, segundos * (2 if t == 0 else 1), plan or None, r, mantener); plan = list(plan)
            if imposible:                             # la ley dice que es imposible: o falla la ley o falta mundo; ir a lo que nadie ha probado
                if visto is None: visto, guia = _probado(L[i][1], maquina, eps, meta)
                plan = _frontera(L[i][1], Z[i], costes[-1], U, H, visto, guia, r)
        if plan: u, plan = plan[0], plan[1:]
        if u is None: u, plan = _azar(r, forma), []
        if L: esperado = L[i][1].paso(Z[i], u)[0]
        if L and visto is not None: k = (clave(Z[i]), u); visto[k] = visto.get(k, 0) + 1
        o = tuple(mundo.step(u)); eps.append((u, o)); hist.append(u); costes.append(_coste(meta, o)); lp = []; seguro = L[0][1].certeza(Z[0], u) if L else 0.
        for j in range(len(L)): Z[j], l = L[j][1].sigue(Z[j], u, o); lp.append(l)
        if len(L) > 1: w = np.array([math.log(x[0]) for x in L]) + lp; w = np.exp(np.maximum(w - w.max(), -7.)); w /= w.sum(); [x.__setitem__(0, float(y)) for x, y in zip(L, w)]
        alarma = False
        if fiado and L and hasattr(maquina, 'media') and seguro >= maquina.media - .7:       # la suma de sorpresas del nucleo, sin contar los sitios donde la propia ley ya avisa de que no sabe
            cus = max(0., cus + min(6., (maquina.media - lp[0]) / maquina.desv) - 1.); alarma = cus > 12.
            if alarma: fiado = False; cus = 0.; plan = []
        if piensa and (alarma or (not fiado and len(hist) >= prox)) and len(hist) < pasos and (mantener or costes[-1] > 0):
            prox = int(len(hist) * 1.7) + 4; pensado += 1; plan = []; maquina.piensa(); L, Z, fiado = arranca(); visto = None
        elif alarma and hasattr(maquina, 'C'): L, Z = _todas(maquina, corrige, forma, meta, eps, 3 if duda else 1)
    return dict(conseguido=min(costes) <= 0, pasos=len(hist), entradas=hist, salidas=[q for _, q in eps], costes=costes, se_fiaba=fiado0, se_fia=fiado, replanes=replanes, pensado=pensado)
def _probado(sim, maquina, eps, meta):
    "cuantas veces se ha probado cada (estado, entrada) y cuanto cambio el coste con cada entrada, contando lo que la maquina vivio al aprender"
    n = {}; g = {}
    for e in list(getattr(maquina, 'E', [])) + ([] if hasattr(maquina, 'E') else [eps]):
        z = sim.m.inicia(e[0][1]); c = _coste(meta, e[0][1])
        for u, o in e[1:]:
            k = (clave(z), u); n[k] = n.get(k, 0) + 1; z = sim.avanza(z, u, o); d = _coste(meta, o)
            if d != c: g.setdefault(u, []).append(d - c)
            c = d
    return n, {u: sum(x) / (len(x) + 1) for u, x in g.items()}
def _todas(maquina, corrige, forma, meta, eps, n):
    "la ley de confianza ha fallado: volver a contar con las primeras"
    L = [[max(.05, c[0]), Sim(c[1], forma, meta, corrige)] for c in maquina.C[:n]]; Z = []
    for l in L:
        z = l[1].m.inicia(eps[0][1])
        for u, q in eps[1:]: z, _ = l[1].sigue(z, u, q)
        Z.append(z)
    return L, Z
