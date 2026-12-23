"""Lector de safetensors sin dependencias (memmap) + dequantizacion de AWQ/GPTQ."""
import json, struct, numpy as np

BASE = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/model/model.safetensors'
AWQ = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/controles/awq/model.safetensors'
GPTQ = '/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/work/mac_campaign/controles/gptq/model.safetensors'

_DT = {'F32': 'f4', 'F16': 'f2', 'I32': 'i4', 'I16': 'i2', 'U8': 'u1', 'I64': 'i8', 'BF16': 'u2'}


class ST:
    def __init__(self, path):
        self.path = path
        with open(path, 'rb') as f:
            n = struct.unpack('<Q', f.read(8))[0]
            self.h = json.loads(f.read(n))
        self.off = 8 + n
        self.mm = np.memmap(path, dtype='u1', mode='r')

    def keys(self):
        return [k for k in self.h if k != '__metadata__']

    def get(self, k):
        e = self.h[k]
        dt = _DT[e['dtype']]
        a, b = e['data_offsets']
        buf = self.mm[self.off + a: self.off + b]
        arr = buf.view(dt).reshape(e['shape'])
        if e['dtype'] == 'BF16':                       # bf16 -> f32 exacto
            return (arr.astype('u4') << 16).view('f4')
        return np.asarray(arr, dtype='f4' if dt in ('f4', 'f2') else arr.dtype)


def unpack4(qw, axis):
    """Desempaqueta enteros de 4 bits empaquetados de 8 en 8 en int32 (orden AWQ/GPTQ)."""
    q = qw.astype('u4')
    sh = np.arange(8, dtype='u4') * 4
    if axis == 1:
        out = ((q[:, :, None] >> sh[None, None, :]) & 0xF).reshape(q.shape[0], -1)
    else:
        out = ((q[:, :, None] >> sh[None, None, :]) & 0xF).transpose(0, 2, 1).reshape(-1, q.shape[1])
    return out.astype('i2')


AWQ_ORDER = np.array([0, 4, 1, 5, 2, 6, 3, 7])


def awq_weight(st, name):
    """Reconstruye W [out, in] en float a partir de qweight/qzeros/scales de AWQ (gemm)."""
    qw = st.get(name + '.qweight')        # [in, out/8]
    qz = st.get(name + '.qzeros')         # [in/128, out/8]
    sc = st.get(name + '.scales').astype('f8')   # [in/128, out]
    w = unpack4(qw, 1)                    # [in, out] con permutacion AWQ
    z = unpack4(qz, 1)                    # [in/128, out]
    w = w.reshape(w.shape[0], -1, 8)[:, :, AWQ_ORDER].reshape(w.shape)
    z = z.reshape(z.shape[0], -1, 8)[:, :, AWQ_ORDER].reshape(z.shape)
    g = np.repeat(np.arange(sc.shape[0]), 128)
    W = (w.astype('f8') - z[g].astype('f8')) * sc[g]
    return W.T.copy()                     # -> [out, in]


def gptq_weight(st, name):
    """Reconstruye W [out, in] a partir de qweight/qzeros/scales de GPTQ (exllama v1)."""
    qw = st.get(name + '.qweight')        # [in/8, out]
    qz = st.get(name + '.qzeros')         # [in/128, out/8]
    sc = st.get(name + '.scales').astype('f8')   # [in/128, out]
    w = unpack4(qw, 0)                    # [in, out]
    z = unpack4(qz, 1) + 1                # [in/128, out]  (GPTQ guarda zero-1)
    g = np.repeat(np.arange(sc.shape[0]), 128)
    W = (w.astype('f8') - z[g].astype('f8')) * sc[g]
    return W.T.copy()


MATRICES = [
    ('q_proj  L12', 'model.layers.12.self_attn.q_proj.weight', None),
    ('down_proj L12', 'model.layers.12.mlp.down_proj.weight', None),
    ('embed_tokens', 'model.embed_tokens.weight', 4096),
]


def load_matrices(extra=False):
    st = ST(BASE)
    out = []
    mats = list(MATRICES)
    if extra:
        mats += [('gate_proj L12', 'model.layers.12.mlp.gate_proj.weight', None),
                 ('o_proj L0', 'model.layers.0.self_attn.o_proj.weight', None),
                 ('up_proj L23', 'model.layers.23.mlp.up_proj.weight', None)]
    for label, key, rows in mats:
        W = st.get(key)
        if rows:
            step = W.shape[0] // rows
            W = np.ascontiguousarray(W[::step][:rows])
        out.append((label, key, np.ascontiguousarray(W, 'f4')))
    return out
