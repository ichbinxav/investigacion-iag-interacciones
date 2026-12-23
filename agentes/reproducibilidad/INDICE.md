# Índice de las pruebas

Órdenes desde la carpeta raíz de las pruebas (R). `python` es el del entorno wave2, con `OMP_NUM_THREADS=2`. Prefijos: R = esta carpeta raíz; C = carpeta de la campaña en Documents; S = carpeta temporal, que se borra; M = `agentes/reproducibilidad`; D = Descargas; RED = internet.

## combinado_05B (auditoría: 63)

- **Pregunta:** En el 0,5B, ¿se suman la mejora del vocabulario y la de las capas al mismo tamaño?
- **Resultado publicado:** Sí, con algo de solape. A 173,7 MB la perplejidad baja un 21,0 % [20,2; 21,7] frente al reparto actual, pero queda un 55 % peor que GPTQ oficial (459 MB) y un 87 % peor que el original.
- **Repetir el análisis (CPU, segundos):** `python -I agentes/reproducibilidad/repite.py --rescate combinado`
- **Al repetirlo:** combinado: IDENTICO.
- **Medir otra vez (modelo y GPU; no se ha hecho):** `zsh combinado_05B/lanzar.sh`
- **Datos para medir otra vez:** `C:work/mac_campaign/model/model.safetensors` (en disco); `R:combinado_05B/examen.en.pkl` (en disco); `R:combinado_05B/noticias.zh.pkl` (en disco); `R:intercambios_05B/resultados.jsonl` (en disco); `S:codec/weights.py` (solo en la carpeta temporal, con copia en rescate/); `S:cabeza/lib/codec.py` (solo en la carpeta temporal, con copia en rescate/).

## compensacion_05B (auditoría: 67)

- **Pregunta:** ¿Compensar el error al cuantizar mejora el códec y gana a GPTQ y AWQ?
- **Resultado publicado:** Sí en la ventana de WikiText: −12,8 % a 3 bits y −3,0 % a 4 bits frente al mismo códec sin compensar; −13,3 % frente a GPTQ oficial de 4 bits.
- **Repetir el análisis (CPU, segundos):** `python -I agentes/reproducibilidad/repite.py --rescate compensacion compensacion_posterior`
- **Al repetirlo:** compensacion: IDENTICO; compensacion_posterior: IDENTICO.
- **Medir otra vez (modelo y GPU; no se ha hecho):** `zsh compensacion_05B/corre.sh codec2 comp2 ... (19 brazos)`
- **Datos para medir otra vez:** `C:work/mac_campaign/model/model.safetensors` (en disco); `C:work/mac_campaign/data` (en disco); `S:compensacion/lib` (solo en la carpeta temporal); `S:codec/weights.py` (solo en la carpeta temporal, con copia en rescate/).

## compensacion_05B/textos_nuevos (auditoría: 68, 70)

- **Pregunta:** ¿Se mantiene con textos nuevos en tres idiomas y con 64 estados?
- **Resultado publicado:** Calibrando en tres idiomas: +2,05 % de perplejidad a 4 bits y +8,1 % a 3 bits (GPTQ propio de 4 bits: +7,3 %). Calibrando solo con WikiText empeora mucho en español y chino. «Tres bits contra cuatro» con el método de 4 estados: no cumple.
- **Repetir el análisis (CPU, segundos):** `python -I agentes/reproducibilidad/repite.py --rescate nuevos_1 nuevos_64 nuevos_f nuevos_r`
- **Al repetirlo:** nuevos_1: IDENTICO; nuevos_64: SIN PUBLICADO; nuevos_f: IDENTICO; nuevos_r: IDENTICO.
- **Medir otra vez (modelo y GPU; no se ha hecho):** `zsh compensacion_05B/textos_nuevos/corre.sh; corre64.sh; corre_f.sh; corre_r.sh`
- **Datos para medir otra vez:** `C:work/mac_campaign/model/model.safetensors` (en disco); `R:compensacion_05B/textos_nuevos/textos.json` (en disco); `R:compensacion_05B/estados64` (en disco); `S:compensacion/lib` (solo en la carpeta temporal); `S:codec/weights.py` (solo en la carpeta temporal, con copia en rescate/).

## exl3_05B (auditoría: 71)

- **Pregunta:** ¿Nuestro método gana al formato público EXL3 con los mismos bits?
- **Resultado publicado:** NO GANAMOS. Error KL nuestro/EXL3: 0,969 [0,953; 0,986] a 3 bits y 1,007 [0,986; 1,029] a 4 bits; el umbral era 0,87.
- **Repetir el análisis (CPU, segundos):** `python -I agentes/reproducibilidad/repite.py --rescate exl3 exl3_verifica`
- **Al repetirlo:** exl3: IDENTICO; exl3_verifica: IDENTICO.
- **Medir otra vez (modelo y GPU; no se ha hecho):** `zsh exl3_05B/corre_x.sh`
- **Datos para medir otra vez:** `C:work/mac_campaign/model/model.safetensors` (en disco); `R:exl3_05B/ids_cal.npy` (en disco); `R:exl3_05B/textos.json` (en disco); `S:compensacion/lib` (solo en la carpeta temporal); `RED: modelos EXL3 de 3 y 4 bits (revisiones e28f3a38 y 7009334d)` (hay que leerlo de internet).

## intercambios_05B (auditoría: 52, 56)

- **Pregunta:** ¿Elegir cambios de bits midiendo el conjunto mejora a sumar efectos sueltos?
- **Resultado publicado:** No aquí: −0,2 % [−0,5; +0,1]. Mover los bits sí ayuda: −10,2 % [−11,2; −9,2].
- **Repetir el análisis (CPU, segundos):** `python -I agentes/reproducibilidad/independiente.py`
- **Nota:** El análisis va dentro del programa que usa el modelo. Se ha rehecho en independiente.py: intervalos y elección de los 12 conjuntos, iguales.
- **Medir otra vez (modelo y GPU; no se ha hecho):** `python -I intercambios_05B/intercambio.py --previas intercambios_05B/sondas_paso_bloque_b3_m15.jsonl`
- **Datos para medir otra vez:** `C:work/mac_campaign/model/model.safetensors` (en disco); `C:work/mac_campaign/data` (en disco); `R:intercambios_05B/sondas_paso_bloque_b3_m15.jsonl` (en disco); `S:codec/weights.py` (solo en la carpeta temporal, con copia en rescate/).

## rondas_05B (auditoría: 69)

- **Pregunta:** ¿Repetir la búsqueda en varias rondas mejora a una sola pasada?
- **Resultado publicado:** Sí, poco: −2,4 % [−2,8; −2,1] frente a una pasada medida y −3,3 % frente al sencillo. Sigue un 80 % peor que el original.
- **Repetir el análisis (CPU, segundos):** `python -I agentes/reproducibilidad/repite.py --rescate rondas_resumen rondas_posterior`
- **Al repetirlo:** rondas_resumen: SIN PUBLICADO; rondas_posterior: SIN PUBLICADO.
- **Medir otra vez (modelo y GPU; no se ha hecho):** `zsh rondas_05B/cadena.sh; zsh rondas_05B/cierre.sh`
- **Datos para medir otra vez:** `C:work/mac_campaign/model/model.safetensors` (en disco); `C:work/mac_campaign/data` (en disco); `R:rondas_05B/ventanas.npz` (en disco); `R:intercambios_05B/resultados.jsonl` (en disco); `S:cabeza/lib/codec.py` (solo en la carpeta temporal, con copia en rescate/); `S:codec/weights.py` (solo en la carpeta temporal, con copia en rescate/).

## vectores_05B (auditoría: 68)

- **Pregunta:** ¿Una rejilla con más estados o vectores (QuIP#, AQLM) mejora al códec con los mismos bytes?
- **Resultado publicado:** La rejilla de 64 estados: −23,9 % a 2 bits y −4,3 % a 3 bits. AQLM con menos bytes: +54 %, peor.
- **Repetir el análisis (CPU, segundos):** `python -I agentes/reproducibilidad/repite.py --rescate vectores_examen vectores_fase1 vectores_diag`
- **Al repetirlo:** vectores_examen: IDENTICO; vectores_fase1: SIN PUBLICADO; vectores_diag: SIN PUBLICADO.
- **Medir otra vez (modelo y GPU; no se ha hecho):** `zsh vectores_05B/cola1.sh; cola2.sh; cola3.sh; cola4.sh`
- **Datos para medir otra vez:** `C:work/mac_campaign/model/model.safetensors` (en disco); `C:work/mac_campaign/data` (en disco); `R:vectores_05B/datos/tablas.npz` (en disco); `R:vectores_05B/datos/diag.npz` (en disco); `R:vectores_05B/captura.py` (FALTA).

## wl27_prueba (auditoría: 61)

- **Pregunta:** ¿La salida WL27 del 7B conserva la calidad en textos nuevos de seis idiomas, y qué ahorra?
- **Resultado publicado:** Inglés +0,41 % [+0,35; +0,47]. No gana a Q5_K: empata en inglés y es peor en español, coreano, árabe e hindi. Ahorra 738 MB; la velocidad no mejora de forma clara.
- **Repetir el análisis (CPU, segundos):** `python -I agentes/reproducibilidad/repite.py --rescate wl27`
- **Al repetirlo:** wl27: IDENTICO.
- **Medir otra vez (modelo y GPU; no se ha hecho):** `python -I wl27_prueba/evalua.py wl27_prueba/nuevos.npy SALIDA.npz ZIP_WL27 PKG`
- **Datos para medir otra vez:** `R:wl27_prueba/nuevos.npy` (en disco); `D:WeightLab_27_Qwen_GPTQ_Salida.zip` (en disco); `S:wl27/pkg` (solo en la carpeta temporal); `RED: Qwen2.5-7B-Instruct-GPTQ-Int4 (revision e9c932ac, por rangos)` (hay que leerlo de internet).

## wl28_salida (auditoría: 64, 65, 66)

- **Pregunta:** ¿La nueva salida WL28 de 337 y 330 MB es más fiel que Q5_K, y fuera de los idiomas calibrados?
- **Resultado publicado:** Sí en KL: 0,64 y 0,71 milésimas frente a 4,29 de Q5_K. En perplejidad, +0,01 %. Fuera de los idiomas calibrados pierde en KL frente a Q5 con matriz y Q6.
- **Repetir el análisis (CPU, segundos):** `python -I agentes/reproducibilidad/repite.py --rescate wl28_examen wl28_desarrollo1 wl28_desarrollo2 wl28_desarrollo3`
- **Al repetirlo:** wl28_examen: IDENTICO; wl28_desarrollo1: IDENTICO; wl28_desarrollo2: IDENTICO; wl28_desarrollo3: IDENTICO.
- **Medir otra vez (modelo y GPU; no se ha hecho):** `python -I wl28_salida/medir3.py wl28_salida/examen_estados.npy wl28_salida/examen.npy wl28_salida/examen.json SALIDA.npz mps wl28_salida/mix_337.bin wl28_salida/mix_330.bin`
- **Datos para medir otra vez:** `R:wl28_salida/examen_estados.npy` (en disco); `R:wl28_salida/examen.npy` (en disco); `R:wl28_salida/mix_337.bin` (en disco); `R:wl28_salida/mix_330.bin` (en disco); `RED: Qwen2.5-7B-Instruct-GPTQ-Int4 (revision e9c932ac, por rangos)` (hay que leerlo de internet).

## votos_cifar10h (auditoría: 59)

- **Pregunta:** ¿Cuántos encargos de etiquetado se pueden cancelar sin cambiar ninguna decisión?
- **Resultado publicado:** Con 5 rondas iguales, 18 de 2.571 (0,7 %; 21 de media al azar). Con 50 rondas eligiendo, 136 (5,3 %). Los 203 encargos anunciados no aparecen. Es una simulación.
- **Repetir el análisis (CPU, segundos):** `python -I agentes/reproducibilidad/repite.py --rescate votos votos_rondas votos_eligiendo votos_unoauno votos_tandas votos_dificiles`
- **Al repetirlo:** votos: IDENTICO; votos_rondas: IDENTICO; votos_eligiendo: IDENTICO; votos_unoauno: IDENTICO; votos_tandas: IDENTICO; votos_dificiles: IDENTICO.
- **Nota:** Faltaba el programa que convierte el CSV público en votos.npz. Rehecho en independiente.py: resultado idéntico.
- **Medir otra vez (modelo y GPU; no se ha hecho):** `Es solo CPU: las mismas órdenes`
- **Datos para medir otra vez:** `S:cifar10h/votos.npz` (solo en la carpeta temporal, con copia en rescate/); `M:rescate/cifar10h/votos.npz` (en disco).

## tres_ideas (auditoría: 62)

- **Pregunta:** ¿Qué filas conviene proteger, y son correctas las tres ideas matemáticas?
- **Resultado publicado:** Sintético: óptimo en 77 de 80, frente a 30 de 80 de la elección individual. Con datos reales, 37 % menos error que Q5_K a 308 MB [−56; −13], con solo 240 predicciones.
- **Repetir el análisis (CPU, segundos):** `python -I agentes/reproducibilidad/repite.py --rescate ideas_sintetico ideas_codigos`
- **Al repetirlo:** ideas_sintetico: SIN PUBLICADO; ideas_codigos: SIN PUBLICADO.
- **Nota:** refute_abcd.py se ejecuta por tramos con refuta_tramos.py (13 tramos, todos acaban).
- **Medir otra vez (modelo y GPU; no se ha hecho):** `python -I tres_ideas/logits.py ESTADOS LOGITS.npz; después rapida.py LOGITS TOKENS K`
- **Datos para medir otra vez:** `R:wl27_prueba/valida_estados.npy` (en disco); `R:wl27_prueba/valida.npy` (en disco); `R:tres_ideas/logits.npz` (FALTA); `RED: Qwen2.5-7B-Instruct-GPTQ-Int4 (revision e9c932ac, por rangos)` (hay que leerlo de internet).

## campana_4bits (auditoría: 54)

- **Pregunta:** ¿Cuánto empeora el códec a 2,5 bits frente a 4?
- **Resultado publicado:** +276,7 % de perplejidad [+267,7; +285,9]. A 4 bits ya pierde un 17,5 % frente al original y a 4,25 bits un 12,0 %.
- **Repetir el análisis (CPU, segundos):** `python -I agentes/reproducibilidad/repite.py --rescate cuatro_bits_bytes cuatro_bits_curva cuatro_bits_curva_sin435 cuatro_bits_potencia`
- **Al repetirlo:** cuatro_bits_bytes: IDENTICO; cuatro_bits_curva: FALLA; cuatro_bits_curva_sin435: SIN PUBLICADO; cuatro_bits_potencia: SIN PUBLICADO.
- **Medir otra vez (modelo y GPU; no se ha hecho):** `zsh campana_4bits/work/correr.sh test 2.5 15`
- **Datos para medir otra vez:** `C:work/mac_campaign/model/model.safetensors` (en disco); `C:work/mac_campaign/data` (en disco); `C:outputs/Benchmarks/Mac_Qwen/WeightLab_barrido/run_model.py` (en disco); `S:sensibilidad/shapes.json` (solo en la carpeta temporal, con copia en rescate/).

## codec_contra_estandar (auditoría: 57)

- **Pregunta:** ¿El códec gana a los formatos habituales de llama.cpp en la tabla del vocabulario?
- **Resultado publicado:** A bytes iguales, sí frente a k-quant. Frente a Q4_K real (4,5 bits contra 4,125) gana Q4_K: +2,2 % frente a +4,4 %. A 5 bits el códec queda en +0,91 % y Q5_K, con más bytes, en +0,48 %.
- **Repetir el análisis (CPU, segundos):** `python -I agentes/reproducibilidad/repite.py --rescate estandar estandar_tablas`
- **Al repetirlo:** estandar: IDENTICO; estandar_tablas: IDENTICO.
- **Medir otra vez (modelo y GPU; no se ha hecho):** `zsh SCRATCH/decisivo/todo.sh SCRATCH/decisivo/ventanas/test_n512_L256.npz`
- **Datos para medir otra vez:** `C:work/mac_campaign/model/model.safetensors` (en disco); `S:decisivo/ejecuciones` (solo en la carpeta temporal, con copia en rescate/); `S:decisivo/banco/stats.py` (solo en la carpeta temporal, con copia en rescate/); `S:decisivo/ventanas/test_n512_L256.npz` (solo en la carpeta temporal, con copia en rescate/); `S:decisivo/correr.py` (solo en la carpeta temporal, con copia en rescate/).

## resultados_vocabulario_05B (auditoría: 51)

- **Pregunta:** ¿Cuántos bits necesita la tabla del vocabulario?
- **Resultado publicado:** Para perder menos del 1 % hacen falta 6 bits (+0,44 % en test); a 4 bits, +4,6 %. A 6 bits la rejilla ya no mejora al redondeo simple.
- **Repetir el análisis (CPU, segundos):** `python -I agentes/reproducibilidad/repite.py --rescate vocab_rejilla vocab_proteccion vocab_curva`
- **Al repetirlo:** vocab_rejilla: IDENTICO; vocab_proteccion: IDENTICO; vocab_curva: IDENTICO.
- **Medir otra vez (modelo y GPU; no se ha hecho):** `python -I resultados_vocabulario_05B/banco.py (banco2.py, banco3.py) con cfg_grid.json y cfg_prot.json`
- **Datos para medir otra vez:** `C:work/mac_campaign/model/model.safetensors` (en disco); `S:cabeza/lib` (solo en la carpeta temporal, con copia en rescate/); `S:cabeza/cfg_grid.json` (solo en la carpeta temporal, con copia en rescate/); `S:cabeza/data` (solo en la carpeta temporal); `S:cabeza/analiza.py` (solo en la carpeta temporal, con copia en rescate/).

## politicas_contexto (auditoría: 53)

- **Pregunta:** ¿Qué forma de recortar el contexto acierta más?
- **Resultado publicado:** En 350 preguntas la respuesta aparece 92 veces con el contexto completo, 147 con la política I y 145 con la C. Las políticas que eligen la evidencia ya marcada ganan; las que la buscan (BM25, TF-IDF) apenas pasan de 98–120.
- **Repetir el análisis (CPU, segundos):** `python -I agentes/reproducibilidad/repite.py --rescate politicas_350 politicas_300 politicas_cruce politicas_cobertura politicas_rescore politicas_perdidasE politicas_contdiff politicas_verif2 politicas_planes politicas_verif politicas_lote`
- **Al repetirlo:** politicas_350: IDENTICO; politicas_300: IDENTICO; politicas_cruce: IDENTICO; politicas_cobertura: SIN PUBLICADO; politicas_rescore: SIN PUBLICADO; politicas_perdidasE: SIN PUBLICADO; politicas_contdiff: SIN PUBLICADO; politicas_verif2: SIN PUBLICADO; politicas_planes: SIN PUBLICADO; politicas_verif: SIN PUBLICADO; politicas_lote: SIN PUBLICADO.
- **Medir otra vez (modelo y GPU; no se ha hecho):** `python -I politicas_contexto/runner2.py`
- **Datos para medir otra vez:** `C:work/mac_campaign/model/model.safetensors` (en disco); `C:work/audit_interacciones/IX_Lanzar/questions.jsonl.gz` (en disco); `C:outputs/Benchmarks/Mac_Qwen/Interacciones/full.jsonl` (en disco); `S:politicas/probe` (solo en la carpeta temporal, con copia en rescate/).
