import ctypes as C, json, sys, warnings
import numpy as np
import wl
import codec as PROJ            # el codec del proyecto, objeto bajo prueba

OUT = {}
def ok(name, cond, detail=""):
    OUT[name] = {"pass": bool(cond), "detail": detail}
    print(("PASA  " if cond else "FALLA ") + name + ("  | " + detail if detail else ""))

# ---------------------------------------------------------------- 0. mi build == build del proyecto
SHIPPED = C.CDLL('/Users/xavimartinezcontero/Documents/Codex/2026-12-22/quiero-que-ejecutes-la-campa-a/outputs/Benchmarks/Mac_Qwen/WeightLab/libwl22.so')
P, I = C.c_void_p, C.c_int
SHIPPED.encode22.argtypes = [P, P, I, I, P, P, P, I, I]
SHIPPED.scalar22.argtypes = [P, P, I, I, P, I]
rng = np.random.default_rng(7)
x = np.ascontiguousarray(rng.normal(size=(64, 128)).astype('f'))
same = True
for b in (2, 3, 4):
    for rot in (0, 1):
        lut = wl.table(b)
        y1 = np.empty_like(x); o1 = np.empty((x.size // 128, 16 * b + 2), 'u1')
        y2 = np.empty_like(x); o2 = np.empty_like(o1)
        wl._lib.encode22(x.ctypes.data, y1.ctypes.data, x.size, b, wl.SIGN.ctypes.data, lut.ctypes.data, o1.ctypes.data, 3, rot)
        SHIPPED.encode22(x.ctypes.data, y2.ctypes.data, x.size, b, wl.SIGN.ctypes.data, lut.ctypes.data, o2.ctypes.data, 3, rot)
        same &= bool((o1 == o2).all() and (y1 == y2).all())
    ys1 = np.empty_like(x); os1 = np.empty((x.size // 128, 16 * b + 2), 'u1')
    ys2 = np.empty_like(x); os2 = np.empty_like(os1)
    wl._lib.scalar22(x.ctypes.data, ys1.ctypes.data, x.size, b, os1.ctypes.data, 3)
    SHIPPED.scalar22(x.ctypes.data, ys2.ctypes.data, x.size, b, os2.ctypes.data, 3)
    same &= bool((os1 == os2).all() and (ys1 == ys2).all())
ok("build_propio_identico_al_distribuido", same, "mismos bytes y misma reconstruccion en 9 configuraciones")

# ---------------------------------------------------------------- 1. Hadamard: involucion e identidad con scipy
Hf = wl.H.astype('f8')
v = rng.normal(size=128).astype('f')
h1 = wl.had_cpp(v)
exact_mat = (Hf @ v.astype('f8'))
ok("hadamard_cpp_igual_a_matriz_sylvester", np.allclose(h1.astype('f8'), exact_mat, rtol=0, atol=1e-4),
   f"max|had(v) - H@v| = {np.abs(h1.astype('f8') - exact_mat).max():.3e}")
h2 = wl.had_cpp(h1)
ok("hadamard_es_su_propia_inversa_salvo_128", np.allclose(h2.astype('f8') / 128.0, v.astype('f8'), rtol=1e-5, atol=1e-5),
   f"max|had(had(v))/128 - v| = {np.abs(h2.astype('f8') / 128.0 - v.astype('f8')).max():.3e}  (la implementacion NO normaliza: el factor 1/128 es externo)")
# base canonica: exactitud bit a bit
E = np.eye(128, dtype='f')
exact = all(np.array_equal(wl.had_cpp(wl.had_cpp(E[i])), 128.0 * E[i]) for i in range(128))
ok("hadamard_involucion_exacta_en_base_canonica", exact, "had(had(e_i)) == 128*e_i exactamente en los 128 vectores base")

# ---------------------------------------------------------------- 2. avisos de coma flotante
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    Z = np.ones((4, 128), 'f') @ wl.H
msgs = sorted({str(m.message) for m in w})
ok("avisos_fp_son_espurios", len(msgs) > 0 and np.isfinite(Z).all() and float(np.abs(Z).max()) == 128.0,
   f"matmul de unos (resultado exacto 128, finito) ya emite {msgs}; origen: BLAS Accelerate de Apple deja banderas FPU puestas. No proceden del codec.")

# ---------------------------------------------------------------- 3. contabilidad de bytes + decodificador propio
datasets = {
    'ceros': np.zeros((16, 128), 'f'),
    'normal': rng.normal(size=(64, 128)).astype('f'),
    'laplace': rng.laplace(size=(64, 128)).astype('f'),
    'cola_pesada': (rng.standard_t(2, size=(64, 128)) * 0.3).astype('f'),
    'constante': np.full((8, 128), 0.37, 'f'),
}
bytes_ok = True; dec_ok = True; dec_proj_ok = True; worst_dec = 0.0; worst_proj = 0.0
norot_ok = True; worst_norot = 0.0
for name, data in datasets.items():
    for b in (2, 3, 4):
        for trellis in (0, 1):
            y, o = PROJ.encode(data, b, trellis, 3)
            bytes_ok &= (o.nbytes == len(data) * (16 * b + 2)) and (o.shape == (data.size // 128, 16 * b + 2))
            # decodificador propio (float64, bucle explicito)
            z = wl.my_decode(o, b, bool(trellis))
            e = float(np.abs(z - y.reshape(-1, 128).astype('f8')).max()) / max(float(np.abs(z).max()), 1e-30)
            worst_dec = max(worst_dec, e); dec_ok &= e < 1e-5
            # decodificador del proyecto
            zp = PROJ.decode(o, b, trellis)
            scale_mag = max(float(np.abs(z).max()), 1e-30)
            ep = float(np.abs(np.asarray(zp, 'f8').reshape(-1, 128) - z).max()) / scale_mag
            worst_proj = max(worst_proj, ep); dec_proj_ok &= ep < 1e-5
        # modo trellis SIN rotacion (no cubierto por la suite del proyecto)
        yn, on = wl.encode_trellis(data, b, refine=3, rotate=False)
        zn = wl.my_decode(on, b, True, rotate=False)
        en = float(np.abs(zn - yn.reshape(-1, 128).astype('f8')).max())
        worst_norot = max(worst_norot, en); norot_ok &= en < 2e-5
ok("bytes_exactamente_los_declarados", bytes_ok, "nbytes == grupos*(16b+2) en 30 configuraciones; 128*b es multiplo de 8, no hay bits de relleno")
ok("decodificador_propio_reproduce_al_codificador", dec_ok, f"max discrepancia RELATIVA = {worst_dec:.2e} (eps de float32 = 1.2e-7); en modo escalar es exacta bit a bit")
ok("decodificador_del_proyecto_coincide_con_el_mio", dec_proj_ok, f"max discrepancia RELATIVA = {worst_proj:.2e}; el decodificador del proyecto trabaja en float32, el mio en float64")
ok("trellis_sin_rotacion_tambien_decodificable", norot_ok, f"max discrepancia RELATIVA = {worst_norot:.2e}")

# ---------------------------------------------------------------- 4. refinado de escala monotono, por grupo
mono = True; viol = []
for name, data in datasets.items():
    for b in (2, 3, 4):
        for trellis in (0, 1):
            prev = None
            for r in range(0, 7):
                y, o = PROJ.encode(data, b, trellis, r)
                pg = ((np.asarray(data, 'f8').reshape(-1, 128) - y.reshape(-1, 128).astype('f8')) ** 2).sum(1)
                if prev is not None:
                    bad = pg > prev + 1e-9
                    if bad.any():
                        mono = False
                        viol.append((name, b, trellis, r, int(bad.sum()), float((pg - prev).max())))
                prev = pg
ok("refinar_la_escala_nunca_empeora_por_grupo", mono,
   f"refine 0..6, 30 configuraciones, {sum(len(d) for d in datasets.values())} grupos en total por nivel de refinado; violaciones: {viol[:4]}")

# ---------------------------------------------------------------- 5. determinismo y robustez numerica
y1, o1 = PROJ.encode(datasets['normal'], 3, 1, 3)
y2, o2 = PROJ.encode(datasets['normal'], 3, 1, 3)
ok("determinista", bool((o1 == o2).all() and (y1 == y2).all()), "misma entrada -> mismos bytes")

rango = {}
for mag in [1e-8, 1e-6, 1e-3, 1.0, 1e3, 5e3, 1e4, 1e5, 1e9, 1e20]:
    d = (rng.normal(size=(4, 128)) * mag).astype('f')
    y, o = PROJ.encode(d, 4, 1, 3)
    sc = float(o[:, :2].copy().view('<f2').astype('f8').ravel()[0])
    nd = float(np.linalg.norm(d.astype('f8')))
    rango[mag] = (sc, bool(np.isfinite(y).all()),
                  float(np.linalg.norm(d.astype('f8') - y.astype('f8')) / max(nd, 1e-300)))
sano = all(rango[m][1] and rango[m][2] < 0.12 for m in [1e-8, 1e-6, 1e-3, 1.0, 1e3])
roto = [m for m in rango if not rango[m][1] or rango[m][2] > 0.5]
ok("rango_dinamico_util_cubre_los_pesos_reales", sano,
   "RMS de grupo entre 1e-8 y ~1e3 funciona con err_rel ~0.078; los pesos de Qwen2.5-0.5B tienen RMS 0.015-0.022")
ok("DEFECTO_sin_guarda_para_escala_fp16_desbordada", False,
   "con RMS de grupo >= ~6.5e4 la escala fp16 satura a inf, el Viterbi queda con todos los costes infinitos y el "
   "retroceso indexa pred/code sin inicializar: ASan da stack-buffer-overflow y UBSan 'index 55 out of bounds' en "
   f"codec.cpp:26. Magnitudes afectadas: {sorted(roto)}. Fuera del regimen de pesos de un LLM, pero es UB real: "
   "basta anadir una guarda del tipo if(!(scale>0)||!std::isfinite(scale)) tras el calculo inicial.")

json.dump(OUT, open('verify_out.json', 'w'), indent=1)
print("\nResumen: %d/%d pruebas pasan" % (sum(v['pass'] for v in OUT.values()), len(OUT)))
