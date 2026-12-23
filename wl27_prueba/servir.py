"""Modelo 7B completo sirviendo en Metal, con tres salidas: fp16 | wl27 | int4.
La SALIDA son los bytes reales (codigo de capa_aislada.py). El CUERPO tiene las formas y el formato GPTQ de 4 bits (grupos de 128, escala FP16)
pero valores aleatorios: memoria y tiempo no dependen de ellos. No mide calidad. Es el mismo cuerpo en los tres brazos.
Uso: servir.py modo ZIP PKG"""
import sys, json, os, time, math, numpy as np, torch
CTX = 1024; NL, H, NH, KV, HD, FF, VOC = 28, 3584, 28, 4, 128, 18944, 152064
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'capa_aislada.py')).read(); corte = 'sinc(); t_prep=t()-t0'; assert src.count(corte) == 1
modo = sys.argv[1]; M = torch.mps; base_res, base_drv = M.current_allocated_memory(), M.driver_allocated_memory()
exec(compile(src.split(corte)[0], 'capa_aislada.py', 'exec')); salida = f; del X; M.synchronize(); M.empty_cache(); mem_salida = M.current_allocated_memory() - base_res
CUERPO = '''#include <metal_stdlib>
using namespace metal;
kernel void una(device float* out[[buffer(0)]],device const float4* x[[buffer(1)]],device const uchar* d[[buffer(2)]],constant int* p[[buffer(3)]],uint r[[thread_position_in_grid]]){
 uint G=p[0]; device const half* sc=(device const half*)(d+(ulong)r*(G*66u)); device const uchar4* q=(device const uchar4*)(sc+G); float acc=0;
 for(uint g=0;g<G;g++){ float s=0; device const float4* v=x+g*32u;
  for(uint i=0;i<16;i++){ uchar4 c=q[g*16+i],l=c&uchar4(15),h=c>>4; s+=dot(v[2*i],float4(l.x,h.x,l.y,h.y)-8.f)+dot(v[2*i+1],float4(l.z,h.z,l.w,h.w)-8.f); }
  acc+=s*float(sc[g]); }
 out[r]=acc; }
kernel void lote16(device float4x4* out[[buffer(0)]],device const float4x4* x[[buffer(1)]],device const uchar* d[[buffer(2)]],constant int* p[[buffer(3)]],uint r[[thread_position_in_grid]]){
 uint G=p[0]; device const half* sc=(device const half*)(d+(ulong)r*(G*66u)); device const uchar* q=(device const uchar*)(sc+G); float4x4 acc(0.f);
 for(uint g=0;g<G;g++){ float4x4 a(0.f); uint k=g*128u;
  for(uint i=0;i<64;i++){ uchar c=q[k/2+i]; a+=x[k+2*i]*(float(c&15)-8.f)+x[k+2*i+1]*(float(c>>4)-8.f); }
  acc+=a*float(sc[g]); }
 out[r]=acc; }'''
LIB = M.compile_shader(CUERPO); torch.manual_seed(7); torch.set_grad_enabled(False)
class Lin:
    def __init__(s, ent, sal):
        assert ent % 128 == 0; G = ent // 128; d = torch.randint(0, 256, (sal, G * 66), dtype=torch.uint8, device='mps')
        esc = torch.full((sal, G), 1 / (4.6 * math.sqrt(ent)), dtype=torch.float16, device='mps'); d[:, :2 * G] = esc.view(torch.uint8); s.d = d; s.sal = sal; s.p = torch.tensor([G], dtype=torch.int32, device='mps')
    def __call__(s, x):                                  # x: [B, ent] float32
        if len(x) == 1: y = torch.empty(s.sal, device='mps'); LIB.una(y, x.contiguous().view(-1), s.d, s.p, threads=s.sal); return y.view(1, -1)
        y = torch.empty(s.sal, 16, device='mps'); LIB.lote16(y, x.T.contiguous(), s.d, s.p, threads=s.sal); return y.T.contiguous()
EMB = torch.randn(VOC, H, device='mps', dtype=torch.float16); CAPAS = [dict(q=Lin(H, H), k=Lin(H, KV * HD), v=Lin(H, KV * HD), o=Lin(H, H), g=Lin(H, FF), u=Lin(H, FF), d=Lin(FF, H)) for _ in range(NL)]
M.synchronize(); M.empty_cache(); mem_pesos = M.current_allocated_memory() - base_res
rms = lambda x: x / x.pow(2).mean(-1, keepdim=True).add(1e-6).sqrt()
inv = 1e6 ** (-torch.arange(0, HD, 2, device='mps').float() / HD)
def gira(x, pos): a = pos * inv; c, s = a.cos(), a.sin(); u, v = x[..., :HD // 2], x[..., HD // 2:]; return torch.cat([u * c - v * s, v * c + u * s], -1)
def ciclo(B, n, ini):
    """n fichas nuevas para B conversaciones, con ini posiciones ya en la cache."""
    K = torch.zeros(NL, B, KV, CTX, HD, dtype=torch.float16, device='mps'); W = torch.zeros_like(K); tok = torch.arange(B, device='mps'); ms = []; pico = 0
    for j in range(n):
        s0 = time.perf_counter(); pos = ini + j; x = EMB[tok].float()
        for l, c in enumerate(CAPAS):
            h = rms(x); q = gira(c['q'](h).view(B, NH, 1, HD), pos); K[l, :, :, pos] = gira(c['k'](h).view(B, KV, HD), pos).half(); W[l, :, :, pos] = c['v'](h).view(B, KV, HD).half()
            k, v = (z[l, :, :, :pos + 1].repeat_interleave(NH // KV, 1) for z in (K, W))
            x = x + c['o'](torch.nn.functional.scaled_dot_product_attention(q.half(), k, v).float().transpose(1, 2).reshape(B, H)); h = rms(x); x = x + c['d'](torch.nn.functional.silu(c['g'](h)) * c['u'](h))
        z = salida(rms(x)); tok = z.argmax(-1); tok.cpu(); ms.append(1e3 * (time.perf_counter() - s0)); pico = max(pico, M.current_allocated_memory() - base_res)
    assert torch.isfinite(z).all(); return ms, pico
res = dict(modo=modo, MB_salida=round(mem_salida / 1e6, 1), MB_pesos=round(mem_pesos / 1e6, 1)); 
for B in (1, 16):
    ms, pico = ciclo(B, 16, 512); v = ms[4:]; res[f'B{B}'] = dict(ms_por_paso=round(float(np.median(v)), 1), fichas_s=round(1000 * B / float(np.median(v)), 1), MB_sirviendo=round(pico / 1e6, 1), MB_controlador=round((M.driver_allocated_memory() - base_drv) / 1e6, 1), crudo=[round(q, 1) for q in ms]); M.empty_cache()
res['carga_sistema'] = round(os.getloadavg()[0], 1); print(json.dumps(res))
