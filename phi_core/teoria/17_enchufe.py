"""Enchufe al nucleo sin tocarlo: PhiTestigo. Se fia solo si una ley CONGELADA acierta en preguntas al azar posteriores a ella."""
import math, os, sys, time
import numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQ))
import nucleo
# ---- enchufe (20 lineas)
def suelo(k, n, a):
    "cota inferior de la media de probabilidades de acierto, aunque cambien de paso en paso; valida en todo n"
    g = np.arange(0, 1, .002); v = np.stack([-l * (n - k) - n * np.log1p((1 - g) * (math.exp(-l) - 1)) for l in (.25, .5, 1., 2., 4., 8.)])
    malo = np.exp(np.clip(v, -700, 700)).mean(0) >= 1 / a; return float(g[malo].max()) if malo.any() else 0.
class PhiTestigo(nucleo.PhiCore):
    def nuevo(s, f): super().nuevo(f); s.W = []; s.k = 0; s.ciego = False            # testigo = [ley, estado, aciertos, preguntas ciegas, numero]
    def _prueba(s): s.ciego = len(s.C) < 2 or s.r.random() < .25; return s._u() if s.ciego else super()._prueba()
    def explora(s, mundo, n): s.mu = mundo; super().explora(s, n)
    def reset(s): o = s.mu.reset(); [w.__setitem__(1, w[0].inicia(o)) for w in s.W]; return o
    def step(s, u):
        o = s.mu.step(u)
        for w in (w for w in s.W if w[1] is not None):
            if s.ciego: w[2] += all(a == b if t == 'entero' else abs(a - b) < .3 * e for a, b, t, e in zip(w[0].predice(w[1], u), o, s.forma['salida'], s.esc)); w[3] += 1
            w[1] = w[0].avanza(w[1], u, o)
        return o
    def piensa(s):
        s.W = [] if s.estado == 'el mundo ha cambiado' else s.W; super().piensa(); s.nucleo_dice = s.estado
        s.cota = max([suelo(w[2], w[3], .05 / (w[4] * (w[4] + 1))) for w in s.W] or [0.]); s.estado = 'fiable' if s.ley is not None and s.cota >= .6 else 'no lo se'
        if s.C: s.k += 1; s.W.append([s.C[0][1], None, 0, 0, s.k])
# ---- mundos de juguete propios (no son los del examen)
class Mundo:
    def __init__(s, t, sd):
        s.r = np.random.default_rng([171, sd]); s.t = t; s.forma = dict(entrada=[(0, 7, True)], salida=['entero']); s.tab = s.r.integers(0, 4, 8); s.a = int(s.r.integers(1, 4)); s.m = int(s.r.integers(3, 6)); s.z = 0
    def reset(s): s.z = 0; return (0,)
    def step(s, u):
        if s.t == 'azar': return (int(s.r.integers(0, 4)),)
        if s.t == 'azar_sesgado': return (int(s.r.choice(4, p=[.7, .1, .1, .1])),)
        if s.t == 'tabla': return (int(s.tab[u[0]]),)
        s.z = (s.z + s.a * u[0]) % s.m; return (s.z,)
if __name__ == '__main__':
    if sys.argv[1] == 'suelo':                            # aciertos con probabilidad que cambia segun lo visto; se mira en cada paso
        r = np.random.default_rng(3); mal = 0
        for _ in range(3000):
            k = 0; M = 0.; roto = False
            for n in range(1, 101): p = .9 if k < .7 * n else .4; M += p; k += r.random() < p; roto |= n % 5 == 0 and suelo(k, n, .05) > M / n
            mal += roto
        print('suelo: promesa rota en', mal, 'de 3000 vidas (permitido 150)'); sys.exit()
    t0 = time.time()
    for sd in range(int(sys.argv[2]), int(sys.argv[3])):
        if time.time() - t0 > 40: break
        w = Mundo(sys.argv[1], sd); q = PhiTestigo(semilla=sd, seg=.3); q.nuevo(w.forma); q.explora(w, 300); r = np.random.default_rng(sd); m = q.predictor(); ok = 0
        for _ in range(10):
            z = m.inicia(w.reset())
            for _ in range(15): u = (int(r.integers(0, 8)),); p = m.predice(z, u); o = w.step(u); ok += p == o; z = m.avanza(z, u, o)
        print(sys.argv[1], sd, 'nucleo dice:', q.nucleo_dice, '| testigo dice:', q.estado, 'suelo', round(q.cota, 3), '| acierta', round(ok / 150, 2), '| seg', round(time.time() - t0), q.registro[-1:], flush=True)
