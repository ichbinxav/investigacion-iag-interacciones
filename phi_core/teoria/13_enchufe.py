"""Enchufe al nucleo: subclase de PhiCore. No toca nucleo.py. La clase Sonda es lo que habria que copiar."""
import sys, os, math, itertools as it; A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(A, '..'))
import numpy as np, nucleo
class Parche:                                                                     # ley principal + 'si E entonces suma d'
    def __init__(s, m, E, d, K): s.m, s.E, s.d, s.K, s.bits = m, E, d, K, m.bits + 12; s.inicia = lambda o: (m.inicia(o), o); s.avanza = lambda z, u, o: (m.avanza(z[0], u, o), o); s.texto = lambda: m.texto() + ' con excepcion'
    def predice(s, z, u): p = s.m.predice(z[0], u); return ((p[0] + s.d) % s.K,) if s.E(np.array([z[1] + u]))[0] else p
class Sonda(nucleo.PhiCore):
    pregunta, fr = True, 0.
    def _lits(s, X):                                                              # X: filas (salida anterior, entradas); pesos 2^-bits
        L = [(X[:, i] == a, 3 + (1 if a in (0, s.K - 1) else 3.8)) for i in range(X.shape[1]) for a in range(s.K)] + [(X[:, i] == X[:, j], 5) for i, j in it.combinations(range(X.shape[1]), 2)]; B = np.array([l[0] for l in L]); i, j = np.triu_indices(len(L)); b = np.array([l[1] for l in L]); return B[i] & B[j], -.69 * (b[i] + b[j] * (i != j))
    def piensa(s):
        super().piensa(); s.post = s.par = None; X, y, e = [], [], .03; s.K = 1 + max(o[0] for q in s.E for _, o in q)
        for q in s.E if s.ley is not None else []:
            for (_, p), (u, o), z in zip(q, q[1:], it.accumulate(q[1:], lambda z, x: s.ley.avanza(z, *x), initial=s.ley.inicia(q[0][1]))): X.append(p + u); y.append((o[0] - s.ley.predice(z, u)[0]) % s.K)
        if not y or np.mean(np.array(y) != 0) > .5: return
        X, y = np.array(X), np.array(y); f = y != 0; H, l = s._lits(X); l = l + np.where(H == f, math.log(1 - e), math.log(e)).sum(1); w = np.exp(l - l.max()); s.post = w / w.sum(); k = int(w.argmax()); v = y[H[k] & f]
        if len(v) > 1 and l.max() > 1 + math.log(e) * f.sum() + math.log(1 - e) * (~f).sum(): s.par = (k, int(np.bincount(v).argmax()))
    def _prueba(s):
        azar = s.ley is None or s.post is None or s.fr > .25 or s.r.random() < .25; U = [s._u() for _ in range(150)]
        return U[0] if azar and s.ley is not None else super()._prueba() if azar or not s.pregunta else U[int(np.argmin(abs(s.post @ s._lits(np.array([s.E[-1][-1][1] + u for u in U]))[0] - .5)))]
    def _vigila(s, u, o): g = o != s.ley.predice(s.zs[0], u); s.fr = .9 * s.fr + .1 * g; s.post = None if s.post is None else (lambda w: w / w.sum())(s.post * np.where(s._lits(np.array([s.E[-1][-2][1] + u]))[0][:, 0] == g, .97, .03)); super()._vigila(u, o)
    def predictor(s): return s.C[0][1] if s.post is None or s.par is None else Parche(s.C[0][1], lambda X: s._lits(X)[0][s.par[0]], s.par[1], s.K)
# ---------------- prueba
class U7:
    facil = False; tol = 0; forma = dict(entrada=[(0, 6, True)] * 3, salida=['entero'])
    def __init__(s, k, tipo, cambia=10**9):
        s.cambia = cambia
        r = s.r = np.random.default_rng([k, 13]); s.a = r.integers(1, 7, 4); s.a[2:] *= not s.facil; s.d = int(r.integers(1, 7)); s.n = 0; i, j = r.choice(4, 2, False); c, e = r.integers(7, size=2) if tipo == 'pares' else r.choice([0, 6], 2)
        s.E = (lambda x: x[i] == c and x[j] == e) if tipo in ('pares', 'extremos') else (lambda x: x[i] == x[j] and x[6 - i - j if 6 - i - j not in (i, j) and 0 <= 6 - i - j < 4 else (i + 1) % 4 if (i + 1) % 4 != j else (i + 2) % 4] == c) if tipo == 'iguales' else (lambda x: False)
    def exc(s, u): return s.E((s.x,) + tuple(u))
    def limpio(s, u): return (int(((s.a % 6 + 1 if s.n >= s.cambia else s.a) @ np.array((s.x,) + tuple(u)) + s.d * s.exc(u)) % 7),)
    def reset(s): s.n += 1; s.x = int(s.r.integers(7)); return (s.x,)
    def step(s, u): v = s.limpio(u)[0]; s.n += 1; s.x = int(s.r.integers(7)) if s.r.random() < .02 else v; return (s.x,)
def mide(w, m, pasos=400):
    r = np.random.default_rng(4); p = m.predictor(); ok = [[], []]; z = p.inicia(w.reset())
    for t in range(pasos * 3):
        u = tuple(int(x) for x in r.integers(0, 7, 3))
        if t % 3 == 0: u = next((q for q in it.product(range(7), repeat=3) if w.exc(q) and r.random() < .3), u)
        e = w.exc(u); ok[e].append(p.predice(z, u) == w.limpio(u)); o = w.step(u); z = p.avanza(z, u, o)
    return np.mean(ok[0]), (np.mean(ok[1]) if ok[1] else 1.)
class Lineal:                                                                      # lenguaje de juguete rapido para la ley principal
    nombre = 'lineal'; C = np.array(list(it.product(range(7), repeat=4)))
    def aplica(s, f): return True
    def ajusta(s, E, f, mem, seg):
        X = np.array([p + u for e in E for (_, p), (u, _) in zip(e, e[1:])]); y = np.array([o[0] for e in E for _, o in e[1:]]); n = ((X @ s.C.T) % 7 == y[:, None]).sum(0); return [Lin(s.C[i], (len(y) - n[i] + 1) / (len(y) + 2)) for i in np.argsort(-n)[:4]]
class Lin:
    bits = 12.
    def __init__(s, a, e): s.a, s.e = a, e
    def inicia(s, o): return o
    def avanza(s, z, u, o): return o
    def predice(s, z, u): return (int(s.a @ np.array(z + tuple(u)) % 7),)
    def logp(s, z, u, o): return math.log(1 - s.e) if o == s.predice(z, u) else math.log(s.e / 6)
    def texto(s): return f'{s.a}'
if __name__ == '__main__':
    N = int(sys.argv[1]); ns = [int(x) for x in sys.argv[2].split(',')]; real = len(sys.argv) > 4 and sys.argv[4] == 'enteros'; U7.facil = real
    for tipo in sys.argv[3].split(','):
        for n in ns:
            for nom in (sys.argv[5].split(',') if len(sys.argv) > 5 else ('parche', 'azar+parche', 'sonda')):
                R = []
                for k in range(N):
                    L = [l for l in nucleo.carga('lenguajes', 'LENGUAJES') for l in l if l.nombre == 'enteros'] if real else [Lineal()]
                    m = (nucleo.PhiCore if nom == 'nucleo' else Sonda)(L, semilla=k, elige=nom != 'azar+parche'); m.pregunta = 'sonda' in nom; cb = tipo.endswith('+cambio'); w = U7(k, tipo[:-7] if cb else tipo, 170 if cb else 10 ** 9); f = nucleo.Fachada(); f.reset, f.step = w.reset, w.step; m.nuevo(w.forma); m.explora(f, n); av = [a for a in m.avisos if a > w.cambia]; R.append(mide(w, m) + (len(m.avisos) - len(av), len(av) > 0, (av or [n])[0] - 170))
                R = np.array(R); print(f'| {tipo} | {n} | {nom} | {R[:, 0].mean():.3f} | {R[:, 1].mean():.3f} +- {1.96 * R[:, 1].std() / N ** .5:.3f} | {R[:, 2].mean():.2f} |' + (f' cambio visto {R[:, 3].mean():.2f}, retraso {np.median(R[:, 4]):.0f} |' if cb else ''), flush=True)
