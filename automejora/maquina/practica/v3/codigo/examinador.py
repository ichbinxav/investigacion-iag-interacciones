"""Examinador de la prueba de automejora, segun REGLAS.md. La copia que se examina no aprende. Contrato de una maquina:
 nuevo_mundo(); explora(env, n) hasta que env.quedan()==0, se puede llamar varias veces; cierra() ajusta con lo visto;
 predice(X, a) con X=(estado, previo, accion previa, paso) por filas -> valores enteros (n,5); fin_mundo(); toma `biblioteca` solo la Referencia."""
import copy, time, numpy as np
from mundos_practica import M, K, A
CORTES = (15, 30, 60, 120, 240, 480)
class Env:
    def __init__(s, m, r): s.m, s.r, s.q, s.n, s.s, s.h = m, r, 0, 0, None, None
    def reset(s):
        assert s.q > 0; s.q -= 1; s.n += 1; s.s, s.h = s.m.inicio(s.r); return s.s
    def step(s, a):
        assert s.q > 0; s.q -= 1; s.n += 1; s.s, s.h, _ = s.m.paso(s.s, int(a), s.h, s.r); return s.s
    def quedan(s): return s.q
def preguntas(m, r, paseos=30, pasos=20):
    "600 pasos al azar con ruido: filas (s5, previo5, accion previa, paso, accion) y verdad sin ruido"
    X, Y, T = [], [], []
    for _ in range(paseos):
        s, h = m.inicio(r); p, pa = None, 6
        for t in range(pasos):
            a = int(r.integers(A)); s2, h, limpio = m.paso(s, a, h, r); X.append([*s, *(p or (5,) * 5), pa, t, a]); Y.append(limpio); T.append([i in m.tocadas(a) for i in range(M)]); p, pa, s = s, a, s2
    return np.array(X), np.array(Y), np.array(T)
def nota(mq, Q):
    if hasattr(mq, 'notas'): return mq.notas(Q)
    X, Y, T = Q; P = np.zeros_like(Y)
    for a in range(A): f = X[:, -1] == a; P[f] = mq.predice(X[f, :-1], a)
    return float((P == Y)[T].mean())
def mundo(mq, m, clave, cortes=CORTES, corta=True, meta=.95):
    "pasa un mundo entero. Devuelve coste interpolado (960 si no llega), notas, observaciones pagadas y segundos (explorar+cerrar, entre mundos)"
    R = lambda f: np.random.default_rng([9300, *clave, f]); env = Env(m, R(1)); Q = preguntas(m, R(2)); mq.nuevo_mundo(); seg = 0.; N = []; ant = 0; coste = 960.
    for q, c in enumerate(cortes):
        env.q = c - ant; ant = c; t = time.process_time(); mq.explora(env); seg += time.process_time() - t
        cp = copy.deepcopy(mq); t = time.process_time(); cp.cierra(); tc = time.process_time() - t; N.append(nota(cp, Q))
        if N[-1] >= meta and coste == 960.:
            coste = float(c) if q == 0 else float(2 ** (np.log2(cortes[q - 1]) + (meta - N[-2]) / (N[-1] - N[-2]) * np.log2(c / cortes[q - 1])))
            if corta: break
    t = time.process_time(); mq.cierra(); mq.fin_mundo(); return dict(coste=coste, notas=N, obs=ant, seg=seg + tc, entre=time.process_time() - t - tc)
