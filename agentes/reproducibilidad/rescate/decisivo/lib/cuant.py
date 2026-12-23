"""Cuantizadores para el experimento decisivo sobre el tensor del vocabulario.

Reutiliza, sin reimplementar:
  * `codec.cpp` recompilado aqui (trellis + Hadamard, 16b+2 bytes por grupo de 128);
  * `wl_ref.py` (copia de `scratchpad/codec/wl.py`), que trae la reimplementacion
    fiel y vectorizada de `make_qkx2_quants` de llama.cpp (`_make_qkx2`), el
    decodificador independiente (`my_decode`) y los brazos Q4_K/Q5_K y
    k-quant-a-bytes-identicos ya validados por otro agente.

Lo unico nuevo aqui es:
  * `_make_qx`: `make_qx_quants` de llama.cpp (simetrica, rmse_type=1),
    vectorizada. Hace falta para Q3_K y Q6_K y NO esta en wl.py.
  * las geometrias de almacenamiento exactas de Q2_K, Q3_K y Q6_K;
  * `int4 g128` con geometria de empaquetado GPTQ (algoritmo RTN, sin Hessiana);
  * el troceado en memoria, para no materializar 136 M pesos en float64.

Declarado en el preregistro: Q2_K, Q3_K y Q6_K son reimplementaciones
reconstruidas de `ggml-quants.c`, no verificadas bit a bit contra el C original
(ese archivo no esta en el sandbox y no se descarga nada). Q4_K y Q5_K, que son
los controles que deciden H1 y H2, vienen de `wl.py` ya validado.
"""
from __future__ import annotations

import ctypes as C
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import wl_ref as WL                                           # noqa: E402

N_VOCAB_TENSOR = 151936 * 896

# ---------------------------------------------------------------- codec, b generico
# El envoltorio de wl.py restringe b a {2,3,4}. El formato (16b+2 bytes, codigo de
# b bits, libro de 2^(b+1) niveles) es general en b: aqui se llama a la misma
# biblioteca compilada sin esa restriccion. Se verifica con el decodificador
# independiente `WL.my_decode`, que no tiene restriccion de b.
def codec_encode(x, b, refine=3, rotate=True):
    x = np.ascontiguousarray(x, dtype='f')
    assert x.size % 128 == 0 and 2 <= b <= 6
    lut = WL.table(b)
    y = np.empty_like(x)
    o = np.empty((x.size // 128, 16 * b + 2), 'u1')
    WL._lib.encode22(x.ctypes.data, y.ctypes.data, x.size, b,
                     WL.SIGN.ctypes.data, lut.ctypes.data, o.ctypes.data,
                     refine, 1 if rotate else 0)
    return y, o


def q_codec(X, b):
    """X: (m, 128k) float32 contiguo. Devuelve la reconstruccion float64."""
    y, _ = codec_encode(X.ravel(), b)
    return y.astype('f8').reshape(X.shape)


# ---------------------------------------------------------------- make_qx_quants
def _make_qx(S, nmax):
    """`make_qx_quants(n, nmax, x, L, rmse_type=1, qw=NULL)` de ggml-quants.c,
    vectorizada. Simetrica: w ~ scale * l, con l en [-nmax, nmax-1] y peso x^2.

    Devuelve (scale, l) con l ya en el rango entero firmado.
    """
    S = np.asarray(S, 'f8')
    ax = np.abs(S)
    imax = ax.argmax(-1)[..., None]
    maxv = np.take_along_axis(S, imax, -1)[..., 0]
    amax = np.take_along_axis(ax, imax, -1)[..., 0]
    dead = amax == 0.0
    mx = np.where(dead, 1.0, maxv)
    w = S * S

    best = None
    scale = None
    bl = None
    for is_ in range(-9, 10):
        iscale = -(nmax + 0.1 * is_) / mx
        l = np.clip(np.rint(iscale[..., None] * S), -nmax, nmax - 1)
        sumlx = (w * S * l).sum(-1)
        suml2 = (w * l * l).sum(-1)
        ok = suml2 > 0
        sc = np.where(ok, sumlx / np.where(ok, suml2, 1.0), 0.0)
        obj = sc * sumlx                       # = sumlx^2/suml2 cuando ok
        if is_ == -9:
            # la pasada inicial de llama.cpp es is=0; se hace aparte mas abajo
            best = np.full(S.shape[:-1], -np.inf)
            scale = np.zeros(S.shape[:-1])
            bl = np.zeros(S.shape, 'f8')
        upd = ok & (obj > best)
        best = np.where(upd, obj, best)
        scale = np.where(upd, sc, scale)
        bl = np.where(upd[..., None], l, bl)
    # llama.cpp arranca en is=0 y solo acepta un is si mejora; el bucle de arriba
    # recorre is=0 tambien, asi que el optimo es el mismo salvo empates exactos.
    scale = np.where(dead, 0.0, scale)
    bl = np.where(dead[..., None], 0.0, bl)
    return scale, bl


def _fp16(a):
    return np.float16(a).astype('f8')


# ---------------------------------------------------------------- Q6_K
def q_q6k(X, superblk=256, sub=16):
    """block_q6_K: ql[128] + qh[64] + scales[16] int8 + d fp16 = 210 B / 256 pesos
    = 6,5625 bits/peso. Escalas por sub-bloque de 16, q en [-32, 31]."""
    B = np.asarray(X, 'f8').reshape(-1, superblk)
    S = B.reshape(-1, superblk // sub, sub)
    sc, _ = _make_qx(S, 32)
    i = np.abs(sc).argmax(1)[:, None]
    max_scale = np.take_along_axis(sc, i, 1)[:, 0]
    dead = max_scale == 0.0
    iscale = -128.0 / np.where(dead, 1.0, max_scale)
    d = _fp16(1.0 / iscale)
    q = np.minimum(np.rint(iscale[:, None] * sc), 127.0)
    q = np.clip(q, -128.0, 127.0)
    dsub = d[:, None] * q
    ds = np.where(dsub != 0, dsub, 1.0)
    l = np.clip(np.rint(S / ds[:, :, None]), -32, 31)
    rec = np.where(dsub[:, :, None] != 0, l * dsub[:, :, None], 0.0)
    rec = np.where(dead[:, None, None], 0.0, rec)
    return rec.reshape(B.shape)


# ---------------------------------------------------------------- Q3_K
def q_q3k(X, superblk=256, sub=16):
    """block_q3_K: hmask[32] + qs[64] + scales[12] (6 b) + d fp16 = 110 B / 256
    = 3,4375 bits/peso. Simetrico, q en [-4, 3], escalas de 6 bits firmadas."""
    B = np.asarray(X, 'f8').reshape(-1, superblk)
    S = B.reshape(-1, superblk // sub, sub)
    sc, _ = _make_qx(S, 4)
    i = np.abs(sc).argmax(1)[:, None]
    max_scale = np.take_along_axis(sc, i, 1)[:, 0]
    dead = max_scale == 0.0
    iscale = -32.0 / np.where(dead, 1.0, max_scale)
    d = _fp16(1.0 / iscale)
    q = np.clip(np.rint(iscale[:, None] * sc), -32, 31)
    dsub = d[:, None] * q
    ds = np.where(dsub != 0, dsub, 1.0)
    l = np.clip(np.rint(S / ds[:, :, None]), -4, 3)
    rec = np.where(dsub[:, :, None] != 0, l * dsub[:, :, None], 0.0)
    rec = np.where(dead[:, None, None], 0.0, rec)
    return rec.reshape(B.shape)


# ---------------------------------------------------------------- Q2_K
def q_q2k(X, superblk=256, sub=16):
    """block_q2_K: scales[16] (4 b escala + 4 b minimo) + qs[64] + d + dmin fp16
    = 84 B / 256 = 2,625 bits/peso. q en [0, 3], asimetrico.

    Usa `_make_qkx2` de wl.py con los parametros de Q2_K (rmin=-0,5, rdelta=0,1,
    nstep=15) y pesos w = |x|. Las versiones recientes de llama.cpp usan
    `make_qkx3_quants` con otros parametros; eso queda declarado como
    incertidumbre del brazo Q2_K en el preregistro.
    """
    B = np.asarray(X, 'f8').reshape(-1, superblk)
    S = B.reshape(-1, superblk // sub, sub)
    sc, mi, _ = _mk_qkx2_w(S, 3, np.abs(S), rmin=-0.5, rdelta=0.1, nstep=15)
    mi = -mi                                     # llama.cpp guarda -min >= 0
    max_sc = sc.max(1)
    max_mi = mi.max(1)
    d = _fp16(np.where(max_sc > 0, max_sc / 15.0, 0.0))
    dmin = _fp16(np.where(max_mi > 0, max_mi / 15.0, 0.0))
    ls = np.clip(np.rint(sc / np.where(max_sc > 0, max_sc / 15.0, 1.0)[:, None]), 0, 15)
    lm = np.clip(np.rint(mi / np.where(max_mi > 0, max_mi / 15.0, 1.0)[:, None]), 0, 15)
    sq = ls * d[:, None]
    mq = lm * dmin[:, None]
    sd = np.where(sq > 0, sq, 1.0)
    q = np.clip(np.rint((S + mq[:, :, None]) / sd[:, :, None]), 0, 3)
    rec = q * sq[:, :, None] - mq[:, :, None]
    rec = np.where(sq[:, :, None] > 0, rec, -mq[:, :, None])
    return rec.reshape(B.shape)


def _mk_qkx2_w(S, nmax, wgt, rmin=-1.0, rdelta=0.1, nstep=20):
    """`_make_qkx2` de wl.py pero con pesos explicitos. Mismo cuerpo, misma
    busqueda; solo cambia de donde sale `wgt` (Q2_K usa |x|, Q4_K/Q5_K usan
    sqrt(sum x^2/n)+|x|)."""
    S = np.asarray(S, 'f8')
    mn = np.minimum(S.min(-1), 0.0)
    mx = S.max(-1)
    rng = mx - mn
    dead = rng <= 0
    rngs = np.where(dead, 1.0, rng)
    iscale = nmax / rngs
    L = np.clip(np.rint(iscale[..., None] * (S - mn[..., None])), 0, nmax)
    scale = rngs / nmax
    best = (wgt * (scale[..., None] * L + mn[..., None] - S) ** 2).sum(-1)
    bs, bm, bL = scale.copy(), mn.copy(), L.copy()
    sw = wgt.sum(-1)
    sx = (wgt * S).sum(-1)
    for is_ in range(nstep + 1):
        isc = (rmin + rdelta * is_ + nmax) / rngs
        La = np.clip(np.rint(isc[..., None] * (S - mn[..., None])), 0, nmax)
        sl = (wgt * La).sum(-1)
        sl2 = (wgt * La * La).sum(-1)
        slx = (wgt * La * S).sum(-1)
        D = sw * sl2 - sl * sl
        okD = D > 0
        Ds = np.where(okD, D, 1.0)
        ts = (sw * slx - sx * sl) / Ds
        tm = (sl2 * sx - sl * slx) / Ds
        neg = tm > 0
        ts = np.where(neg, slx / np.maximum(sl2, 1e-30), ts)
        tm = np.where(neg, 0.0, tm)
        mad = (wgt * (ts[..., None] * La + tm[..., None] - S) ** 2).sum(-1)
        upd = okD & (mad < best)
        bs = np.where(upd, ts, bs)
        bm = np.where(upd, tm, bm)
        bL = np.where(upd[..., None], La, bL)
        best = np.where(upd, mad, best)
    return np.where(dead, 0.0, bs), np.where(dead, 0.0, bm), bL


# ---------------------------------------------------------------- int4 g128 (GPTQ)
def q_int4_g128(X, group=128, bits=4):
    """Geometria de empaquetado de GPTQ/AutoGPTQ: por grupo de `group` pesos de
    la fila, escala en fp16 (16 b) y cero entero de 4 bits.
    Coste: 4 + 16/128 + 4/128 = 4,15625 bits/peso.
    Algoritmo: redondeo al vecino mas proximo asimetrico. **No** implementa la
    compensacion de error por Hessiana de GPTQ (declarado en el preregistro)."""
    G = np.asarray(X, 'f8').reshape(-1, group)
    L = (1 << bits) - 1
    lo = G.min(1)
    hi = G.max(1)
    s = _fp16((hi - lo) / L)
    sd = np.where(s > 0, s, 1.0)
    z = np.clip(np.rint(-lo / sd), 0, L)
    q = np.clip(np.rint(G / sd[:, None]) + z[:, None], 0, L)
    rec = (q - z[:, None]) * s[:, None]
    rec = np.where(s[:, None] > 0, rec, lo[:, None])
    return rec.reshape(np.shape(X))


# ---------------------------------------------------------------- registro de brazos
# periodo = numero de pesos que debe ser multiplo el trozo que se le pase
BRAZOS = {}


def _reg(nombre, periodo, fn, bytes_por_periodo, nota):
    BRAZOS[nombre] = {
        "periodo": periodo, "fn": fn,
        "bytes_por_periodo": bytes_por_periodo, "nota": nota,
    }


for _b in (2, 3, 4, 5):
    _reg("codec%d" % _b, 128, (lambda b: lambda X: q_codec(X, b))(_b), 16 * _b + 2,
         "codec.cpp trellis+Hadamard, grupo 128, 16b+2 B")
    _reg("kqeq%d" % _b, 512,
         (lambda b: lambda X: WL.q_kquant_mismos_bytes_fiel(X, b, sub=128, superblk=512)[0])(_b),
         64 * _b + 8, "k-quant make_qkx2 a bytes identicos al codec (superbloque 512, sub 128)")

_reg("q4k", 256, lambda X: WL.q_kquant_llamacpp_fiel(X, 4, sub=32, superblk=256)[0], 144,
     "Q4_K de llama.cpp (wl.py, make_qkx2 validado)")
_reg("q5k", 256, lambda X: WL.q_kquant_llamacpp_fiel(X, 5, sub=32, superblk=256)[0], 176,
     "Q5_K de llama.cpp (wl.py, make_qkx2 validado)")
_reg("q6k", 256, q_q6k, 210, "Q6_K reimplementado (make_qx_quants reconstruido)")
_reg("q3k", 256, q_q3k, 110, "Q3_K reimplementado (make_qx_quants reconstruido)")
_reg("q2k", 256, q_q2k, 84, "Q2_K reimplementado (make_qkx2 con parametros de Q2_K)")
_reg("int4g128", 128, q_int4_g128, 66.5, "RTN int4 grupo 128 con geometria GPTQ")

# variantes alineadas a la fila (superbloque 224 = 7x32, cabe en 896)
_reg("q4k_fila", 224, lambda X: WL.q_kquant_llamacpp_fiel(X, 4, sub=32, superblk=224)[0],
     224 * 4 / 8 + 7 * 12 / 8 + 4, "Q4_K con superbloque 224 alineado a la fila")
_reg("q5k_fila", 224, lambda X: WL.q_kquant_llamacpp_fiel(X, 5, sub=32, superblk=224)[0],
     224 * 5 / 8 + 7 * 12 / 8 + 4, "Q5_K con superbloque 224 alineado a la fila")
_reg("q6k_fila", 224, lambda X: q_q6k(X, superblk=224, sub=16), 224 * 6 / 8 + 14 + 2,
     "Q6_K con superbloque 224 alineado a la fila")
_reg("q3k_fila", 224, lambda X: q_q3k(X, superblk=224, sub=16), 224 * 3 / 8 + 14 * 6 / 8 + 2,
     "Q3_K con superbloque 224 alineado a la fila")
_reg("q2k_fila", 224, lambda X: q_q2k(X, superblk=224, sub=16), 224 * 2 / 8 + 14 + 4,
     "Q2_K con superbloque 224 alineado a la fila")


# ---------------------------------------------------------------- aplicacion troceada
def aplicar(w_flat: np.ndarray, nombre: str, pesos_por_trozo: int = 4 << 20):
    """Cuantiza y desquantiza `w_flat` (1-D float32) por trozos, en memoria.

    Devuelve (reconstruccion float32, informe). El error de Frobenius se acumula
    en float64 trozo a trozo para no materializar 136 M pesos en float64.
    """
    spec = BRAZOS[nombre]
    per = spec["periodo"]
    n = w_flat.size
    if n % per:
        raise ValueError("%d pesos no es multiplo del periodo %d de %s" % (n, per, nombre))
    paso = max(per, (pesos_por_trozo // per) * per)
    out = np.empty(n, dtype='f4')
    num = 0.0
    den = 0.0
    for i in range(0, n, paso):
        j = min(i + paso, n)
        chunk = np.ascontiguousarray(w_flat[i:j])
        rec = np.asarray(spec["fn"](chunk.reshape(-1, per)), 'f8').ravel()
        c64 = chunk.astype('f8')
        num += float(((c64 - rec) ** 2).sum())
        den += float((c64 ** 2).sum())
        out[i:j] = rec.astype('f4')
        del rec, c64, chunk
    bytes_tensor = n // per * spec["bytes_por_periodo"]
    return out, {
        "brazo": nombre,
        "nota": spec["nota"],
        "periodo": per,
        "pesos": int(n),
        "bytes_tensor": float(bytes_tensor),
        "bits_por_peso": float(bytes_tensor * 8 / n),
        "error_relativo_frobenius": float(np.sqrt(num / den)),
        "suma_cuadrados_error": num,
        "suma_cuadrados_pesos": den,
    }
