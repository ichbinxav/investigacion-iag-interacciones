"""53, enchufe: elige la pregunta que estrena mas casillas (prediccion, S, valores). No toca el nucleo. Solo: prueba de humo."""
import itertools as it, numpy as np

class Examen:
    def __init__(s, k=2): s.k = k; s.vistas = set()
    def casillas(s, fila, v): return {(v, S, tuple(fila[j] for j in S)) for S in it.combinations(range(len(fila)), s.k)}
    def pregunta(s, candidatas, columnas, predice):
        "columnas(u) -> tupla de valores discretos (mandos, ultima salida, piezas de la memoria); None = nada nuevo que preguntar"
        P = [(len(s.casillas(columnas(u), predice(u)) - s.vistas), -i, u) for i, u in enumerate(candidatas)]; m = max(P, key=lambda p: p[:2]); return m[2] if m[0] else None
    def apunta(s, u, columnas, v): s.vistas |= s.casillas(columnas(u), v)

if __name__ == '__main__':
    r = np.random.default_rng(5); n = 10; E = []; R = []
    for _ in range(40):
        P = r.permutation(n); g = lambda u: int(all(u[j] for j in P[:4])); a = r.integers(0, 2, 2); roto = lambda u: g(u) and u[P[4]] == a[0] and u[P[5]] == a[1]; x = Examen(); t = 0
        while t < 400:
            t += 1; C = [tuple(map(int, c)) for c in r.integers(0, 2, (64, n))]; u = x.pregunta(C, lambda u: u, g) or C[0]; x.apunta(u, lambda u: u, g(u))
            if roto(u): break
        E.append(t); t = 1
        while not roto(tuple(r.integers(0, 2, n))) and t < 400: t += 1
        R.append(t)
    print('examen con 64 candidatas: mediana', np.median(E), 'peor', max(E), '| azar: mediana', np.median(R), 'peor', max(R))
