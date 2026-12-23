"""Pruebas antes/después de los defectos del núcleo. Uso: py.sh pruebas11.py"""
import sys, os, json, random, time, numpy as np
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../nucleo_comun')); sys.path[:0] = [R, os.path.dirname(os.path.abspath(__file__))]
import nucleo as N, nucleo11 as M, pruebas as P
from scipy.stats import beta, binom
print('1. cota con muchos casos (fallos, n, delta): v1 / exacta;  k_max nuevo / exacto')
for k, n, r in ((990, 10000, .1), (790, 40000, .02), (1000, 5000, .2), (12, 2315, .01), (3, 700, .02)):
    e = beta.ppf(.95, k + 1, n - k); kk = M.k_max(n, r, .05); b = int(binom.ppf(.05, n, r)); b -= binom.cdf(b, n, r) > .05
    print('  ', k, n, '%.6f / %.6f   %d / %d' % (N.cota(k, n, .05), e, kk, b))
class Exacta(P.Moneda):
    exacto = True
    def puede_parar(s, e): return abs(e[2]) > s.T - e[1]
ad = Exacta(); casos = range(400); T = range(5000, 6000)
g1, f1, _ = N.mide(ad, N.aprende(ad, casos, .01), [N.Nodo(ad, ad.inicio(c), 0, 0.) for c in T]); g2, f2, _ = N.mide(ad, M.aprende(ad, casos, .01), M.raices(ad, T))
print('2. exacto=True con puede_parar: tiradas v1 %.3f, 1.1 %.3f, fallos %d y %d' % (g1.mean(), g2.mean(), f1.sum(), f2.sum()))
ad = P.Moneda(); pol = N.Politica(tipo='regla', rasgo=0, signo=1, umbral=1, accion='tirar')
def reinicios(E, guarda):                         # riesgo muy por encima; ¿la alarma sobrevive a reiniciar el programa?
    e = E(None); 
    for c in range(20000):
        e.caso(c)
        if e.alarma: break
    antes = e.alarma; e = E(e.guarda() if guarda else None); return antes, e.alarma
print('3. alarma antes y después de reiniciar: v1', reinicios(lambda st: N.Ejecutor(ad, pol, .02), False), ' 1.1', reinicios(lambda st: M.Ejecutor(ad, pol, .02, semilla=1, estado=st), True))
VR = M.raices(ad, range(10 ** 6, 10 ** 6 + 5000)); t = time.time()
p = M.aprende(ad, range(3000), .02); g, f, _ = N.mide(ad, p, VR); q = N.aprende(ad, range(3000), .02); h, k, _ = N.mide(ad, q, VR)
print('4. moneda: v1 coste %.3f fallos %.4f; 1.1 %.3f %.4f' % (h.mean(), k.mean(), g.mean(), f.mean()), p.d['tipo'], '%.0f s' % (time.time() - t))
z = M.Politica(**json.loads(json.dumps(p.d))); print('5. JSON y ejecución = medida:', [M.Ejecutor(ad, z, .02, auditoria=0, semilla=0).caso(c)[1] for c in range(10 ** 6, 10 ** 6 + 500)] == g[:500].tolist())
