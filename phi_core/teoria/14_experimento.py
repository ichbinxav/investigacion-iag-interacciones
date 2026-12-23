"""uso: censo e  -> censo frente a contar distintos | rival e tamanos semillas -> estados que dice el lenguaje 'automatas' con las mismas observaciones, y si los datos del censo le sirven"""
import importlib.util, os, sys, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__))
def carga(n, f): s = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
c = carga('c14', os.path.join(AQ, '14_censo.py')); modo, e = sys.argv[1], float(sys.argv[2]); A, O, t, k = 3, 3, 8, 8; NS = (1, 3, 8, 20, 50, 200)
md = lambda v: '%.0f' % np.median(v)
if modo == 'censo':
    print(f'ruido {e}. medianas de 200 mundos. fallo = dice mas estados de los que hay')
    for m in (12, 30, 60, 120):
        for n in NS:
            R = []; r = np.random.default_rng([14, n, m])
            for _ in range(200):
                M = c.Maq(n, A, O, e, r); w, Y, H = c.recoge(M, A, m, t, k, r); cl, ef = M.verdad(t, w); q = c.censo(Y, (3, 5, 8)); D = len({y[0] for y in Y}); s = c.certifica_sin_ruido(m, D) if e == 0 else 0; R.append((cl, ef, D, q[0], s, q[1], D > n, q[0] > n, s > n, abs(np.log2(q[1] / ef)) < 1, abs(np.log2(D / ef)) < 1))
            R = np.array(R, float); print(f'm={m:3d} obs={2 * m * (1 + t + k):4d} n={n:3d} | visibles por w {md(R[:, 0]):>3s} efectivos {np.median(R[:, 1]):5.1f} | distintos {md(R[:, 2]):>3s} (fallo {R[:, 6].mean():.2f}) | certificado {md(R[:, 3]):>3s} (fallo {R[:, 7].mean():.3f})' + (f' | cert sin ruido {md(R[:, 4]):>3s} (fallo {R[:, 8].mean():.3f})' if e == 0 else '') + f' | estimado {np.median(R[:, 5]):5.1f}, a menos de x2 de los efectivos: {R[:, 9].mean():.2f} (distintos {R[:, 10].mean():.2f})')
else:
    L = carga('aut', os.path.join(AQ, '..', 'lenguajes', 'automatas.py')).Automatas(); f = dict(entrada=[(0, A - 1, True)], salida=['entero']); m = 30; SS = [int(x) for x in sys.argv[3].split(',')]
    print(f'ruido {e}, {2 * m * (1 + t + k)} observaciones; K = estados de la mejor maquina del lenguaje automatas')
    for n in SS:
        R = []
        for i in [int(x) for x in sys.argv[4].split(',')]:
            r = np.random.default_rng([15, n, i]); M = c.Maq(n, A, O, e, r); w, Y, H = c.recoge(M, A, m, t, k, r); q = c.censo(Y, (3, 5, 8)); ef = M.verdad(t, w)[1]; fila = [ef, q[0], q[1], c.certifica_sin_ruido(m, len({y[0] for y in Y})) if e == 0 else 0]
            az = []
            for _ in range(2 * m): p = tuple(int(x) for x in r.integers(0, A, t + k)); o, _y = c.vive(M, p, ()); az.append((p, o))
            for D in (H, az):
                E = [[(None, (o[0],))] + [((u,), (x,)) for u, x in zip(p, o[1:])] for p, o in D]; mo = L.ajusta(E, f, {}, 1.5); K = next((x.K for x in mo if type(x).__name__ == 'Maquina'), 0); b = mo[0]; ok = 0
                for _ in range(30):
                    z = b.inicia((M.reset(),))
                    for _ in range(16): u = int(r.integers(A)); p = b.predice(z, (u,))[0]; x = M.step(u); ok += p == M.o[M.z]; z = b.avanza(z, (u,), (x,))
                fila += [K, ok / 480]
            R = np.array([fila]); print(f'n={n:3d} mundo {i} efectivos {np.median(R[:, 0]):5.1f} | censo: cert {md(R[:, 1])}, cert sin ruido {md(R[:, 3])}, estimado {np.median(R[:, 2]):.1f} | automatas con datos del censo: K={md(R[:, 4])} acierto {R[:, 5].mean():.2f} | con paseos al azar: K={md(R[:, 6])} acierto {R[:, 7].mean():.2f}', flush=True)
