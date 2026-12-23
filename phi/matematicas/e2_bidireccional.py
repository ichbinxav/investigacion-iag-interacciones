"""PHI-95-98: 241920 (mapa completo) frente a 330504 (bidireccional). Falta el numero de objetivos: se estima con mis variantes."""
import os, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    from e_xor import bfs, izq
n = 4; I = tuple(1 << i for i in range(n)); V = izq(n); d = bfs([I], V); G = list(d); r = random.Random(5)
def bidi(meta, menor, corte):
    """Capas completas desde los dos lados. corte=True: para en cuanto toca el otro lado (dentro de la capa)."""
    if meta == I: return 0, 0
    A = {I: 0}; B = {meta: 0}; fa, fb = [I], [meta]; tr = 0; turno = 0
    while True:
        lado = (len(fa) <= len(fb)) if menor else turno == 0; turno ^= 1
        X, Y, f = (A, B, fa) if lado else (B, A, fb); nu = []; toca = None
        for s in f:
            for t in V(s):
                tr += 1
                if t not in X:
                    X[t] = X[s] + 1; nu.append(t)
                    if t in Y: toca = X[t] + Y[t] if toca is None else min(toca, X[t] + Y[t])
            if corte and toca is not None: break
        if toca is not None: return tr, toca
        if lado: fa = nu
        else: fb = nu
M = r.sample(G, 1500)
for menor in (False, True):
    for corte in (False, True):
        x = [bidi(m, menor, corte) for m in M]; assert all(z[1] == d[m] for z, m in zip(x, M)); mu = sum(z[0] for z in x) / len(x)
        print(f"frontera {'menor' if menor else 'alterna'}, {'corta al tocar' if corte else 'capa entera'}: {mu:.0f} transiciones por objetivo -> 330504 serian ~{330504/mu:.0f} objetivos; el mapa completo (241920) se amortiza en ~{241920/mu:.0f}; mapa entre 20160 = {241920/20160:.0f} por matriz")
