"""Comprueba en TODOS los casos pequenos el lema del rastro y busca contraejemplos a dos versiones mas fuertes.
Ley: p tablas en cadena, z_i = T_i[a_i, z_{i-1}], respuesta z_p. Casilla = (i, a, z). q simbolos, A contextos."""
import itertools, sys
import numpy as np
def corre(L, x, p, A, q):
    z = x[0]; r = []
    for i in range(p): c = (i * A + x[1 + i]) * q + z; r.append(c); z = L[c]
    return z, r
def prueba(p, A, q, pares=None, semilla=0):
    S = p * A * q; X = list(itertools.product(range(q), *[range(A)] * p)); leyes = list(itertools.product(range(q), repeat=S)); r = np.random.default_rng(semilla)
    C = {L: [corre(L, x, p, A, q) for x in X] for L in leyes}
    it = itertools.product(leyes, leyes) if pares is None else ((leyes[i], leyes[j]) for i, j in r.integers(0, len(leyes), (pares, 2)))
    n = lema = sube = nohay = atasco = 0; ej = None
    for L, M in it:
        n += 1; mal = [t for t in range(len(X)) if C[L][t][0] != C[M][t][0]]; e = len(mal); mejora = False; sube_aqui = False
        if not mal: continue
        for t in mal:
            d = [c for c in C[L][t][1] if L[c] != M[c]]
            if not d: lema += 1            # tumbaria el lema
            for c in d:
                N = L[:c] + (M[c],) + L[c + 1:]; en = sum(C[N][u][0] != C[M][u][0] for u in range(len(X)))
                if en > e: sube_aqui = True
                if en < e: mejora = True
        sube += sube_aqui
        if not mejora:
            nohay += 1                      # ningun arreglo VERDADERO suelto baja el error
            todas = any(sum(C[L[:c] + (v,) + L[c + 1:]][u][0] != C[M][u][0] for u in range(len(X))) < e for c in range(S) for v in range(q))
            if not todas:
                atasco += 1                 # ni ningun arreglo suelto, verdadero o no: el voraz se atasca
                k = sum(a != b for a, b in zip(L, M))
                if ej is None or k < ej[0]: ej = (k, L, M, e)
    print(f'p={p} A={A} q={q} S={S} pares={n}: fallos del lema={lema}; un arreglo verdadero SUBE el error en {sube}; ningun arreglo verdadero lo baja en {nohay}; voraz atascado en {atasco}; minimo={ej}', flush=True)
def arbol(p, A, q):
    "para todo par (L,M) a distancia k, el arbol de fallos de profundidad k contiene una ley igual a M en todas las preguntas, y no pasa de (p(q-1))^k hojas"
    S = p * A * q; X = list(itertools.product(range(q), *[range(A)] * p)); leyes = list(itertools.product(range(q), repeat=S)); C = {L: [corre(L, x, p, A, q) for x in X] for L in leyes}; malos = pasa = n = 0; mx = {}
    F = {L: tuple(z for z, _ in C[L]) for L in leyes}
    for L in leyes:
        for M in leyes:
            k = sum(a != b for a, b in zip(L, M)); n += 1; niv = [L]; ok = F[L] == F[M]
            for _ in range(k):
                if ok: break
                sig = []
                for N in niv:
                    t = next(t for t in range(len(X)) if F[N][t] != F[M][t])
                    sig += [N[:c] + (v,) + N[c + 1:] for c in C[N][t][1] for v in range(q) if v != N[c]]
                pasa += len(sig) > (p * (q - 1)) ** (_ + 1); niv = list(dict.fromkeys(sig)); mx[_ + 1] = max(mx.get(_ + 1, 0), len(niv)); ok = any(F[N] == F[M] for N in niv)
                if not ok and any(F[N] == F[M] for N in niv): ok = True
            malos += not ok
    print(f'arbol p={p} A={A} q={q}: pares={n}, sin encontrar la ley={malos}, niveles que pasan de la cota={pasa}, tamano maximo por nivel={mx}', flush=True)
if __name__ == '__main__':
    prueba(2, 1, 2); prueba(2, 2, 2); prueba(2, 1, 3); prueba(3, 1, 2); prueba(4, 1, 2)
    arbol(2, 1, 2); arbol(3, 1, 2)
