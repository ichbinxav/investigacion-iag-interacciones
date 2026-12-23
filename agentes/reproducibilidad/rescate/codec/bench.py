"""Error de reconstruccion sobre pesos reales de Qwen2.5-0.5B-Instruct.
Todas las alternativas a BYTES EXACTAMENTE IGUALES: 16b+2 bytes por grupo de 128 = b+0.125 bits/peso.
"""
import json, numpy as np, wl, weights as W

def rel(x, y):
    x = np.asarray(x, 'f8'); y = np.asarray(y, 'f8')
    return float(np.linalg.norm(x - y) / np.linalg.norm(x))

mats = W.load_matrices()
rows = []
for label, key, X in mats:
    X64 = X.astype('f8')
    nb_ref = X.size  # pesos
    for b in (2, 3, 4):
        bpw = b + 2 * 8 / 128.0
        R = {'matriz': label, 'clave': key, 'n': int(X.size), 'bits': b, 'bits_por_peso': bpw}

        # --- el codec, sus dos modos
        y, o = wl.encode_trellis(X, b, refine=3, rotate=True)
        assert o.nbytes == X.size // 128 * (16 * b + 2)
        R['codec_trellis'] = rel(X64, y)
        R['bytes'] = int(o.nbytes)
        ys, os_ = wl.encode_scalar(X, b, refine=3)
        assert os_.nbytes == o.nbytes
        R['codec_escalar'] = rel(X64, ys)

        # --- (a) escalar uniforme por grupo, escala absmax en media precision  (linea base trivial)
        ra, _ = wl.q_rtn_absmax(X64, b, refine=0)
        R['alt_a_absmax_fp16'] = rel(X64, ra)
        # --- (b) escalar con escala por minimos cuadrados
        rb, _ = wl.q_rtn_ls(X64, b)
        R['alt_b_escalar_MC'] = rel(X64, rb)
        # --- (c) tipo k-quants a bytes identicos (superbloque 512, escala y minimo de 4 bits por subbloque de 128)
        n512 = (X.size // 512) * 512
        rc = np.empty(X.size)
        rc[:n512], _ = wl.q_kquant_equalbytes(X64.ravel()[:n512], b)
        if n512 < X.size:
            rc[n512:], _ = wl.q_rtn_absmax(X64.ravel()[n512:], b, refine=3)
        R['alt_c_kquant_mismos_bytes'] = rel(X64, rc.reshape(X.shape))

        # --- referencia externa con MAS bytes: geometria real Q4_K/QK_K de llama.cpp (b+0.5 bpw)
        n256 = (X.size // 256) * 256
        rk, _ = wl.q_kquant_llamacpp(X64.ravel()[:n256], b)
        R['ref_llamacpp_QK_K_%.3fbpw' % (b + .5)] = rel(X64.ravel()[:n256], rk)
        rows.append(R)
        print(json.dumps(R), flush=True)

json.dump(rows, open('bench_out.json', 'w'), indent=1)
