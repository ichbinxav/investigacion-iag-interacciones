"""Enchufe: aduana para cualquier cambio de la maquina. Solo se acepta si la mejora viene de lo vivido Y supera a una referencia congelada de fuera."""
import copy, numpy as np
class Aduana:
    "dos apuestas: contra 'esta memoria no sabe nada de la familia' y contra 'no supera a la referencia'. Vale la peor. Si una de las dos es cierta, llegar a 20 tiene probabilidad <= 1/20, se mire cuando se mire"
    L = np.array([.2, .4, .6, .8])[:, None]
    def __init__(s): s.K = np.ones((4, 2))
    def familia(s, propia, ajena, ref):
        "notas en [0,1] del MISMO examen: con vida de esta familia, con vida de otra, y la referencia congelada. Familia nueva y secreta cada vez"
        s.K = s.K * (1 + s.L * (propia - np.array([ajena, ref]))); return s.K.mean(0).min()
    def acepta(s): return s.K.mean(0).min() >= 20
def nota(PhiCore, L, mem, mundo, n, entradas, semilla):
    q = PhiCore(L, semilla=semilla)
    if mem: q.mem, q.exito = copy.deepcopy(mem)
    q.nuevo(mundo.forma); q.explora(mundo, n); m = q.predictor()                      # nunca se llama a acaba(): la copia examinada no aprende
    return float(np.mean([m.predice(m.inicia(mundo.reset()), u) == mundo.step(u) for u in entradas]))
# en la automejora:  for familia in secretas: a.familia(nota(.., mem_propia, ..), nota(.., mem_ajena, ..), nota(PhiCore congelado, .., None, ..)); si a.acepta(), entra el cambio
if __name__ == '__main__':
    import os, sys, importlib.util
    s = importlib.util.spec_from_file_location('t', os.path.join(os.path.dirname(os.path.abspath(__file__)), '09_torre.py')); t = importlib.util.module_from_spec(s); s.loader.exec_module(t)
    N, H, DA, DB = int(sys.argv[1]), 80, list(range(4)), list(range(4, 8))
    def vida(rho, r): S = [t.pieza(rho, t.MA, r) for _ in range(3)]; return [t.ley(x, DA, r) for x in S for _ in (0, 1)], S, True
    def una(sem):
        r = np.random.default_rng([99, sem]); a, b = r.integers(t.k, size=2); va, vb = vida(a, r), vida(b, r); z = []
        for cl in (va[1][0], t.pieza(a, t.MB, r)):
            f = t.ley(cl, DB, r); q = r.choice(49, 4, replace=False); no = np.setdiff1d(np.arange(49), q); g = lambda x, e: float((t.responde(x, e, q, f[q], DB)[no] == f[no]).mean()); ref = g('nace', ([], [], False))
            z.append([(g(x, va), g(x, vb), ref, g(x, ([], [], False))) for x in t.TIPOS])
        return z
    M = np.array([una(i) for i in range(N)]); e = lambda d: f'{100*d.mean():6.1f}±{196*d.std(ddof=1)/N**.5:3.1f}'
    print(f'{N} familias, mismo examen para las dos vidas. Magnitud = min(cruce, ventaja sobre la referencia)')
    for p, piso in enumerate(('pieza vista', 'familia')):
        for j, x in enumerate(t.TIPOS):
            a, b, c, n = M[:, p, j].T; cu = 0
            for i in range(0, N - H + 1, H): A = Aduana(); cu += max(A.familia(*M[q, p, j, :3]) for q in range(i, i + H)) >= 20
            print(f'  {piso:12s} {x:12s} antes-despues {e(a - n)}  cruce {e(a - b)}  ventaja {e(a - c)}  magnitud {100*min((a-b).mean(), (a-c).mean()):6.1f}  pasan {cu}/{N // H} series de {H}')
