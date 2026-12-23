"""22. Cuantas consultas hacen falta para DESCUBRIR una simetria: invariancia (b=0) frente a equivariancia (b desconocido).
Mundo: x en {0..N-1}, periodo p = N/g. Invariante: f(x) = h[x mod p]. Equivariante: f(x) = h[x mod p] + c*(x//p), c al azar en 1..50.
h al azar en 0..L-1. Se mide la primera n (consultas al azar sin repetir) en la que el censo acepta una a multiplo de p y ninguna falsa.
Prediccion (22.md, ley de las coincidencias): invariante ~ raiz(N/g); equivariante ~ raiz(N) * g^(-1/4)."""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
s = importlib.util.spec_from_file_location('sim22', os.path.join(os.path.dirname(os.path.abspath(__file__)), '22_simetria.py')); S = importlib.util.module_from_spec(s); s.loader.exec_module(S)

def primera(N, g, equi, rng, L=50):
    p = N // g; h = rng.integers(0, L, p); c = int(rng.integers(1, 51)) if equi else 0
    f = lambda x: int(h[x % p] + c * (x // p)); orden = rng.permutation(N); n = 4
    while n <= N:
        X = [(int(x),) for x in orden[:n]]; A = S.censo(X, [f(x[0]) for x in X])
        bien = [a for a in A if a[0] % p == 0]; mal = [a for a in A if a[0] % p]
        if bien and not mal: return n
        n = int(n * 1.15) + 1
    return N

if __name__ == '__main__':
    sem = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    print('N g | mediana n invariante (raiz(N/g)) | mediana n equivariante (raiz(N) g^-1/4)')
    for g in (4, 16):
        for N in (64, 128, 256, 512, 1024):
            a = np.median([primera(N, g, False, np.random.default_rng([1, N, g, k])) for k in range(sem)])
            b = np.median([primera(N, g, True, np.random.default_rng([2, N, g, k])) for k in range(sem)])
            print(f'{N:5d} {g:3d} | {a:6.1f} ({math.sqrt(N / g):5.1f}) | {b:6.1f} ({math.sqrt(N) * g ** -.25:5.1f})')
