"""Vigilar (versión 2): auditar poco, avisar con garantía, volver a la referencia y dejar un registro verificable.

No conoce ninguna aplicación. Sirve cualquier adaptador del contrato actual y cualquier política con corre(adaptador, raíz, conoce)
que devuelva un nodo con .e (estado), .n (pasos) y .g (coste), como la de la versión 1.

Piezas (enunciados y demostraciones en VIGILAR.md):
  Alarma     detector con apuestas mezcladas y reinicio de investigacion/nucleo_alarma/detector.py, con reloj general.
  Guardia    cuándo auditar: un centinela al azar por bloque de m casos; si un centinela falla, ráfaga que audita todo hasta n2
             casos y que se suelta antes si la sospecha se apaga. Avisa la Alarma, nunca la ráfaga por sí sola.
  disena     elige (m, n2, suelta) y el umbral para un gasto de auditoría dado y calcula el retraso que se puede prometer.
  Vigilante  aplica la política, audita cortando cuando el veredicto ya es seguro (si el adaptador sabe decirlo), vuelve a la
             referencia al avisar y encadena cada decisión con SHA-256.
  verifica   comprueba un registro: cadena, reglas de vigilancia y, si se le dan adaptador y política, cada decisión."""
import collections, hashlib, json, math, random, sys
import numpy as np

APUESTAS = (1.5, 2.0, 3.0, 5.0, 10.0)


class Alarma:
    """R_c <- (R_c + masa) * L_c(fallo); avisa si la media de los R_c llega al umbral y entonces vuelve a cero.
    L_c(1) = c, L_c(0) = (1 - c r)/(1 - r). La masa es lo que se suma al reloj ANTES de ver el caso: con masa 1 por caso es
    exactamente detector.py. Garantía (T1): E[avisos] <= E[masa total] / umbral mientras el riesgo no pase de r."""
    def __init__(s, r, umbral, veces=APUESTAS):
        assert 0 < r < 1 and umbral > 0; s.veces = [float(c) for c in veces if c * r < 1]; assert s.veces
        s.r, s.A, s.avisos, s.m = r, float(umbral), 0, 0.0; s.baja = [(1 - c * r) / (1 - r) for c in s.veces]; s.reinicia()
    def reinicia(s): s.R = [0.0] * len(s.veces); s.pend = 0.0
    def reloj(s, masa=1.0): s.pend += masa
    def audita(s, fallo):
        p = s.pend; s.R = [(x + p) * l for x, l in zip(s.R, s.veces if fallo else s.baja)]; s.pend = 0.0; s.m = sum(s.R) / len(s.R)
        if s.m >= s.A: s.avisos += 1; s.reinicia(); return True
        return False


class Guardia:
    """Estado de la vigilancia, sin aplicación. toca() dice ANTES de ver el caso si se audita (0 no, 1 centinela, 2 ráfaga);
    anota(fallo) recibe el resultado de la auditoría y devuelve (disparo, aviso).
    Cada centinela fallido dispara: suma masa 1 al detector y abre su propia ráfaga, con su cuenta (auditorías, fallos). Se audita
    todo mientras quede alguna abierta. Una ráfaga se cierra a las n2 auditorías o antes, si su propia mezcla de apuestas cae
    por debajo de `suelta` (la sospecha se ha apagado)."""
    def __init__(s, riesgo, diseno, semilla=0):
        d = diseno; s.m, s.n2, s.eps = int(d['m']), int(d['n2']), float(d['eps'])
        s.det = Alarma(riesgo, d['A'], d.get('apuestas', APUESTAS)); s.bajo = frontera(riesgo, s.n2, d.get('suelta', 0.0), s.det.veces)
        s.rng = random.Random(semilla); s.disparos = 0; s.i = 0; s.pos = -1; s.cent = False; s.reinicia()
    def reinicia(s): s.raf = []; s.det.reinicia()      # los bloques de centinelas siguen su cuenta
    def toca(s):
        k = s.i % s.m
        if k == 0: s.pos = s.rng.randrange(s.m)        # posición del centinela, sorteada sin mirar ningún caso
        s.cent = k == s.pos; s.i += 1; s.det.pend += s.eps
        return 1 if s.cent else 2 if s.raf else 0
    def anota(s, fallo):
        fallo = bool(fallo); aviso = s.det.audita(fallo); disparo = s.cent and fallo
        if s.raf: s.raf = [(n + 1, k + fallo) for n, k in s.raf if n + 1 < s.n2 and k + fallo >= s.bajo[n + 1]]
        if disparo: s.raf.append((0, 0)); s.det.pend += 1.0; s.disparos += 1
        if aviso: s.reinicia()
        return disparo, aviso


# ---------------------------------------------------------------- diseño y retraso prometido
def _mezcla(r, veces):
    """log de la mezcla de apuestas tras n auditorías con k fallos, partiendo de masa 1."""
    V = [c for c in veces if c * r < 1]; a = [math.log(c) for c in V]; b = [math.log((1 - c * r) / (1 - r)) for c in V]; w = math.log(len(V))
    def f(n, k):
        z = [k * x + (n - k) * y for x, y in zip(a, b)]; t = max(z); return t + math.log(sum(math.exp(x - t) for x in z)) - w
    return f


def frontera(r, n2, suelta, veces=APUESTAS):
    """bajo[n]: fallos mínimos para que una ráfaga siga abierta tras n auditorías (mezcla >= suelta). No decrece con n."""
    if not suelta: return [0] * (n2 + 1)
    f = _mezcla(r, veces); l = math.log(suelta); out = [0]; k = 0
    for n in range(1, n2 + 1):
        while f(n, k) < l: k += 1
        out.append(k)
    return out


def cruces(q, r, A, n2, suelta=0.0, veces=APUESTAS):
    """C[n], n = 0..n2: probabilidad de que, con fallos independientes de probabilidad q y partiendo de masa 1, la mezcla de
    apuestas llegue a A en n auditorías o menos sin caer antes por debajo de `suelta`. Programación dinámica exacta."""
    f = _mezcla(r, veces); lA = math.log(A); ls = math.log(suelta) if suelta else None
    p = np.zeros(64); p[0] = 1.0; ks = kb = 0; C = np.zeros(n2 + 1); hecho = 0.0
    for n in range(1, n2 + 1):
        p[1:] = p[1:] * (1 - q) + p[:-1] * q; p[0] *= 1 - q
        while f(n, ks) < lA: ks += 1                    # con ks fallos o más en n auditorías ya se ha llegado; no baja al crecer n
        while ks + 2 > len(p): p = np.r_[p, np.zeros(len(p))]
        hecho += p[ks:].sum(); p[ks:] = 0.0; C[n] = hecho
        if ls is not None:
            while f(n, kb) < ls: kb += 1                # con menos de kb fallos la ráfaga se suelta
            p[:kb] = 0.0
        if p.sum() < 1e-12: C[n:] = hecho; break
    return C


def largos(theta, r, N, suelta, veces=APUESTAS):
    """L[n2], n2 = 0..N: auditorías medias que pide una ráfaga de tope n2 con riesgo constante theta si nunca avisa (cota de su gasto)."""
    if not suelta: return np.arange(N + 1, dtype=float)
    bajo = frontera(r, N, suelta, veces); p = np.zeros(bajo[-1] + 2); p[0] = 1.0; v = np.zeros(N + 1); v[0] = 1.0     # v[n] = P(abierta tras n auditorías)
    for n in range(1, N):
        f = p[-1] * theta; p[1:] = p[1:] * (1 - theta) + p[:-1] * theta; p[0] *= 1 - theta; p[-1] += f      # la última casilla junta todo lo que queda por encima
        p[:bajo[n]] = 0.0; v[n] = p.sum()
        if v[n] < 1e-13: break
    return np.r_[0.0, np.cumsum(v)[:-1]]


def retraso(C, n2, m, q, falla):
    """Menor D tal que, si el riesgo pasa a ser >= q, hay aviso en D casos con probabilidad >= 1 - falla sea cual sea el pasado (T-R):
    suma sobre j de q (1-q)^(j-1) C[min(n2, D + 1 - (j+1) m)] >= 1 - falla. -> (D, probabilidad) o None."""
    J = int(math.log(1e-9) / math.log(1 - q)) + 2; j = np.arange(1, J + 1); w = q * (1 - q) ** (j - 1.0)
    P = lambda D: float((w * C[np.clip(D + 1 - (j + 1) * m, 0, n2)]).sum())
    lo, hi = 0, (J + 1) * m + n2
    if P(hi) < 1 - falla: return None
    while hi - lo > 1:
        mid = (lo + hi) // 2; lo, hi = (lo, mid) if P(mid) >= 1 - falla else (mid, hi)
    return hi, P(hi)


def disena(riesgo, tasa, entre=2e6, veces=3.0, falla=.1, holgura=1.0, reparto=1.0, sueltas=(.05, .1, .15, .2, .3, .4), apuestas=APUESTAS):
    """Diseño de vigilancia con el menor retraso prometido para un gasto dado.

    riesgo: el prometido (r).  tasa: auditorías por caso que como mucho se gastan, de media, mientras el riesgo no pase de holgura*r.
    entre: casos por falsa alarma, como mínimo (E[avisos en N casos buenos] <= (N + m)/entre).
    Promesa de retraso: si el riesgo pasa a ser >= veces*r, hay aviso en D casos con probabilidad >= 1 - falla, sea cual sea el pasado."""
    assert 0 < tasa <= 1 and veces * riesgo < 1; q = veces * riesgo; th = holgura * riesgo; V = [float(c) for c in apuestas if c * riesgo < 1]; mejor = None
    m0 = max(1, math.ceil(1 / tasa - 1e-9)); umbral = lambda m: math.exp(math.ceil(math.log(entre * (1 + reparto) * riesgo / m) * 100) / 100)   # hacia arriba: nunca menos que el que pide la garantía
    g = max(q * math.log(c) + (1 - q) * math.log((1 - c * riesgo) / (1 - riesgo)) for c in V); N = int(4 * (math.log(max(umbral(m0), 3.0)) + 3) / g) + 50
    for su in sueltas:
        L = largos(th, riesgo, N, su, V); m = m0; n2 = None
        for vuelta in range(3):                    # las dos primeras eligen n2 y m; la tercera calcula las cifras exactas del elegido
            if umbral(m) <= 1: n2 = None; break
            C = cruces(q, riesgo, umbral(m), N, su, V)
            if vuelta == 2: x = retraso(C, n2, m, q, falla); break
            x = None
            for k in sorted({int(np.searchsorted(C, f * C[-1])) for f in (.5, .7, .8, .9, .95, .98, .995, .9999)} - {0}):
                m2 = max(m0, math.ceil((1 + th * L[k]) / tasa - 1e-9)); y = retraso(C, k, m2, q, falla)
                if y and (x is None or y[0] < x[0]): x = y; n2, mm = k, m2
            if x is None: n2 = None; break
            m = mm
        if n2 is None or x is None: continue
        if mejor is None or x[0] < mejor['D']:
            mejor = dict(riesgo=riesgo, entre=entre, veces=veces, falla=falla, holgura=holgura, tasa=tasa, m=m, n2=n2, suelta=su, A=umbral(m), eps=reparto * riesgo / m, D=x[0], potencia=x[1], apuestas=V)
    if mejor: mejor['tasa_r'] = gasto(mejor, riesgo)
    return mejor


def gasto(d, theta):
    """Auditorías por caso, de media y como mucho, con riesgo constante theta (centinelas más ráfagas)."""
    return (1 + theta * float(largos(theta, d['riesgo'], d['n2'], d.get('suelta', 0.0), d['apuestas'])[-1])) / d['m']


def retraso_medio(d, veces):
    """Cota de la media de casos hasta el aviso si el riesgo pasa a veces*r, solo con centinelas (red de seguridad, T3 de nucleo_alarma)."""
    r = d['riesgo']; q = veces * r; V = d['apuestas']; mejor = None
    for c in V:
        g = q * math.log(c) + (1 - q) * math.log((1 - c * r) / (1 - r))
        if g > 0: n = (math.log(d['A'] * len(V) / d['eps']) + math.log(c)) / g; mejor = n if mejor is None else min(mejor, n)
    return None if mejor is None else d['m'] * (mejor + 1)


def suelo(theta, rho, D, falla=.1, alfa=.05, horizonte=1e5):
    """Auditorías por caso que necesita CUALQUIER vigilancia en marcha buena (T3 de nucleo_auditoria)."""
    kl = lambda x, y: (x * math.log(x / y) if x else 0.0) + ((1 - x) * math.log((1 - x) / (1 - y)) if x < 1 else 0.0)
    a = -math.log(1 - alfa) * D / horizonte
    return (1 - alfa) * kl(a, 1 - falla) / (D * kl(theta, rho)) if a < 1 - falla else 0.0


# ---------------------------------------------------------------- ejecución
def corre(ad, pol, caso, raiz=None, z=None):
    """La política sobre un caso, sin mirar la respuesta. raiz(caso) -> nodo inicial. Si no se da: la función raiz(ad, caso, z, conoce)
    del módulo de la política, si la tiene (el núcleo 2, con z = sorteo del caso), y si no el Nodo de la versión 1."""
    if raiz is not None: return pol.corre(ad, raiz(caso), False)
    f = getattr(sys.modules.get(type(pol).__module__), 'raiz', None)
    if f is not None: return pol.corre(ad, f(ad, caso, z, False), False)
    import nucleo; return pol.corre(ad, nucleo.Nodo(ad, ad.inicio(caso), 0, 0.0, False), False)


def sorteo(semilla, i, caso):
    """Uniforme en [0, 1) propio del caso i, que cualquiera puede recalcular con la semilla del registro."""
    return int(hashlib.sha256(f'{semilla}|{i}|{caso}'.encode()).hexdigest()[:13], 16) / 16 ** 13


def referencia(ad, caso):
    """La acción habitual hasta que no quede nada. -> (estado, pasos, coste)."""
    e = ad.inicio(caso); n = 0; g = 0.0
    while True:
        acc = ad.acciones(e)
        if not acc: return e, n, g
        e = ad.aplica(e, acc[0][0]); n += 1; g += acc[0][1]


def audita(ad, parada, veredicto=None):
    """Sigue la referencia desde la parada hasta que el veredicto sea seguro (o hasta el final). -> (fallo, coste, pasos, cortada)."""
    e = parada; n = 0; g = 0.0
    while True:
        acc = ad.acciones(e)
        if veredicto is not None and acc:
            v = veredicto(parada, e)
            if v is not None: return float(v), g, n, True
        if not acc: return float(ad.fallo(parada)), g, n, False
        e = ad.aplica(e, acc[0][0]); n += 1; g += acc[0][1]


class Fin:
    __slots__ = ('e', 'n', 'g')
    def __init__(s, e, n, g): s.e, s.n, s.g = e, n, g


def _huella(previa, registro):
    t = json.dumps(registro, sort_keys=True, separators=(',', ':'), default=str); return hashlib.sha256((previa + t).encode()).hexdigest(), t


def huella_politica(pol):
    d = getattr(pol, 'd', None); return hashlib.sha256(json.dumps(d, sort_keys=True, default=str).encode()).hexdigest()[:16] if isinstance(d, dict) else type(pol).__name__


class Vigilante:
    """Aplica la política en producción.

    caso(c) -> (nodo final, coste). .alarma dice si ya trabaja con la referencia; rearma() vuelve a la política (tras volver a
    probar su riesgo con casos nuevos). veredicto(parada, ahora): opcional; 0 o 1 si con lo consultado en `ahora` ya es seguro
    que parar en `parada` acierta o falla, None si aún no. Si falta, se usa adaptador.veredicto si existe; si tampoco, la
    auditoría llega hasta la referencia. registro: archivo abierto para escribir; cada línea lleva la huella encadenada."""
    def __init__(s, ad, pol, riesgo, tasa=.02, entre=2e6, diseno=None, semilla=0, registro=None, veredicto=None, raiz=None):
        s.ad, s.pol, s.riesgo, s.reg, s.semilla = ad, pol, riesgo, registro, semilla
        s.ver = veredicto if veredicto is not None else getattr(ad, 'veredicto', None); s.raiz = raiz
        s.d = None if getattr(ad, 'exacto', False) else (diseno or disena(riesgo, tasa, entre))
        s.guardia = Guardia(riesgo, s.d, semilla) if s.d else None; s.alarma = False; s.avisos = []
        s.n = 0; s.coste = 0.0; s.coste_auditoria = 0.0; s.centinelas = 0; s.rafaga = 0; s.fallos = 0
        s.huella, t = _huella('', dict(v='vigilancia-2', ad=getattr(ad, 'nombre', '?'), riesgo=riesgo, diseno=s.d, semilla=semilla, politica=huella_politica(pol), corta=s.ver is not None))
        if s.reg is not None: s.reg.write(t[:-1] + ',"h":"%s"}\n' % s.huella[:16])

    # las tres cosas que se hacen con un caso; solo _audita mira la respuesta
    def _politica(s, caso): return corre(s.ad, s.pol, caso, s.raiz, sorteo(s.semilla, s.n - 1, caso))
    def _referencia(s, caso): return referencia(s.ad, caso)
    def _audita(s, parada): return audita(s.ad, parada, s.ver)

    def _apunta(s, r):
        s.huella, t = _huella(s.huella, r); s.reg.write(t[:-1] + ',"h":"%s"}\n' % s.huella[:16])
    def caso(s, caso):
        i = s.n; s.n += 1
        if s.alarma or s.guardia is None:
            if s.alarma: e, n, g = s._referencia(caso); nodo = Fin(e, n, g)
            else: nodo = s._politica(caso); g = nodo.g
            s.coste += g
            if s.reg is not None: s._apunta(dict(i=i, caso=caso, modo='r' if s.alarma else 'p', n=nodo.n, g=g))
            return nodo, g
        t = s.guardia.toca(); nodo = s._politica(caso); g = nodo.g
        if not t:
            s.coste += g
            if s.reg is not None: s._apunta(dict(i=i, caso=caso, modo='p', n=nodo.n, g=g))
            return nodo, g
        f, ga, na, corta = s._audita(nodo.e); g += ga; s.coste += g; s.coste_auditoria += ga; s.fallos += f > 0
        if t == 1: s.centinelas += 1
        else: s.rafaga += 1
        disparo, aviso = s.guardia.anota(f)
        if aviso: s.alarma = True; s.avisos.append(i)
        if s.reg is not None: s._apunta(dict(i=i, caso=caso, modo='p', n=nodo.n, g=g, a=t, f=f, ga=ga, na=na, corta=corta, R=s.guardia.det.m, d=int(disparo), al=int(aviso)))
        return nodo, g
    def rearma(s, pol=None):
        """Vuelve a la política. Llamar solo después de probar otra vez su riesgo con casos nuevos (confianza del intento j: 6*delta/(pi^2 j^2))."""
        if pol is not None: s.pol = pol
        s.alarma = False
        if s.guardia: s.guardia.reinicia()
        if s.reg is not None: s._apunta(dict(i=s.n, rearme=1, politica=huella_politica(s.pol)))
    def cierra(s):
        """Última línea del registro: totales y huella completa. Publicar esa huella impide reescribir el registro sin que se note."""
        r = dict(cierre=1, casos=s.n, coste=s.coste, coste_auditoria=s.coste_auditoria, centinelas=s.centinelas, rafaga=s.rafaga, fallos_vistos=s.fallos,
                 disparos=s.guardia.disparos if s.guardia else 0, avisos=s.avisos, alarma=s.alarma)
        if s.reg is not None: s._apunta(r); s.reg.write(json.dumps(dict(huella=s.huella)) + '\n'); s.reg.flush()
        return s.huella


def verifica(lineas, ad=None, pol=None, veredicto=None, raiz=None):
    """Comprueba un registro. Siempre: (1) la cadena de huellas; (2) que cada auditoría, disparo, aviso y vuelta a la referencia es
    la que dictan las reglas, repitiendo la vigilancia con la semilla y los fallos apuntados. Con adaptador y política:
    (3) repite cada decisión y cada auditoría y compara pasos, costes y fallos. -> dict(ok, registros, errores)."""
    L = [json.loads(x) for x in lineas if x.strip()]; err = []; previa = ''; G = None; alarma = False; tot = collections.Counter(); V = None
    for k, r in enumerate(L):
        if 'huella' in r:
            if r['huella'] != previa: err.append((k, 'huella final'))
            continue
        h = r.pop('h', None); previa, _ = _huella(previa, r)
        if previa[:16] != h: err.append((k, 'cadena rota')); break
        if k == 0:
            cab = r
            if cab.get('diseno'): G = Guardia(cab['riesgo'], cab['diseno'], cab['semilla'])
            if ad is not None:
                if pol is not None and huella_politica(pol) != cab['politica']: err.append((0, 'política distinta'))
                V = Vigilante(ad, pol, cab['riesgo'], diseno=cab['diseno'], semilla=cab['semilla'], veredicto=veredicto, raiz=raiz)
                if cab['corta'] != (V.ver is not None): err.append((0, 'veredicto anticipado distinto'))
            continue
        if 'rearme' in r:
            alarma = False
            if G: G.reinicia()
            continue
        if 'cierre' in r:
            for a, b in (('casos', tot['n']), ('centinelas', tot[1]), ('rafaga', tot[2]), ('fallos_vistos', tot['f'])):
                if r[a] != b: err.append((k, 'total ' + a))
            if abs(r['coste'] - tot['g']) > 1e-6 * (1 + abs(tot['g'])) or bool(r['alarma']) != alarma: err.append((k, 'total coste o alarma'))
            continue
        if r['i'] != tot['n']: err.append((k, 'numeración'))
        tot['n'] += 1; tot['g'] += r['g']
        if (r['modo'] == 'r') != alarma: err.append((k, 'modo')); alarma = r['modo'] == 'r'
        if r['modo'] == 'p' and G:
            t = G.toca()
            if r.get('a', 0) != t: err.append((k, 'auditoría fuera de regla')); break
            if t:
                d, al = G.anota(r['f']); tot[t] += 1; tot['f'] += r['f'] > 0
                if (d, al) != (bool(r['d']), bool(r['al'])) or abs(G.det.m - r['R']) > 1e-9 * (1 + abs(r['R'])): err.append((k, 'disparo, aviso o estadístico')); break
                alarma = al
        if V is not None and not err:
            V.n = r['i'] + 1
            if r['modo'] == 'r': e, n, g = V._referencia(r['caso']); ok = n == r['n'] and abs(g - r['g']) < 1e-9 * (1 + abs(g))
            else:
                nodo = V._politica(r['caso']); g = nodo.g; ok = nodo.n == r['n']
                if r.get('a'): f, ga, na, corta = V._audita(nodo.e); g += ga; ok = ok and f == r['f'] and na == r['na'] and abs(ga - r['ga']) < 1e-9 * (1 + abs(ga))
                ok = ok and abs(g - r['g']) < 1e-9 * (1 + abs(g))
            if not ok: err.append((k, 'decisión no reproducida'))
    return dict(ok=not err, registros=len(L), errores=err[:10])


# ---------------------------------------------------------------- calibración del gasto
def mide_costes(ad, pol, casos, veredicto=None, raiz=None):
    """Con casos ya resueltos: coste medio de la política, de auditar cortando y de auditar entera, y fallos. Para fijar la tasa."""
    g = []; a = []; b = []; f = []
    for c in casos:
        n = corre(ad, pol, c, raiz, sorteo('calibra', len(g), c)); x = audita(ad, n.e, veredicto); y = audita(ad, n.e); assert x[0] == y[0], 'el veredicto anticipado no coincide con la referencia'
        g.append(n.g); a.append(x[1]); b.append(y[1]); f.append(x[0])
    return dict(casos=len(g), coste_politica=float(np.mean(g)), coste_auditoria=float(np.mean(a)), coste_auditoria_entera=float(np.mean(b)), fallos=int(sum(f)))


def tasa_para(sobrecoste, medidas):
    """Auditorías por caso que caben en un sobrecoste dado (fracción del coste de la política)."""
    return min(1.0, sobrecoste * medidas['coste_politica'] / max(medidas['coste_auditoria'], 1e-12))


# ---------------------------------------------------------------- complementos de adaptadores existentes (no son vigilancia)
def veredicto_votos(ad):
    """Para ad_votos.Votos sin tocarlo (T1 de nucleo_auditoria; exige saber de antemano cuántos votos tendrá el panel):
    con d = mejor cuenta ajena - cuenta de la clase elegida y q votos por llegar, acierto seguro si d <= -q y fallo seguro si d > q."""
    def v(parada, ahora):
        j = parada[2].index(max(parada[2])); h = ahora[2]; q = len(ad.v[ahora[0]]) - ahora[1]; d = max(x for i, x in enumerate(h) if i != j) - h[j]
        return 0.0 if d <= -q else 1.0 if d > q else None
    return v
