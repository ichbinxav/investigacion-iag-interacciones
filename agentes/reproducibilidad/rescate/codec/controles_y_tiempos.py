import json, time, numpy as np, wl, weights as W, codec as PROJ

def rel(x, y):
    return float(np.linalg.norm(np.asarray(x, 'f8') - np.asarray(y, 'f8')) / np.linalg.norm(np.asarray(x, 'f8')))

stb, sta, stg = W.ST(W.BASE), W.ST(W.AWQ), W.ST(W.GPTQ)
print("=== A) frente a los controles oficiales AWQ e INT4-GPTQ del mismo modelo ===")
print("    (AWQ/GPTQ cuestan 4 + (16+4)/128 = 4,156 bits/peso; el codec a b=4 cuesta 4,125)")
out = []
for name in ['model.layers.12.self_attn.q_proj', 'model.layers.12.mlp.down_proj',
             'model.layers.12.mlp.gate_proj', 'model.layers.12.self_attn.o_proj',
             'model.layers.0.mlp.up_proj', 'model.layers.23.self_attn.q_proj']:
    Wb = stb.get(name + '.weight').astype('f8')
    Wa = W.awq_weight(sta, name); Wg = W.gptq_weight(stg, name)
    s = (Wb * Wa).sum(0) / np.maximum((Wb * Wb).sum(0), 1e-30)   # deshace el escalado por canal de AWQ
    y4, _ = wl.encode_trellis(np.ascontiguousarray(Wb, 'f4'), 4, refine=3)
    y3, _ = wl.encode_trellis(np.ascontiguousarray(Wb, 'f4'), 3, refine=3)
    r = {'tensor': name, 'forma': list(Wb.shape),
         'codec_4.125bpw': rel(Wb, y4), 'codec_3.125bpw': rel(Wb, y3),
         'awq_4.156bpw': rel(Wb, Wa / s), 'gptq_4.156bpw': rel(Wb, Wg)}
    out.append(r)
    print(f"  {name:42s} codec4={r['codec_4.125bpw']:.5f}  codec3={r['codec_3.125bpw']:.5f}  AWQ={r['awq_4.156bpw']:.5f}  GPTQ={r['gptq_4.156bpw']:.5f}")
print("  NOTA: AWQ y GPTQ no optimizan el error de pesos sino el de salida de capa con calibracion;")
print("        esta tabla mide solo reconstruccion de pesos y por tanto no les favorece.")

print("\n=== B) coste: tiempo por millon de pesos (1 hilo, sin OpenMP) ===")
X = np.ascontiguousarray(stb.get('model.layers.12.mlp.down_proj.weight'), 'f4')
M = X.size / 1e6
tim = {}
def bench(f, reps=5):
    ts = []
    f()
    for _ in range(reps):
        t = time.perf_counter(); f(); ts.append(time.perf_counter() - t)
    return min(ts) / M, float(np.median(ts)) / M

for b in (2, 3, 4):
    for mode, lbl in [(1, 'trellis+Hadamard'), (0, 'escalar')]:
        mn, md = bench(lambda: PROJ.encode(X, b, mode, 3))
        _, o = PROJ.encode(X, b, mode, 3)
        dmn, dmd = bench(lambda: PROJ.decode(o, b, mode))
        mn0, _ = bench(lambda: PROJ.encode(X, b, mode, 0))
        tim[f'b{b}_{lbl}'] = {'cod_s_Mpeso_min': mn, 'cod_s_Mpeso_mediana': md,
                              'cod_refine0_s_Mpeso': mn0,
                              'dec_s_Mpeso_min': dmn, 'dec_s_Mpeso_mediana': dmd}
        print(f"  b={b} {lbl:18s} codificar {mn*1000:7.1f} ms/Mpeso (refine3) | {mn0*1000:7.1f} ms/Mpeso (refine0) | descodificar {dmn*1000:7.1f} ms/Mpeso")

mn, _ = bench(lambda: wl.q_rtn_absmax(X.astype('f8'), 4, refine=0))
print(f"  referencia: mi RTN absmax numpy b=4           codificar {mn*1000:7.1f} ms/Mpeso")
print(f"  (matriz de prueba: {X.size} pesos; codificador en C++, descodificador en numpy)")

json.dump({'controles': out, 'tiempos': tim}, open('controles_tiempos_out.json', 'w'), indent=1)
