"""Cálculos POSTERIORES al prerregistro. 1) Riesgo real si los controles sobreestiman al revisor. 2) Potencia de la regla PARAR."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from revision import cota_errores, limite_inferior, cola_binomial
g = np.random.default_rng(3); T = [(360, 60)] * 5; M = 1800
sl = {(ok, a): limite_inferior(ok, 60, a) for ok in range(61) for a in (.01,)}
print('Detección real del revisor 58,4 %. Porcentaje de certificados falsos según el tipo de control (20.000 sorteos cada uno)')
for r in (.01, .02, .05, .10, .20):
    E = int(r * M); k = sum(g.hypergeometric(g.multinomial(1, [1], 20000)[:, 0] * E // 5, 360 - E // 5, 60) for _ in range(5)); k = g.binomial(k, .584); q = []
    for s in (.584, .717, .989):
        ok = g.binomial(60, s, 20000); mem = {}
        def u(a, b):
            if (a, b) not in mem: mem[a, b] = cota_errores(a, T, .04, sl[b, .01])
            return mem[a, b]
        q.append(100 * np.mean([u(int(a), int(b)) + a < E // 5 * 5 for a, b in zip(k, ok)]))
    print(f'  errores reales {100*r:.0f} %: controles reales {q[0]:.1f} %, ya hallados por una persona {q[1]:.1f} %, inventados {q[2]:.1f} %')
print('PARAR (tolerancia 2 %, 60 al azar por tanda de 360): probabilidad de haber parado al acabar cada tanda')
lim = [next(k for k in range(1, 60 * t + 1) if limite_inferior(k, 60 * t, .01 / 5) > .02) for t in range(1, 6)]; print('  graves en la muestra que hacen parar tras 1..5 tandas:', lim)
for r in (.02, .03, .05, .08, .15):
    k = np.cumsum(g.binomial(60, r, (100000, 5)), 1); p = np.maximum.accumulate(k >= np.array(lim), 1).mean(0); print(f'  tasa real {100*r:.0f} %:', ' '.join(f'{100*x:.1f} %' for x in p))
