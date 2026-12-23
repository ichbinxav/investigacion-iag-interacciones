import sys, os, importlib.util, numpy as np
s_ = importlib.util.spec_from_file_location('e52', os.path.join(os.path.dirname(os.path.abspath(__file__)), '52_enchufe.py')); e = importlib.util.module_from_spec(s_); s_.loader.exec_module(e)
def trozos():
    "x en 0..19, y en 0..4: si x<c (a x+b y) mod 5, si no (d x+e y) mod 5"
    x, y = np.divmod(np.arange(100), 5); F = [np.where(x < c, (a * x + b * y) % 5, (d * x + f * y) % 5) for c in (5, 10, 15) for a in range(5) for b in range(5) for d in range(5) for f in range(5)]
    return np.unique(np.array(F), axis=0)
def problemas(T, n, K, r, peso=None, fuera=False):
    X = np.array([r.choice(T.shape[1], n, replace=False) for _ in range(K)]); h = r.choice(len(T), K, p=peso); Y = T[h[:, None], X]
    if fuera: Y = r.integers(0, T.max() + 1, Y.shape)
    return X, Y, h
def lineal(T, X, Y):
    F = 0
    for x, y in zip(X, Y): f = T[:, x] != y; F += np.where(f.any(1), f.argmax(1) + 1, len(x)).sum()
    return F / len(X)
def mide(C, P):
    c = l = 0
    for x, y, h in zip(*P):
        R, a, b = C.busca(x, y); c += a; l += b
        if (C.T[h][x] == y).all(): assert h in R
        assert len(R) == ((C.T[:, x] == y).all(1)).sum()
    return f'grupos {c/len(P[0]):7.0f} casillas {l/len(P[0]):7.0f}'
def prueba(nombre, T, n, sem, peso=None):
    r = np.random.default_rng([52, sem]); ap = problemas(T, n, 400, r, peso); te = problemas(T, n, 200, r, peso); fu = problemas(T, n, 200, r, peso, True)
    print(f'## {nombre}: {T.shape[0]} leyes, {T.shape[1]} preguntas, {n} datos, semilla {sem}; de una en una: casillas {lineal(T, *te[:2]):.0f} (sin ley cierta {lineal(T, *fu[:2]):.0f})')
    for no, o in (('barajado', r.permutation(len(T))), ('por parecido', e.por_parecido(T, r))):
        C = e.Catalogo(T, o); print(f'{no:13}', mide(C, te), '| sin ley cierta', mide(C, fu))
        k = 0
        for _ in range(15):
            q = C.gira(*ap[:2]); k += q
            if not q: break
        print(f'  + {k} giros ', mide(C, te), '| sin ley cierta', mide(C, fu)); q = C.aplana(*ap[:2]); print(f'  + quitar {q}', mide(C, te), '| sin ley cierta', mide(C, fu), flush=True)
if __name__ == '__main__':
    q = sys.argv[1]; sem = int(sys.argv[2]) if len(sys.argv) > 2 else 0; r = np.random.default_rng(sem)
    if q == 'trozos': prueba('dos trozos', trozos(), int(sys.argv[3]), sem)
    if q == 'azar': prueba('al azar', r.integers(0, 2, (1024, 4096)), 26, sem)
    if q == 'bloques': prueba('bloques', np.repeat((np.arange(1024)[:, None] >> np.arange(10)) & 1, 10, 1), int(sys.argv[3]), sem)
    if q == 'uso':
        T = trozos(); w = 1. / (1 + r.permutation(len(T))) ** 1.5; prueba('dos trozos, unas leyes salen mucho mas', T, int(sys.argv[3]), sem, w / w.sum())
    if q == 'ideal':
        T = np.repeat((np.arange(1024)[:, None] >> np.arange(9, -1, -1)) & 1, 10, 1); C = e.Catalogo(T)
        for n in (20, 40, 60): te = problemas(T, n, 200, r); v = np.prod([(90 - i) / (100 - i) for i in range(n)]); print('bloques, orden ideal', n, 'datos:', mide(C, te), '| cota de desvios D*q =', round(10 * v, 3))
    if q == 'tiempo':
        import time
        T = trozos(); C = e.Catalogo(T, e.por_parecido(T, r)); ap = problemas(T, 8, 400, r); C.gira(*ap[:2]); C.aplana(*ap[:2]); te = problemas(T, 8, 500, r); t = time.perf_counter()
        for x, y, h in zip(*te): C.busca(x, y)
        a = time.perf_counter()
        for x, y, h in zip(*te): np.flatnonzero((T[:, x] == y).all(1))
        b = time.perf_counter(); print('milisegundos por problema: arbol', round((a - t) * 2, 3), 'lista entera en bloque con numpy', round((b - a) * 2, 3))
    if q == 'saludo':
        T = trozos()
        for k in (4, 5, 6, 8, 10):
            v = []
            for _ in range(50):
                x = r.choice(100, k, replace=False); _, c = np.unique(T[:, x], axis=0, return_counts=True); v.append((c ** 2).sum() / len(T))
            S = []                                            # saludo elegido: la pregunta que deja menos leyes juntas
            for _ in range(k):
                S.append(min((x for x in range(100) if x not in S), key=lambda x: (np.unique(T[:, S + [x]], axis=0, return_counts=True)[1] ** 2).sum()))
            c = np.unique(T[:, S], axis=0, return_counts=True)[1]; print(f'saludo de {k}: leyes a comprobar tras mirar la tabla: al azar {np.mean(v):.1f} (peor {max(v):.1f}), elegido {(c**2).sum()/len(T):.2f}; lista entera {len(T)}')
