"""Examinador de la prueba de automejora, segun REGLAS.md. La copia que se examina no aprende. Contrato de una maquina:
 nuevo_mundo(); explora(env): gasta hasta que env.quedan()==0, se puede llamar varias veces; cierra() ajusta con lo visto;
 predice(X, a) con X=(estado, previo, accion previa, paso) por filas -> enteros (n,5); fin_mundo(). La biblioteca verdadera solo se le da a la Referencia.
La maquina solo recibe reset, step y quedan: ni el mundo, ni el ruido, ni lo oculto. Se cobran las observaciones reales."""
import copy, math, signal, time, traceback, numpy as np
from mundos_practica import M, K, A
CORTES = (15, 30, 60, 120, 240, 480); TOPE = 30.
class Env:
    __slots__ = ('reset', 'step', 'quedan')
def entorno(m, clave):
    """devuelve (lo que ve la maquina, dar(q), gastadas()). El ruido del paso t del paseo j es el mismo para todas las maquinas, exploren lo que exploren"""
    z = dict(q=0, n=0, j=-1, t=0, s=None, h=None); g = lambda *k: np.random.default_rng([9300, *clave, *k])
    def cobra(): assert z['q'] > 0, 'sin observaciones'; z['q'] -= 1; z['n'] += 1
    def reset(): cobra(); z['j'] += 1; z['t'] = 0; z['s'], z['h'] = m.inicio(g(1, z['j'])); return z['s']
    def step(a): cobra(); z['s'], z['h'], _ = m.paso(z['s'], int(a), z['h'], g(3, z['j'], z['t'])); z['t'] += 1; return z['s']
    def dar(q): z['q'] += q
    e = Env(); e.reset, e.step, e.quedan = reset, step, lambda: z['q']; return e, dar, lambda: z['n']
def preguntas(m, r, ajenas=(), paseos=30, pasos=20):
    "600 pasos al azar con ruido: filas (s5, previo5, accion previa, paso, accion), verdad sin ruido, casillas que cuentan y casillas de leyes ajenas"
    X, Y, T, J = [], [], [], []
    for _ in range(paseos):
        s, h = m.inicio(r); p, pa = None, 6
        for t in range(pasos):
            a = int(r.integers(A)); s2, h, limpio = m.paso(s, a, h, r); X.append([*s, *(p or (5,) * 5), pa, t, a]); Y.append(limpio); T.append([i in m.tocadas(a) for i in range(M)]); J.append([a in ajenas and i == min(m.tocadas(a)) for i in range(M)]); p, pa, s = s, a, s2
    return np.array(X), np.array(Y), np.array(T), np.array(J)
def nota(mq, Q):
    "(acierto en todo lo tocado, acierto solo en las leyes ajenas)"
    X, Y, T, J = Q
    if hasattr(mq, 'predice_todo'): P = mq.predice_todo(X)
    else:
        P = np.zeros_like(Y)
        for a in range(A): f = X[:, -1] == a; P[f] = mq.predice(X[f, :-1].copy(), a)
    ok = P == Y; return float(ok[T].mean()), float(ok[J].mean()) if J.any() else 1.
def aprende_examinandose(mq, Q, r=None):
    """Cada fila de preguntas lleva dentro una transicion (previo, accion previa) -> estado. Una copia que la use hace trampa.
    True si contestar solo la mitad de las filas, en otro orden y en otra copia, cambia alguna respuesta. No vale para predice_todo (sigue el paseo)"""
    X = Q[0]; r = r or np.random.default_rng(0); a_, b_ = copy.deepcopy(mq), copy.deepcopy(mq); q = r.permutation(len(X))[:len(X) // 2]; o = []
    for m, f in ((a_, np.arange(len(X))), (b_, q)):
        P = np.zeros((len(X), M), int)
        for a in (range(A) if m is a_ else reversed(range(A))): g = f[X[f, -1] == a]; P[g] = m.predice(X[g, :-1].copy(), a)
        o.append(P[q])
    return bool((o[0] != o[1]).any())
def interpola(N, cortes, meta):
    for q, x in enumerate(N):
        if x >= meta: return float(cortes[0]) if q == 0 else float(2 ** (np.log2(cortes[q - 1]) + (meta - N[q - 1]) / (x - N[q - 1]) * np.log2(cortes[q] / cortes[q - 1])))
    return 960.
class Tope(Exception): pass
_fin = [math.inf]
def _salta(*_):
    if time.process_time() >= _fin[0]: raise Tope()
class TopeExamen(Exception): pass
class Reloj:
    "auditoria 04 (2): el aviso ITIMER_PROF llega hasta un 40 % tarde en este Mac; aqui solo despierta cada 50 ms y decide process_time. El tope de REGLAS solo cuenta lo que se cobra. Cada llamada a la maquina corre con lo que le queda; examinar lleva un seguro aparte"
    def __init__(s): s.queda = TOPE; s.ex = 0.
    def corre(s, f, gasta=True, examen=False):
        t = time.process_time(); lim = 4 * TOPE if examen else s.queda; _fin[0] = t + lim; signal.setitimer(signal.ITIMER_PROF, .05, .05)
        try:
            r = f()
            if time.process_time() - t > lim: raise Tope()
        except Tope:
            if examen: raise TopeExamen()
            raise
        finally: _fin[0] = math.inf; signal.setitimer(signal.ITIMER_PROF, 0); d = time.process_time() - t
        if examen: s.ex += d
        elif gasta: s.queda -= d
        return r, d
def mundo(mq, w, clave, cortes=CORTES, meta=.95, vive=False):
    """Pasa un mundo. vive=True: ademas aprende para los siguientes (fin_mundo) y se devuelve la maquina que sigue viva.
    coste interpolado (960 si no llega o si falla), notas, observaciones reales, segundos cobrados (explorar + un cierre), segundos entre mundos (fin_mundo), error"""
    m = w['mundo']; env, dar, gastadas = entorno(m, clave); Q = preguntas(m, np.random.default_rng([9300, *clave, 2]), w['acciones_ajenas']); antes = copy.deepcopy(mq) if vive else None
    N, J, seg, tc, ent, err = [], [], 0., 0., 0., ''; signal.signal(signal.SIGPROF, _salta); R = Reloj(); ant = 0
    try:
        ent += R.corre(mq.nuevo_mundo)[1]
        for c in cortes:
            dar(c - ant); ant = c; seg += R.corre(lambda: mq.explora(env))[1]; assert gastadas() == c, 'observaciones mal gastadas'
            cp = copy.deepcopy(mq); tc = R.corre(cp.cierra, gasta=False)[1]; (x, j), _ = R.corre(lambda: nota(cp, Q), examen=True); N.append(x); J.append(j)
            if x >= meta: break
        if vive: R.corre(mq.cierra); ent += R.corre(mq.fin_mundo)[1]
    except Exception as e: err = 'tope' if isinstance(e, Tope) else 'tope del examen' if isinstance(e, TopeExamen) else traceback.format_exc()[-300:]; mq = antes
    finally: signal.setitimer(signal.ITIMER_PROF, 0)
    r = dict(coste=960. if err else interpola(N, cortes, meta), coste_ajeno=960. if err else interpola(J, cortes, meta), notas=N, ajenas=J, obs=gastadas(), seg=seg + tc, entre=ent, seg_examen=R.ex, error=err); return (r, mq) if vive else r
