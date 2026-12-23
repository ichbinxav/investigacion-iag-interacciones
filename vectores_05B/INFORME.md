# ¿Cuantizar vectores mejora el códec actual a 2–3 bits con los mismos bytes?

22-12-2026 · Qwen2.5-0.5B-Instruct · vocabulario sin comprimir en todos los brazos · protocolo y código firmados antes del examen (`SHA256SUMS`)

## Respuesta
**Cambiar a AQLM o a la red E8 de QuIP#: no, con lo probado aquí. Dar más estados a la rejilla que ya tenemos: sí.**
Pasar de 4 a 64 estados con una tabla de valores mejor, sin un byte más por matriz, baja la perplejidad un **23,9 % a 2 bits** y un **4,3 % a 3 bits**. Con 256 estados, un 32,3 % y un 6,1 %. A 2 bits el modelo sigue muy dañado; a 3 bits queda un 22–25 % peor que el original.

## Examen: modelo entero, 512 ventanas de `dev` (152–663)
Bytes de las 168 matrices más las normas y sesgos de los bloques.

| Brazo | Bytes | Perplejidad | Frente al original | Frente al códec, mismos bits (IC 95 %) | Ventanas que mejoran |
|---|---:|---:|---:|---:|---:|
| Original BF16 | 715.794.432 | 23,86 | – | – | – |
| Códec actual, 2 bits | 95.680.512 | 112,08 | +370 % | – | – |
| Rejilla de 64 estados | 95.680.512 | 85,32 | +258 % | **−23,9 %** [−27,1, −20,6] | 483/512 |
| Rejilla de 256 estados | 95.680.512 | 75,89 | +218 % | −32,3 % [−34,3, −30,8] | 507/512 |
| Mixto (AQLM en q y o, 256 estados en el resto) | 95.471.616 | 77,66 | +225 % | −30,7 % [−32,9, −29,1] | 508/512 |
| AQLM 2×256 | 91.205.631 | 172,93 | +625 % | **+54,3 %** [+47,5, +61,4] | 22/512 |
| Códec actual, 3 bits | 140.408.832 | 31,09 | +30,3 % | – | – |
| Rejilla de 64 estados | 140.408.832 | 29,76 | +24,7 % | **−4,3 %** [−4,9, −3,7] | 370/512 |
| Rejilla de 256 estados | 140.408.832 | 29,20 | +22,4 % | −6,1 % [−6,6, −5,5] | 433/512 |
| Mixto | 140.396.544 | 29,74 | +24,6 % | −4,3 % [−4,9, −3,8] | 382/512 |

- Contrastes principales, en negrita. A 2 bits, 64 estados queda respaldado y útil (≥5 %). A 3 bits queda **respaldado, pero no llega al 5 %** que fijé como útil. AQLM a 2 bits fracasa.
- 256 frente a 64 estados: −11,1 % a 2 bits y −1,9 % a 3 bits (secundario).
- Mixto no mejora a 256 estados en ninguno de los dos presupuestos.
- Sin corrección por comparaciones múltiples. Remuestreando bloques de 8 ventanas seguidas, las conclusiones no cambian.
- No se cuentan las cabeceras por tesela del archivo (iguales para las rejillas y el códec) ni la tabla universal de la rejilla, una por archivo: 512 B a 1 KB con 64 estados y 2 a 4 KB con 256 (FP16).

## Fase 1: seis matrices
Error ponderado tr(E H Eᵀ) con activaciones reservadas, dividido por el del códec actual con su igualación por columnas. Media geométrica; menos de 1 es mejor. Sin compensación entre columnas.

| Método | 2 bits | 3 bits | ¿Pasa? |
|---|---:|---:|---|
| Códec actual | 1 | 1 | referencia |
| 4 estados, tabla aprendida | 0,96 | 0,96 | no |
| 64 estados, tabla del códec | 0,95 | 0,92 | no |
| 16 estados, tabla aprendida | 0,87 | 0,85 | sí |
| **64 estados, tabla aprendida** | **0,83** | **0,83** | sí |
| 256 estados, tabla aprendida | 0,82 | 0,81 | sí |
| E8P en el contenedor del códec | 1,06 | 1,26 | no |
| QuIP# (Hadamard doble, una escala) + igualación; 6–4 % menos bytes | 1,37 | 1,77 | no |
| AQLM dentro del presupuesto (v_proj compartido entre 24 capas) | 0,70 | 0,84 | 2 bits sí; 3 bits no: empeora en dos MLP (+10 %, +7 %) |

La ventaja de AQLM viene sobre todo de q_proj del bloque 0 (0,23 a 2 bits). Los bytes exactos y los errores de cada matriz están en `out/fase1.jsonl`; `resumen1.py` los tabula.

**Los diccionarios en un modelo pequeño.** En v_proj (114.688 pesos), dos diccionarios propios suben de 30.464 a 37.120 bytes: no caben. Compartidos entre 24 capas ocupan 29.269 y sí caben, pero el error ponderado pasa de 0,038 a 0,050.

## Por qué
1. **El códec ya está cerca de E8.** Con ruido gaussiano a 2 bits, el error es 0,0876 para el códec, 0,0912 para E8P, 0,0725 con 64 estados y 0,0700 con 256. El límite teórico es 0,0625. A 3 bits: 0,0232, 0,0295, 0,0186 y 0,0185; límite 0,0156.
2. **Hacen falta las dos cosas, estados y tabla.** Más estados con la tabla actual ganan solo un 5–8 % de error; la tabla nueva con 4 estados, un 4 %; juntas, un 17 %.
3. **AQLM engaña a la medida por matriz.** Su error ponderado era menor y la perplejidad fue mucho peor. En algunos `down_proj` (bloques 2, 3 y 21) hay columnas con activaciones 10⁵–10⁶ veces mayores que la mediana, y AQLM gasta ahí sus códigos. Diagnóstico posterior con 64 ventanas de `cal` y solo unos bloques comprimidos: en los MLP 1–2, AQLM da 34,5; recortando esos pesos, 33,1; el códec, 31,8. El recorte explica una parte, no todo. En q_proj y o_proj los métodos casi empatan.

**Consecuencia:** el error ponderado por matriz no basta para elegir entre familias de métodos distintas. Hay que confirmar con perplejidad.

## Con ajuste entre columnas (4 matrices, solo error ponderado, sin perplejidad)
Marco BlockLDLQ de QuIP#, con Hadamard doble y una escala por matriz: 2,0 y 3,0 bits por peso, menos bytes que el códec. Razón frente al códec actual sin ajuste:

| Método | 2 bits | 3 bits |
|---|---:|---:|
| Rejilla actual de 4 estados + ajuste (control) | 0,35 | 0,37 |
| **64 estados + ajuste (estilo QTIP)** | **0,27** | **0,26** |
| E8P + ajuste (QuIP#) | 0,51 | 0,61 |
| AQLM + H completa (en v_proj se pasa de bytes) | 0,33 | 0,48 |

El ajuste reduce este error mucho más que cambiar de códec, y los 64 estados siguen aportando encima: −23 % a 2 bits y −31 % a 3 bits. Es una señal para combinar las dos cosas, **no una mejora de perplejidad medida**.

## Coste de descodificar
| Método | Por peso | Tabla |
|---|---|---|
| Códec actual | 1 consulta, 1 producto, ventana de bits; más Hadamard (7 sumas) | 16 / 32 valores |
| 64 estados | **lo mismo** | 256 / 512 valores |
| 256 estados | lo mismo | 1.024 / 2.048 valores |
| E8P | 1/8 de consulta, signos y desplazamiento; más Hadamard | 256 × 8 valores |
| AQLM | b/8 consultas y b sumas; sin Hadamard | b × 256 × 8 por matriz |

Prueba en este Mac, un hilo, código sin optimizar: 4, 64 y 256 estados tardan lo mismo, 1,3–1,6 ns por peso; AQLM, 0,2; el Hadamard, común al códec y las rejillas, 4,6–5,0. Supone guardar los mismos bits en otro orden. El coste extra está en **codificar**, una sola vez: para las 168 matrices, 22 s el códec, 76 s con 64 estados y 237 s con 256 a 2 bits (23, 100 y 402 s a 3 bits; 3 hilos, máquina compartida). AQLM tardó 1.928 s a 2 bits.

## Qué es fiel a los artículos y qué es aproximación mía
- **E8P:** los 227 vectores base son los descritos en QuIP#. Los 29 de relleno los elegí yo. A 3 bits, E8P más E8 de 1 bit, como el artículo; el signo del relleno y la escala son míos.
- **AQLM:** diccionarios sumados, inicio por k-medias residual y búsqueda en haz. Cambio Adam por mínimos cuadrados. **No hago su ajuste fino por bloque**, que es parte importante del método. En el modelo entero usé 10 iteraciones y haz 8, y dejé sin gastar un 4,7 % de los bytes.
- **Rejilla:** es la idea de QTIP con otra conexión: entra 1 bit por paso, no 2 o 3. Con 64 estados y ruido gaussiano da menos error que la conexión de QTIP en mi prueba (0,0725 frente a 0,0775). QTIP usa 2¹⁶ estados y publica 0,069–0,071.

**Cifras publicadas, de modelos mucho mayores.** Llama 2 7B a 2 bits, WikiText-2: QTIP 5,86, AQLM 6,14, QuIP# 6,19, todos con ajuste fino. Sin él, QTIP 6,82 y QuIP# 8,22. No encontré cifras publicadas para un modelo de 0,5B.
Fuentes: [AQLM](https://arxiv.org/html/2401.06118), [QuIP#](https://arxiv.org/html/2402.04396), [QTIP](https://arxiv.org/html/2406.11235).

## Qué NO queda respaldado
- Que AQLM o QuIP# sean peores en general. Aquí pierden mis versiones, sin ajuste fino y en un modelo de 0,5B.
- Que 64 estados más compensación mejore la perplejidad: solo hay error ponderado en 4 matrices.
- Que se cumpla el objetivo de menos del 2 %, o que se gane a IQ3 o a un control fuerte de 4 bits. No se compararon.
- Que la mejora se mantenga con reparto de bits por capas, en 4 bits, en otros idiomas, en otro modelo o con el vocabulario comprimido.
- Una velocidad real de inferencia. La prueba de descodificado es sintética.

## Ejecución e incidencias
- Todo en CPU, float32. No usé la GPU.
- La primera captura de activaciones falló por disco lleno; borré mi archivo roto y la repetí por capas.
- Antes del límite de 1,5 GB, la primera captura llegó a 3,2 GB. Después lo superé en cuatro procesos: tres pruebas cortas (hasta 2,2 GB) y un brazo del examen (1,61 GB).
- El control sin recorte ni Hadamard de la fase 1 se añadió tras ver la primera matriz. No cambia la conclusión.
- El diagnóstico de AQLM es posterior al examen y no reabrió `dev`.
- La reimplementación del códec coincide byte a byte en 3.999 de 4.000 grupos a 2 y a 3 bits; en el otro cambia solo la escala. Los pesos de las rejillas de 64 y 256 estados se recuperan desde sus bytes en 2 matrices con diferencia menor de 10⁻⁶.

## Recomendación
Cambiar la rejilla del códec a 64 estados con la tabla aprendida y repetir con ella la compensación de error y el reparto de bits. 256 estados es una opción si el tiempo de codificar no importa. Dejaría AQLM y E8P.
