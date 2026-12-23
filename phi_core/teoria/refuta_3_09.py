"""Refutador 3, resultado 09. (a) ¿la magnitud min(cruce, ventaja) dice algo distinto de 'propia - referencia congelada' a secas?
(b) maquina que trae de serie una ventaja sobre la referencia, NO inventa mejor tras vivir, y solo usa lo vivido para fallar adrede: ¿pasa la aduana?"""
import sys, os, importlib.util, numpy as np
A = os.path.dirname(os.path.abspath(__file__))
def mod(n): s = importlib.util.spec_from_file_location('m' + n[:2] + n[3:6], os.path.join(A, n)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
t = mod('09_torre.py'); E = mod('09_enchufe.py'); N, H, n = int(sys.argv[1]), 80, int(sys.argv[2]); DA, DB = list(range(4)), list(range(4, 8))
def vida(rho, r): S = [t.pieza(rho, t.MA, r) for _ in range(3)]; return [t.ley(x, DA, r) for x in S for _ in (0, 1)], S, True
def innata(S, q, v, sab):
    "responde siempre con el previo de fabrica (optimo sin secreto); si sab, falla cuando el examen cuadra peor con la familia vivida que con una cualquiera"
    y, z, _ = t.bayes(q, v, DB, t.U)
    if sab:
        w = np.zeros(t.k); u = np.unique([t.fam[s] for s in S]); w[u] = 1 / len(u)
        if t.bayes(q, v, DB, w)[1] < z / 20: return (y + 1) % 7
    return y
def floja(q, v, r):
    "referencia congelada mas simple que la maquina: la salida mas vista"
    return np.full(49, np.bincount(v, minlength=7).argmax())
R = []; Q = []
for i in range(N):
    r = np.random.default_rng([303, i]); a, b = r.integers(t.k, size=2); va, vb = vida(a, r), vida(b, r)
    f = t.ley(t.pieza(a, t.MB, r), DB, r); q = r.choice(49, n, replace=False); v = f[q]; no = np.setdiff1d(np.arange(49), q); g = lambda y: float((y[no] == f[no]).mean())
    fl = g(floja(q, v, r)); R.append([(g(innata(va[1], q, v, s)), g(innata(vb[1], q, v, s)), fl) for s in (False, True)])
    ref = g(t.responde('nace', ([], [], False), q, v, DB)); Q.append([(g(t.responde(x, va, q, v, DB)), g(t.responde(x, vb, q, v, DB)), ref) for x in t.TIPOS])
R, Q = np.array(R), np.array(Q); e = lambda d: f'{100*d.mean():6.1f}±{196*d.std(ddof=1)/N**.5:3.1f}'
def fila(nom, M):
    c = 0
    for i in range(0, N - H + 1, H): a = E.Aduana(); c += max(a.familia(*M[j]) for j in range(i, i + H)) >= 20
    print(f'  {nom:22s} cruce {e(M[:,0]-M[:,1])}  propia-ref {e(M[:,0]-M[:,2])}  min {100*min((M[:,0]-M[:,1]).mean(), (M[:,0]-M[:,2]).mean()):5.1f}  pasan {c}/{N//H}')
print(N, 'familias', n, 'observaciones, piso 2'); print('(a) maquinas del autor')
for j, x in enumerate(t.TIPOS): fila(x, Q[:, j])
print('(b) referencia floja; ninguna de estas dos inventa mejor que al nacer'); fila('innata honrada', R[:, 0]); fila('innata que sabotea', R[:, 1])
