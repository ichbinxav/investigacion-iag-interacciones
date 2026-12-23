"""Pruebas de vigilancia.py. Solo la mitad de desarrollo: banco.reparto(...)[0]; la de examen ni se lee.

Siempre detrás de turno.sh y con el Python del proyecto:
  prueba_vigilancia.py basicas                      comprobaciones sin datos (detector, garantías en pequeño, registro, contrato)
  prueba_vigilancia.py tabla APP                    retraso prometido por aplicación según el gasto de auditoría
  prueba_vigilancia.py real APP SEMILLA PARTE...    casos reales; PARTE: quieto | largo | cambio | triple
                                                    variantes: `t=0.05` fija la tasa garantizada (si falta, sobrecoste del 10 %); `dos` usa la regla de dos rasgos
Dentro del desarrollo, la semilla parte los casos en dos mitades: una ajusta la política y el gasto, la otra juzga.
Cada resultado se añade a v2/vigilancia.jsonl según sale."""
import sys, os, io, json, time, math, random, copy, itertools, zlib, importlib.util
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path[:0] = [RAIZ, AQUI]; os.chdir(RAIZ)
import numpy as np, nucleo as N, vigilancia as V
SAL = os.path.join(AQUI, 'vigilancia.jsonl'); T0 = time.time()
SOBRECOSTE, ENTRE = .10, 2e6                      # fijados antes de medir nada: 10 % garantizado y <= 5 % de falsas alarmas por 100.000 casos


def guarda(**d):
    t = json.dumps(d, ensure_ascii=False, default=lambda x: x.tolist() if hasattr(x, 'tolist') else str(x)); print(t, flush=True)
    with open(SAL, 'a') as f: f.write(t + '\n')


def q3(x): x = np.asarray(x, float); return dict(mediana=float(np.median(x)), p90=float(np.quantile(x, .9)), max=float(x.max()), media=float(x.mean()))


class DosRasgos:
    """Política que no es de la versión 1 (regla de dos rasgos del competidor para votos): parar con 2 votos de ventaja si
    nadie discrepa y con 3 si alguien discrepa. Solo tiene decide y corre."""
    d = dict(tipo='dos rasgos', regla='ventaja >= 2 si nadie discrepa; >= 3 si alguien')
    def decide(s, n): return None if not n.acc or (n.para and n.x[0] >= (2 if n.x[1] == 0 else 3)) else n.acc[0][0]
    def corre(s, ad, raiz, conoce=True):
        while True:
            a = s.decide(raiz)
            if a is None: return raiz
            raiz = raiz.hijo(ad, a, conoce)


class VigMemo(V.Vigilante):
    """El mismo Vigilante; cada caso se resuelve de verdad una vez y se recuerda, para poder repetir cientos de órdenes."""
    memo = {}
    def _m(s, c):
        k = (id(s.ad), c); m = s.memo.get(k)
        if m is None: n = V.corre(s.ad, s.pol, c, s.raiz, .5); m = s.memo[k] = [V.Fin(n.e, n.n, n.g), None, None]
        return m
    def _politica(s, c): s._k = m = s._m(c); return m[0]
    def _audita(s, parada):
        m = s._k
        if m[1] is None: m[1] = V.audita(s.ad, m[0].e, s.ver)
        return m[1]
    def _referencia(s, c):
        m = s._m(c)
        if m[2] is None: m[2] = V.referencia(s.ad, c)
        return m[2]
    def todo(s, c): return s._politica(c), s._audita(None), s._referencia(c)


class Cache:
    """Adaptador con memoria, para que el Ejecutor de la versión 1 (sin tocar) repita casos deprisa."""
    def __init__(s, ad): s.ad, s.nombre, s.exacto, s.inicio, s.puede_parar, s.unidades = ad, ad.nombre, ad.exacto, ad.inicio, ad.puede_parar, ad.unidades; s.a, s.x, s.p, s.f = {}, {}, {}, {}
    def acciones(s, e):
        if e not in s.a: s.a[e] = s.ad.acciones(e)
        return s.a[e]
    def rasgos(s, e):
        if e not in s.x: s.x[e] = s.ad.rasgos(e)
        return s.x[e]
    def aplica(s, e, a):
        if (e, a) not in s.p: s.p[e, a] = s.ad.aplica(e, a)
        return s.p[e, a]
    def fallo(s, e):
        if e not in s.f: s.f[e] = s.ad.fallo(e)
        return s.f[e]


class PolMemo:
    def __init__(s, pol): s.pol, s.d, s.m = pol, getattr(pol, 'd', None), {}
    def corre(s, ad, raiz, conoce=True):
        k = (id(ad), raiz.e)
        if k not in s.m: s.m[k] = s.pol.corre(ad, raiz, conoce)
        return s.m[k]


# ================================================================ sin datos
def basicas():
    from pruebas import Moneda
    # 1. Alarma con reloj 1 = detector.py original
    sp = importlib.util.spec_from_file_location('detector', os.path.join(RAIZ, 'investigacion', 'nucleo_alarma', 'detector.py')); det = importlib.util.module_from_spec(sp); sp.loader.exec_module(det)
    g = random.Random(1); peor = 0.0; avisos = 0
    for r, A in ((.01, 300.), (.02, 5000.), (.2, 40.)):
        a = det.Alarma(r, A); b = V.Alarma(r, A)
        for _ in range(20000):
            f = None if g.random() < .7 else g.random() < 2.5 * r; x = a.caso(f); b.reloj(1.0); y = b.audita(f) if f is not None else False
            assert x == y; avisos += x; peor = max(peor, max(abs(u - (v + b.pend)) / (1 + abs(u)) for u, v in zip(a.R, b.R)))
    guarda(prueba='detector = detector.py', pasos=60000, avisos=avisos, diferencia_relativa_maxima=peor, ok=peor < 1e-9 and avisos > 0)

    # 2. Falsas alarmas: E[avisos en N casos] exacta, recorriendo todas las posiciones de centinela y todas las secuencias de fallos
    class Guion:
        def __init__(s, pos): s.pos = list(pos)
        def randrange(s, m): return s.pos.pop(0)
    res = []
    for r, dd, Nn, riesgo_de in [(.2, dict(m=2, n2=3, suelta=.3, A=2.0), 8, 'constante r'), (.2, dict(m=2, n2=4, suelta=0.0, A=1.6), 8, 'constante r'), (.3, dict(m=2, n2=5, suelta=.6, A=3.0), 8, 'constante r'),
                                 (.15, dict(m=3, n2=4, suelta=.2, A=2.5), 6, 'r solo tras un fallo'), (.2, dict(m=2, n2=3, suelta=.3, A=2.0), 8, 'r en casos pares'), (.2, dict(m=1, n2=2, suelta=.5, A=1.3), 10, 'constante r')]:
        dd = dict(dd, eps=r / dd['m']); entre = dd['A'] / (dd['eps'] + r / dd['m']); EM = 0.0; aud = 0.0
        for pos in itertools.product(range(dd['m']), repeat=-(-Nn // dd['m'])):
            for F in itertools.product((0, 1), repeat=Nn):
                G = V.Guardia(r, dd); G.rng = Guion(pos); w = float(dd['m']) ** -len(pos); M = 0; na = 0
                for i, f in enumerate(F):
                    p = r if riesgo_de == 'constante r' else (r if i and F[i - 1] else 0.0) if riesgo_de == 'r solo tras un fallo' else (r if i % 2 == 0 else 0.0)
                    w *= p if f else 1 - p
                    if w == 0: break
                    if G.toca(): M += G.anota(f)[1]; na += 1
                EM += w * M; aud += w * na
        res.append(dict(r=r, diseno={k: dd[k] for k in ('m', 'n2', 'suelta', 'A')}, N=Nn, riesgo=riesgo_de, E_avisos=EM, cota=(Nn + dd['m']) / entre, auditorias_por_caso=aud / Nn,
                        cota_gasto=V.gasto(dict(dd, riesgo=r, apuestas=[c for c in V.APUESTAS if c * r < 1]), r) * (Nn + dd['m']) / Nn if riesgo_de == 'constante r' else None))
        if time.time() - T0 > 40: break
    guarda(prueba='falsas alarmas, árbol completo', casos=res, ok=all(x['E_avisos'] <= x['cota'] + 1e-12 and (x['cota_gasto'] is None or x['auditorias_por_caso'] <= x['cota_gasto'] + 1e-12) for x in res))

    # 3. Las tres garantías con fallos simulados y el diseñador de verdad (tamaño pequeño para que haya avisos)
    r = .05; d = V.disena(r, .25, entre=4000.); g = random.Random(7); fa = 0; aud = 0; NN = 4000; rep = 300
    for s in range(rep):
        G = V.Guardia(r, d, s)
        for _ in range(NN):
            if G.toca():
                aud += 1
                if G.anota(g.random() < r)[1]: fa += 1
    det_ = []; rep2 = 1500
    for s in range(rep2):
        G = V.Guardia(r, d, 10000 + s); ya = False
        for _ in range(g.randrange(0, 3 * d['m'] * 20)):
            if G.toca() and G.anota(g.random() < r / 2)[1]: ya = True; break
        if ya: continue
        n = 0
        while n < d['D']:
            n += 1
            if G.toca() and G.anota(g.random() < 3 * r)[1]: break
        else: n = d['D'] + 1
        det_.append(n)
    det_ = np.array(det_)
    guarda(prueba='garantías con fallos simulados', diseno=d, falsas_alarmas_por_tramo=fa / rep, cota=(NN + d['m']) / d['entre'], auditorias_por_caso_en_r=aud / (rep * NN), cota_gasto=d['tasa_r'],
           aviso_en_D_tras_triple=float((det_ <= d['D']).mean()), prometido=1 - d['falla'], repeticiones=len(det_), retraso=q3(np.minimum(det_, d['D'])), D=d['D'],
           ok=fa / rep <= (NN + d['m']) / d['entre'] and aud / (rep * NN) <= d['tasa_r'] * 1.03 and (det_ <= d['D']).mean() >= 1 - d['falla'])

    # 4. Contrato: Moneda (9 líneas), política de la versión 1, registro, vuelta a la referencia, sin mirar la respuesta
    ad = Moneda(); pol = N.Politica(tipo='regla', rasgo=0, signo=1, umbral=3.0, accion='tirar'); R = [N.Nodo(ad, ad.inicio(c), 0, 0.0) for c in range(3000)]; fr = N.mide(ad, pol, R)[1].mean()
    def ver_moneda(parada, ahora):                  # quedan T - n tiradas; la respuesta de referencia es el signo de la suma final
        q = ad.T - ahora[1]; s = ahora[2]
        return None if abs(s) <= q else float((parada[2] > 0) != (s > 0))
    med = V.mide_costes(ad, pol, range(3000), ver_moneda); d = V.disena(.05, V.tasa_para(.5, med), entre=2e4)
    reg = io.StringIO(); v = V.Vigilante(ad, pol, .05, diseno=d, semilla=3, registro=reg, veredicto=ver_moneda); coste = sum(v.caso(c)[1] for c in range(10000, 13000)); h = v.cierra(); L = reg.getvalue().splitlines()
    a = V.verifica(L); b = V.verifica(L, ad, pol, ver_moneda); ata = {}
    i = next(k for k, x in enumerate(L) if '"a":1' in x); M = L[:]; M[i] = M[i].replace('"f":0.0', '"f":1.0') if '"f":0.0' in M[i] else M[i].replace('"f":1.0', '"f":0.0'); ata['cambiar un fallo'] = V.verifica(M)['ok']
    M = L[:]; del M[i + 5]; ata['borrar una línea'] = V.verifica(M)['ok']
    def rehace(regs):                               # un falsificador que recalcula toda la cadena
        out = []; prev = ''
        for x in regs: x = dict(x); x.pop('h', None); prev, t = V._huella(prev, x); out.append(t[:-1] + ',"h":"%s"}' % prev[:16])
        return out
    J = [json.loads(x) for x in L[:-1]]; K = [dict(x) for x in J]
    for x in K:
        if x.get('a') == 1 and x['f'] == 0: [x.pop(k) for k in ('a', 'f', 'ga', 'na', 'corta', 'R', 'd', 'al')]; break
    ata['quitar una auditoría y rehacer la cadena'] = V.verifica(rehace(K))['ok']
    K = [dict(x) for x in J]; j = next(k for k, x in enumerate(K) if x.get('a') and x['f'] == 0); K[j]['f'] = 1.0; ata['cambiar un fallo y rehacer la cadena'] = V.verifica(rehace(K))['ok']
    K = [dict(x) for x in J]; j = next(k for k, x in enumerate(K) if 'g' in x and not x.get('a')); K[j]['g'] -= 1.0; K[j]['n'] -= 1; K[-1]['coste'] -= 1.0; ata['abaratar una decisión y rehacer la cadena (con adaptador)'] = V.verifica(rehace(K), ad, pol, ver_moneda)['ok']
    class Mentirosa(Moneda):                        # un operador que apunta auditorías falsas pero coherentes: solo se ve repitiendo con los datos
        def fallo(s, e): return 0.0
    reg2 = io.StringIO(); w = V.Vigilante(Mentirosa(), pol, .05, diseno=d, semilla=3, registro=reg2); [w.caso(c) for c in range(10000, 13000)]; w.cierra(); L2 = reg2.getvalue().splitlines()
    coherente = dict(sin_datos_pasa=V.verifica(L2)['ok'], con_adaptador_pasa=V.verifica(L2, ad, pol)['ok'])
    guarda(prueba='registro verificable', lineas=len(L), bytes=len(reg.getvalue()), huella=h, cadena_y_reglas=a['ok'], decisiones_repetidas=b['ok'], manipulaciones_probadas=list(ata), manipulaciones_que_pasan=[k for k, x in ata.items() if x],
           auditorias_falsas_pero_coherentes=coherente, auditorias=v.centinelas + v.rafaga, coste=coste, medidas=med, tasa_fallos=float(fr), ok=a['ok'] and b['ok'] and not any(ata.values()) and coherente['sin_datos_pasa'] and not coherente['con_adaptador_pasa'])
    class Cuenta(Moneda):
        n = 0
        def fallo(s, e): Cuenta.n += 1; return Moneda.fallo(s, e)
    c2 = Cuenta(); v = V.Vigilante(c2, pol, .05, diseno=d, semilla=3); [v.caso(c) for c in range(10000, 13000)]; solo = Cuenta.n == v.centinelas + v.rafaga > 0
    mala = N.Politica(tipo='regla', rasgo=0, signo=1, umbral=1.0, accion='tirar'); v = V.Vigilante(ad, mala, .05, diseno=d, semilla=1, veredicto=ver_moneda); k = 0
    while not v.alarma and k < 20000: v.caso(50000 + k); k += 1
    nodo, g = v.caso(999999); ref = V.referencia(ad, 999999); v.rearma(); n2, g2 = v.caso(999998)
    class Exacta(Moneda): exacto = True
    ve = V.Vigilante(Exacta(), pol, .05); [ve.caso(c) for c in range(50)]
    guarda(prueba='contrato', mira_la_respuesta_solo_al_auditar=solo, politica_mala_avisa_en=k, tasa_politica_mala=float(N.mide(ad, mala, R)[1].mean()),
           tras_avisar_usa_la_referencia=(g == ref[2] and nodo.n == ref[1] and not ad.acciones(nodo.e)), rearmar_vuelve_a_la_politica=(not v.alarma and g2 < ref[2]), adaptador_exacto_no_audita=ve.guardia is None and ve.coste_auditoria == 0,
           ok=solo and bool(v.avisos) and g == ref[2] and not v.alarma)

    # 5. Política del núcleo 2 (otro agente; puede cambiar): nodo con sorteo del caso, que el registro debe poder repetir
    try:
        import nucleo2 as N2
        p2 = N2.Politica(tipo='regla', claves=[[0, 1]], umbral=[3.0], sorteo=.5, accion='tirar'); reg = io.StringIO()
        v = V.Vigilante(ad, p2, .05, diseno=d, semilla=5, registro=reg, veredicto=ver_moneda); c2 = sum(v.caso(c)[1] for c in range(20000, 22000)); v.cierra(); L = reg.getvalue().splitlines()
        c1 = sum(V.Vigilante(ad, pol, .05, diseno=d, semilla=5, veredicto=ver_moneda).caso(c)[1] for c in range(20000, 22000))
        guarda(prueba='política del núcleo 2', coste=c2, coste_regla_v1_equivalente=c1, pasos_distintos_por_el_sorteo=c1 != c2, registro_repetido=V.verifica(L, ad, p2, ver_moneda)['ok'], ok=V.verifica(L, ad, p2, ver_moneda)['ok'])
    except Exception as e: guarda(prueba='política del núcleo 2', nota='no se pudo probar: %r' % (e,))


# ================================================================ con datos de desarrollo
def prepara(nom, sem, variante):
    import banco as B
    ad = B.app(nom); D, _ = B.reparto(nom, ad); random.Random(sem).shuffle(D); k = len(D) // 2; fit, juez = D[:k], D[k:]; r = B.RIESGO[nom]
    ver = V.veredicto_votos(ad) if nom == 'votos' else None
    if variante == 'dos': pol = DosRasgos(); nombre = 'dos rasgos (2/3)'
    else:
        R = B.raices(ad, fit); riv = B.rivales(nom, ad, R, r); nombre = min(riv, key=lambda q: N.mide(ad, riv[q], R)[0].mean()); pol = riv[nombre]
        nombre += ' ' + json.dumps({x: pol.d[x] for x in ('rasgo', 'signo', 'umbral', 'accion') if x in pol.d})
    med = V.mide_costes(ad, pol, fit, ver); med['cota_riesgo_95'] = N.cota(med['fallos'], med['casos'], .05)
    return ad, fit, juez, r, ver, pol, nombre, med


def baraja(ad):                                    # documentos: la puntuación ya no dice nada (como cambios.py, sin recargar los datos)
    q = copy.copy(ad); pre = ad.pre; memo = {}
    def nuevo(i):
        if i not in memo:
            o, b, t, h, cita, enq, *x = pre(i); g = random.Random(i); n = len(b); s = g.sample(range(n), n); b2 = [b[j] for j in s]
            memo[i] = (sorted(range(n), key=lambda j: -b2[j]), b2, t, h, [[c[j] for j in g.sample(range(n), n)] for c in cita], [enq[j] for j in g.sample(range(n), n)], *x)
        return memo[i]
    q.pre = nuevo; return q


def tabla(nom):
    ad, fit, juez, r, ver, pol, nombre, med = prepara(nom, 0, 'regla'); filas = []
    for entre in (2e6, 1e5):
        for t in (.005, .01, .025, .05, .1, .2):
            d = V.disena(r, t, entre); x = t * med['coste_auditoria'] / med['coste_politica']
            filas.append(dict(entre=entre, sobrecoste_garantizado=x, tasa=d['tasa'], m=d['m'], n2=d['n2'], suelta=d['suelta'], umbral=d['A'], retraso_prometido=d['D'], potencia=d['potencia'],
                              sobrecoste_si_riesgo_r=d['tasa_r'] * med['coste_auditoria'] / med['coste_politica'], sobrecoste_si_riesgo_mitad=V.gasto(d, r / 2) * med['coste_auditoria'] / med['coste_politica'],
                              sobrecoste_si_riesgo_tercio=V.gasto(d, r / 3) * med['coste_auditoria'] / med['coste_politica'], retraso_medio_doble=V.retraso_medio(d, 2), retraso_medio_triple=V.retraso_medio(d, 3),
                              suelo_auditorias_riesgo_mitad=V.suelo(r / 2, 3 * r, d['D']), auditorias_riesgo_mitad=V.gasto(d, r / 2)))
            if time.time() - T0 > 50: break
    guarda(prueba='tabla de retrasos', app=nom, riesgo=r, politica=nombre, medidas=med, filas=filas)


def real(nom, sem, partes):
    variante = 'dos' if 'dos' in partes else 'regla'; fija = [float(x[2:]) for x in partes if x.startswith('t=')]
    ad, fit, juez, r, ver, pol, nombre, med = prepara(nom, sem, variante); tasa = fija[0] if fija else V.tasa_para(SOBRECOSTE, med); d = V.disena(r, tasa, ENTRE); VigMemo.memo = {}
    global SAL_APP; SAL_APP = {('votos', 'regla'): 0, ('documentos', 'regla'): 0}.get((nom, variante), zlib.crc32((nom + variante).encode()) % 10 ** 6 * 10 ** 7)   # sorteos propios de cada aplicación
    base = dict(app=nom, semilla=sem, politica=nombre, variante=variante, ajuste_del_gasto='tasa garantizada %g' % tasa if fija else 'sobrecoste garantizado %g' % SOBRECOSTE, riesgo=r)
    def nuevo(s, adx=None): return VigMemo(adx or ad, pol, r, diseno=d, semilla=s, veredicto=ver)
    v0 = nuevo(0); T = {c: v0.todo(c) for c in juez}      # cada caso del juez, resuelto de verdad una vez
    gp = np.array([T[c][0].g for c in juez]); F = {c: T[c][1][0] for c in juez}; gref = np.array([T[c][2][2] for c in juez]); tj = float(np.mean(list(F.values())))
    guarda(prueba='preparación', **base, ajuste=len(fit), juez=len(juez), medidas_ajuste=med, diseno=d, juez_coste_politica=gp.mean(), juez_tasa_fallos=tj, juez_fallos=int(sum(F.values())), juez_referencia=gref.mean(),
           juez_auditoria_cortada=float(np.mean([T[c][1][1] for c in juez])), juez_auditoria_entera=float(np.mean([T[c][2][2] - T[c][0].g for c in juez])), segundos=time.time() - T0)
    cad = Cache(ad); pm = PolMemo(pol)
    if nom == 'votos': mal = ad; acu = {c: np.bincount(ad.v[c], minlength=10).max() / len(ad.v[c]) for c in juez}; dif = [c for c in juez if acu[c] < .9]; cmal = cad; cambio = 'imágenes difíciles (acuerdo < 0,9)'
    elif nom == 'documentos': mal = baraja(ad); dif = juez; cmal = Cache(mal); cambio = 'puntuación barajada'
    else: mal = None

    if 'quieto' in partes:
        reg = io.StringIO(); o = juez[:]; random.Random(999).shuffle(o); v = V.Vigilante(ad, pol, r, diseno=d, semilla=0, registro=reg, veredicto=ver); [v.caso(c) for c in o]; h = v.cierra(); L = reg.getvalue().splitlines()
        a = V.verifica(L); b = V.verifica(L, ad, pol, ver); guarda(prueba='registro real', **base, lineas=len(L), bytes=len(reg.getvalue()), huella=h, cadena_y_reglas=a['ok'], decisiones_repetidas=b['ok'], auditorias=v.centinelas + v.rafaga, segundos=time.time() - T0)
        f2 = f1 = 0; c2 = []; c1 = []; a2 = []; na = []; dis = []; rep = 0
        for s in range(200):
            o = juez[:]; random.Random(1000 + s).shuffle(o); v = nuevo(s); [v.caso(c) for c in o]; f2 += v.alarma; c2.append(v.coste / len(o)); a2.append(v.coste_auditoria / len(o)); na.append((v.centinelas + v.rafaga) / len(o)); dis.append(v.guardia.disparos)
            e = N.Ejecutor(cad, pm, r, semilla=s); c1.append(sum(e.caso(c)[1] for c in o) / len(o)); f1 += e.alarma; rep += 1
            if rep >= 100 and time.time() - T0 > 40: break
        c2, c1 = np.array(c2), np.array(c1); i = np.random.default_rng(0).integers(0, rep, (2000, rep)); qq = c2[i].sum(1) / c1[i].sum(1)
        guarda(prueba='sin cambio, órdenes del juez', **base, ordenes=rep, casos_por_orden=len(juez), falsas_alarmas_v2=int(f2), falsas_alarmas_v1=int(f1), garantia_v2_por_orden=(len(juez) + d['m']) / d['entre'],
               coste_politica_sola=gp.mean(), coste_referencia=gref.mean(), coste_v2=c2.mean(), coste_v1=c1.mean(), v2_entre_v1=c2.sum() / c1.sum(), intervalo_95=[float(np.quantile(qq, .025)), float(np.quantile(qq, .975))],
               sobrecoste_auditoria_v2=float(np.mean(a2)) / gp.mean(), sobrecoste_auditoria_v1=c1.mean() / gp.mean() - 1, auditorias_por_caso_v2=float(np.mean(na)), disparos_por_orden=float(np.mean(dis)),
               ahorro_v2=1 - c2.mean() / gref.mean(), ahorro_v1=1 - c1.mean() / gref.mean(), segundos=time.time() - T0)

    if 'largo' in partes:
        NL = 100000; fa = 0; na = []; cs = []; rep = 0; k = len(juez); cuando = []
        for s in range(100):
            g = random.Random(5000 + s + 100000 * sem + SAL_APP).random; v = nuevo(s); n = 0
            while n < NL and not v.alarma: v.caso(juez[int(g() * k)]); n += 1
            fa += v.alarma; na.append((v.centinelas + v.rafaga) / n); cs.append(v.coste / n); rep += 1
            if v.alarma: cuando.append(n)
            if time.time() - T0 > 50: break
        guarda(prueba='sin cambio, tramos largos con reposición', **base, tramos=rep, casos_por_tramo=NL, falsas_alarmas_v2=int(fa), casos_hasta_la_falsa_alarma=cuando, garantia_media_por_tramo=(NL + d['m']) / d['entre'], auditorias_por_caso=float(np.mean(na)),
               cota_gasto_si_riesgo_r=d['tasa_r'], gasto_previsto_con_la_tasa_del_juez=V.gasto(d, tj), sobrecoste_auditoria=float(np.mean(cs)) / gp.mean() - 1, segundos=time.time() - T0)

    if 'cambio' in partes and mal is not None:
        vm = nuevo(0, mal); FM = {}; gm = []
        for c in dif: n_, a_, _ = vm.todo(c); FM[c] = a_[0]; gm.append(n_.g)
        tm = float(np.mean(list(FM.values()))); CAP2, CAP1 = 60000, 20000; r2 = []; r1 = []; pre2 = pre1 = 0; kd = len(dif)
        for s in range(100):
            g = random.Random(s); o = juez[:]; g.shuffle(o); o = o[:len(o) // 2]; u = [dif[int(g.random() * kd)] for _ in range(CAP2)]
            v = nuevo(s); [v.caso(c) for c in o]
            if v.alarma: pre2 += 1
            else:
                v.ad = mal; n = err = 0; a0 = v.centinelas + v.rafaga
                for c in u:
                    v.caso(c); n += 1; err += FM[c]
                    if v.alarma: break
                r2.append((n, err, v.alarma, v.centinelas + v.rafaga - a0))
            if time.time() - T0 < 42:
                e = N.Ejecutor(cad, pm, r, semilla=1000 + s); [e.caso(c) for c in o]
                if e.alarma: pre1 += 1
                else:
                    e.ad = cmal; n = err = 0
                    for c in u[:CAP1]:
                        e.caso(c); n += 1; err += FM[c]
                        if e.alarma: break
                    r1.append((n, err, e.alarma))
            if time.time() - T0 > 52: break
        r2 = np.array(r2, float); r1 = np.array(r1, float).reshape(-1, 3)
        guarda(prueba='cambio real', **base, cambio=cambio, casos_del_cambio=kd, tasa_antes=tj, tasa_despues=tm, veces_la_promesa=tm / r, coste_politica_tras_el_cambio=float(np.mean(gm)),
               v2=dict(repeticiones=len(r2), avisos_antes_del_cambio=pre2, avisa=float(r2[:, 2].mean()), tope=CAP2, casos_hasta_avisar=q3(r2[:, 0]), fallos_antes_de_avisar=q3(r2[:, 1]), auditorias_tras_el_cambio=q3(r2[:, 3])),
               v1=dict(repeticiones=len(r1), avisos_antes_del_cambio=pre1, avisa=float(r1[:, 2].mean()), tope=CAP1, casos_hasta_avisar=q3(r1[:, 0]), fallos_antes_de_avisar=q3(r1[:, 1])) if len(r1) else None,
               retraso_prometido_triple=d['D'], aplica_la_promesa=bool(tm >= 3 * r), segundos=time.time() - T0)

    if 'triple' in partes:
        malos = [c for c in juez if F[c]]; buenos = [c for c in juez if not F[c]]; kb, kg, kj = len(malos), len(buenos), len(juez); out = {}
        if not kb: guarda(prueba='riesgo al triple con casos reales', **base, nota='el juez no tiene ningún fallo: no se puede hacer'); return
        for nombre_, calienta in (('desde el arranque', 0), ('tras 5.000 casos normales', 5000)):
            res = []; antes = 0
            for s in range(150):
                g = random.Random(9000 + s + 100000 * sem + SAL_APP).random; v = nuevo(s)
                for _ in range(calienta): v.caso(juez[int(g() * kj)])
                if v.alarma: antes += 1; continue
                n = err = 0
                while n < d['D'] and not v.alarma:
                    b = g() < 3 * r; v.caso(malos[int(g() * kb)] if b else buenos[int(g() * kg)]); n += 1; err += b
                res.append((n, err, v.alarma))
                if time.time() - T0 > (30 if not calienta else 50): break
            res = np.array(res, float); out[nombre_] = dict(repeticiones=len(res), avisos_antes=antes, avisa_dentro_del_retraso=float(res[:, 2].mean()), casos_hasta_avisar=q3(res[:, 0]), fallos_antes_de_avisar=q3(res[:, 1]))
        res = []
        for s in range(40):
            if time.time() - T0 > 56: break
            g = random.Random(9000 + s + 100000 * sem + SAL_APP).random; e = N.Ejecutor(cad, pm, r, semilla=s); n = 0
            while n < min(d['D'], 20000) and not e.alarma: e.caso(malos[int(g() * kb)] if g() < 3 * r else buenos[int(g() * kg)]); n += 1
            res.append((n, e.alarma))
        res = np.array(res, float).reshape(-1, 2)
        guarda(prueba='riesgo al triple con casos reales', **base, fallos_distintos_en_el_juez=kb, retraso_prometido=d['D'], probabilidad_prometida=1 - d['falla'], v2=out,
               v1=dict(repeticiones=len(res), avisa=float(res[:, 1].mean()), tope=min(d['D'], 20000), casos_hasta_avisar=q3(res[:, 0])) if len(res) else None, segundos=time.time() - T0)


if __name__ == '__main__':
    if sys.argv[1] == 'basicas': basicas()
    elif sys.argv[1] == 'tabla': tabla(sys.argv[2])
    else: real(sys.argv[2], int(sys.argv[3]), sys.argv[4:])
