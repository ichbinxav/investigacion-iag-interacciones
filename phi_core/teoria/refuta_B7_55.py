"""Rival que falta en 55: hucha con garantia CIERTA (sin moneda), exceso <= C + eps*T0, modo 'seguro' de su propia clase."""
import importlib.util, itertools, os, numpy as np
sp = importlib.util.spec_from_file_location('a', os.path.join(os.path.dirname(os.path.abspath(__file__)), '55_auditor.py')); a = importlib.util.module_from_spec(sp); sp.loader.exec_module(a)
G = np.array(list(itertools.product(range(-3, 4), repeat=2))); x, y = G.T; u = np.ones_like(x); hoja = [x, y, u, 2*u, 3*u]; ops = [np.add, np.subtract, np.multiply, np.maximum, np.minimum]
N1 = [f(p, q) for f in ops for p in hoja for q in hoja]; N2 = [f(p, q) for f in ops for A, B in ((N1, hoja), (hoja, N1)) for p in A for q in B]; V = np.array(hoja + N1 + N2); n = len(V)
for s in range(8):
    r = np.random.default_rng(s); vis = {}; [vis.setdefault(v.tobytes(), i) for i, v in enumerate(V)]
    hondas = [i for i in vis.values() if i > 1000]; bajas = [i for i in vis.values() if i < 130]; fam = r.choice(hondas, 12, False)
    tareas = [r.choice(fam) for _ in range(1200)] + [r.choice(bajas) for _ in range(1200)]; Ss = []
    for t in tareas: k = r.choice(49, 4, False); Ss.append(set((np.flatnonzero((V[:, k] == V[t, k]).all(1)) + 1).tolist()))
    T0 = np.array([min(S) for S in Ss]); out = [f'orig {T0[:1200].mean():.0f}']
    for nom, modo, C, e in (('auditor', 'moneda', 50, .01), ('cierto', 'seguro', 510, .01), ('cierto', 'seguro', 50, .05), ('cierto', 'seguro', 50, .2), ('libre', 'libre', 50, 0)):
        A = a.Auditor(C, .2, 40, modo=modo, semilla=s, eps=e); c = np.array([A.busca(S.__contains__, n)[1] for S in Ss])
        ex = (np.cumsum(c - T0) - (C if modo == 'seguro' else 510) - e * np.cumsum(T0)).max()
        out.append(f'{nom} C{C} e{e}: fam {c[:1200].mean():.1f} total {c.sum()} margen {ex:.0f}')
    F = []; c = np.array([a.intercala(F, S, .2) for S in Ss]); out.append(f'intercala.2 fam {c[:1200].mean():.1f} total {c.sum()}'); print(s, ' | '.join(out), flush=True)
