"""34, T3: se simula de verdad al alumno (la mas barata entre las piezas con ese mensaje; empate = fallo), con el alumno mas facil: K_B = K_A.
Se busca por fuerza bruta el menor numero de mensajes con el que llega TODA f, y se compara con W."""
import itertools
n = mal = 0; justo = set(); ej = None
def llega(K, M):
    for f in range(len(K)):
        if any(g != f and M[g] == M[f] and K[g] <= K[f] for g in range(len(K))): return False
    return True
for F in (2, 3, 4):
    for K in itertools.combinations_with_replacement(range(6), F):
        real = next(m for m in range(1, F + 1) if any(llega(K, M) for M in itertools.product(range(m), repeat=F)))
        justo.add(real == F)
        for c in (0, 1, 2):
            W = max(sum(l <= k <= l + 2 * c for k in K) for l in range(6)); n += 1
            if W < real: mal += 1; ej = ej or (K, c, W, real)
print('casos', n, '; W no basta ni con K_B = K_A en', mal, '; el minimo real es siempre el numero de piezas:', justo == {True}, '; ejemplo (costes, c, W, real)', ej)
