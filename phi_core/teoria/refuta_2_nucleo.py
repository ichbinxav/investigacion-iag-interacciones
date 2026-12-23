"""05 y 06 dentro del nucleo contra el lenguaje 'enteros' (que ya guarda tablas como piezas). uso: 06 mundo n semilla | 05 n semilla ruido"""
import sys, os, importlib.util, numpy as np, time
AQ = os.path.dirname(os.path.abspath(__file__))
def trae(n, f): s = importlib.util.spec_from_file_location(n, os.path.join(AQ, f)); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
N = trae('nuc', '../nucleo.py'); en = trae('en', '../lenguajes/enteros.py').LENGUAJES; t0 = time.time()
def di(*a): print(*a, f'{time.time()-t0:.0f}s', flush=True)
if sys.argv[1] == '06':
    z = trae('l6', '06_lenguaje.py'); q, n, k = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    for nom, L in (('enteros', list(en)), ('enteros+disfraz', list(en) + [z.Disfraz()])):
        x = N.examina(z.mundo(q, k), N.PhiCore(L, k, seg=.7), n); di('06', q, n, k, nom, round(x['acierto'], 3), x['estado'], x['lenguaje'], x['errores'])
else:
    e = trae('e5', '05_enchufe.py'); n, sem, ru = int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]); rg = np.random.default_rng([55, sem]); lib = [rg.integers(0, 6, (6, 6)) for _ in range(3)]; T = lib[rg.integers(3)]; X = rg.permutation(6)[T[rg.permutation(6)][:, rg.permutation(6)]]
    class R(e.Mundo):
        r = np.random.default_rng([8, sem])
        def limpio(s, u): return (int(s.T[u]),)
        def step(s, u): return s.limpio(u) if s.r.random() >= ru else (int(s.r.integers(6)),)
    for nom, L, mem in (('piezas', [e.Piezas()], True), ('enteros sin memoria', list(en), False), ('enteros con memoria', list(en), True)):
        q = N.PhiCore(L, semilla=sem, memoria=mem, seg=.5)
        if mem:
            for A in lib: N.examina(R(A), q, 150 if nom[0] == 'e' else 300, 1, 1); q.acaba()
        x = N.examina(R(X), q, n, 20, 15); di('05 n', n, 'sem', sem, 'ruido', ru, nom, round(x['acierto'], 3), x['estado'], x['lenguaje'], 'guardadas', len(next(iter(q.mem.values())).get('T', next(iter(q.mem.values())).get('piezas', []))), x['errores'])
