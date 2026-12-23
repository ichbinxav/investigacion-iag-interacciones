"""Candidato ECO (ideas 54 y 61): una ley de otro lenguaje + las situaciones donde esa ley falla SIEMPRE igual.
Que hace. Toma las mejores leyes que acaban de proponer los demas lenguajes y repasa con ellas los datos de ajuste.
 'Situacion' = (salida anterior, entrada) o solo (entrada). Cuando una situacion se ha visto varias veces hay eco:
   - si la ley fallo una vez y al volver acierta, era azar: se queda la ley;
   - si al volver sale otra vez lo mismo que la ley no esperaba, es una excepcion fija: en esa situacion manda lo visto.
 No es una regla a mano sino una mezcla honrada: cada situacion es 'normal' (vale la ley) o 'propia' (tabla local) con
 probabilidad a priori pi; pi, y la clase de situacion, se eligen por la evidencia de los datos de ajuste tomados en orden.
 Con azar puro pi sale 0 y el candidato NO propone nada (lista vacia): la maquina queda como estaba.
Como consigue las leyes de los demas (ojo, es un atajo): al llamarse aplica(), envuelve EN MEMORIA el ajusta() de los
 lenguajes cargados por nucleo.carga (modulos 'lenguajes_*') para guardar lo ultimo que devolvieron. No vuelve a ajustarlos,
 asi que casi no gasta tiempo. Si no encuentra esas leyes (otro orden, otro modo de cargar) devuelve [] y no molesta.
Limites: solo entradas y salidas enteras. Con reales dos situaciones casi nunca coinciden (lo avisa UNION.md).
 No usa los ecos para reajustar la ley de fondo (UNION.md, seccion 5: eso la estropea)."""
import math, sys, time

ALFAS = (.05, .4)                     # cuanto se fia la tabla local de lo ya visto en una situacion
PIS = (.01, .03, .08, .2)             # proporcion a priori de situaciones con tabla propia (raras: nunca mas de una de cada cinco)
RARO = 8.                             # un valor nunca visto se reparte entre al menos 8 posibles


def _firma(E):
    E = [e for e in E if len(e) > 1]
    return (len(E), sum(len(e) for e in E), repr(E[-1][-1]) if E else '')


def _oye(l):
    "guarda lo ultimo que devuelve ajusta() de un lenguaje, sin cambiar lo que devuelve"
    if getattr(l, '_eco_oye', False): return
    f = l.ajusta
    def ajusta(E, forma, memoria, segundos, *a, **k):
        M = f(E, forma, memoria, segundos, *a, **k)
        try: l._eco = (_firma(E), list(M[:2]), memoria)
        except Exception: pass
        return M
    try: l.ajusta = ajusta; l._eco_oye = True
    except Exception: pass


def _lme(a, b):
    m = max(a, b); return m + math.log(math.exp(a - m) + math.exp(b - m))


class Modelo:
    "ley de fondo + tabla de situaciones con vida propia. Estado = (estado de la ley de fondo, ultima salida vista)"
    def __init__(s, base, clase, pi, alfa, K, T, bits, cuenta, leng=None, mem=None):
        s.base, s.clase, s.pi, s.alfa, s.K, s.T, s.bits, s.cuenta, s.leng, s.mem = base, clase, pi, alfa, K, T, float(bits), cuenta, leng, mem
    def _c(s, z, u): return (z[1], u) if s.clase else u
    def inicia(s, o): return (s.base.inicia(o), tuple(o))
    def avanza(s, z, u, o): return (s.base.avanza(z[0], u, o), tuple(o))
    def _local(s, t, o):
        "probabilidad que la tabla local da a o. t = (peso de la ley, recuentos, visitas, mas visto) o None si la situacion es nueva"
        if t is None: return 1. / s.K if o in s.cuenta else 1. / (s.K * RARO)
        c = t[1].get(o, 0)
        return (c + s.alfa) / (t[2] + s.alfa * s.K) if (c or o in s.cuenta) else s.alfa / (t[2] + s.alfa * s.K) / RARO
    def logp(s, z, u, o):
        o = tuple(o); lb = max(-30., float(s.base.logp(z[0], u, o))); t = s.T.get(s._c(z, u)); w = t[0] if t else 1. - s.pi
        return max(-30., math.log(w * math.exp(lb) + (1. - w) * s._local(t, o) + 1e-300))
    def predice(s, z, u):
        p = tuple(s.base.predice(z[0], u)); t = s.T.get(s._c(z, u))
        if t is None or t[3] == p or t[0] > .85: return p
        q = t[3]; w = t[0]
        a = w * math.exp(max(-30., float(s.base.logp(z[0], u, p)))) + (1. - w) * s._local(t, p)
        b = w * math.exp(max(-30., float(s.base.logp(z[0], u, q)))) + (1. - w) * s._local(t, q)
        return q if b > a else p
    def texto(s):
        X = [(c, t) for c, t in s.T.items() if t[0] < .5]
        d = ' '.join(f"{c}->{t[3]}" for c, t in X[:3]).replace(' ', '')
        return s.base.texto()[:120] + f" | SALVO {len(X)} situaciones {'(salida anterior, entrada)' if s.clase else '(entrada)'} que al repetirse dan siempre otra cosa: {d}"


class Eco:
    nombre = 'eco'
    def _hermanos(s):
        H = []
        for n, m in list(sys.modules.items()):
            if n.startswith('lenguajes_'):
                for l in getattr(m, 'LENGUAJES', None) or []:
                    if l is not s and hasattr(l, 'ajusta'): H.append(l)
        return H
    def aplica(s, forma):
        ok = len(forma['salida']) > 0 and all(t == 'entero' for t in forma['salida']) and len(forma['entrada']) > 0 and all(e[2] for e in forma['entrada'])
        if ok:
            for l in s._hermanos(): _oye(l)
        return ok
    def ajusta(s, E, forma, memoria, segundos):
        t0 = time.process_time(); fin = t0 + .5 * min(segundos, 1.5); fm = _firma(E); E = [e for e in E if len(e) > 1]; n = sum(len(e) - 1 for e in E)
        if n < 16: return []
        B = []
        for l in s._hermanos():
            r = getattr(l, '_eco', None)
            if r and r[0] == fm: B += [(i, m, l, r[2]) for i, m in enumerate(r[1])]
        B.sort(key=lambda b: b[0])                       # primero la mejor ley de cada lenguaje
        vals = {tuple(o) for e in E for _, o in e[1:]}; K = len(vals) + 1; R = []
        for _, base, leng, mem in B:
            if time.process_time() > fin: break
            try: R += s._uno(base, leng, mem, E, vals, K)
            except Exception: continue
        R.sort(key=lambda r: -r[0])
        return [m for _, m in R[:1]]                     # una sola propuesta: no quitar sitio a las leyes de los demas
    def _uno(s, base, leng, mem, E, vals, K):
        "repasa los datos de ajuste con una ley de fondo y mira si alguna clase de situacion tiene excepciones que se repiten"
        P = []                                           # por paso: (salida anterior, entrada, salida, logp de la ley, prediccion de la ley)
        for e in E:
            z = base.inicia(e[0][1]); a = tuple(e[0][1])
            for u, o in e[1:]:
                o = tuple(o); P.append((a, u, o, max(-30., float(base.logp(z, u, o))), tuple(base.predice(z, u)))); z = base.avanza(z, u, o); a = o
        tot = sum(p[3] for p in P); mejor = None
        for clase in (0, 1):
            G = {}
            for a, u, o, lp, pr in P: G.setdefault((a, u) if clase else u, []).append((o, lp, pr))
            if len(G) > .8 * len(P): continue            # casi nada se repite: no hay eco que escuchar
            for alfa in ALFAS:
                S = {}
                for c, V in G.items():
                    cnt = {}; ll = le = 0.
                    for i, (o, lp, pr) in enumerate(V): ll += lp; le += math.log((cnt.get(o, 0) + alfa) / (i + alfa * K)); cnt[o] = cnt.get(o, 0) + 1
                    S[c] = (ll, le, cnt, len(V), V[-1][2])
                for pi in PIS:
                    a0, a1 = math.log(1 - pi), math.log(pi); ev = sum(_lme(a0 + x[0], a1 + x[1]) for x in S.values())
                    if mejor is None or ev > mejor[0]: mejor = (ev, clase, alfa, pi, S)
        if mejor is None: return []
        ev, clase, alfa, pi, S = mejor
        if ev - tot < 4. + math.log(2 * len(ALFAS) * len(PIS)): return []     # no gana a la ley sola con claridad: no hay nada que decir
        a0, a1 = math.log(1 - pi), math.log(pi); T = {}; cambia = 0
        for c, (ll, le, cnt, nv, pr) in S.items():
            d = (a1 + le) - (a0 + ll); w = 1. / (1. + math.exp(min(50., max(-50., d)))); top = max(cnt, key=cnt.get); T[c] = (w, cnt, nv, top)
            cambia += w < .5 and nv >= 2 and top != pr
        if not cambia: return []
        cuenta = {v: 1 for v in vals}
        bits = getattr(base, 'bits', 0.) + 8 + cambia * (math.log2(max(2, len(S))) + math.log2(K))
        return [(ev - .1 * bits * math.log(2), Modelo(base, clase, pi, alfa, K, T, bits, cuenta, leng, mem))]
    # lo que el nucleo haria con el lenguaje de la ley de fondo, se le pasa a el
    def recuerda(s, m, E, memoria):
        l = m.leng
        if l is not None and hasattr(l, 'recuerda') and m.mem is not None: l.recuerda(m.base, E, m.mem)
    def repara(s, m, E, forma, segundos):
        l = getattr(m, 'leng', None)
        return l.repara(m.base, E, forma, segundos) if l is not None and hasattr(l, 'repara') else []


LENGUAJES = [Eco()]
