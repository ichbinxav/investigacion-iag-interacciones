"""Refutacion 18: mundos de otro autor. uso: familia s0 s1
rectas5: maquina de 5 estados, 5 rectas al azar SIN separarlas a mano (cumple H). ruidoso: 3 estados, ruido 0.3 (cumple H). dosx: dos mandos reales, 3 planos (cumple H).
eco: la pieza lee la salida anterior (incumple). liso: y = a*u0*x + b (una sola ecuacion, control). raro: una recta que manda 1 de cada 16 veces."""
import sys, os, time, importlib.util
import numpy as np
A = os.path.dirname(os.path.abspath(__file__)); s = importlib.util.spec_from_file_location('e18', os.path.join(A, '18_experimento.py')); X = importlib.util.module_from_spec(s); s.loader.exec_module(X); N, C = X.N, X.C
class M:
    def __init__(s, f, sem):
        r = np.random.default_rng([518, sem]); s.r = np.random.default_rng([519, sem]); s.f = f; n = 5 if f == 'rectas5' else 3; s.sd = .3 if f == 'ruidoso' else .05; s.tol = .6 if f == 'ruidoso' else .2
        while True:
            s.T = r.integers(0, n, (n, 3)); v = {0}
            for _ in range(n): v |= {int(q) for p in v for q in s.T[p]}
            if len(v) == n: break
        s.a = r.uniform(-2, 2, (n, 2)); s.b = r.uniform(-2, 2, n); s.forma = dict(entrada=([(0, 3, True)] * 2 if f == 'raro' else [(0, 2, True)]) + [(-2., 2., False)] * (2 if f == 'dosx' else 1), salida=['real'])
    def reset(s): s.q = 0; s.y = 0.; return (0.,)
    def limpio(s, u):
        x = u[-1]
        if s.f == 'dosx': return (s.a[s.q] @ np.array(u[1:]) + s.b[s.q],)
        if s.f == 'eco': return (s.a[s.q, 0] * x + .5 * s.y,)
        if s.f == 'liso': return (s.a[0, 0] * u[0] * x + s.b[0],)
        if s.f == 'raro': i = int(u[0] == 1 and u[1] == 2); return (s.a[i, 0] * x + s.b[i],)
        return (s.a[s.q, 0] * x + s.b[s.q],)
    def step(s, u): y = float(s.limpio(u)[0]) + s.r.normal() * s.sd; s.y = y; s.q = int(s.T[s.q, u[0] % 3]); return (y,)
class Cas(X.Casillas): pass
t0 = time.time(); L = [l for x in N.carga('lenguajes', 'LENGUAJES') for l in x]; en = [l for l in L if l.nombre in ('automatas', 'programas')]
for sem in range(int(sys.argv[2]), int(sys.argv[3])):
    if time.time() - t0 > 38: break
    w = M(sys.argv[1], sem); r = np.random.default_rng([3, sem]); E = []; d = []
    for _ in range(23):
        e = [(None, w.reset())]
        for _ in range(12): u = X.alea(w.forma, r); e.append((u, w.step(u)))
        E.append(e)
    for le in (L, L + [C.Costura(en)]):
        p = N.PhiCore(lenguajes=le, seg=.6); p.nuevo(w.forma); p.E = E; p.n = 299; p.piensa(); d += [X.nota(p.predictor(), w), p.estado]
    print(sys.argv[1], sem, 'nucleo', d[:2], 'costura', d[2:], 'casillas', X.nota(X.Casillas(E, w.forma), w) if sys.argv[1] != 'dosx' else '-', p.predictor().texto()[:80], flush=True)
