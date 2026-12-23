"""Comprobación EXACTA (enumerando todas las muestras) del teorema 1 en modelos pequeños al azar, y contraejemplos."""
import json, math, itertools, numpy as np, metodo as M
rng = np.random.default_rng(1); r, d, n, K, T = .3, .2, 9, 4, 5
comp = np.array([c for c in itertools.product(range(n + 1), repeat=K) if sum(c) == n]); lf = np.array([math.lgamma(x + 1) for x in range(n + 1)])
top = M.k_max(n, r, d); out = dict(tope=top, nivel_binomial=sum(math.comb(n, k) * r**k * (1 - r)**(n - k) for k in range(top + 1)))
peor = dict(teorema=0, salto=0, rejilla=0); viol = dict(teorema=0, salto=0, rejilla=0); usados = 0
for _ in range(3000):
    V = rng.integers(0, 6, (K, T)).astype(float); F = rng.integers(0, 2, (K, T)).astype(float); V[:, -1] = -np.inf; F[:, -1] = 0   # el fallo NO es monótono
    p = rng.dirichlet(np.ones(K)); us = np.arange(5, -1, -1)
    G = np.array([[F[i, np.flatnonzero(V[i] >= u)[0]] if (V[i] >= u).any() else 0 for u in us] for i in range(K)])     # fallo por tipo y umbral
    mala = p @ G > r
    if not mala.any(): continue
    usados += 1; P = np.exp(lf[n] - lf[comp].sum(1) + comp @ np.log(p)); pasa = comp @ G <= top
    suc = M.sucesos(V, F)
    cam = np.cumprod(pasa, 1).astype(bool)
    if usados <= 30:                                                                  # el programa coincide con la definición directa
        for c, a in zip(comp[::7], cam[::7]):
            rep = np.repeat(np.arange(K), c); u = M.umbral(M.sucesos(V[rep], F[rep]), np.ones(n, bool), top)
            assert np.array_equal(a, us >= u) or all(np.array_equal((comp[0]*0 + c) @ G[:, k], (c @ G)[k]) and ((us[k] >= u) == a[k] or not ((V[rep] < us[k]) & (V[rep] >= min(u, us[k]))).any()) for k in range(6))
    solo = pasa.copy()                                                                # atajo falso 1: cualquier umbral que pase, sin exigir los anteriores
    ini = comp[:, 0] % 2 == 0; rej = cam.copy(); par = np.cumprod(pasa[:, ::2], 1).astype(bool); rej[ini] = False; rej[np.ix_(ini, range(0, 6, 2))] = par[ini]  # atajo falso 2: rejilla elegida con los datos
    for k, a in (('teorema', cam), ('salto', solo), ('rejilla', rej)):
        e = float(P[(a & mala).any(1)].sum()); peor[k] = max(peor[k], e); viol[k] += e > d + 1e-12
out.update(modelos=usados, muestras=len(comp), peor_probabilidad_de_aceptar_mala=peor, modelos_que_superan_delta=viol)
def ncero(r, d): return math.ceil(math.log(d) / math.log1p(-r))
z = {}
for r_ in (.01, .02):
    for R in (0, r_ / 4, r_ / 2):                                                     # casos para aceptar con prob. >= 0,8 una regla de riesgo R
        def nec(d_, R=R):
            k = 0
            while True:                                                               # n mínimo que permite k fallos, y potencia ahí
                lo, hi = 1, 400000
                while lo < hi:
                    m = (lo + hi) // 2; lo, hi = (lo, m) if M.k_max(m, r_, d_) >= k else (m + 1, hi)
                pot = 1.0 if R == 0 else sum(math.exp(math.lgamma(lo + 1) - math.lgamma(j + 1) - math.lgamma(lo - j + 1) + j * math.log(R) + (lo - j) * math.log1p(-R)) for j in range(k + 1))
                if pot >= .8: return lo
                k += 1
        a = nec(.05 / 3); z[f'r={r_} R={R}'] = dict(nucleo_prueba=a, nucleo_total=math.ceil(a / .45), una_familia=nec(.05), **{f'{m}_familias': nec(.05 / m) for m in (3, 14, 32, 52)})
out['casos_necesarios'] = z; json.dump(out, open('comprueba.json', 'w'), indent=1); print(json.dumps(out, indent=1))
