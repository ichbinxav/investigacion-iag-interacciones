"""Analisis POSTERIOR: cuatro tandas (4, 7, 12, 20; ventaja 4) frente a votos fijos, por dificultad y con encargos reales de 200 imagenes."""
import sys, numpy as np
from math import comb
src = open('votos.py').read().split("def certeza(")[0]; exec(src); rng = np.random.default_rng(11); O = [np.arange(NP)] + [rng.permutation(NP) for _ in range(10)]
def matriz(o): pos = np.empty(NP, int); pos[o] = np.arange(NP); k = np.lexsort((pos[A], I)); M = np.full((NI, V.max()), -1); j = np.concatenate([np.arange(v) for v in V]); M[I[k], j] = L[k]; return M
def una(M, puntos, m):
    C = np.zeros((NI, 10), int); act = np.ones(NI, bool); a = 0; q = []
    for p in puntos:
        q.append((p - a, int(act.sum())))
        for t in range(a, p): h = act & (M[:, t] >= 0); C[np.nonzero(h)[0], M[h, t]] += 1
        a = p; act &= lider(C) < m
    return C, q, int(act.sum())
ac = mx / V; B = [('todas', ac >= 0), ('claras: 90 % o mas', ac >= .9), ('dudosas: 70-90 %', (ac < .9) & (ac >= .7)), ('muy dudosas: < 70 %', ac < .7)]
M = [matriz(o) for o in O]; R = {}
for nom, p, m in (('4 tandas', (4, 7, 12, 20), 4), ('fijo 11', (11,), 99), ('fijo 20', (20,), 99)): R[nom] = [una(x, p, m) for x in M]
for n, b in B:
    print(f'\n{n}: {b.sum()} imagenes. Con todos los votos coincide con la etiqueta oficial {100*(G == ver)[b].mean():.2f} %')
    for nom, r in R.items():
        c = np.array([[(~conserva(C))[b].sum(), (C.argmax(1) != ver)[b].sum(), C.sum(1)[b].mean()] for C, _, _ in r]); print(f'  {nom:9s} discrepa del panel: {c[0,0]:.0f} por id, {c[1:,0].mean():.1f} al azar | errores frente a la etiqueta oficial: {c[0,1]:.0f}, {c[1:,1].mean():.1f} | votos por imagen {c[1:,2].mean():.1f}')
a, f = R['4 tandas'][0][0].argmax(1) == ver, R['fijo 11'][0][0].argmax(1) == ver; x, y = int((a & ~f).sum()), int((~a & f).sum()); n = x + y
print(f'\nEtiqueta oficial, por id: solo acierta tandas {x}, solo acierta fijo 11 {y}, McNemar p = {min(1, 2*sum(comb(n, k) for k in range(min(x, y)+1))/2**n):.3f}')
for i in range(3):
    C, q, fin = R['4 tandas'][i]; enc = sum(v * int(np.ceil(k / 200)) for v, k in q); print('orden', i, 'tandas (votos por imagen, imagenes):', q, 'sin decidir al final', fin, '| encargos de 200:', enc, f'= {1.5*enc:.0f} USD; ideal {C.sum()/200:.0f}; fijo 11 = 550, 825 USD; fijo 20 = 1000, 1500 USD')
