"""El dado pegado: el lenguaje 'automatas' siembra su azar con la cantidad de datos. Aqui se le llama R veces con los MISMOS datos y memoria vacia,
con el dado de fabrica (pegado) y con el dado suelto. No cambia ningun archivo: solo se envuelve default_rng dentro de este proceso.
Uso: 43_dado.py <segundos por llamada> <estados> <mundos> <semilla>"""
import sys, os, time, importlib.util, numpy as np
ini = time.time()
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import nucleo
seg, K, W, sem = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); R = 4
base = np.random.default_rng; sal = [None]
np.random.default_rng = lambda s=None: base(s) if sal[0] is None or s is None else base([sal[0], *np.atleast_1d(s)])
q = importlib.util.spec_from_file_location('automatas', os.path.join(nucleo.AQUI, 'lenguajes', 'automatas.py')); mod = importlib.util.module_from_spec(q); q.loader.exec_module(mod); A = mod.Automatas('A')
forma = dict(entrada=[(0, 2, True)], salida=['entero'])
def vida(r, T, S, n, largo=15):
    E = []
    for _ in range(n):
        q = 0; e = [(None, (int(S[0]),))]
        for u in r.integers(0, 3, largo): q = T[q, u]; e.append(((int(u),), (int(S[q]),)))
        E.append(e)
    return E
A.ajusta(vida(base(0), base(0).integers(0, 3, (3, 3)), np.arange(3) % 2, 4), forma, {}, .1)
sal_ = []; print('preparado en %.0f s' % (time.time()-ini), flush=True)
for w in range(W):
    r = base([sem, w]); T = r.integers(0, K, (K, 3)); S = r.permutation(np.arange(K) % 2); E, V = vida(r, T, S, 24), vida(r, T, S, 12); fila = []
    for suelto in (0, 1):
        ac = []
        for k in range(R):
            sal[0] = 1000*w+k if suelto else None; M = A.ajusta(E, forma, {}, seg); sal[0] = None
            ac.append(np.mean([m >= -.35 for m in nucleo.reproduce(M[0], V)]) if M else 0.)
        fila.append(ac)
    sal_.append(fila)
    if time.time()-ini > 31: break
X = np.array(sal_); ok = X > .97
if not sal_: sys.exit('sin tiempo')
print('preparar y todo: %.0f s' % (time.time()-ini), 'mundos', len(X), 'seg', seg, 'K', K)
for i, n in enumerate(('pegado', 'suelto')): print(n, 'resuelto en la 1a llamada %d, en alguna de %d: %d' % (ok[:, i, 0].sum(), R, ok[:, i].any(1).sum()), '| llamadas resueltas %d de %d' % (ok[:, i].sum(), ok[:, i].size), '| resultados distintos por mundo %.2f' % np.mean([len(set(np.round(a, 4))) for a in X[:, i]]))
