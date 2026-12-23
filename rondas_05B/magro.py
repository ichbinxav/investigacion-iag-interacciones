"""Carga directa al dispositivo, tensor a tensor, y medida de la memoria real del proceso."""
import ctypes, os, torch
from pathlib import Path
from safetensors import safe_open
_lib = ctypes.CDLL('/usr/lib/libproc.dylib')
def memoria():
    b = ctypes.create_string_buffer(512); assert _lib.proc_pid_rusage(os.getpid(), 0, b) == 0
    return int.from_bytes(b.raw[72:80], 'little') / 1e9            # phys_footprint: incluye la memoria de GPU
_c = ctypes.CDLL(None); _c.malloc_zone_pressure_relief.argtypes = [ctypes.c_void_p, ctypes.c_size_t]; _c.malloc_zone_pressure_relief.restype = ctypes.c_size_t
def suelta():
    import gc
    gc.collect(); return _c.malloc_zone_pressure_relief(None, 0)      # devuelve al sistema la memoria de CPU ya liberada
def llena(c, dtype, disp, F=8192):
    t = torch.empty(tuple(c.get_shape()), dtype=dtype, device=disp)
    for i in range(0, len(t), F): t[i:i + F].copy_(c[i:i + F].clone())
    if disp == 'mps': torch.mps.synchronize()
    return t
def carga(ruta, disp, dtype=torch.bfloat16):
    from transformers import AutoConfig, AutoModelForCausalLM
    c = AutoConfig.from_pretrained(str(ruta), local_files_only=True, trust_remote_code=False)
    with torch.device('meta'): m = AutoModelForCausalLM.from_config(c, dtype=dtype)
    with safe_open(str(Path(ruta) / 'model.safetensors'), framework='pt') as st:
        for n in st.keys():
            pad, h = n.rsplit('.', 1); mod = m.get_submodule(pad); assert mod._parameters[h].shape == st.get_slice(n).get_shape() or tuple(mod._parameters[h].shape) == tuple(st.get_slice(n).get_shape())
            mod._parameters[h] = torch.nn.Parameter(llena(st.get_slice(n), dtype, disp), requires_grad=False)
    if c.tie_word_embeddings: m.lm_head.weight = m.model.embed_tokens.weight
    m.model.rotary_emb = type(m.model.rotary_emb)(config=c).to(disp)   # sus frecuencias no estan en el archivo
    assert not any(p.is_meta for p in m.parameters()) and not any(b.is_meta for b in m.buffers())
    return m.eval()
class Qwen2:
    """Pasada hacia delante de Qwen2 sin transformers (ahorra ~0,1 GB). Mismas operaciones y precisiones que la version oficial con sdpa."""
    def __init__(s, ruta, disp, dtype=torch.bfloat16):
        import json
        s.c = c = json.load(open(Path(ruta) / 'config.json')); s.dev = disp; assert c['model_type'] == 'qwen2' and c['tie_word_embeddings'] and not c.get('use_sliding_window') and c['hidden_act'] == 'silu'
        with safe_open(str(Path(ruta) / 'model.safetensors'), framework='pt') as st: s.w = {n: llena(st.get_slice(n), dtype, disp) for n in sorted(st.keys())}
        s.H = c['num_attention_heads']; s.KV = c['num_key_value_heads']; s.D = c['hidden_size'] // s.H; th = c.get('rope_theta') or c['rope_parameters']['rope_theta']
        s.inv = (1.0 / (th ** (torch.arange(0, s.D, 2, dtype=torch.int64).float() / s.D))).to(disp)
        assert len(s.w) == 2 + 12 * c['num_hidden_layers']
    def norma(s, x, n):
        t = x.dtype; x = x.float(); return s.w[n + '.weight'] * (x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + s.c['rms_norm_eps'])).to(t)
    def __call__(s, x):
        F = torch.nn.functional; w = s.w; B, T = x.shape; h = F.embedding(x, w['model.embed_tokens.weight'])
        fr = (s.inv[None, :, None].float().expand(1, -1, 1) @ torch.arange(T, device=x.device)[None, None, :].float()).transpose(1, 2); e = torch.cat((fr, fr), -1); cos, sen = e.cos().to(h.dtype)[:, None], e.sin().to(h.dtype)[:, None]
        gira = lambda z: torch.cat((-z[..., z.shape[-1] // 2:], z[..., :z.shape[-1] // 2]), -1)
        for l in range(s.c['num_hidden_layers']):
            p = f'model.layers.{l}.'; a = p + 'self_attn.'; z = s.norma(h, p + 'input_layernorm')
            q, k, v = (F.linear(z, w[a + f'{o}_proj.weight'], w[a + f'{o}_proj.bias']).view(B, T, -1, s.D).transpose(1, 2) for o in 'qkv')
            q, k = q * cos + gira(q) * sen, k * cos + gira(k) * sen; r = s.H // s.KV
            k, v = (y[:, :, None].expand(B, s.KV, r, T, s.D).reshape(B, s.H, T, s.D) for y in (k, v))
            o = F.scaled_dot_product_attention(q, k, v, is_causal=True).transpose(1, 2).contiguous().reshape(B, T, -1)
            h = h + F.linear(o, w[a + 'o_proj.weight']); z = s.norma(h, p + 'post_attention_layernorm'); m = p + 'mlp.'
            h = h + F.linear(F.silu(F.linear(z, w[m + 'gate_proj.weight'])) * F.linear(z, w[m + 'up_proj.weight']), w[m + 'down_proj.weight'])
        return s.norma(h, 'model.norm')
