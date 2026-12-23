"""58. Senal temprana de profundidad: cuanto cuesta ver una ley profunda con estadisticas de pocos mandos
frente a la sonda de toques (cambiar un mando y repetir).
Mundo sin memoria: n mandos en {0,1,2}, y = (x_a + x_b + x_c + x_d) mod 3, y con ruido: con prob. eps sale otro valor al azar.
(A) buscador de orden bajo: con M ejemplos al azar, informacion mutua (con correccion de Miller-Madow) de cada
    grupo de 1..k mandos; acierta si el mejor grupo de tamano k es el verdadero (le regalamos k).
(B) sonda: en cada ronda, x al azar; se pregunta y(x), y(x) otra vez, y(x con el mando i resorteado) para un i que rota,
    y y(x') con x' independiente. D0, Di, Dinf = proporciones de desacuerdo. rho = sum_i (Di-D0)/(Dinf-D0).
    Elige los round(rho) mandos con mayor Di. Acierta si son los verdaderos. No se le dice k.
Uso: python 58_experimento.py [n] [semillas]"""
import sys, itertools, math
import numpy as np

def mundo(r, n, k, eps):
    S = sorted(r.choice(n, k, replace=False))
    def y(X):
        v = X[:, S].sum(1) % 3
        ruido = r.random(len(X)) < eps
        return np.where(ruido, (v + r.integers(1, 3, len(X))) % 3, v)
    return S, y

def mi(cod, y, celdas):
    c = np.bincount(cod * 3 + y, minlength=celdas * 3).reshape(celdas, 3).astype(float); M = len(y)
    pxy = c / M; px = pxy.sum(1, keepdims=True); py = pxy.sum(0, keepdims=True)
    with np.errstate(all='ignore'): t = np.where(pxy > 0, pxy * np.log(pxy / (px * py)), 0.)
    no0 = (c > 0).sum() - (px > 0).sum() - (py > 0).sum() + 1
    return t.sum() - no0 / (2 * M)

def busca_orden_bajo(r, n, k, eps, M):
    S, y = mundo(r, n, k, eps); X = r.integers(0, 3, (M, n)); Y = y(X)
    pot = 3 ** np.arange(k); mejor = (-9, None)
    for T in itertools.combinations(range(n), k):
        v = mi(X[:, T] @ pot, Y, 3 ** k)
        if v > mejor[0]: mejor = (v, T)
    return list(mejor[1]) == list(S)

def sonda(r, n, k, eps, rondas):
    "cada ronda: y(x), y(x) repetido, y(x') independiente y y(x con el mando i resorteado) para todos los i: n+3 preguntas"
    S, y = mundo(r, n, k, eps); d0 = dinf = 0; di = np.zeros(n); q = 0
    for t in range(rondas):
        x = r.integers(0, 3, (1, n)); X = np.repeat(x, n + 3, 0)
        X[2] = r.integers(0, 3, n)
        for i in range(n): X[3 + i, i] = r.integers(0, 3)
        Y = y(X); q += n + 3
        d0 += Y[0] != Y[1]; dinf += Y[0] != Y[2]; di += Y[0] != Y[3:]
    D0, Dinf, Di = d0 / rondas, dinf / rondas, di / rondas
    rho = ((Di - D0).sum() / (Dinf - D0)) if Dinf > D0 else 0.
    base = np.median(Di)   # casi todos los mandos no importan: la mediana estima el desacuerdo que pone solo el ruido
    R = sorted(np.flatnonzero(Di > base + 3 * math.sqrt(max(base * (1 - base), .02) / rondas)))
    return list(R) == list(S), rho, q

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 16; sem = int(sys.argv[2]) if len(sys.argv) > 2 else 10; k = 4; eps = .1
    print(f'n={n} mandos ternarios, ley = suma de {k} mod 3, ruido {eps}; grupos de {k} posibles: {math.comb(n, k)}')
    import time
    for M in (100, 300):
        r = np.random.default_rng([58, M]); t0 = time.process_time(); ok = sum(busca_orden_bajo(r, n, k, eps, M) for _ in range(sem))
        print(f'  (A) orden bajo (sabiendo k) con {M} ejemplos: acierta {ok}/{sem}; trabajo {math.comb(n, k) * M:,} celdas-ejemplo por mundo; {(time.process_time() - t0) / sem:.2f} s por mundo')
    for rondas in (10, 20, 40):
        r = np.random.default_rng([59, rondas]); res = [sonda(r, n, k, eps, rondas) for _ in range(sem)]
        print(f'  (B) sonda con {res[0][2]} preguntas: acierta {sum(z[0] for z in res)}/{sem}; rho medio {np.mean([z[1] for z in res]):.2f} (cierto: {k})')
