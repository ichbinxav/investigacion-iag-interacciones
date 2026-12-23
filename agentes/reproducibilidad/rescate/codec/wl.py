"""Envoltorio independiente del codec WL22 + decodificador escrito desde cero.

No reutiliza codec.py salvo para cargarlo como objeto bajo prueba.
"""
import ctypes as C, pathlib, numpy as np
from scipy.special import ndtri
from scipy.linalg import hadamard

ROOT = pathlib.Path(__file__).resolve().parent
P, I = C.c_void_p, C.c_int

# --- biblioteca compilada por mi (misma fuente, Apple clang -std=c++17, sin OpenMP)
_lib = C.CDLL(str(ROOT / 'libwl22.so'))
_lib.encode22.argtypes = [P, P, I, I, P, P, P, I, I]
_lib.scalar22.argtypes = [P, P, I, I, P, I]
_had = C.CDLL(str(ROOT / 'libhad.so'))
_had.had_test.argtypes = [P]

# --- constantes reconstruidas desde la especificacion, no importadas
SIGN = np.random.default_rng(19).choice([-1, 1], 128).astype('f')
H = hadamard(128).astype('f')
COSET = np.array([[0, 2], [3, 1], [2, 0], [1, 3]])


def table(b):
    """Libro de codigos: cuantiles gaussianos de 2^(b+1) niveles, escalados 1.35."""
    return (ndtri((np.arange(2 << b) + .5) / (2 << b)) * 1.35).astype('f')


def uniform_table(b, match_rms=True):
    """Rejilla uniforme de 2^(b+1) niveles, misma RMS que table(b)."""
    L = 2 << b
    t = (np.arange(L) - (L - 1) / 2).astype('f')
    if match_rms:
        t = t * (np.sqrt((table(b).astype('f8') ** 2).mean()) / np.sqrt((t.astype('f8') ** 2).mean()))
    return t.astype('f')


def encode_trellis(x, b, lut=None, refine=3, rotate=True):
    """Llama directamente a encode22 con los interruptores separados."""
    x = np.ascontiguousarray(x, dtype='f')
    assert x.size % 128 == 0 and b in (2, 3, 4)
    lut = table(b) if lut is None else np.ascontiguousarray(lut, dtype='f')
    y = np.empty_like(x)
    o = np.empty((x.size // 128, 16 * b + 2), 'u1')
    _lib.encode22(x.ctypes.data, y.ctypes.data, x.size, b,
                  SIGN.ctypes.data, lut.ctypes.data, o.ctypes.data, refine, 1 if rotate else 0)
    return y, o


def encode_scalar(x, b, refine=3):
    x = np.ascontiguousarray(x, dtype='f')
    y = np.empty_like(x)
    o = np.empty((x.size // 128, 16 * b + 2), 'u1')
    _lib.scalar22(x.ctypes.data, y.ctypes.data, x.size, b, o.ctypes.data, refine)
    return y, o


def had_cpp(v):
    """Aplica la transformada tal y como la implementa codec.cpp."""
    a = np.ascontiguousarray(v, dtype='f').copy()
    _had.had_test(a.ctypes.data)
    return a


# ---------------------------------------------------------------- decodificador propio
def my_decode(o, b, trellis=True, lut=None, rotate=True):
    """Decodificador escrito desde cero: desempaqueta bits a mano y replica el trellis
    con un bucle explicito. Trabaja en float64 para no confundir error de codec con
    error de redondeo."""
    o = np.ascontiguousarray(o)
    ng = o.shape[0]
    assert o.shape[1] == 16 * b + 2
    out = np.zeros((ng, 128), 'f8')
    lut = (table(b) if lut is None else lut).astype('f8')
    Hf = hadamard(128).astype('f8')
    sgn = SIGN.astype('f8')
    for g in range(ng):
        scale = float(np.frombuffer(o[g, :2].tobytes(), dtype='<f2')[0])
        bits = np.unpackbits(o[g, 2:], bitorder='little')
        codes = (bits.reshape(128, b) * (1 << np.arange(b))).sum(1)
        if trellis:
            r = np.empty(128)
            st = 0
            for i in range(128):
                c = int(codes[i]); v = c & 1
                j = (c >> 1) * 4 + COSET[st][v]
                r[i] = lut[j]
                st = ((st & 1) << 1) | v
            rec = r * scale
            if rotate:
                rec = (Hf @ rec) * sgn / 128.0
        else:
            L = 1 << b
            rec = (codes - (L - 1) / 2.0) * scale
        out[g] = rec
    return out


# ---------------------------------------------------------------- alternativas propias
def _fp16(x):
    return np.float16(x).astype('f8')


def q_rtn_absmax(x, b, refine=0, group=128):
    """(a) Escalar uniforme por grupo, escala absmax en media precision.
    Bytes: 2 + 16b por grupo de 128 == identico al codec."""
    X = np.asarray(x, 'f8').reshape(-1, group)
    L = 1 << b
    mx = np.abs(X).max(1)
    scale = np.float16(mx / (L - 1) * 2).astype('f8')
    best = np.full(len(X), np.inf); bs = scale.copy(); bq = None
    for it in range(refine + 1):
        s = np.where(scale > 0, scale, 1.0)[:, None]
        c = np.clip(np.rint(X / s + (L - 1) * .5), 0, L - 1)
        c = np.where(scale[:, None] > 0, c, L // 2)
        r = c - (L - 1) * .5
        err = ((X - r * scale[:, None]) ** 2).sum(1)
        upd = err < best
        if bq is None:
            bq = c.copy()
        bq[upd] = c[upd]; bs[upd] = scale[upd]; best[upd] = err[upd]
        nxt = np.float16(np.maximum(0, (X * r).sum(1) / np.maximum((r * r).sum(1), 1e-20))).astype('f8')
        if np.all(nxt == scale):
            break
        scale = nxt
    rec = (bq - (L - 1) * .5) * bs[:, None]
    return rec.reshape(np.shape(x)), best.sum()


def q_rtn_ls(x, b, group=128):
    """(b) Igual que (a) pero con escala ajustada por minimos cuadrados (3 refinados)."""
    return q_rtn_absmax(x, b, refine=3, group=group)


def q_kquant_equalbytes(x, b, sub=128, superblk=512):
    """(c) Variante tipo k-quants a BYTES IDENTICOS al codec.
    Superbloque de 512 pesos: d y dmin en fp16 (4 B) + por cada uno de los 4 subbloques
    de 128 una escala de 4 bits y un minimo de 4 bits (4 B) = 8 B == 4 x (2 B) del codec.
    Cuantizacion asimetrica: w ~ s*q + m, q en [0, 2^b-1]."""
    X = np.asarray(x, 'f8').reshape(-1, superblk)
    nsub = superblk // sub
    S = X.reshape(-1, nsub, sub)
    L = 1 << b
    lo = S.min(2); hi = S.max(2)
    s_ideal = (hi - lo) / (L - 1)
    m_ideal = lo
    # d, dmin en fp16 por superbloque
    d = np.float16(s_ideal.max(1) / 15.0).astype('f8')
    dmin = np.float16(np.abs(m_ideal).max(1) / 15.0).astype('f8')
    d = np.where(d > 0, d, 1e-30); dmin = np.where(dmin > 0, dmin, 1e-30)
    qs = np.clip(np.rint(s_ideal / d[:, None]), 0, 15)
    qm = np.clip(np.rint(np.abs(m_ideal) / dmin[:, None]), 0, 15)
    sgn = np.sign(m_ideal); sgn[sgn == 0] = 1
    s = qs * d[:, None]
    m = sgn * qm * dmin[:, None]
    sd = np.where(s > 0, s, 1.0)
    q = np.clip(np.rint((S - m[:, :, None]) / sd[:, :, None]), 0, L - 1)
    rec = q * s[:, :, None] + m[:, :, None]
    rec = np.where(s[:, :, None] > 0, rec, m[:, :, None])
    return rec.reshape(np.shape(x)), ((X - rec.reshape(X.shape)) ** 2).sum()


def q_kquant_llamacpp(x, b=4, sub=32, superblk=256):
    """Geometria real de Q4_K de llama.cpp: subbloques de 32, escalas y minimos de 6 bits,
    d/dmin en fp16 por superbloque de 256. Gasta b + 0.5 bits/peso (no bytes identicos)."""
    X = np.asarray(x, 'f8').reshape(-1, superblk)
    nsub = superblk // sub
    S = X.reshape(-1, nsub, sub)
    L = 1 << b
    lo = S.min(2); hi = S.max(2)
    s_ideal = (hi - lo) / (L - 1)
    m_ideal = -lo                      # llama.cpp guarda el minimo con signo cambiado
    d = np.float16(s_ideal.max(1) / 63.0).astype('f8')
    dmin = np.float16(m_ideal.max(1) / 63.0).astype('f8')
    d = np.where(d > 0, d, 1e-30); dmin = np.where(dmin > 0, dmin, 1e-30)
    qs = np.clip(np.rint(s_ideal / d[:, None]), 0, 63)
    qm = np.clip(np.rint(np.maximum(m_ideal, 0) / dmin[:, None]), 0, 63)
    s = qs * d[:, None]
    m = -qm * dmin[:, None]
    sd = np.where(s > 0, s, 1.0)
    q = np.clip(np.rint((S - m[:, :, None]) / sd[:, :, None]), 0, L - 1)
    rec = q * s[:, :, None] + m[:, :, None]
    rec = np.where(s[:, :, None] > 0, rec, m[:, :, None])
    return rec.reshape(np.shape(x)), ((X - rec.reshape(X.shape)) ** 2).sum()


def _indep_chunk(X0, cb, rotate, refine, group):
    Hf = hadamard(group).astype('f8')
    sgn = SIGN.astype('f8')
    X = (X0 * sgn) @ Hf if rotate else X0
    scale = np.float16(np.sqrt((X ** 2).sum(1) / group)).astype('f8')
    best = np.full(len(X), np.inf); bs = scale.copy(); bq = np.zeros(X.shape, np.int64)
    for it in range(refine + 1):
        s = np.where(scale > 0, scale, 1.0)[:, None]
        q = np.abs((X / s)[:, :, None] - cb[None, None, :]).argmin(2)
        r = cb[q]
        err = ((X - r * scale[:, None]) ** 2).sum(1)
        upd = err < best
        bq[upd] = q[upd]; bs[upd] = scale[upd]; best[upd] = err[upd]
        nxt = np.float16(np.maximum(0, (X * r).sum(1) / np.maximum((r * r).sum(1), 1e-20))).astype('f8')
        if np.all(nxt == scale):
            break
        scale = nxt
    rec = cb[bq] * bs[:, None]
    if rotate:
        rec = (rec @ Hf) * sgn / group
    return rec


def q_independent(x, b, codebook, rotate=False, refine=3, group=128, chunk=16384):
    """Redondeo independiente sobre un libro de 2^b entradas (sin trellis), escala fp16
    refinada por minimos cuadrados. Bytes identicos al codec: b bits/peso + 2 B/grupo."""
    X = np.asarray(x, 'f8').reshape(-1, group)
    cb = np.asarray(codebook, 'f8')
    assert len(cb) == (1 << b), (len(cb), 1 << b)
    out = np.empty_like(X)
    for i in range(0, len(X), chunk):
        out[i:i + chunk] = _indep_chunk(X[i:i + chunk], cb, rotate, refine, group)
    return out.reshape(np.shape(x)), float(((X - out) ** 2).sum())


def relerr(x, y):
    x = np.asarray(x, 'f8'); y = np.asarray(y, 'f8')
    return float(np.linalg.norm(x - y) / np.linalg.norm(x))


def _make_qkx2(S, nmax, rmin=-1.0, rdelta=0.1, nstep=20):
    """Replica vectorizada de make_qkx2_quants de llama.cpp (ggml-quants.c):
    busqueda sobre la escala + ajuste por minimos cuadrados ponderado de (escala, minimo),
    con pesos w = sqrt(sum x^2 / n) + |x| como en quantize_row_q4_K_impl."""
    n = S.shape[-1]
    wgt = np.sqrt((S ** 2).sum(-1, keepdims=True) / n) + np.abs(S)
    mn = S.min(-1); mx = S.max(-1)
    mn = np.minimum(mn, 0.0)
    rng = mx - mn
    dead = rng <= 0
    rngs = np.where(dead, 1.0, rng)
    iscale = nmax / rngs
    L = np.clip(np.rint(iscale[..., None] * (S - mn[..., None])), 0, nmax)
    scale = rngs / nmax
    best = (wgt * (scale[..., None] * L + mn[..., None] - S) ** 2).sum(-1)
    bs, bm, bL = scale.copy(), mn.copy(), L.copy()
    for is_ in range(nstep + 1):
        isc = (rmin + rdelta * is_ + nmax) / rngs
        La = np.clip(np.rint(isc[..., None] * (S - mn[..., None])), 0, nmax)
        sw = wgt.sum(-1)
        sx = (wgt * S).sum(-1)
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
        bs = np.where(upd, ts, bs); bm = np.where(upd, tm, bm)
        bL = np.where(upd[..., None], La, bL); best = np.where(upd, mad, best)
    return np.where(dead, 0.0, bs), np.where(dead, 0.0, bm), bL


def q_kquant_llamacpp_fiel(x, b=4, sub=32, superblk=256):
    """Geometria y algoritmo reales de Q4_K/Q5_K de llama.cpp: subbloques de 32, escalas y
    minimos de 6 bits, d/dmin en fp16 por superbloque de 256, con make_qkx2_quants.
    Coste: b + 6*2/32 + 32/256 = b + 0.5 bits/peso."""
    X = np.asarray(x, 'f8').reshape(-1, superblk)
    S = X.reshape(-1, superblk // sub, sub)
    nmax = (1 << b) - 1
    sc, mi, L = _make_qkx2(S, nmax)
    mi = -mi                                   # llama.cpp guarda -min
    max_sc = sc.max(1); max_mi = mi.max(1)
    d = np.float16(np.where(max_sc > 0, max_sc / 63.0, 0.0)).astype('f8')
    dmin = np.float16(np.where(max_mi > 0, max_mi / 63.0, 0.0)).astype('f8')
    ls = np.clip(np.rint(sc / np.where(d > 0, d, 1.0)[:, None]), 0, 63)
    lm = np.clip(np.rint(mi / np.where(dmin > 0, dmin, 1.0)[:, None]), 0, 63)
    sq = ls * d[:, None]; mq = lm * dmin[:, None]
    # recuantizar L con la escala ya cuantizada, como hace llama.cpp
    sd = np.where(sq > 0, sq, 1.0)
    q = np.clip(np.rint((S + mq[:, :, None]) / sd[:, :, None]), 0, nmax)
    rec = q * sq[:, :, None] - mq[:, :, None]
    rec = np.where(sq[:, :, None] > 0, rec, -mq[:, :, None])
    return rec.reshape(np.shape(x)), float(((X - rec.reshape(X.shape)) ** 2).sum())


def q_kquant_mismos_bytes_fiel(x, b, sub=128, superblk=512):
    """k-quants a BYTES IDENTICOS al codec (b + 0.125 bits/peso), con el mismo algoritmo
    make_qkx2_quants de llama.cpp. Superbloque de 512: d y dmin en fp16 (32 bits) +
    4 subbloques de 128 con escala y minimo de 4 bits (32 bits) = 64 bits = 4 x 16."""
    X = np.asarray(x, 'f8').reshape(-1, superblk)
    S = X.reshape(-1, superblk // sub, sub)
    nmax = (1 << b) - 1
    sc, mi, L = _make_qkx2(S, nmax)
    mi = -mi
    max_sc = sc.max(1); max_mi = mi.max(1)
    d = np.float16(np.where(max_sc > 0, max_sc / 15.0, 0.0)).astype('f8')
    dmin = np.float16(np.where(max_mi > 0, max_mi / 15.0, 0.0)).astype('f8')
    ls = np.clip(np.rint(sc / np.where(d > 0, d, 1.0)[:, None]), 0, 15)
    lm = np.clip(np.rint(mi / np.where(dmin > 0, dmin, 1.0)[:, None]), 0, 15)
    sq = ls * d[:, None]; mq = lm * dmin[:, None]
    sd = np.where(sq > 0, sq, 1.0)
    q = np.clip(np.rint((S + mq[:, :, None]) / sd[:, :, None]), 0, nmax)
    rec = q * sq[:, :, None] - mq[:, :, None]
    rec = np.where(sq[:, :, None] > 0, rec, -mq[:, :, None])
    return rec.reshape(np.shape(x)), float(((X - rec.reshape(X.shape)) ** 2).sum())
