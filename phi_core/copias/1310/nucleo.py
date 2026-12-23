"""PHI CORE. Una maquina, un bucle, varios lenguajes. No sabe en que universo esta.
 1 mira  2 cada lenguaje propone leyes  3 elige que probar: donde las leyes discrepan  4 comprueba con datos que nadie uso para ajustar
 5 se fia, o dice 'no lo se'  6 vigila si el mundo cambia  7 repara antes de reaprender  8 guarda lo comprobado para el siguiente universo
Interruptores para quitarle piezas y medir que aporta cada una: memoria, elige, comprueba, vigila, repara."""
import math, os, sys, time, importlib.util, copy
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
def carga(carpeta, atributo):
    o = []
    for f in sorted(os.listdir(os.path.join(AQUI, carpeta))):
        if f.endswith('.py') and not f.startswith('_'):
            s = importlib.util.spec_from_file_location(f'{carpeta}_{f[:-3]}', os.path.join(AQUI, carpeta, f)); m = importlib.util.module_from_spec(s); sys.modules[s.name] = m; s.loader.exec_module(m)
            if hasattr(m, atributo): o.append(getattr(m, atributo))
    return o
def reproduce(m, eps):
    "log probabilidad de cada paso, prediciendo cada uno con el pasado de su episodio"
    L = []
    for e in eps:
        z = m.inicia(e[0][1])
        for u, o in e[1:]: x = m.logp(z, u, o); L.append(max(-30., float(x)) if x == x else -30.); z = m.avanza(z, u, o)
    return L
class Ignorante:
    "la ley de quien no sabe nada: cada salida, por su frecuencia. Es el liston que cualquier ley tiene que saltar"
    nombre = 'no lo se'; bits = 0.
    def __init__(s, eps, forma):
        s.f = forma['salida']; O = [o for e in eps for _, o in e]; s.d = []
        for j, t in enumerate(s.f):
            v = [o[j] for o in O]
            if t == 'entero': c = {x: v.count(x) for x in set(v)}; s.d.append((c, len(v), max(c, key=c.get)))
            else: s.d.append((float(np.mean(v)), float(np.std(v)) + 1e-6))
    def inicia(s, o): return o
    def avanza(s, z, u, o): return o
    def predice(s, z, u): return tuple(d[2] if t == 'entero' else d[0] for t, d in zip(s.f, s.d))
    def logp(s, z, u, o):
        r = 0.
        for t, d, x in zip(s.f, s.d, o): r += math.log((d[0].get(x, 0) + .5) / (d[1] + .5 * (len(d[0]) + 1))) if t == 'entero' else -.5 * ((x - d[0]) / d[1]) ** 2 - math.log(d[1] * 2.5066)
        return r
    def texto(s): return 'sin ley'
class PhiCore:
    def __init__(s, lenguajes=None, semilla=0, memoria=True, elige=True, comprueba=True, vigila=True, repara=True, largo=12, seg=1.5):
        s.L = lenguajes if lenguajes is not None else [l for x in carga('lenguajes', 'LENGUAJES') for l in x]
        s.op = dict(memoria=memoria, elige=elige, comprueba=comprueba, vigila=vigila, repara=repara); s.r = np.random.default_rng([77, semilla]); s.largo, s.seg = largo, seg; s.mem = {l.nombre: {} for l in s.L}; s.exito = {l.nombre: 1. for l in s.L}
    # ---------- vivir un universo
    def nuevo(s, forma):
        s.forma = forma; s.E = []; s.F = []; s.C = []; s.estado = 'aprendiendo'; s.z = None; s.t = 0; s.n = 0; s.prox = 24; s.ley = None; s.cus = 0.; s.avisos = []; s.registro = []; s.act = [l for l in s.L if l.aplica(forma)]; s.zs = []
    def _u(s): return tuple(int(s.r.integers(a, b + 1)) if e else float(s.r.uniform(a, b)) for a, b, e in s.forma['entrada'])
    def _prueba(s):
        "elige la entrada donde las leyes vivas mas discrepan; una de cada cuatro, al azar, por si ninguna es cierta"
        if not s.op['elige'] or len(s.C) < 2 or s.r.random() < .25: return s._u()
        P = [s._u() for _ in range(12)]; w = np.array([c[0] for c in s.C[:5]]); m = (-1., None)
        for u in P:
            O = [c[1].predice(z, u) for c, z in zip(s.C[:5], s.zs)]; d = 0.
            for j, t in enumerate(s.forma['salida']):
                v = np.array([o[j] for o in O], float)
                if t == 'entero': d += 1 - max(w[v == x].sum() for x in set(v))
                else: a = (w * v).sum(); d += math.sqrt(max(0., (w * (v - a) ** 2).sum())) / s.esc[j]
            if d > m[0]: m = (d, u)
        return m[1]
    def explora(s, mundo, n):
        "gasta n observaciones"
        while n > 0:
            if s.z is None or len(s.E[-1]) > s.largo: o = mundo.reset(); s.E.append([(None, o)]); s.z = True; s.zs = [c[1].inicia(o) for c in s.C[:5]]
            else:
                u = s._prueba(); o = mundo.step(u); s.E[-1].append((u, o))
                if s.ley is not None and s.op['vigila']: s._vigila(u, o)
                s.zs = [c[1].avanza(z, u, o) for c, z in zip(s.C[:5], s.zs)]
            n -= 1; s.n += 1
            if s.n >= s.prox and n > 0: s.piensa(); s.prox = int(s.n * 1.5) + 4
        s.piensa()
    # ---------- creer
    def _parte(s):
        "uno de cada tres episodios se guarda para comprobar: ninguna ley los ve al ajustarse"
        E = [e for e in s.E if len(e) > 1]; k = [i % 3 == 2 for i in range(len(E))] if s.op['comprueba'] and len(E) >= 3 else [False] * len(E); return [e for e, x in zip(E, k) if not x], [e for e, x in zip(E, k) if x]
    def piensa(s):
        A, V = s._parte()
        if not A:
            if s.E and not s.C: s.C = [(1., Ignorante(s.E, s.forma), 0., None)]; s.estado = 'no lo se'; s.zs = [s.E[-1][-1][1]]
            return
        O = np.array([o for e in s.E for _, o in e], float); s.esc = O.std(0) + 1e-9; V = V or A; base = Ignorante(A, s.forma); lb = np.array(reproduce(base, V)); R = [(0., base, 0., None, None)]
        for l in s.act:
            try: M = l.ajusta(A, s.forma, s.mem[l.nombre] if s.op['memoria'] else {}, s.seg)[:8]
            except Exception as e: s.registro.append((s.n, l.nombre, repr(e)[:150])); continue
            for m in M:
                try: x = np.array(reproduce(m, V)) - lb; m.predice(m.inicia(V[0][0][1]), V[0][1][0])
                except Exception as e: s.registro.append((s.n, l.nombre, repr(e)[:150])); continue
                pre = math.log(s.exito[l.nombre] / sum(s.exito.values())) if s.op['memoria'] else 0.
                R.append((x.sum() + pre - min(3., .1 * m.bits * math.log(2)), m, s._fia(x, len(M) * len(s.act), m, V, base), l, x))
        R.sort(key=lambda r: (r[2] <= 0, -r[0])); R = R[:8]; w = np.exp(np.clip([r[0] - R[0][0] for r in R], -50, 0)); w /= w.sum(); s.C = [(float(q), r[1], r[2], r[3]) for q, r in zip(w, R)]
        g = s.C[0]; s.ley = g[1] if g[3] is not None else None; s.estado = 'fiable' if g[3] is not None and g[2] > 0 else 'no lo se'; s.cus = 0.
        s.nv = sum(len(e) - 1 for e in V); s.media = float(np.mean(reproduce(g[1], V))); s.desv = float(np.std(reproduce(g[1], V))) + .3
        if s.E:
            s.zs = []
            for c in s.C[:5]:
                z = c[1].inicia(s.E[-1][0][1])
                for u, o in s.E[-1][1:]: z = c[1].avanza(z, u, o)
                s.zs.append(z)
    def _err(s, m, V):
        R = []
        for e in V:
            z = m.inicia(e[0][1])
            for u, o in e[1:]: R.append(sum(float(a != b) if t == 'entero' else min(3., abs(a - b) / q) for a, b, t, q in zip(m.predice(z, u), o, s.forma['salida'], s.esc))); z = m.avanza(z, u, o)
        return np.array(R)
    def _fia(s, x, k, m, V, base):
        "se fia si gana a la ignorante en probabilidad Y en prediccion: asi un lenguaje que declare mal sus probabilidades no engana a la maquina"
        if x.sum() <= 3 + math.log(k): return -1.
        d = s._err(base, V) - s._err(m, V); b = lambda v, c: v.mean() - c * v.std() / math.sqrt(max(1, len(v) - 1))
        return min(b(x, 3), b(d, 2))
    # ---------- vigilar y reparar
    def _vigila(s, u, o):
        "suma de sorpresas: si la ley en la que confiaba empieza a fallar mas de lo que falla el ruido, el mundo ha cambiado"
        if s.estado != 'fiable' or s.nv < 30: return   # con menos de 30 pasos de comprobacion no sabe aun cuanto falla su ley: no vigila
        x = max(-30., s.ley.logp(s.zs[0], u, o)); s.cus = max(0., s.cus + min(6., (s.media - x) / s.desv) - 1.)
        if s.cus > 18.:
            s.avisos.append(s.n); s.cus = 0.; vieja, l = s.C[0][1], getattr(s.C[0][3], 'l', s.C[0][3]); ult = s.E[-1]; s.E = s.E[-1:] if len(ult) > 3 else s.E[-2:]; s.C = []; s.ley = None; s.estado = 'el mundo ha cambiado'; s.prox = s.n + 12; s.z = None; s.zs = []
            if s.op['repara'] and hasattr(l, 'repara'): s.act = [_Repara(l, vieja)] + [q for q in s.act if not isinstance(q, _Repara)]; s.exito.setdefault('repara', 1.); s.mem.setdefault('repara', {})
    def acaba(s):
        "lo comprobado pasa a la memoria"
        if s.estado == 'fiable' and s.op['memoria']:
            l = s.C[0][3]; s.exito[l.nombre] = s.exito.get(l.nombre, 1.) + 1
            l = getattr(l, 'l', l)
            if hasattr(l, 'recuerda'):
                try: l.recuerda(s.C[0][1], s.E, s.mem[l.nombre])
                except Exception as e: s.registro.append((s.n, l.nombre, repr(e)[:150]))
    # ---------- usar
    def predictor(s): return s.C[0][1]
class _Repara:
    nombre = 'repara'
    def __init__(s, l, m): s.l, s.m = l, m
    def aplica(s, f): return True
    def ajusta(s, E, f, mem, seg): return [s.m] + s.l.repara(s.m, E, f, seg)
# ---------- examinador
class Fachada:
    __slots__ = ('reset', 'step')
def _grifo(mundo, n):
    "fachada que cuenta: al gastar n observaciones se cierra"
    g = [0]; f = Fachada()
    def cierra(h):
        def k(*a):
            if g[0] >= n: raise RuntimeError('presupuesto agotado')
            g[0] += 1; return h(*a)
        return k
    f.reset, f.step = cierra(mundo.reset), cierra(mundo.step); return f
def examina(mundo, maquina, n=300, paseos=20, pasos=15, semilla=1):
    "aprende con n observaciones y predice paseos nuevos al azar. Acierto = salida limpia dentro de la tolerancia, por cada salida"
    f = _grifo(mundo, n); t = time.process_time(); maquina.nuevo(mundo.forma); maquina.explora(f, n); maquina.acaba(); seg = time.process_time() - t; m = maquina.predictor(); r = np.random.default_rng([5, semilla]); ok = tot = lis = 0; ig = Ignorante([e for e in (getattr(maquina, 'E', None) or getattr(maquina, 'eps', [])) if e], mundo.forma); m = m or ig
    for _ in range(paseos):
        z = m.inicia(mundo.reset())
        for _ in range(pasos):
            u = tuple(int(r.integers(a, b + 1)) if e else float(r.uniform(a, b)) for a, b, e in mundo.forma['entrada']); v = mundo.limpio(u); p = m.predice(z, u); o = mundo.step(u); z = m.avanza(z, u, o)
            ok += sum((a == b) if q == 'entero' else abs(a - b) <= mundo.tol for a, b, q in zip(p, v, mundo.forma['salida'])); tot += len(v); lis += sum((a == b) if q == 'entero' else abs(a - b) <= mundo.tol for a, b, q in zip(ig.predice(None, u), v, mundo.forma['salida']))
    return dict(acierto=ok / tot, liston=lis / tot, seg=round(seg, 2), estado=maquina.estado, ley=m.texto()[:200], lenguaje=getattr(maquina.C[0][3], 'nombre', None), avisos=maquina.avisos, errores=maquina.registro[-3:])
