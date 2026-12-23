"""Descomposicion de la ganancia por mecanismo, a bytes identicos (b bits/peso + 2 B/grupo).

Factorial completo 2x2x2 x {refine 0,3}:
  rotacion  : sin / con (Hadamard 128 con signos aleatorios)
  libro     : rejilla uniforme / cuantiles gaussianos
  codificacion: redondeo independiente (2^b niveles) / trellis de 4 estados (2^(b+1) niveles)
"""
import json, numpy as np, wl, weights as W

def rel(x, y):
    return float(np.linalg.norm(np.asarray(x, 'f8') - np.asarray(y, 'f8')) / np.linalg.norm(np.asarray(x, 'f8')))

mats = W.load_matrices()
res = []
for label, key, X in mats:
    X64 = X.astype('f8')
    for b in (2, 3, 4):
        cell = {}
        for rot in (0, 1):
            for book in ('uniforme', 'gauss'):
                for refine in (0, 3):
                    # --- trellis: libro de 2^(b+1), via el propio encode22
                    lut = wl.table(b) if book == 'gauss' else wl.uniform_table(b)
                    y, o = wl.encode_trellis(X, b, lut=lut, refine=refine, rotate=bool(rot))
                    assert o.nbytes == X.size // 128 * (16 * b + 2)
                    cell[f'rot{rot}_{book}_trellis_r{refine}'] = rel(X64, y)
                    # --- independiente: libro de 2^b, mismo numero de bytes
                    cb = wl.table(b - 1) if book == 'gauss' else wl.uniform_table(b - 1)
                    r2, _ = wl.q_independent(X64, b, cb, rotate=bool(rot), refine=refine)
                    cell[f'rot{rot}_{book}_indep_r{refine}'] = rel(X64, r2)
        res.append({'matriz': label, 'bits': b, 'celdas': cell})
        print(json.dumps(res[-1]), flush=True)

json.dump(res, open('ablate_out.json', 'w'), indent=1)
