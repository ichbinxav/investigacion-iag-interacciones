"""Encontrar e identificar la excepcion. Ley principal conocida; cada consulta dice 'falla / no falla' con ruido eps.
Una sola regla para la maquina: preguntar donde la probabilidad de excepcion q(x) este mas cerca de 1/2.
Rivales: azar; azar hasta el primer fallo y luego la misma regla (azar+sonda); cobertura sin saber leyes (el punto mas lejano) y luego la misma regla."""
import numpy as np, sys, importlib.util, os
s = importlib.util.spec_from_file_location('foco', os.path.join(os.path.dirname(os.path.abspath(__file__)), '13_foco.py')); F = importlib.util.module_from_spec(s); s.loader.exec_module(F)
P, T, H, w = F.cortas(); HF = H.astype(np.float32); n = H.shape[1]; D4 = (P[:, None] != P[None]).sum(2)
def corre(metodo, E, eps, r, tope=150, nada=.2, mezcla=0.):
    L = np.concatenate([[np.log(nada)], np.log(w * (1 - nada))]); a, b = np.log(1 - eps), np.log(eps); hit = idt = None; cub = np.full(n, 99); fallo = False; fal = 0
    W = np.exp(L); q = W[1:].astype(np.float32) @ HF
    for t in range(1, tope + 1):
        if metodo == 'azar' or r.random() < mezcla or (metodo == 'azar+sonda' and not fallo): x = int(r.integers(n))
        elif metodo == 'cobertura' and not fallo: m = np.flatnonzero(cub == cub.max()); x = int(r.choice(m))
        else: d = -abs(q - .5) + 1e-6 * r.random(n); x = int(d.argmax())
        cub = np.minimum(cub, D4[x]); y = bool(E[x]) ^ (r.random() < eps); fallo |= y
        if E[x] and hit is None: hit = t
        z = H[:, x]; L[0] += b if y else a; L[1:] += np.where(z == y, a, b)
        W = np.exp(L - L.max()); W /= W.sum(); q = W[1:].astype(np.float32) @ HF; pred = q > .5
        # identificada: lo que predice coincide con la verdad en el 99,5 % de los puntos y en el 95 % de la excepcion, desde ahora y 5 pasos mas
        ok = (pred == E).mean() > .995 and (E.sum() == 0 or pred[E].mean() > .95); fal = fal + 1 if ok else 0
        if fal == 5: idt = t - 4; break
    return hit or tope + 1, idt or tope + 1
def mundo(tipo, r):
    if tipo == 'corta': return H[r.choice(len(H), p=w)]
    if tipo == 'plana': return H[r.integers(len(H))]
    if tipo == 'pares': i, j = r.choice(4, 2, False); return (P[:, i] == r.integers(6)) & (P[:, j] == r.integers(6))
    if tipo == 'triple':
        LL = F.literales(P, 6)
        while True:
            E = np.all([LL[i][1] for i in r.choice(len(LL), 3, False)], 0)
            if .01 <= E.mean() <= .1 and not (H == E).all(1).any(): return E
    if tipo == 'sin ley': return r.random(n) < .04
if __name__ == '__main__':
    eps = float(sys.argv[1]); N = int(sys.argv[2]); print('ruido', eps, 'mundos', N, 'celda: media hasta tocar / media hasta identificar (tope 151) / identificadas %')
    MM = [('azar', 0), ('azar+sonda', 0), ('cobertura', 0), ('sonda', 0), ('sonda', .25)]; print('| excepcion |' + '|'.join(m + (' con 1/4 al azar' if z else '') for m, z in MM) + '|\n|---' * 1 + '|---' * 5 + '|')
    for tipo in sys.argv[3].split(','):
        fila = []
        for m, z in MM:
            R = np.array([corre(m, mundo(tipo, np.random.default_rng([3, i])), max(eps, 1e-3), np.random.default_rng([9, i]), mezcla=z) for i in range(N)]); fila.append(R)
        print(f'| {tipo} |' + '|'.join(f'{R[:, 0].mean():.1f} / {R[:, 1].mean():.1f} / {100 * (R[:, 1] <= 150).mean():.0f}' for R in fila) + '|', flush=True)
        for nom, k in (('cobertura', 2), ('azar+sonda', 1)):
            d = fila[k][:, 1] - fila[3][:, 1]; print(f'    identificar, {nom} menos sonda: {d.mean():.1f} +- {1.96 * d.std() / N ** .5:.1f}', flush=True)
