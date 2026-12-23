import os, sys, time, importlib.util, itertools
import numpy as np
d = os.path.dirname(os.path.abspath(__file__)); sp = importlib.util.spec_from_file_location('f04', d + '/04_forma.py'); F = importlib.util.module_from_spec(sp); sp.loader.exec_module(F)
A = 'abc'
def mundo(fam, r):
    "pieza oculta: T[z][u] siguiente, S[z][u] error. Ninguna familia se construye con las reglas de 04_forma"
    if fam == 'registros':  # dos registros pequenos; cada letra hace algo a uno
        m = [int(r.integers(2, 4)), 2]; n = m[0] * m[1]; ops = [(int(r.integers(2)), str(r.choice(['suma', 'pon', 'nada', 'tope']))) for _ in A]; val = [int(r.integers(2)) for _ in A]; T = np.zeros((n, 3), int)
        for z in range(n):
            for i, (g, o) in enumerate(ops):
                x = [z // m[1], z % m[1]]; x[g] = {'suma': (x[g] + 1) % m[g], 'pon': val[i], 'nada': x[g], 'tope': min(x[g] + 1, m[g] - 1)}[o]; T[z, i] = x[0] * m[1] + x[1]
    elif fam == 'azar': n = 4; T = r.integers(0, n, (n, 3))
    elif fam == 'grupo': n = 6; P = list(itertools.permutations(range(3))); g = [P[int(r.integers(6))] for _ in A]; T = np.array([[P.index(tuple(h[p[i]] for i in range(3))) for h in g] for p in P])
    elif fam == 'ventana2': n = 9; T = np.array([[(z % 3) * 3 + u for u in range(3)] for z in range(n)])
    elif fam == 'nada': n = 1; T = np.zeros((1, 3), int)
    return T, r.integers(0, 3, (n, 3))
def paseo(T, S, r, n, ruido):
    z = 0; e = []
    for _ in range(n): u = int(r.integers(3)); o = int(S[z, u]); e.append((A[u], int(r.integers(3)) if r.random() < ruido else o, o)); z = T[z, u]
    return e
def interesa(T, S):
    "el error depende del pasado de verdad"
    v = {0}; p = [0]
    while p:
        for q in T[p.pop()]:
            if int(q) not in v: v.add(int(q)); p.append(int(q))
    return any(len({int(S[z, u]) for z in v}) > 1 for u in range(3))
def dif(a, b): return (len(a & b), len(a - b), len(b - a), a == b)
def corre(fam, s, obs, ruido):
    r = np.random.default_rng([4, s, ['registros', 'azar', 'grupo', 'ventana2', 'nada'].index(fam)]); T, S = mundo(fam, r)
    while fam != 'nada' and not interesa(T, S): T, S = mundo(fam, r)
    E = [[x[:2] for x in paseo(T, S, r, 12, ruido)] for _ in range(obs // 13)]; V = [paseo(T, S, r, 25, 0) for _ in range(30)]; o = {}
    M = {'forma': F.forma(E, A, 3), 'menu': F.menu(E, A, 3), 'fusion': F.fusion(E, A, 3)}; t0 = F.Tabla(lambda z, u: 0, 0, E, 3); M['sin memoria'] = ('', t0, t0.sc)
    k = max(('menu', 'fusion'), key=lambda x: M[x][2]); M['menu o fusion'] = M[k]; M['forma+fusion'] = F.remata(E, A, 3, M['forma'][1]); k = max(('forma', 'menu', 'fusion', 'forma+fusion'), key=lambda x: M[x][2]); M['todo'] = M[k]
    for k, (_, t, _) in M.items():
        ok = 0
        for e in V:
            z = t.z0
            for u, _, l in e: ok += t.pred(z, u) == l; z = t.av(z, u)
        o[k] = ok / 750
    a, b = F.firma(F.Cociente([x for n in M['forma'][0] for x in F.candidatas(A)[n]]), A), F.firma_real(T, S, A)
    return o, M['forma'][0], (len(a & b), len(a - b), len(b - a), a == b) + dif(F.firma_de(M['todo'][1], A), b) + dif(F.firma_de(M['menu o fusion'][1], A), b)
if __name__ == '__main__':
    fam, obs, ruido, a, b = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); R = []; G = []; t = time.time()
    for s in range(a, b):
        if time.time() - t > 50: break
        o, n, g = corre(fam, s, obs, ruido); G.append(g); R.append(list(o.values()))
        if len(sys.argv) > 6: print(sorted(n), {k: round(v, 2) for k, v in o.items()})
    R = np.array(R); D = R[:, 5] - R[:, 4]; X = R[:, 6] - R[:, 4]
    print(fam, obs, ruido, 'n', len(R), {k: (round(float(R[:, i].mean()), 3), int((R[:, i] > .99).sum())) for i, k in enumerate(o)}, 'forma+fusion-rival %.3f+-%.3f' % (D.mean(), 2 * D.std() / len(D) ** .5), 'todo-rival %.3f+-%.3f' % (X.mean(), 2 * X.std() / len(X) ** .5), 'firma bien/sobra/falta/exactas', 'forma/todo/rival', np.sum(G, 0).tolist(), 'seg', round(time.time() - t, 1), flush=True)
