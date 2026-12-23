# Error fertil: elegir la ley falsa por acierto o por informacion, y repararla. Presupuesto = parejas (parte, reparacion) probadas.
import sys, itertools, numpy as np
modo = sys.argv[1]; SEM = int(sys.argv[2]); r = np.random.default_rng(SEM); n = 12
def piezas(X):
    L = []; T = []
    for k in (1, 2, 3):
        for S in itertools.combinations(range(n), k):
            Y = X[:, S]
            L += [Y.all(1), Y.any(1)] if k > 1 else [Y[:, 0]]; T += ['Y', 'O'] if k > 1 else ['x']
            if k > 1: L.append(Y.sum(1) % 2 == 1); T.append('P')
            if k == 3: L.append(Y.sum(1) >= 2); T.append('M')
    L += [np.zeros(len(X), bool), np.ones(len(X), bool)]; T += ['c', 'c']
    return np.array(L, dtype=np.int8), T
TODO = ((np.arange(2**n)[:, None] >> np.arange(n)) & 1).astype(bool)
A, T = piezas(TODO); M = len(A)
OPS = {'Y': lambda a, b: a & b, 'O': lambda a, b: a | b, 'XOR': lambda a, b: a ^ b}
def info(G, y):
    N = len(y); s = np.zeros(len(G)); g1 = G.sum(1) / N; y1 = y.mean()
    j = (G @ y) / N
    for p, a, b in ((j, g1, y1), (g1-j, g1, 1-y1), (y1-j, 1-g1, y1), (1-g1-y1+j, 1-g1, 1-y1)):
        with np.errstate(divide='ignore', invalid='ignore'): s += np.where(p > 1e-12, p*np.log2(p/(a*b)), 0)
    return s
def acierto(G, y): return (G == y).mean(1)
buenas = [i for i in range(M) if .2 < A[i].mean() < .8]
G32 = A.astype(np.int32)
if modo == 'parte':   # h fuera del lenguaje: al azar. Se encuentra la parte verdadera (o su negada)?
    print('piezas', M, 'mundos por celda 200')
    for op in OPS:
        for p in (.5, .3, .8):
            for N in (30, 60, 120, 240):
                ok = np.zeros(2); cert = falso = 0
                for _ in range(200):
                    i = int(r.choice(buenas)); x = r.choice(2**n, N, replace=False)
                    y = OPS[op](G32[i, x], (r.random(N) < p).astype(np.int32)); G = G32[:, x]
                    ia = int(np.argmax(acierto(G, y))); I = info(G, y); ii = int(np.argmax(I))
                    ok += [ia == i, ii == i]
                    c = N*I[ii] >= np.log2(M) + 3*np.log2(N+1) + np.log2(20); cert += c; falso += c and ii != i
                print(op, 'P(h=1)=%.1f' % p, 'N', N, 'acierto %.2f informacion %.2f' % tuple(ok/200), 'certifica %.2f, y senala otra pieza %.2f' % (cert/200, falso/200))
    c = 0
    for _ in range(400):
        x = r.choice(2**n, 60, replace=False); I = info(G32[:, x], r.integers(0, 2, 60).astype(np.int32)); c += 60*I.max() >= np.log2(M)+3*np.log2(61)+np.log2(20)
    print('mundo sin ley: certifica', c, 'de 400')
if modo == 'repara':   # f = g op h, las dos del lenguaje. K leyes falsas, todas sus reparaciones, frente a parejas al azar
    N = 80; W = 150; K = 5; print('piezas', M, 'parejas', 3*M*M, 'presupuesto', 3*K*M, 'N', N)
    for op in OPS:
        res = dict(nada=0, acierto=0, acierto_justo=0, informacion=0)
        for _ in range(W):
            while True:
                i, k = r.choice(buenas, 2, replace=False); f = OPS[op](G32[i], G32[k])
                if .1 < f.mean() < .9 and (G32 == f).mean(1).max() < .95 and (G32 != f).mean(1).max() < .95: break
            x = r.choice(2**n, N, replace=False); G = G32[:, x]; y = f[x]
            def prueba(cand):
                for a in cand:
                    for o in OPS.values():
                        v = np.nonzero((o(G[a][None], G) == y).all(1))[0]
                        if len(v): return (o(G32[a], G32[v[0]]) == f).mean() > .99
                return False
            res['acierto'] += prueba(np.argsort(-acierto(G, y), kind='stable')[:K])
            aj = np.maximum(acierto(G, y), acierto(1-G, y)); aj[G.min(1) == G.max(1)] = 0   # rival mas fuerte: sin constantes y vale la negada
            res['acierto_justo'] += prueba(np.argsort(-aj, kind='stable')[:K])
            res['informacion'] += prueba(np.argsort(-info(G, y), kind='stable')[:K])
            res['nada'] += prueba(r.choice(M, K, replace=False))
        print(op, {a: round(float(b/W), 3) for a, b in res.items()})
