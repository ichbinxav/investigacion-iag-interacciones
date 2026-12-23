"""IX: resumen de un solo numero (recuento de positivos por bloque) como rival.
VIII: respuesta exacta por enumeracion de contextos, sin muestreo. Uso: ix_y_viii.py potencia.npy pesos.json muestra.npz"""
import sys, json, itertools, numpy as np
x = np.load(sys.argv[1]).astype('i8')
print('IX  bloque umbral | recuento: valores revelados (1 numero/bloque) ')
for w in (5, 15, 60):
    f = np.pad(x, (0, (-len(x)) % w), constant_values=-1).reshape(-1, w); n = (f >= 0).sum(1)
    for H in (7000, 8000, 9000, 10000):
        c = (f >= H).sum(1); print('   ', w, H, int(np.where((c > 0) & (c < n), np.minimum(c, n - c), 0).sum()), 'positivos', int(c.sum()))
L = len(x); bad = np.r_[0, np.cumsum(x < 0)]
a = np.arange(L // 5 + 22, L * 4 // 5 - 60); a = a[bad[a + 61] == bad[a - 22]]
def cod(t):
    c = np.zeros(len(t), dtype=int)
    for h in range(22): c = 2 * c + (x[t - h - 1] > 1000)
    return c
U = cod(a); m = cod(np.load(sys.argv[3])['audit']); ids = np.unique(U >> 10)
print('VIII filas', len(U), 'contextos de 12 bits: poblacion', len(ids), 'muestra', len(np.unique(m >> 10)), 'consultas exactas', len(ids) * 176, 'frente a', len(np.unique(m >> 10)) * 176)
D = json.load(open(sys.argv[2]))['triples']; A = np.zeros((len(ids), 1024), dtype='i8')
for e, w in zip(D['edges'], D['weights'][1:]):
    v = w[2]; k = 0
    for i in e:
        if i < 12: v = v * (2 * ((ids >> (11 - i)) & 1) - 1)
        else: k += 1 << (21 - i); v = -v
    A[:, k] += v
for b in range(10):
    B = A.reshape(len(ids), -1, 2, 1 << b); l = B[:, :, 0].copy(); r = B[:, :, 1].copy(); B[:, :, 0] = l + r; B[:, :, 1] = l - r
A = A.reshape([len(ids)] + [2] * 10); c, cnt = np.unique(U, return_counts=True); I = (np.searchsorted(ids, c >> 10),) + tuple((c >> i) & 1 for i in range(9, -1, -1))
for k in (1, 2, 3):
    out = []
    for s in itertools.combinations(range(1, 11), k):
        v = np.broadcast_to(A.max(axis=s, keepdims=True) - A.min(axis=s, keepdims=True), A.shape)[I]; p = np.argsort(v)
        out.append((v[p[np.searchsorted(np.cumsum(cnt[p]), np.ceil(.99 * cnt.sum()))]] / 2000, [i + 12 for i in s]))
    print('   ocultar', k, 'mejor p99 exacto', min(out))
