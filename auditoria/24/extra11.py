"""(a) Falsas alarmas del detector con riesgo JUSTO en lo prometido. (b) Cuántas veces un examen pasa del riesgo pedido aunque la política cumpla."""
import sys, os, json, random, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(AQ + '/../../nucleo_comun'); sys.path[:0] = [R, AQ]
import nucleo11 as M
from scipy.stats import binom
for baja, alta in ((.05, .05), (.025, .5)):
    f = 0; n = 300
    for s in range(n):
        m = M.Ejecutor(None, None, .01, auditoria=baja, alta=alta); g = random.Random(s)
        for _ in range(4855):
            t = m.alta if sum(m.R) / 5 >= m.sos * m.A else m.baja
            m.observa(float(g.random() < .01) if g.random() < t else None)
            if m.alarma: f += 1; break
    print('auditoría', baja, alta, 'falsas alarmas en 4.855 casos con riesgo 1 %:', f, 'de', n, '(garantía: 4,9 %)')
for r, n, q in ((.02, 1632, .9), (.02, 1632, .8), (.01, 4855, .9), (.01, 4855, .8)): print(f'riesgo real {q:.0%} del pedido ({r:.0%}), {n} casos de examen: el examen pasa del límite el {1 - binom.cdf(int(r * n), n, q * r):.1%} de las veces')
