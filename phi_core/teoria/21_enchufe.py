"""21. Enchufe para phi_core/planifica.py: ensayar solo hasta el ultimo paso donde una ley viva me dejaria tirado, y luego jugarsela.
 Mundo entero, determinista, con reset libre para ensayar y UN intento que cuenta. uso: 21_enchufe.py MUNDOS"""
import importlib.util, os, random, sys, types
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
def _carga(n, r): s = importlib.util.spec_from_file_location(n, r); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
P = _carga('planifica', os.path.join(AQUI, '..', 'planifica.py'))
# ---------- el enchufe
def ensaya(mundo, maquina, meta, H=25, seg=.1, entero=False):
    "devuelve (leyes que siguen vivas, observaciones gastadas). entero=True: rival, ensaya el plan completo"
    f = maquina.forma; r = np.random.default_rng(0); U, _ = P._entradas(f, r); C = [c for c in maquina.C[:5] if c[3] is not None]; n = 0; hecho = set()
    llega = lambda l, z: P._arbol(l, z, U, H, seg, True, r)
    for _ in range(len(C) + 1):
        o = tuple(mundo.reset()); L = [P.Sim(c[1], f, meta, False) for c in C]; Z = [l.m.inicia(o) for l in L]; nota, plan, _a = llega(L[0], Z[0]); ult = len(plan) if entero else 0
        if nota >= 0: C = C[1:] + C[:1]; continue
        for l, z in zip(L[1:], Z[1:]) if not entero else ():
            y, a = Z[0], z
            for i, u in enumerate(plan):
                p, y, _c = L[0].paso(y, u); q, a, c = l.paso(a, u)
                if q != p:                                # primera diferencia: si esta ley manda, sigo pudiendo llegar?
                    if c > 0 and llega(l, a)[0] >= 0 and llega(l, z)[0] < 0: ult = max(ult, i + 1)
                    break
        if not ult or tuple(plan) in hecho: break
        hecho.add(tuple(plan)); vivas = set(range(len(C)))
        for u in plan[:ult]:
            o = tuple(mundo.step(u)); n += 1; vivas -= {j for j in vivas if L[j].paso(Z[j], u)[0] != o}; Z = [l.avanza(z, u, o) for l, z in zip(L, Z)]
            if 0 not in vivas: break
        C = [C[j] for j in sorted(vivas)] or C
    return C, n
# ---------- prueba con leyes de juguete
class Ley:
    bits = 1.
    def __init__(s, T): s.T = T
    def inicia(s, o): return o[0]
    def predice(s, z, u): return (s.T[z, u[0]],)
    def logp(s, z, u, o): return -.01 if o == s.predice(z, u) else -8.
    def avanza(s, z, u, o): return o[0]
    def texto(s): return 'tabla'
class Mundo:
    def __init__(s, T): s.T = T
    def reset(s): s.x = 0; return (0,)
    def step(s, u): s.x = s.T[s.x, u[0]]; return (s.x,)
if __name__ == '__main__':
    X = _carga('exp21', os.path.join(AQUI, '21_experimento.py')); M = int(sys.argv[1]); forma = dict(entrada=[(0, 3, True)], salida=['entero'])
    for corr in (0., .3):
        r = random.Random(f'enchufe{corr}'); R = {k: [0, 0] for k in ('directo', 'corto', 'entero')}; k = 0
        while k < M:
            T, L, s, G = X.rejilla(r, corr)
            if s not in X.alcanza(T, G): continue
            F = [T]; cam = X.camino(T, G, s, lambda q: 0); Q = [q for q in T if L[q]]
            for _ in range(4):
                W = dict(T); W.update({q: r.choice(L[q]) for q in {r.choice(cam), r.choice(Q), r.choice(Q)}}); F.append(W)
            V = r.choice(F)
            if s not in X.alcanza(V, G): continue
            k += 1; meta = lambda o: 0. if o[0] == G else 1.; maq = lambda C: types.SimpleNamespace(C=C, forma=forma, estado='fiable'); C0 = [(.2, Ley(W), 1., 'toy') for W in F]
            for m in R:
                C, n = (C0, 0) if m == 'directo' else ensaya(Mundo(V), maq(C0), meta, 40, .1, m == 'entero')
                R[m][0] += P.actua(Mundo(V), maq(C), meta, 60, .03)['conseguido']; R[m][1] += n
        print(f'corrientes={corr}: ' + ' | '.join(f'{m} {100*a/M:.1f}% ensayo={n/M:.1f}' for m, (a, n) in R.items()), flush=True)
