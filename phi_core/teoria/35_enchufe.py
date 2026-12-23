# fertiles(G, y): que leyes falsas merece la pena reparar. G = piezas x datos (enteros), y = salida entera.
import sys, itertools, numpy as np
def informa(G, y):
    "bits por dato que cada pieza dice de la salida, sin saber como se combina ni que le falta"
    N = len(y); y = np.unique(y, return_inverse=True)[1]; Y = np.eye(y.max() + 1)[y]
    H = lambda P: -np.where(P > 0, P*np.log2(np.where(P > 0, P, 1)), 0).sum(-1)
    J = np.stack([(G == a).astype(float) @ Y for a in np.unique(G)], 1) / N
    return H(J.sum(1)) + H(J.sum(2)) - H(J.reshape(len(G), -1))
def fertiles(G, y, r, k=5, B=19):
    "las k mejores, y si la primera supera lo que da el azar (permutando y; error 1/(B+1) si los datos son intercambiables)"
    I = informa(G, y); o = np.argsort(-I, kind='stable')[:k]
    return o, I[o], bool(I[o[0]] > max(informa(G, r.permutation(y)).max() for _ in range(B)))
if __name__ == '__main__':   # mundo de enteros 0..4: y = op(pieza, h) con h al azar, que la maquina no puede expresar
    r = np.random.default_rng(int(sys.argv[1])); q = 5; n = 6; X = r.integers(0, q, (4000, n)); P = [X[:, i] for i in range(n)]
    for i, j in itertools.combinations(range(n), 2):
        a, b = X[:, i], X[:, j]; P += [(a+b) % q, a*b % q, np.maximum(a, b), np.minimum(a, b), (a-b) % q, abs(a-b)]
    P = np.array(P); print('piezas', len(P))
    OPS = dict(max=np.maximum, mult=lambda a, b: a*b % q, suma=lambda a, b: (a+b) % q, resto=lambda a, b: np.where(a < 2, a, b))
    for op, f in OPS.items():
        for N in (int(sys.argv[2]),):
            s = np.zeros(4)
            for _ in range(40):
                i = r.integers(len(P)); x = r.choice(4000, N, replace=False); y = f(P[i, x], r.integers(0, q, N)); G = P[:, x]
                o, _, c = fertiles(G, y, r); s += [np.argmax((G == y).mean(1)) == i, o[0] == i, c, c and o[0] != i]
            print(op, 'N', N, 'acierto %.2f informacion %.2f certifica %.2f senala otra %.2f' % tuple(s/40))
    c = sum(fertiles(P[:, r.choice(4000, N, replace=False)], r.integers(0, q, N), r)[2] for _ in range(100)); print('sin ley: certifica', c, 'de 100')
