# IA en móviles y portátiles: qué hay que leer para elegir la palabra siguiente

## Respuesta
- **Lo que se necesita de verdad es la palabra siguiente, no las 151.936 notas** que el modelo calcula para elegirla.
- **En la última capa basta leer el 32,9 % de los bytes** (67,1 % menos que leerla entera en 8 bits) [MEDIDO]. Modelo real de 0,5B: en 2.911 palabras de examen hubo como mucho una distinta.
- **Con riesgo cero el ahorro baja al 40 %** (hay que leer el 60 %). No llegué a mi meta del 50 %.
- **La garantía no abarata: empata con el mejor rival.** «Mirar el resumen y repasar siempre 16 filas» lee lo mismo y no falló en el examen. Lo que se puede vender es saber cuánto riesgo hay, no más ahorro.
- **Solo pesa en modelos diminutos con mucho vocabulario.** Serían cerca del 48 % de los bytes por palabra en Gemma 3 270M, 27 % en Qwen 0.5B y unos pocos por ciento en un modelo de 3B como el de Apple [DEDUCIDO]. Con la capa ya en 4 bits quedan en 22 % y 11 %.
- **No hay certificado para el resto del modelo**, que es donde está el gasto en los modelos medianos y grandes. Ahí no hay un ganador que certificar.
- No he medido energía. Bytes no son vatios.

## 1. Qué decide, qué lee y qué basta
| | |
|---|---|
| Decisión | Una palabra: la más probable, o una al azar con la semilla fijada |
| Lo que lee hoy | Todos los pesos en cada palabra. [MNN-AECS](https://arxiv.org/html/2506.19884v1) (leído con extractor) da de 1 a 3 GB por palabra y sostiene que la memoria es lo que limita |
| Lo que basta en la última capa | Un resumen de cada fila (64 direcciones comunes en 8 bits, el resto en 2 bits, una escala y la norma del error) y unas pocas filas completas |
| Certificado que cabe | **Suficiencia** exacta (tau = 1) o con riesgo (tau aprendido). **Minimalidad** solo entre métodos que usan ese mismo resumen |

## 2. Los dos certificados
Fila i: nota verdadera s_i, nota del resumen a_i, error máximo r_i = ‖e_i‖·‖h‖ (Cauchy-Schwarz: |s_i − a_i| ≤ r_i). Ganador w, con nota M = s_w. Sin empates. **Regla:** abrir filas de mayor a menor V_i = a_i + tau·r_i; parar cuando la mejor nota exacta alcance a la siguiente V.

**Teorema 1: con menos no se puede, dado este resumen (tau = 1) [DEMOSTRADO].**
*Hipótesis:* de una fila sin abrir solo se conocen a_i y la norma de su error, que puede apuntar a cualquier lado; las filas se abren enteras; no se admite ningún error; ninguna fila tiene a_i + r_i = M. Sea B el número de filas i ≠ w con a_i + r_i > M. Entonces todo método correcto abre al menos B filas y la regla abre como mucho B + 1.
1. *Al menos B.* El método debe responder w. Si no abrió una fila i ≠ w con a_i + r_i > M, es compatible con lo leído que su error apunte justo hacia h. Entonces s_i = a_i + r_i > M, y w deja de ser la ganadora. El método no lo distingue y falla.
2. *Acierta.* Al parar, toda fila cerrada tiene s_i ≤ a_i + r_i ≤ mejor nota abierta.
3. *Como mucho B + 1.* Si abre una fila i ≠ w con a_i + r_i < M, la mejor nota hasta entonces era menor que M, así que w seguía cerrada. Pero a_w + r_w ≥ M y se abre en orden descendente: w iba antes. Contradicción. Solo abre esas B filas y quizá w. ∎

*Caso pequeño:* 3.000 problemas de 6 filas contra todos los subconjuntos posibles; 0 incumplimientos y exceso máximo de 1. *Límite:* otro resumen, o abrir trozos de fila, podría necesitar menos. No es un mínimo universal. Es la idea de los algoritmos de umbral de Fagin, conocida.

**Teorema 2: con esto basta, salvo un riesgo conocido [DEMOSTRADO].**
Para cada palabra, t = (M − a_w)/r_w. Para cada respuesta, T = el mayor t de sus palabras. tau = el mayor T de n respuestas de ajuste (acotado en 0).
*Hipótesis:* las n respuestas y la nueva son intercambiables; resumen y direcciones se fijaron con otros datos; el resto del modelo es idéntico y determinista. Entonces P(alguna palabra distinta en toda la respuesta) ≤ 1/(n+1).
1. *Si t ≤ tau, acierta.* V_w = a_w + tau·r_w ≥ M. Mientras w esté cerrada, la mejor nota abierta es menor que M ≤ V_w: la regla no puede parar.
2. *Toda la respuesta.* Hasta el primer fallo, el texto y los estados son los de la referencia. Hay algún fallo solo si T > tau en el recorrido de referencia.
3. *Riesgo.* Por intercambiabilidad, la nueva T supera a las otras n con probabilidad ≤ 1/(n+1). ∎

Es predicción conforme, conocida. Lo útil: se aprende **un solo número** y no hace falta que la cota de error sea rigurosa. Para un 1 % por respuesta hacen falta 99 respuestas independientes.

**Palabra al azar [DEMOSTRADO].** Elegir con temperatura equivale a quedarse con el máximo de s_i + ruido de Gumbel_i (truco conocido). Con la semilla fijada, el ruido se suma a a_i y a s_i, t no cambia de forma y valen ambos teoremas. No cubre recortes top-p o top-k: exigen certificar el conjunto, no solo el ganador.

## 3. Prueba
Criterio escrito antes: [CRITERIO_PREVIO.md](CRITERIO_PREVIO.md), con una enmienda. Qwen2.5 0.5B real, copia local. Son 32 respuestas de ajuste y 32 de examen, de hasta 96 palabras, con 8 tipos de tarea. Referencia: capa y estado en 8 bits.

| Método | Bytes leídos | Resultado en el examen |
|---|---:|---|
| Leer todo en 8 bits | 100 % | referencia |
| Leer todo en 4 bits (bloques de 32, redondeo simple; visto después) | 56 % | cambia 6 de 117 palabras |
| Solo el resumen, sin repasar | 32,9 % | cambia el 9,4 % |
| Resumen y siempre 16 filas (**rival fuerte**) | 32,9 % | 0 fallos en 2.911 palabras |
| **Resumen con tau aprendido (0,220)** | **32,9 %** | como mucho 1 en 2.911 (1 de 32 respuestas) |
| Resumen con tau = 1, riesgo cero | 60,2 % | 0 en 41 comprobadas |

| Criterio | Veredicto |
|---|---|
| 1. Riesgo cero con 50 % o menos | **No cumple** (60,2 %), como predije |
| 2. Con riesgo: ≤ 1 respuesta fallida, ≤ 45 % de bytes, ≥ 30 % menos tiempo | Cumple: 1; 32,9 %; 50 % menos |
| 3. No más de un 5 % peor que el rival fuerte | Cumple: empate, sin ventaja |

- **Tiempo de esa capa, un hilo:** 9,1 ms frente a 22,2 ms en medianas separadas; mediana de las razones por palabra, 0,50. Máquina ocupada: vale como proporción aproximada, no como velocidad. Es un M5, no un móvil.
- **Filas abiertas:** mediana 1, media 7,7, máximo 388 (101 palabras). Con riesgo cero, media 41.448: el error en el peor caso es mucho mayor que el típico.
- **Coste del certificado:** 4 de los 296 bytes por fila, más esas filas. Está incluido.
- **Al azar, temperatura 0,7 (parcial: 145 palabras, estados del texto sin azar):** 32,9 % de los bytes. Con tau, 0 fallos reales, aunque 2 palabras superaron tau. **El rival de número fijo, que aquí se ajustó en 4 filas, falló 2.** Son muy pocos datos para llamarlo ventaja.

**Avisos**
- Las 32 respuestas de ajuste salen de solo 4 documentos. Si las de un mismo documento se parecen, el «1 de 33» no está garantizado; contando documentos sería 1 de 5. El producto necesita muchos más datos independientes.
- El fallo «como mucho 1» se cuenta por t > tau. No comprobé si esa palabra cambió de verdad. En la muestra de 101 no hubo ninguna distinta.
- Hallar los ganadores exactos tardó 274 s y pasó el límite de 30 s del encargo. Por eso la enmienda reduce la muestra.
- `CONGELADO.sha256` guarda la huella del primer `mide.py`, conservado como `mide_v1.py`. `extra.py` es posterior al examen.

## 4. Cuánto pesa en el modelo entero [DEDUCIDO]
Resto del modelo a 4,5 bits por peso. Un solo uso, sin contar la memoria de la conversación.

| Modelo | Parte de la última capa (8 bits) | Ahorro total frente a 8 bits | Frente a 4 bits en esa capa |
|---|---:|---:|---:|
| Gemma 3 270M ([170 de 270 millones son vocabulario](https://developers.googleblog.com/en/introducing-gemma-3-270m/)) | 75 % | cerca del 48 % | cerca del 22 % |
| Qwen2.5 0.5B | 40 % | 27 % | 11 % |
| Apple, 3B ([49.000 palabras, 3,7 bits](https://machinelearning.apple.com/research/introducing-apple-foundation-models)) | 4-5 % a 3,7 bits, suponiendo filas de 2.048-3.072 | — | menos del 3 % |
| Qwen2.5 7B | 7,7 % de los pesos | — | [2,2 %, medido antes](../../../precision_certificada/RESULTADO.md) |

En Gemma supongo la misma proporción de filas abiertas: no lo he probado.

**Memoria frente a cálculo:** el resumen *añade* 45 MB a los 137 MB de la capa. Solo ahorra memoria si las filas completas se quedan en el almacenamiento y se traen las 8 que hacen falta de media: 45 MB en vez de 137 [CONJETURA; no he medido la espera, y 388 lecturas seguidas se notarían].

## 5. Qué se hace ya y cuánto queda
| Palanca | Cifra publicada | Qué deja |
|---|---|---|
| Buscar en la última capa con un índice aproximado ([2608.27460](https://arxiv.org/html/2608.27460), leído con extractor) | Hasta un 82 % más de velocidad en Gemma 3 270M | **Rival directo.** Compara con una capa sin comprimir (32 bits) y no garantiza el ganador. No lo he probado |
| Proponer varias palabras y comprobarlas juntas ([Google](https://developers.googleblog.com/en/blazing-fast-on-device-genai-with-litert-lm/), visto en el buscador) | Hasta 2,2 veces más rápido | Ya certifica cada palabra propuesta. Es la palanca grande en modelos medianos |
| Elegir núcleos del procesador ([MNN-AECS](https://arxiv.org/html/2506.19884v1)) | 23 % menos energía de media, medida en móviles | No toca la calidad y se suma a lo demás |
| Pesos de 2 a 4 bits | Ya habitual (Apple, 3,7 bits) | Poco margen y sin certificado de calidad |

Proponer varias palabras compite con esto: si se comprueban 4 juntas, los pesos del cuerpo se leen una vez para todas, pero también los de la última capa. Los ahorros no se suman sin medirlo.

**¿Un 50 % en la mayoría de los equipos?** No con esto. Puede acercarse, en bytes, en modelos de unos 300 millones de pesos con la capa en 8 bits. En los de 3B o más, no.

## 6. Adaptador, encaje y venta
- **Adaptador:** una pieza que sustituye a la última capa. Entra el estado; salen la palabra y un «certificada con riesgo x». `nucleo.py` no sirve en el aparato: decide fila a fila en Python. Aquí basta un número, tau, y unas 60 líneas de C ([nucleo_c.c](nucleo_c.c)).
- **¿Cabe?** En el procesador normal, sí: usa instrucciones corrientes en ARM de 64 bits recientes. En el acelerador neuronal lo dudo, porque abrir filas distintas cada vez no encaja con tablas fijas [CONJETURA].
- **Qué compraría el cliente:** (1) una herramienta que prepara el resumen y tau con sus textos; (2) la pieza de C; (3) un informe con el riesgo por respuesta; (4) una auditoría que lee la capa entera de vez en cuando y avisa si tau se queda corto.
- **A quién:** fabricantes de programas que ejecutan modelos en el aparato, y quien ponga modelos diminutos en muchos idiomas en relojes, auriculares o electrodomésticos. No a quien use modelos de 3B o más solo por esto.
- **Debilidad:** el rival de 16 filas es público y se programa en una tarde. Lo defendible es la garantía y la auditoría, no la velocidad.

## 7. Abierto
1. Medir energía en un móvil real, con el modelo entero.
2. Gemma 3 270M, y el índice aproximado como rival.
3. Calibrar con cientos de documentos independientes.
4. Certificar top-p y top-k.
5. Las capas internas: ningún certificado útil a la vista.

**Repetir:** compilar `nucleo_c.c` como `n.so` (`clang -O3 -mcpu=native -shared`) en una carpeta temporal O; después `prepara.py O`, `mide.py O pares 0`, `mide.py O examen 0` y `extra.py O`. Resultados: `resultado.jsonl` y `extra.json`. Los archivos grandes no se conservan.
