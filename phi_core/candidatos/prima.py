"""PRIMA (idea 21): la prima de no fiarse. Envoltorio OPCIONAL de planifica.actua; no es un lenguaje (LENGUAJES esta vacio).
 Antes del intento que cuenta, ensaya (reset + pasos, que se pagan como observaciones) SOLO hasta el ultimo paso del plan en el que alguna ley
 rival todavia viva dice: 'ahi el mundo hace otra cosa, y desde donde caes ya no se llega, aunque al empezar si se podia' (paso critico, teorema T2).
 Con lo ensayado: tira las leyes desmentidas, corrige las que quedan en la casilla vivida y, si fallaron todas, deja que la maquina vuelva a pensar.
 Luego llama a planifica.actua tal cual. Misma firma que planifica.actua, con dos opciones mas (modo, tope).
 Solo actua si: salidas enteras, pocas entradas (se prueban todas), no es 'mantener' y la maquina guarda al menos dos leyes. Si no, es planifica.actua sin tocar.
 Limites medidos (ver prima.md): solo ve las trampas que alguna ley rival imagina.
 Pruebas propias: prima.py juguete|maquina|lee|banco ...  (ver el final del archivo)"""
import copy, importlib.util, json, math, os, random, sys, time, types
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
LENGUAJES = []                                          # para que el banco comun pueda cargar el archivo: no anade ningun lenguaje
def _carga(nombre, ruta):
    if nombre in sys.modules: return sys.modules[nombre]
    s = importlib.util.spec_from_file_location(nombre, ruta); m = importlib.util.module_from_spec(s); sys.modules[nombre] = m; s.loader.exec_module(m); return m
def _P(): return _carga('planifica', os.path.join(AQUI, '..', 'planifica.py'))
_ACTUA0 = []                                            # el actua original (por si alguien pone el mio en su sitio)
def _actua0():
    if not _ACTUA0: _ACTUA0.append(_P().actua)
    return _ACTUA0[0]
class Corregida:
    "una ley con las casillas (estado, entrada) que el ensayo desmintio cambiadas por lo vivido. logp honrado: mezcla normalizada .9 lo vivido + .1 la ley vieja"
    def __init__(s, m, fix, clave): s.m, s.fix, s.k = m, fix, clave; s.bits = float(getattr(m, 'bits', 0.)) + 8. * len(fix)
    def __getattr__(s, a): return getattr(s.__dict__['m'], a)
    def inicia(s, o): return s.m.inicia(o)
    def avanza(s, z, u, o): return s.m.avanza(z, u, o)
    def predice(s, z, u): q = s.fix.get((s.k(z), u)); return q if q is not None else tuple(s.m.predice(z, u))
    def logp(s, z, u, o):
        l = float(s.m.logp(z, u, o)); l = max(-30., l) if l == l else -30.; q = s.fix.get((s.k(z), u))
        return l if q is None else math.log(.9 * (tuple(o) == q) + .1 * math.exp(l))
    def texto(s): return s.m.texto() + f' [+{len(s.fix)} casillas corregidas al ensayar]'
def _ultimo(L, Z, plan, llega):
    "ultimo paso (contando desde 1) del plan de la primera ley que es critico para alguna rival; 0 = ninguno"
    ult = 0
    for l, z in zip(L[1:], Z[1:]):
        y, a = Z[0], z
        for i, u in enumerate(plan):
            p, y, _c = L[0].paso(y, u); q, a, c = l.paso(a, u)
            if q != p:                                  # primera diferencia: si esta rival tiene razon, desde donde caigo se llega todavia?
                if i + 1 > ult and c > 0 and llega(l, a)[0] >= 0 and llega(l, z)[0] < 0: ult = i + 1
                break
    return ult
def ensaya(mundo, maquina, meta, H=25, seg=.1, modo='critico', tope=40, aprende=True):
    """ensaya antes del intento que cuenta y deja en maquina.C las leyes que siguen vivas. Devuelve un dict: ensayo = observaciones gastadas (los reset cuentan).
    modo='entero': rival, ensaya el plan completo."""
    P = _P(); info = dict(ensayo=0, rondas=0, tiradas=0, corregidas=0, repensado=0, aplicable=False)
    if not hasattr(maquina, 'C') or not hasattr(maquina, 'forma'): return info
    f = maquina.forma; r = np.random.default_rng(0); U, todas = P._entradas(f, r)
    if not todas or not all(t == 'entero' for t in f['salida']): return info
    def vivas(): return [dict(c=c, a=0., fix={}) for c in list(maquina.C)[:5] if c[3] is not None]
    K = vivas(); C0 = [k['c'] for k in K]
    if len(K) < (1 if modo == 'entero' else 2): return info
    info['aplicable'] = True; cima0 = K[0]['c'][1]
    mod = lambda k: Corregida(k['c'][1], k['fix'], P.clave) if k['fix'] else k['c'][1]
    llega = lambda l, z: P._arbol(l, z, U, H, seg, True, r)
    E = [e for e in getattr(maquina, 'E', []) if e]; o = E[0][0][1] if len(E) >= 2 and all(e[0][1] == E[0][0][1] for e in E) else None       # si siempre se empieza igual, no hace falta un reset para saber donde
    n = 0; enini = False; hecho = set(); giros = 0; ep = None; cambio = False; fija = o is not None
    def reset():
        nonlocal n, enini, ep
        q = tuple(mundo.reset()); n += 1; enini = True; ep = [(None, q)]
        if hasattr(maquina, 'E'): maquina.E.append(ep); maquina.z = None
        return q
    for _ in range(3 * len(K) + 3):
        if n >= tope or not K: break
        if o is None: o = reset()
        L = [P.Sim(mod(k), f, meta, False) for k in K]; Z = [l.m.inicia(o) for l in L]; nota, plan, _a = llega(L[0], Z[0])
        if nota >= 0:                                   # la primera ley no sabe llegar: que mande la siguiente
            giros += 1
            if giros >= len(K): break
            K = K[1:] + K[:1]; continue
        giros = 0; ult = len(plan) if modo == 'entero' else _ultimo(L, Z, plan, llega); marca = (id(K[0]['c']), len(K[0]['fix']), tuple(plan[:ult]))
        if not ult or marca in hecho: break
        if not enini:
            q = reset()
            if q != o: o = q; fija = False; continue                  # no se empieza siempre igual: planear desde donde estoy de verdad
        hecho.add(marca); info['rondas'] += 1; enini = False; falla = [False] * len(K)
        for u in plan[:ult]:
            if n >= tope: break
            pre = [l.paso(z, u)[0] for l, z in zip(L, Z)]; kz = [P.clave(z) for z in Z]; ob = tuple(mundo.step(u)); n += 1; ep.append((u, ob))
            for j, k in enumerate(K):
                Z[j], lp = L[j].sigue(Z[j], u, ob); k['a'] += lp
                if pre[j] != ob and lp < -6.: k['fix'][(kz[j], u)] = ob; falla[j] = True; info['corregidas'] += 1; cambio = True       # la ley daba a lo vivido menos de un 0,25 %: no es ruido
            if falla[0]: break
        if not fija: o = None                           # salida no fija: el siguiente plan, desde el siguiente reset
        tras = [k for k in K if k['a'] >= max(x['a'] for x in K) - 7.]; info['tiradas'] += len(K) - len(tras); cambio = cambio or len(tras) < len(K)
        if all(falla) and aprende and hasattr(maquina, 'piensa') and not info['repensado']:       # nadie lo vio venir: volver a pensar con lo ensayado
            try: maquina.piensa(); info['repensado'] = 1; K = vivas(); C0 = [k['c'] for k in K]; hecho.clear(); cambio = False; cima0 = K[0]['c'][1] if K else None; continue
            except Exception: pass
        K = tras
    info['ensayo'] = n
    if cambio and K:                                    # dejar en la maquina lo que el ensayo ha ensenado; si no enseno nada, la maquina queda intacta
        K.sort(key=lambda k: next(i for i, c in enumerate(C0) if c is k['c']))       # en el orden en que la maquina las tenia
        b = max(k['a'] for k in K); w = [max(1e-12, k['c'][0]) * math.exp(max(-7., k['a'] - b)) for k in K]; t = sum(c[0] for c in C0) / sum(w)
        maquina.C = [(float(x * t), mod(k), k['c'][2], k['c'][3]) for x, k in zip(w, K)] + [c for c in maquina.C if not any(c is q for q in C0)]
        if K[0]['c'][1] is not cima0 and getattr(maquina, 'estado', None) == 'fiable': maquina.estado = 'no lo se'       # la ley en la que confiaba cayo en el ensayo
        if getattr(maquina, 'ley', None) is not None: maquina.ley = maquina.C[0][1]
        if hasattr(maquina, 'z'): maquina.z = None
    return info
def actua(mundo, maquina, meta, pasos=50, segundos=.2, horizonte=None, mantener=False, corrige=True, duda=True, aprende=True, semilla=0, modo='critico', tope=None):
    "planifica.actua con ensayo previo de los pasos criticos. El dict que devuelve lleva ademas: ensayo (observaciones gastadas antes del intento), rondas, tiradas, corregidas, repensado"
    info = dict(ensayo=0, aplicable=False)
    if not mantener and modo:
        try: info = ensaya(mundo, maquina, meta, horizonte or pasos, segundos, modo, pasos if tope is None else tope, aprende)
        except RuntimeError: raise                     # presupuesto de observaciones agotado: que se entere quien llama
        except Exception as e: info['error'] = repr(e)[:150]
    d = _actua0()(mundo, maquina, meta, pasos, segundos, horizonte, mantener, corrige, duda, aprende, semilla); d.update(info); return d
def planifica(*a, **k): return _P().planifica(*a, **k)
# ====================================================================== pruebas propias (escritas antes de mirar resultados)
# juguete: rejilla 7x7 con fosos (y corrientes), 5 leyes en la maquina; 'dentro' = la verdad es una de las 5, 'fuera' = no lo es (el punto debil del refutador)
# maquina: PhiCore con sus lenguajes de verdad aprende una rejilla 5x5 con fosos mirando n observaciones, y luego UN intento
MOV = [(0, 1), (0, -1), (1, 0), (-1, 0)]
def _rejilla(r, corr, n):
    "tabla T[(celda, u)], aterrizajes falsos posibles L[(celda, u)], meta. Foso: no se sale. Corriente: las 4 entradas llevan al mismo vecino"
    C = [(i, j) for i in range(n) for j in range(n)]; I = {c: i for i, c in enumerate(C)}; T = {}; L = {}
    foso = {c for c in C[1:-1] if r.random() < .10}; cor = {c: r.randrange(4) for c in C[1:-1] if c not in foso and r.random() < corr}
    def v(c, d): e = (c[0] + MOV[d][0], c[1] + MOV[d][1]); return I[e if e in I else c]
    for c in C:
        i = I[c]
        for u in range(4): T[i, u] = i if c in foso or c == C[-1] else v(c, cor.get(c, u))
        for u in range(4): L[i, u] = [] if c in foso or c == C[-1] else sorted({i, *[v(c, d) for d in range(4)]} - {T[i, u]})
    return T, L, len(C) - 1
def _llegan(T, G):
    A = {}
    for q, y in T.items(): A.setdefault(y, []).append(q[0])
    v = {G}; Q = [G]
    for y in Q:
        for x in A.get(y, ()):
            if x not in v: v.add(x); Q.append(x)
    return v
def _camino(T, G):
    pad = {0: None}; Q = [0]
    for x in Q:
        for u in range(4):
            y = T[x, u]
            if y not in pad: pad[y] = (x, u); Q.append(y)
    p = []; y = G
    while pad.get(y): p.append(pad[y]); y = pad[y][0]
    return p[::-1]
class _Ley:
    bits = 1.
    def __init__(s, T): s.T = T
    def inicia(s, o): return o[0]
    def predice(s, z, u): return (s.T[z, u[0]],)
    def logp(s, z, u, o): return -.01 if tuple(o) == s.predice(z, u) else -8.
    def avanza(s, z, u, o): return o[0]
    def texto(s): return 'tabla'
class _Mundo:
    def __init__(s, T): s.T = T; s.obs = 0
    def reset(s): s.x = 0; s.obs += 1; return (0,)
    def step(s, u): s.x = s.T[s.x, u[0]]; s.obs += 1; return (s.x,)
def juguete(M, sem, n=7):
    P = _P(); forma = dict(entrada=[(0, 3, True)], salida=['entero']); MO = ('directo', 'critico', 'entero')
    for corr in (0., .3):
        for donde in ('dentro', 'fuera'):
            r = random.Random(f'prima{corr}{donde}{sem}'); R = {m: [0, 0] for m in MO}; solo = [0, 0]; k = 0; t = time.process_time()
            while k < M:
                T, L, G = _rejilla(r, corr, n)
                if 0 not in _llegan(T, G): continue
                cam = _camino(T, G); Q = [q for q in T if L[q]]
                def variante(): W = dict(T); W.update({q: r.choice(L[q]) for q in {r.choice(cam), r.choice(Q), r.choice(Q)}}); return W
                F = [T] + [variante() for _ in range(4)]; V = r.choice(F) if donde == 'dentro' else variante()
                if 0 not in _llegan(V, G): continue
                k += 1; meta = lambda o: 0. if o[0] == G else 1.; ok = {}
                for m in MO:
                    maq = types.SimpleNamespace(C=[(.2, _Ley(W), 1., 'toy') for W in F], forma=forma, estado='fiable'); w = _Mundo(V)
                    d = _actua0()(w, maq, meta, 60, .03) if m == 'directo' else actua(w, maq, meta, 60, .03, modo=m); ok[m] = d['conseguido']; R[m][0] += d['conseguido']; R[m][1] += d.get('ensayo', 0)
                solo[0] += ok['critico'] and not ok['directo']; solo[1] += ok['directo'] and not ok['critico']
            print(f'juguete corrientes={corr} verdad {donde} semilla={sem} mundos={M}: ' + ' | '.join(f'{m} {100 * a / M:.1f}% ensayo={e / M:.2f}' for m, (a, e) in R.items()) + f' | solo critico {solo[0]}, solo directo {solo[1]} | {time.process_time() - t:.0f}s', flush=True)
class Fosos:
    """rejilla n x n, se ve (x, y), se sale de (0,0) y hay que llegar a la otra esquina. Foso: una vez dentro no se sale. Determinista.
    corr='suave' (segundo diseno, hecho despues de ver que en el primero la maquina no aprende ni a moverse): solo 2 fosos y ninguno a menos de 3 pasos de la salida"""
    def __init__(s, k, corr=0., n=5, intento=0):
        if corr == 'suave4': n = 4                      # tercer diseno: lo mismo en 4x4, porque en 5x5 la maquina casi nunca llega a ver la meta al explorar
        r = random.Random(f'fosos{k}{corr}{intento}'); s.n = n; C = [(i, j) for i in range(n) for j in range(n)]; s.foso = {c for c in C[1:-1] if r.random() < .12} if corr not in ('suave', 'suave4') else set(r.sample([c for c in C[1:-1] if c[0] + c[1] > 2], 2)); s.cor = {c: r.randrange(4) for c in C[1:-1] if c not in s.foso and r.random() < corr} if corr not in ('suave', 'suave4') else {}
        s.forma = dict(entrada=[(0, 3, True)], salida=['entero'] * 2); s.G = (n - 1, n - 1); s.tol = 0; s.obs = 0; v = {(0, 0)}; Q = [(0, 0)]
        for c in Q:
            for u in range(4):
                y = s._sig(c, u)
                if y not in v: v.add(y); Q.append(y)
        if s.G not in v or not s.foso: s.__init__(k, corr, n, intento + 1)
    def _sig(s, c, u):
        if c in s.foso or c == s.G: return c
        d = s.cor.get(c, u); e = (c[0] + MOV[d][0], c[1] + MOV[d][1]); return e if 0 <= e[0] < s.n and 0 <= e[1] < s.n else c
    def meta(s, o): return abs(o[0] - s.G[0]) + abs(o[1] - s.G[1])
    def reset(s): s.x = (0, 0); s.obs += 1; return s.x
    def step(s, u): s.x = s._sig(s.x, int(u[0])); s.obs += 1; return s.x
def _copia(M):
    c = copy.copy(M); c.E = [list(e) for e in M.E]; c.avisos = list(M.avisos); c.registro = list(M.registro); c.exito = dict(M.exito); c.r = copy.deepcopy(M.r); c.z = None
    try: c.mem = copy.deepcopy(M.mem)
    except Exception: pass
    return c
def maquina(sal, corr, n, k0, k1, seg_leng=.3, limite=38.):
    "por cada mundo k: la maquina de verdad aprende con n observaciones; luego 4 maneras de usar lo aprendido en UN intento. 'mas' = 13 observaciones mas de exploracion normal y actua directo"
    nucleo = _carga('nucleo', os.path.join(AQUI, '..', 'nucleo.py')); fin = time.time() + limite; os.makedirs(sal, exist_ok=True)
    for k in range(k0, k1):
        f = os.path.join(sal, f'{corr}_{n}_{k}.json')
        if os.path.exists(f): continue
        if time.time() > fin: break
        t = time.process_time(); w = Fosos(k, corr); M = nucleo.PhiCore(semilla=k, seg=seg_leng); M.nuevo(w.forma); M.explora(w, n); R = dict(k=k, corr=corr, n=n, estado=M.estado, leyes=sum(c[3] is not None for c in M.C), lenguaje=getattr(M.C[0][3], 'nombre', None), fosos=len(w.foso), seg_aprender=round(time.process_time() - t, 1))
        for m in ('directo', 'critico', 'entero', 'mas'):
            c = _copia(M); v = Fosos(k, corr); t = time.process_time()
            if m == 'mas': c.explora(v, 13)
            d = _actua0()(v, c, v.meta, 40, .3) if m in ('directo', 'mas') else actua(v, c, v.meta, 40, .3, modo=m)
            R[m] = dict(ok=bool(d['conseguido']), pasos=d['pasos'], ensayo=d.get('ensayo', 13 if m == 'mas' else 0), obs=v.obs, seg=round(time.process_time() - t, 1), tiradas=d.get('tiradas', 0), corregidas=d.get('corregidas', 0), repensado=d.get('repensado', 0), error=d.get('error', ''))
        open(f, 'w').write(json.dumps(R)); print(json.dumps(R)[:400], flush=True)
def lee(sal):
    import glob
    D = [json.loads(open(f).read()) for f in sorted(glob.glob(os.path.join(sal, '*.json')))]
    for key in sorted({(d['corr'], d['n']) for d in D}, key=str):
        Q = [d for d in D if (d['corr'], d['n']) == key]; N = len(Q)
        print(f"corrientes={key[0]} observaciones={key[1]} mundos={N} fiables={sum(d['estado'] == 'fiable' for d in Q)} leyes vivas (media)={sum(d['leyes'] for d in Q) / N:.1f}")
        for m in ('directo', 'critico', 'entero', 'mas'):
            print(f"   {m:8s} llega {sum(d[m]['ok'] for d in Q)}/{N}  ensayo {sum(d[m]['ensayo'] for d in Q) / N:.1f}  pasos {sum(d[m]['pasos'] for d in Q) / N:.1f}  seg {sum(d[m]['seg'] for d in Q) / N:.1f}  tiradas {sum(d[m]['tiradas'] for d in Q)}  corregidas {sum(d[m]['corregidas'] for d in Q)}  repensado {sum(d[m]['repensado'] for d in Q)}  errores {sum(bool(d[m]['error']) for d in Q)}")
        print(f"   solo critico {sum(d['critico']['ok'] and not d['directo']['ok'] for d in Q)}, solo directo {sum(d['directo']['ok'] and not d['critico']['ok'] for d in Q)}; critico ensayo algo en {sum(d['critico']['ensayo'] > 0 for d in Q)} mundos")
def banco(args):
    "las pruebas de planifica_prueba.py con mi actua en el sitio del suyo (en memoria): no deberia danar nada. Uso: prima.py banco <argumentos de planifica_prueba>"
    P = _P(); _actua0(); G = [0, 0]
    def mio(*a, **k): d = actua(*a, **k); G[0] += d.get('ensayo', 0); G[1] += 1; return d
    P.actua = mio; sys.argv = ['planifica_prueba.py'] + args; src = os.path.join(AQUI, '..', 'pruebas', 'planifica_prueba.py'); g = {'__name__': '__main__', '__file__': src}; exec(compile(open(src).read(), src, 'exec'), g); print(f'   (con prima: {G[0]} observaciones de ensayo en {G[1]} episodios)')
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'juguete': juguete(int(a[1]), a[2])
    elif a[0] == 'maquina': maquina(a[1], a[2] if a[2].startswith('suave') else float(a[2]), int(a[3]), int(a[4]), int(a[5]))
    elif a[0] == 'lee': lee(a[1])
    elif a[0] == 'banco': banco(a[1:])
