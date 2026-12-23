### Tabla principal — 512 ventanas x 256 tokens = 131072 predicciones, escala de logit 1,0

| variante | bytes del tensor | bits/peso | PPL | degrad. vs control | IC 95% Bonferroni (M=23) | ¿cruza el 2 % tras Bonferroni? | err. rel. Frobenius | acierto top-1 |
|---|---:|---:|---:|---:|---|:--:|---:|---:|
| **control bf16 sin cuantizar** | 272269312 | 16.0000 | **22.194446** | — | — | — | 0 | 0.41961 |
| Q6_K | 111672960 | 6.56250 | 22.132969 | -0.277 % | [-0.438 %, -0.116 %] | no | 0.018184 | 0.42047 |
| Q5_K | 93592576 | 5.50000 | 22.301455 | +0.482 % | [+0.288 %, +0.685 %] | no | 0.036569 | 0.41833 |
| códec b=5 | 87211264 | 5.12500 | 22.397142 | +0.913 % | [+0.686 %, +1.141 %] | no | 0.039413 | 0.41729 |
| k-quant bytes idénticos b=5 | 87211264 | 5.12500 | 22.605848 | +1.854 % | [+1.608 %, +2.109 %] | **sí** | 0.051048 | 0.41644 |
| Q4_K | 76575744 | 4.50000 | 22.684018 | +2.206 % | [+1.590 %, +2.826 %] | **sí** | 0.073081 | 0.41547 |
| int4 g128 (geometría GPTQ) | 70726208 | 4.15625 | 24.126128 | +8.703 % | [+8.066 %, +9.344 %] | **sí** | 0.104816 | 0.40555 |
| códec b=4 | 70194432 | 4.12500 | 23.179448 | +4.438 % | [+3.884 %, +4.995 %] | **sí** | 0.077591 | 0.41252 |
| k-quant bytes idénticos b=4 | 70194432 | 4.12500 | 23.559109 | +6.149 % | [+5.690 %, +6.609 %] | **sí** | 0.101724 | 0.41014 |
| Q3_K | 58495360 | 3.43750 | 25.922772 | +16.798 % | [+15.539 %, +18.071 %] | **sí** | 0.155928 | 0.39741 |
| códec b=3 | 53177600 | 3.12500 | 25.669133 | +15.656 % | [+14.671 %, +16.649 %] | **sí** | 0.152320 | 0.40082 |
| k-quant bytes idénticos b=3 | 53177600 | 3.12500 | 29.229314 | +31.697 % | [+28.683 %, +34.781 %] | **sí** | 0.202903 | 0.37331 |
| Q2_K | 44669184 | 2.62500 | 40.668562 | +83.238 % | [+75.093 %, +91.760 %] | **sí** | 0.289510 | 0.33983 |
| códec b=2 | 36160768 | 2.12500 | 40.605993 | +82.956 % | [+78.417 %, +87.610 %] | **sí** | 0.295707 | 0.33074 |
| k-quant bytes idénticos b=2 | 36160768 | 2.12500 | 75.390015 | +239.680 % | [+209.675 %, +272.592 %] | **sí** | 0.398236 | 0.28422 |

### Contrastes cara a cara (margen positivo = gana el códec)

| contraste | bytes códec | bytes rival | margen PPL a favor del códec | IC 95 % Bonferroni | σ_d | semianchura | veredicto |
|---|---:|---:|---:|---|---:|---:|---|
| H1_codec5_vs_kqeq5 | 87211264 | 87211264 | +0.932 % | [+0.553 %, +1.312 %] | 0.01820 | 0.248 % | gana el códec |
| H1b_codec5_vs_q5k | 87211264 | 93592576 | -0.427 % | [-0.738 %, -0.115 %] | 0.01578 | 0.215 % | gana el k-quant |
| H2_codec4_vs_kqeq4 | 70194432 | 70194432 | +1.638 % | [+0.941 %, +2.340 %] | 0.03457 | 0.472 % | gana el códec |
| H2b_codec4_vs_q4k | 70194432 | 76575744 | -2.137 % | [-2.805 %, -1.466 %] | 0.02843 | 0.388 % | gana el k-quant |
| H2c_codec4_vs_int4g128 | 70194432 | 70726208 | +4.084 % | [+3.237 %, +4.939 %] | 0.03215 | 0.439 % | gana el códec |
| H3_codec3_vs_kqeq3 | 53177600 | 53177600 | +13.870 % | [+11.973 %, +15.798 %] | 0.06696 | 0.916 % | gana el códec |
| H3b_codec3_vs_q3k | 53177600 | 58495360 | +0.988 % | [-0.478 %, +2.475 %] | 0.05419 | 0.741 % | no resuelto |
| codec2_vs_kqeq2 | 36160768 | 36160768 | +85.662 % | [+72.605 %, +99.707 %] | 0.18228 | 2.513 % | gana el códec |
| codec2_vs_q2k | 36160768 | 44669184 | +0.154 % | [-2.872 %, +3.274 %] | 0.12187 | 1.673 % | no resuelto |

### Curvas tasa–perplejidad

**codec** — pendiente -0.18870 en log PPL por bit

| brazo | bits/peso | PPL |
|---|---:|---:|
| codec2 | 2.12500 | 40.605993 |
| codec3 | 3.12500 | 25.669133 |
| codec4 | 4.12500 | 23.179448 |
| codec5 | 5.12500 | 22.397142 |

**kqeq** — pendiente -0.38291 en log PPL por bit

| brazo | bits/peso | PPL |
|---|---:|---:|
| kqeq2 | 2.12500 | 75.390015 |
| kqeq3 | 3.12500 | 29.229314 |
| kqeq4 | 4.12500 | 23.559109 |
| kqeq5 | 5.12500 | 22.605848 |

**kquant_real** — pendiente -0.13350 en log PPL por bit

| brazo | bits/peso | PPL |
|---|---:|---:|
| q2k | 2.62500 | 40.668562 |
| q3k | 3.43750 | 25.922772 |
| q4k | 4.50000 | 22.684018 |
| q5k | 5.50000 | 22.301455 |
| q6k | 6.56250 | 22.132969 |

### Equivalencia en bits (¿cuántos bits de k-quant compra el códec?)

| brazo del códec | bits | PPL | bits equivalentes de kq-igual-bytes | ahorro | bits equivalentes de Qx_K real | ahorro | ¿extrapolado? |
|---|---:|---:|---:|---:|---:|---:|:--:|
| codec2 | 2.12500 | 40.605993 | 2.7780 | +0.6530 | 2.6278 | +0.5028 | kq:False Qx:False |
| codec3 | 3.12500 | 25.669133 | 3.7273 | +0.6023 | 3.5158 | +0.3908 | kq:False Qx:False |
| codec4 | 4.12500 | 23.179448 | 4.5183 | +0.3933 | 4.3280 | +0.2030 | kq:False Qx:False |
| codec5 | 5.12500 | 22.397142 | 5.3496 | +0.2246 | 5.2483 | +0.1233 | kq:True Qx:False |

### H3 — diferencia de diferencias

| comparación | margen en la tasa baja | margen en la tasa alta | DiD (log) | IC 95 % Bonferroni | ¿crece al bajar la tasa? |
|---|---:|---:|---:|---|:--:|
| margen_b3_menos_margen_b5 | +13.870 % | +0.932 % | +0.120608 | [+0.108540, +0.132391] | **sí** |
| margen_b2_menos_margen_b5 | +85.662 % | +0.932 % | +0.609484 | [+0.565154, +0.650334] | **sí** |
| margen_b2_menos_margen_b4 | +85.662 % | +1.638 % | +0.602513 | [+0.557674, +0.643612] | **sí** |
| margen_b3_menos_margen_b4 | +13.870 % | +1.638 % | +0.113636 | [+0.100809, +0.126297] | **sí** |

### Frobenius vs perplejidad, a bytes idénticos

| b | bytes | err. Frobenius códec | err. Frobenius kq-eq | gana en pesos | PPL códec | PPL kq-eq | gana en PPL | ¿coincide el orden? |
|---:|---:|---:|---:|---|---:|---:|---|:--:|
| 2 | 36160768 | 0.295707 | 0.398236 | codec | 40.605993 | 75.390015 | codec | sí |
| 3 | 53177600 | 0.152320 | 0.202903 | codec | 25.669133 | 29.229314 | codec | sí |
| 4 | 70194432 | 0.077591 | 0.101724 | codec | 23.179448 | 23.559109 | codec | sí |
| 5 | 87211264 | 0.039413 | 0.051048 | codec | 22.397142 | 22.605848 | codec | sí |

Correlación de rangos (Spearman) entre error de Frobenius y perplejidad sobre los 14 brazos cuantizados: **0.9956**. Pares discordantes: **1 de 91**.

| brazo A | brazo B | Frobenius A | Frobenius B | PPL A | PPL B |
|---|---|---:|---:|---:|---:|
| codec2 | q2k | 0.295707 | 0.289510 | 40.605993 | 40.668562 |

### Potencia alcanzada por contraste

| contraste | σ_d | corr. ventana a ventana | reducción por emparejar | semianchura IC | n para resolver 1 % | ¿resoluble al 1 % con 512? |
|---|---:|---:|---:|---:|---:|:--:|
| codec5_vs_control | 0.01349 | 0.999445 | 42.4 | 0.184 % | 29 | sí |
| q5k_vs_control | 0.01327 | 0.999462 | 43.1 | 0.181 % | 28 | sí |
| q6k_vs_control | 0.01033 | 0.999675 | 55.3 | 0.141 % | 17 | sí |
| int4g128_vs_control | 0.02621 | 0.998016 | 22.0 | 0.358 % | 106 | sí |
| codec4_vs_control | 0.02233 | 0.998527 | 25.7 | 0.305 % | 77 | sí |
| q4k_vs_control | 0.02173 | 0.998582 | 26.4 | 0.296 % | 73 | sí |
| codec3_vs_control | 0.04244 | 0.995325 | 13.7 | 0.580 % | 278 | sí |
| q3k_vs_control | 0.04342 | 0.995165 | 13.4 | 0.593 % | 291 | sí |
| codec2_vs_control | 0.09363 | 0.979462 | 6.4 | 1.283 % | 1352 | **NO** |
| q2k_vs_control | 0.11327 | 0.979811 | 5.5 | 1.554 % | 1979 | **NO** |
| kqeq5_vs_control | 0.01610 | 0.999216 | 35.6 | 0.219 % | 40 | sí |
| kqeq4_vs_control | 0.02845 | 0.997645 | 20.3 | 0.388 % | 125 | sí |
| kqeq3_vs_control | 0.06607 | 0.990470 | 9.0 | 0.904 % | 674 | **NO** |
| kqeq2_vs_control | 0.19524 | 0.960517 | 3.5 | 2.694 % | 5878 | **NO** |
| H1_codec5_vs_kqeq5 | 0.01820 | 0.998997 | 31.5 | 0.248 % | 52 | sí |
| H1b_codec5_vs_q5k | 0.01578 | 0.999241 | 36.3 | 0.215 % | 39 | sí |
| H2_codec4_vs_kqeq4 | 0.03457 | 0.996441 | 16.7 | 0.472 % | 185 | sí |
| H2b_codec4_vs_q4k | 0.02843 | 0.997572 | 20.3 | 0.388 % | 125 | sí |
| H2c_codec4_vs_int4g128 | 0.03215 | 0.996923 | 18.0 | 0.439 % | 160 | sí |
| H3_codec3_vs_kqeq3 | 0.06696 | 0.988540 | 9.0 | 0.916 % | 692 | **NO** |
| H3b_codec3_vs_q3k | 0.05419 | 0.991674 | 11.0 | 0.741 % | 453 | sí |
| codec2_vs_kqeq2 | 0.18228 | 0.954644 | 3.9 | 2.513 % | 5123 | **NO** |
| codec2_vs_q2k | 0.12187 | 0.967392 | 5.3 | 1.673 % | 2290 | **NO** |
