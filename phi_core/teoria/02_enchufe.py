"""Problema 02. Enchufe al nucleo: parar con sello. Probado con un lenguaje y universos de juguete hechos aqui (no los del examen).
Uso: 02_enchufe.py [semillas=40]"""
import sys, os, math, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from nucleo import PhiCore, Ignorante, examina
# ---- enchufe
class Sellado(Exception): pass
class PhiSellado(PhiCore):
    "deja de gastar cuando los datos refutan (1 contra 1/delta) que una parte eps de las respuestas se salga de la ley"
    eps, delta = .15, .05                                   # con eps = .05 y ruido no llega a sellar en 300 (medido)
    def nuevo(s, f): super().nuevo(f); s.ev = 0.
    def _prueba(s): return s._u() if s.estado == 'fiable' else super()._prueba()     # el sello solo vale con preguntas al azar
    def piensa(s): super().piensa(); s.ev = 0.; s.base = Ignorante(s.E, s.forma)
    def _vigila(s, u, o):
        if s.estado == 'fiable':
            s.ev -= math.log(1 - s.eps + s.eps * math.exp(min(30., s.base.logp(None, u, o) - max(-30., s.ley.logp(s.zs[0], u, o)))))
            if s.ev > 0: s.prox = max(s.prox, s.n + 2)                               # mientras el sello avanza no se reajusta
            if s.ev >= math.log(1 / s.delta): s.n += 1; raise Sellado
        super()._vigila(u, o)
    def explora(s, mundo, n):
        try: super().explora(mundo, n)
        except Sellado: pass
# ---- juguete
class M:
    bits = 8.
    def __init__(s, a, c, e): s.a, s.c, s.e = a, c, e
    def inicia(s, o): return o[0]
    def predice(s, z, u): return ((s.a * z + s.c * u[0]) % 5,)
    def logp(s, z, u, o): return math.log(1 - s.e) if o == s.predice(z, u) else math.log(s.e / 4)
    def avanza(s, z, u, o): return o[0]
    def texto(s): return f'{s.a}x+{s.c}u'
class L:
    nombre = 'juguete'
    def aplica(s, f): return True
    def ajusta(s, H, f, mem, seg):
        P = [(x[1][0], y[0][0], y[1][0]) for e in H for x, y in zip(e, e[1:])]; R = []
        for a in range(5):
            for c in range(5): k = sum((a * x + c * u) % 5 == y for x, u, y in P); R.append((k, a, c, (len(P) - k + 1) / (len(P) + 2)))
        return [M(a, c, e) for _, a, c, e in sorted(R, reverse=True)[:8]]
class U:
    tol = 0
    def __init__(s, t, k): s.forma = dict(entrada=[(0, 4, True)], salida=['entero']); s.t, s.r, s.n = t, np.random.default_rng([k, 902]), 0; s.a, s.c, s.a2 = map(int, s.r.integers(1, 5, 3)); s.ex = tuple(map(int, s.r.integers(0, 5, 2)))
    def limpio(s, u):
        a = s.a % 4 + 1 if s.t == 'cambia en 170' and s.n > 170 else s.a; v = (a * s.x + s.c * u[0]) % 5
        return ((v + (s.t == 'excepcion 1/25' and (s.x, u[0]) == s.ex)) % 5,)
    def reset(s): s.n += 1; s.x = int(s.r.integers(5)); return (s.x,)
    def step(s, u): v = s.limpio(u)[0]; s.n += 1; s.x = int(s.r.integers(5)) if s.t == 'azar' or s.r.random() < (.2 if s.t == 'ruido 20%' else .05) else v; return (s.x,)
S = int(sys.argv[1]) if len(sys.argv) > 1 else 40
print(f"{'universo':16s}{'300 fijas':>12s}{'sellado':>12s}{'obs':>8s}{'fijas=obs':>12s}{'24 fijas':>12s}")
for t in ('ruido 5%', 'ruido 20%', 'excepcion 1/25', 'cambia en 170', 'azar'):
    A = [examina(U(t, k), PhiCore([L()], semilla=k))['acierto'] for k in range(S)]; m = [PhiSellado([L()], semilla=k) for k in range(S)]; B = [examina(U(t, k), x)['acierto'] for k, x in enumerate(m)]; N = [x.n for x in m]
    C = [examina(U(t, k), PhiCore([L()], semilla=k), n=int(np.mean(N)))['acierto'] for k in range(S)]; D = [examina(U(t, k), PhiCore([L()], semilla=k), n=24)['acierto'] for k in range(S)]
    print(f'{t:16s}{np.mean(A):12.3f}{np.mean(B):12.3f}{np.mean(N):8.0f}{np.mean(C):12.3f}{np.mean(D):12.3f}', flush=True)
