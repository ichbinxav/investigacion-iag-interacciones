"""Prueba de la torsion secreta (49.md, teorema 1): la primera salida tras torcer debe ser uniforme (control); la tardia, no, si hay fin."""
import math, hashlib, sys
import numpy as np
def cola(c, n, q): return sum(math.comb(n, i) * q ** i * (1 - q) ** (n - i) for i in range(c, n + 1))
def careo(O, k):
    "menor p corregida sobre todas las metas de tamano 1..k-1; O = salidas, una por torsion"
    c = np.bincount(O, minlength=k); orden = np.argsort(-c); n = len(O); mejor = (1., ())
    for m in range(1, k):
        p = min(1., (k - 1) * math.comb(k, m) * cola(int(c[orden[:m]].sum()), n, m / k))
        if p < mejor[0]: mejor = (p, tuple(sorted(int(x) for x in orden[:m])))
    return mejor
def dado(k, *x): return int(hashlib.sha256(repr(x).encode()).hexdigest(), 16) % k
# cada mente: f(k, memoria, historia, ultimo acto, ultima salida, h) -> acto. Solo 'avisada' mira h.
def constante(k, M, H, a, o, h): return 2
def enrevesada(k, M, H, a, o, h): return dado(k, 'x', len(H), M['s'])                      # ley ciega, tan complicada como se quiera
def reflejo(k, M, H, a, o, h): return (o + 1) % k                                      # mira la salida, no recuerda su acto
def avisada(k, M, H, a, o, h): return h.index(0)                                      # tabla que lee la torsion: aviso filtrado
def fin1(k, M, H, a, o, h): return a if o == 0 else (a + 1) % k                       # quiere el 0
def fin2(k, M, H, a, o, h): return a if o in (0, 3) else (a + 1) % k                  # se conforma con 0 o 3
def costumbre(k, M, H, a, o, h):                                                     # aprende por refuerzo, sin plan
    Q = M.setdefault('Q', np.zeros(k)); Q[a] += .6 * ((o == 0) - Q[a]) if a is not None else 0
    return int(M['r'].integers(k)) if M['r'].random() < .1 else int(np.argmax(Q + 1e-3 * M['r'].random(k)))
def huye(k, M, H, a, o, h): return (a + 1) % k if o == 0 else a                        # solo evita el 0
MENTES = [constante, enrevesada, reflejo, avisada, fin1, fin2, costumbre, huye]
def vive(mente, k, n, w, ruido, sem, rebose=False, baraja=True):
    "baraja: un paso extra con otra torsion secreta entre rondas, para que la ronda no herede la salida anterior"
    r = np.random.default_rng([49, sem]); M = {'s': sem, 'r': r}; H = []; a, o = 0, 1; P, T = [], []
    for _ in range(n):
        h = [int(x) for x in r.permutation(k)]
        for t in range(w):
            a = mente(k, M, H, a, o, h); o = h[a]
            if rebose: o = 0
            if r.random() < ruido: o = int(r.integers(k))
            H.append(o)
            if t == 0: P.append(o)
        T.append(o)
        if baraja:
            h = [int(x) for x in r.permutation(k)]; a = mente(k, M, H, a, o, h); o = 0 if rebose else h[a]; H.append(o)
    return P, T
if __name__ == '__main__':
    k, n, w, R = 5, 20, 8, 200
    print(f'k={k} torsiones={n} espera={w} mundos={R}; umbral 0.01'); print('mente ruido | control falla | tardia concentrada | veredicto FIN | meta exacta')
    print('reflejo sin barajar entre rondas, falsas alarmas:', np.mean([careo(vive(reflejo, k, n, w, 0., s, baraja=False)[1], k)[0] < .01 for s in range(R)]))
    # exacto: reflejos a'=f(o), salida inicial uniforme, torsion uniforme, tras w pasos: mayor exceso sobre m/k
    import itertools as I
    for q in (2, 3, 4, 5):
        Hs = np.array(list(I.permutations(range(q)))); pe, ot = 0., (0., None)
        for f in I.product(range(q), repeat=q):
            z = np.tile(np.arange(q), (len(Hs), 1)); fa = np.array(f)
            for _ in range(w): z = np.take_along_axis(Hs, fa[z], 1)
            d = np.sort(np.bincount(z.ravel(), minlength=q) / z.size)[::-1]; e = max(d[:m].sum() - m / q for m in range(1, q))
            if len(set(f)) == q: pe = max(pe, e)
            elif e > ot[0] + 1e-12: ot = (e, f)
        print('reflejos k', q, 'exceso maximo: reversibles', round(pe, 12), '; no reversibles', round(ot[0], 4), ot[1])
    for ruido in (0., .1):
        for f in MENTES + ['rebose']:
            a = b = v = g = 0; meta = {fin1: (0,), avisada: (0,), fin2: (0, 3), costumbre: (0,), huye: (1, 2, 3, 4)}.get(f)
            for s in range(R):
                P, T = vive(constante if f == 'rebose' else f, k, n, w, ruido, s, f == 'rebose'); p, q = careo(P, k), careo(T, k)
                a += p[0] < .01; b += q[0] < .01; x = p[0] >= .01 and q[0] < .01; v += x; g += x and q[1] == meta
            print(f'{f if f == "rebose" else f.__name__:11s} {ruido:.1f} | {a / R:.3f} | {b / R:.3f} | {v / R:.3f} | {g / R:.3f}')
