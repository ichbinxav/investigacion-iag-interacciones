"""24. Enchufe: un lenguaje nuevo para el nucleo. Prueba en mundos inventados aqui (nada de universos/)."""
import itertools as it, math, os, sys, time
import numpy as np
# --- enchufe: 17 lineas + 2
class Mezcla:
    def __init__(s, S, w, e, v): s.S, s.w, s.e, s.v = S, w, e, v; s.bits = 8. + 2 * len(S[0][0])
    inicia = lambda s, o: o; avanza = lambda s, z, u, o: o; texto = lambda s: 'lee los mandos ' + ' o '.join(str(R) for R, _ in s.S[:3])
    hueco = lambda s, u: sum(w for (R, t), w in zip(s.S, s.w) if tuple(u[j] for j in R) not in t)                        # peso de las leyes que nunca vieron esta celda
    dist = lambda s, u: sum(w * t.get(tuple(u[j] for j in R), np.full(len(s.v), 1 / len(s.v))) for (R, t), w in zip(s.S, s.w))
    predice = lambda s, z, u: (s.v[int(s.dist(u).argmax())],)
    logp = lambda s, z, u, o: math.log(max(1e-13, s.dist(u)[s.v.index(o[0])] * .99)) if o[0] in s.v else -10.
class Zigzag:
    nombre = 'zigzag'; aplica = lambda s, f: f['salida'] == ['entero'] and all(e and b - a < 6 for a, b, e in f['entrada'])
    def ajusta(s, E, f, mem, seg, e=.05):
        D = [(u, o[0]) for ep in E for u, o in ep[1:]]; v = sorted({y for _, y in D}); q = len(v); C = []; m = len(f['entrada'])
        for R in (R for k in range(3) for R in it.combinations(range(m), k)):
            t = {}; L = -math.log(math.comb(m, len(R)))
            for u, y in D: t.setdefault(tuple(u[j] for j in R), np.zeros(q))[v.index(y)] += 1
            for c, n in t.items(): l = n * math.log(1 - e) + (n.sum() - n) * math.log(e / max(q - 1, 1)); x = l.max(); w = np.exp(l - x); L += x + math.log(w.sum() / q); w /= w.sum(); t[c] = w * (1 - e) + (1 - w) * e / max(q - 1, 1)
            C.append((L, R, t))
        C.sort(key=lambda c: -c[0]); C = C[:12]; w = np.exp([c[0] - C[0][0] for c in C]); return [Mezcla([c[1:] for c in C], w / w.sum(), e, v)]
# --- fin. Y en PhiCore._prueba, antes de mirar discrepancias, dos lineas mas:
def prueba_huecos(s, vieja):
    P = [s._u() for _ in range(40)]; h = [sum(c[0] * c[1].hueco(u) for c in s.C[:5] if hasattr(c[1], 'hueco')) for u in P]
    return P[int(np.argmax(h))] if s.C and max(h) > .02 and s.r.random() > .25 else vieja()
class Mundo:
    def __init__(s, r, sem, ruido):
        s.g = np.random.default_rng([240, r, sem]); s.R = s.g.choice(8, r, replace=False); s.t = s.g.integers(0, 3, (3,) * r); s.ru = ruido; s.forma = dict(entrada=[(0, 2, True)] * 8, salida=['entero']); s.tol = 0
    def limpio(s, u): return (int(s.t[tuple(u[j] for j in s.R)]),)
    def reset(s): return (0,)
    def step(s, u): return s.limpio(u) if s.g.random() >= s.ru else (int(s.g.integers(0, 3)),)
if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import nucleo
    # el nucleo entero no cabe en 60 s con el portatil cargado: rival = su lenguaje 'automatas', que ya trae tablas por mandos ('memoria corta')
    n, ruido, L = int(sys.argv[1]), float(sys.argv[2]), None; t0 = time.time(); ini = int(sys.argv[3])
    import importlib.util as iu; e = iu.spec_from_file_location('aut', os.path.join(nucleo.AQUI, 'lenguajes', 'automatas.py')); m = iu.module_from_spec(e); e.loader.exec_module(m); L = [l for l in m.LENGUAJES if l.nombre == 'automatas']; t0 = time.time()
    class Con(nucleo.PhiCore):
        def _prueba(s): return prueba_huecos(s, super()._prueba)
    Z = []; F = []
    for i in range(ini, ini + 40):
        if time.time() - t0 > 38: break
        fila = []; fi = []
        for cl, LL in ((nucleo.PhiCore, L), (nucleo.PhiCore, L + [Zigzag()]), (Con, L + [Zigzag()]), (nucleo.PhiCore, [Zigzag()]), (Con, [Zigzag()])):
            z = nucleo.examina(Mundo(2, i, ruido), cl(LL, semilla=i, seg=.2), n=n, semilla=i); fila.append(z['acierto']); fi.append(z['estado'] == 'fiable')
        Z.append(fila); F.append(fi); print('fila', n, ruido, i, *[round(x, 4) for x in fila], *map(int, fi), flush=True)
    Z = np.array(Z); d = Z - Z[:, :1]
    print(f'n={n} ruido={ruido} mundos={ini}..{ini + len(Z) - 1}')
    for j, k in enumerate(('automatas', '+zigzag', '+zigzag+huecos', 'solo zigzag', 'solo zigzag+huecos')): print(f'  {k:19} acierto {Z[:, j].mean():.3f}  perfectos {(Z[:, j] > .999).mean():.2f}  fiable {np.mean(np.array(F)[:, j]):.2f}  dif {d[:, j].mean():+.3f} +- {d[:, j].std() / math.sqrt(len(Z)):.3f}')
