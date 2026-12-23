"""Renderiza las tablas del informe a partir de analisis.json.
Uso: python -I tablas.py <analisis.json> <salida.md>
"""
import json
import sys

A = json.load(open(sys.argv[1]))
P = A["tabla_principal"]
C = A["contrastes"]
out = []
w = out.append

ORDEN = ["control", "q6k", "q5k", "codec5", "kqeq5", "q4k", "int4g128", "codec4", "kqeq4",
         "q3k", "codec3", "kqeq3", "q2k", "codec2", "kqeq2"]
CMAP = {"codec5": "codec5_vs_control", "codec4": "codec4_vs_control",
        "codec3": "codec3_vs_control", "codec2": "codec2_vs_control",
        "kqeq5": "kqeq5_vs_control", "kqeq4": "kqeq4_vs_control",
        "kqeq3": "kqeq3_vs_control", "kqeq2": "kqeq2_vs_control",
        "q2k": "q2k_vs_control", "q3k": "q3k_vs_control", "q4k": "q4k_vs_control",
        "q5k": "q5k_vs_control", "q6k": "q6k_vs_control", "int4g128": "int4g128_vs_control"}

w("### Tabla principal — %d ventanas x %d tokens = %d predicciones, escala de logit 1,0\n"
  % (A["n_ventanas"], A["tokens_por_ventana"], A["predicciones"]))
w("| variante | bytes del tensor | bits/peso | PPL | degrad. vs control | IC 95%% Bonferroni (M=%d) | ¿cruza el 2 %% tras Bonferroni? | err. rel. Frobenius | acierto top-1 |"
  % A["contrastes_bonferroni"])
w("|---|---:|---:|---:|---:|---|:--:|---:|---:|")
for r in ORDEN:
    v = P[r]
    if r == "control":
        w("| **%s** | %d | %.4f | **%.6f** | — | — | — | 0 | %.5f |"
          % (v["etiqueta"], v["bytes"], v["bits"], v["ppl"], v["acierto_top1"]))
        continue
    c = C[CMAP[r]]
    w("| %s | %d | %.5f | %.6f | %+.3f %% | [%+.3f %%, %+.3f %%] | %s | %.6f | %.5f |"
      % (v["etiqueta"], v["bytes"], v["bits"], v["ppl"], c["pct"],
         c["ic_pct"][0], c["ic_pct"][1],
         "**sí**" if c["cruza_umbral_2pct_tras_bonferroni"] else "no",
         v["error_relativo_frobenius"], v["acierto_top1"]))

w("\n### Contrastes cara a cara (margen positivo = gana el códec)\n")
w("| contraste | bytes códec | bytes rival | margen PPL a favor del códec | IC 95 % Bonferroni | σ_d | semianchura | veredicto |")
w("|---|---:|---:|---:|---|---:|---:|---|")
for k, c in C.items():
    if c["tipo"] != "cara_a_cara":
        continue
    bc = P[c["control_del_contraste"]]["bytes"]
    br = P[c["candidato_del_contraste"]]["bytes"]
    w("| %s | %d | %d | %+.3f %% | [%+.3f %%, %+.3f %%] | %.5f | %.3f %% | %s |"
      % (k, bc, br, c["pct"], c["ic_pct"][0], c["ic_pct"][1],
         c["sd_emparejada"], c["semianchura_pct"], c["veredicto"]))

w("\n### Curvas tasa–perplejidad\n")
for f, pts in A["curvas_tasa_perplejidad"].items():
    w("**%s** — pendiente %.5f en log PPL por bit\n" % (f, A["pendientes"][f]["pendiente_logppl_por_bit"]))
    w("| brazo | bits/peso | PPL |")
    w("|---|---:|---:|")
    for p in pts:
        w("| %s | %.5f | %.6f |" % (p["brazo"], p["bits"], p["ppl"]))
    w("")

w("### Equivalencia en bits (¿cuántos bits de k-quant compra el códec?)\n")
w("| brazo del códec | bits | PPL | bits equivalentes de kq-igual-bytes | ahorro | bits equivalentes de Qx_K real | ahorro | ¿extrapolado? |")
w("|---|---:|---:|---:|---:|---:|---:|:--:|")
for r, e in A["equivalencia_en_bits"].items():
    a = e["frente_a_kqeq"]
    b = e["frente_a_kquant_real"]
    w("| %s | %.5f | %.6f | %s | %s | %s | %s | %s |"
      % (r, e["bits_codec"], e["ppl"],
         "%.4f" % a["bits_equivalentes"] if a else "—",
         "%+.4f" % a["ahorro_bits"] if a else "—",
         "%.4f" % b["bits_equivalentes"] if b else "—",
         "%+.4f" % b["ahorro_bits"] if b else "—",
         ("kq:%s Qx:%s" % (a["extrapolado"] if a else "-", b["extrapolado"] if b else "-"))))

w("\n### H3 — diferencia de diferencias\n")
w("| comparación | margen en la tasa baja | margen en la tasa alta | DiD (log) | IC 95 % Bonferroni | ¿crece al bajar la tasa? |")
w("|---|---:|---:|---:|---|:--:|")
for k, d in A["H3_diferencia_de_diferencias"].items():
    lo_b = k.split("_")[1]
    hi_b = k.split("_")[-1]
    w("| %s | %+.3f %% | %+.3f %% | %+.6f | [%+.6f, %+.6f] | %s |"
      % (k, d["margen_%s_pct" % lo_b], d["margen_%s_pct" % hi_b], d["did_log"],
         d["ic_did_log"][0], d["ic_did_log"][1],
         "**sí**" if d["crece_al_bajar_la_tasa"] else
         ("no, se encoge" if d["se_encoge_al_bajar_la_tasa"] else "no resuelto")))

w("\n### Frobenius vs perplejidad, a bytes idénticos\n")
w("| b | bytes | err. Frobenius códec | err. Frobenius kq-eq | gana en pesos | PPL códec | PPL kq-eq | gana en PPL | ¿coincide el orden? |")
w("|---:|---:|---:|---:|---|---:|---:|---|:--:|")
for p in A["frobenius_vs_perplejidad"]["a_bytes_identicos"]:
    w("| %d | %d | %.6f | %.6f | %s | %.6f | %.6f | %s | %s |"
      % (p["b"], p["bytes"], p["frobenius_codec"], p["frobenius_kqeq"], p["gana_en_pesos"],
         p["ppl_codec"], p["ppl_kqeq"], p["gana_en_ppl"], "sí" if p["coincide"] else "**NO**"))
fv = A["frobenius_vs_perplejidad"]
w("\nCorrelación de rangos (Spearman) entre error de Frobenius y perplejidad sobre "
  "los %d brazos cuantizados: **%.4f**. Pares discordantes: **%d de %d**.\n"
  % (fv["n_brazos"], fv["spearman_frobenius_vs_ppl"], fv["n_inversiones"], fv["n_pares"]))
if fv["inversiones"]:
    w("| brazo A | brazo B | Frobenius A | Frobenius B | PPL A | PPL B |")
    w("|---|---|---:|---:|---:|---:|")
    for i in fv["inversiones"]:
        w("| %s | %s | %.6f | %.6f | %.6f | %.6f |"
          % (i["a"], i["b"], i["frobenius"][0], i["frobenius"][1], i["ppl"][0], i["ppl"][1]))

w("\n### Potencia alcanzada por contraste\n")
w("| contraste | σ_d | corr. ventana a ventana | reducción por emparejar | semianchura IC | n para resolver 1 % | ¿resoluble al 1 % con 512? |")
w("|---|---:|---:|---:|---:|---:|:--:|")
for k, c in C.items():
    w("| %s | %.5f | %.6f | %.1f | %.3f %% | %s | %s |"
      % (k, c["sd_emparejada"], c["correlacion"],
         c["factor_reduccion_emparejar"] or 0, c["semianchura_pct"],
         c["n_para_resolver_1pct"],
         "sí" if (c["n_para_resolver_1pct"] or 0) <= A["n_ventanas"] else "**NO**"))

open(sys.argv[2], "w").write("\n".join(out) + "\n")
print("\n".join(out))
