"""Refutacion 17. a) rival de reparto mejor (mitad / dos tercios apartados, mirando con la misma cota) en maquinas con memoria. b) enchufe frente a nucleo en mundos que no probo.
uso: memoria tipo s0 s1 | nucleo mundo s0 s1"""
import sys, os, time, importlib.util
import numpy as np
A = os.path.dirname(os.path.abspath(__file__))
def carga(n, f): s = importlib.util.spec_from_file_location(n, os.path.join(A, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
t0 = time.time()
if sys.argv[1] == 'memoria':
    from scipy.stats import beta
    q = carga('s17', '17_sueno.py'); S, U, O, T = q.S, q.U, q.O, q.T; R = []
    def cp(k, n, a): return float(beta.ppf(a, k, n - k + 1)) if k else 0.
    for sd in range(int(sys.argv[3]), int(sys.argv[4])):
        if time.time() - t0 > 45: break
        r = np.random.default_rng([170, sd]); K = 1500; D = r.integers(0, S, (K, S, U)); Om = r.integers(0, O, (K, S, U)); j = r.integers(K); d, o = D[j].copy(), Om[j].copy()
        for _ in range(2): o[r.integers(S), r.integers(U)] = r.integers(O)
        if sys.argv[2] == 'falsa': d[r.integers(1, S), r.integers(U)] = r.integers(S)
        E = []
        for _ in range(23):
            us = r.integers(0, U, T); z = 0; os_ = []
            for u in us: os_.append(int(o[z, u])); z = d[z, u]
            E.append((us, os_))
        f = []
        W = [q.inventa(D, Om, E[:n // 13]) for n in q.MIRA]; L = [q.t17.banda(int(q.clava(x, E[n // 13:]).sum()), 23 - n // 13, .05 / ((i + 1) * (i + 2)))[0] for i, (x, n) in enumerate(zip(W[:-1], q.MIRA))]; f.append(max(L))
        for ap in (lambda i: i % 3 == 2, lambda i: i % 2 == 1, lambda i: i % 3 != 0):
            V = [e for i, e in enumerate(E) if ap(i)]; m = q.inventa(D, Om, [e for i, e in enumerate(E) if not ap(i)]); k = int(q.clava(m, V).sum()); f += [cp(k, len(V), .05 / 7), cp(k, len(V), .05)]
        # un solo corte: aprende con los 7 primeros, congela, examina con los otros 16
        for c in (5, 7, 9): m = q.inventa(D, Om, E[:c]); f.append(cp(int(q.clava(m, E[c:]).sum()), 23 - c, .05))
        R.append(f)
    print(sys.argv[2], 'vidas', len(R)); [print(f'  {n:32s} {v:.3f}') for n, v in zip(['testigo', 'aparta 1/3 alfa/7', 'aparta 1/3 una mirada', 'aparta 1/2 alfa/7', 'aparta 1/2 una mirada', 'aparta 2/3 alfa/7', 'aparta 2/3 una mirada', 'un corte en 5', 'un corte en 7', 'un corte en 9'], np.mean(R, 0))]
else:
    t = carga('e17', '17_enchufe.py')
    class W(t.Mundo):
        def reset(s): s.z = 0; return (0,)
        def step(s, u):
            r = s.r
            if s.t == 'sesgo90': return (int(r.choice(4, p=[.9, .04, .03, .03])),)
            if s.t == 'tabla_ruido': return (int(s.tab[u[0]]) if r.random() < .5 else int(r.integers(0, 4)),)
            if s.t == 'contador_ruido': s.z = (s.z + s.a * u[0]) % s.m; return (s.z if r.random() < .5 else int(r.integers(0, s.m)),)
    for sd in range(int(sys.argv[3]), int(sys.argv[4])):
        if time.time() - t0 > 45: break
        w = W(sys.argv[2], sd); q = t.PhiTestigo(semilla=sd, seg=.3); q.nuevo(w.forma); q.explora(w, 300); m = q.predictor(); ok = 0
        if sys.argv[2] == 'tabla_ruido': ok = np.mean([m.predice(m.inicia((0,)), (x,))[0] == w.tab[x] for x in range(8)])
        print(sys.argv[2], sd, 'nucleo:', q.nucleo_dice, '| testigo:', q.estado, round(q.cota, 2), '| ley', m.texto()[:50], '| acierta limpio', ok, flush=True)
