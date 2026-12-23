"""Uso: 63_fe.py mundo semillas. Tabla con y sin curiosidad: entradas vistas, verdad, y k = 10 catas al azar frescas (regla de 63.md) que callan si fallan."""
import sys, os, importlib.util, numpy as np
s = importlib.util.spec_from_file_location('espejo', os.path.join(os.path.dirname(os.path.abspath(__file__)), '63_espejo.py')); e = importlib.util.module_from_spec(s); s.loader.exec_module(e)
def catas(q, w, k=10):
    "k preguntas al azar, no elegidas por la ley; True si la ley aguanta todas"
    h = q.predictor(); o = w.reset(); z = h.inicia(o); ok = True
    for _ in range(k): u = q._u(); p = h.predice(z, u); o = w.step(u); ok &= tuple(p) == tuple(o); z = h.avanza(z, u, o)
    return ok
for sem in map(int, sys.argv[2].split(',')):
    for elige in (True, False):
        w = e.M[sys.argv[1]](sem); q = e.nucleo.PhiCore(lenguajes=e.LENG, semilla=sem, seg=e.SEG, elige=elige); q.nuevo(w.forma); q.explora(w, 60)
        real = e.igual(w.forma['entrada'], w, q.predictor(), np.random.default_rng(3)); c = catas(q, w)
        print(sys.argv[1], sem, 'curiosa' if elige else 'al azar', q.estado, 'vistas', len({x[0] for E in q.E for x in E[1:]}), 'real %.2f' % real, 'aguanta 10 catas:', c, flush=True)
