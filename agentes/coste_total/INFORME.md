# Coste total de Interacciones AI con límite de calidad

> **Corregido tras la revisión (23-12-2026).** Manda este recuadro si contradice al texto.
> - La ventaja de calidad frente a BM25 **depende de la métrica**. Contiene la solución 6,3 puntos más a menudo, pero en coincidencia exacta acierta menos (16 frente a 23, no demostrado) y en F1 empatan.
> - La caché sale más barata desde 4 preguntas **según el cálculo**, si el contexto va antes que la pregunta y supera el mínimo del modelo. La calidad con ese orden no se ha medido.

23 de diciembre de 2026. Política principal: **E** (el selector de frases medido en las 3.205 preguntas).

## Respuesta corta

- **Compensa** frente a enviar todo el contexto sin caché: cuesta un **54,2 % menos** (IC95: 53,5 a 54,9 %), ya contados salida y CPU del selector.
- **No compensa** si se hacen **4 o más preguntas sobre el mismo contexto** y el rival usa bien la caché de prefijo.
- **No cumple el criterio que fijé antes de calcular**, porque hay un rival sencillo admisible y más barato. BM25 con dos documentos cuesta menos: E sale un **39,6 % más caro**, aunque acierta 6,3 puntos más.
- **Casi todo el ahorro lo da el filtro de documentos.** E solo rebaja otro 14,4 % sobre él y no demuestra la misma calidad.
- **Un error caro se come el ahorro.** A 2 USD por millón de tokens se ahorran 0,14 céntimos por pregunta. Si solo contaran los aciertos perdidos, bastaría con que cada uno costase 3 céntimos para anularlo.

## Qué es cada cosa

| Tipo | Qué incluye |
|---|---|
| **Medido antes** | Tokens y respuestas por pregunta con Qwen 0,5B: 3.205 preguntas para E y el contexto completo, 350 para los demás |
| **Medido ahora** | CPU de E y de BM25; respuestas del recorte y de E en 150 preguntas, todo en CPU |
| **Calculado** | Costes y puntos de equilibrio a partir de esos tokens y de unos precios |
| **Supuesto** | Precios de referencia, valor de un error, contextos mayores de 3.771 tokens, reutilización de la caché |

Precio de referencia: 2 USD por millón de tokens de entrada, 8 de salida y 1 USD por hora de CPU. No hay ninguna factura real.
«Acierto» significa que la respuesta contiene la solución.

## 1. Cuenta completa por 1.000 preguntas, sin caché

| Política | Preguntas | Coste (USD) | Ahorro total frente al completo (IC95) | Aciertos: política / completo | Gana / pierde |
|---|---:|---:|---:|---:|---:|
| **E** | 3.205 | 1,171 (completo: 2,558) | **54,2 %** (53,5 a 54,9) | 1.334 / 966 | 509 / 141 |
| BM25, dos documentos | 350 | 0,823 (completo: 2,553) | **67,8 %** (66,3 a 69,2) | 120 / 92 | 54 / 26 |
| I (selector más agresivo) | 350 | 1,004 | 60,7 % (58,5 a 62,7) | 147 / 92 | 70 / 15 |
| C | 350 | 1,092 | 57,2 % (55,1 a 59,2) | 145 / 92 | 60 / 7 |
| E, en esas mismas 350 | 350 | 1,148 | 55,0 % (52,8 a 57,1) | 142 / 92 | 60 / 10 |
| Solo filtro de documentos | 350 | 1,342 | 47,5 % (45,0 a 49,8) | 144 / 92 | 62 / 10 |

- El ahorro de entrada de E es del 59,1 %. Baja al 54,2 % porque la salida no se reduce (sube un 2,7 %) y la CPU cuesta algo.
- **CPU del selector:** unos 42 ms por pregunta. De ellos, 16,4 ms los he medido ahora y 26 ms son el filtro previo, según el registro de LXII. Son 0,012 USD por 1.000 preguntas. BM25 tarda 0,5 ms.
- **Límite estricto (perder como mucho un 1 % de aciertos): no lo cumple nadie.** E pierde el 4,4 %, BM25 el 7,4 %.
- De los 141 aciertos que pierde E, **139 tenían toda la evidencia delante**. Conservar la evidencia no garantiza conservar la respuesta.
- Con palabras enteras y sin las preguntas de sí o no, el resultado se mantiene: 496 ganados y 135 perdidos.
- Con coincidencia exacta la diferencia es de solo 123 frente a 116: con esa métrica no hay mejora demostrada.

## 2. E contra cada rival sencillo, emparejado

| Rival | Preguntas | Diferencia de coste de E (IC95) | Diferencia de aciertos (IC95) | Lectura |
|---|---:|---:|---:|---|
| Contexto completo sin caché | 3.205 | −54,2 % (−54,9 a −53,5) | +11,5 puntos (+10,0 a +13,0) | **E gana** |
| Recorte al mismo tamaño | 150 | +3,5 % (+2,0 a +5,2) | +21,3 puntos (+14,7 a +28,7) | E gana en calidad, no en coste |
| BM25 por frases, presupuesto B | 350 | −0,8 % (−2,6 a +1,0) | +10,6 puntos (+6,0 a +15,1) | E gana en calidad, no en coste |
| BM25, dos documentos | 350 | **+39,6 %** (+31,6 a +48,4) | +6,3 puntos (+1,4 a +11,4) | **E es más caro**, y acierta más |
| Solo filtro de documentos | 350 | −14,4 % (−16,5 a −12,3) | −0,6 puntos (−4,0 a +2,9) | **Ahorro menor del 20 % y calidad igual sin demostrar** |
| I | 350 | **+14,4 %** (+12,6 a +16,3) | −1,4 puntos (−4,0 a +1,1) | **E es más caro sin acertar más** |

- Frente a BM25 de dos documentos, cada acierto adicional de E cuesta **0,5 céntimos** (0,3 a 2,3). Merece la pena si un acierto vale más que eso.
- Ese BM25 deja sin evidencia completa a 2.394 de las 3.205 preguntas; E, a 37. Con un modelo mayor BM25 podría salir peor parado, pero no está medido.
- El recorte conserva la evidencia completa en solo 451 de 3.205 con los mismos tokens que E.

## 3. Caché de prefijo: el rival fuerte

El selector cambia el texto con cada pregunta, así que he supuesto que no reutiliza nada de caché.

**Preguntas sobre el mismo contexto para que la caché iguale a E:**

| Escritura / lectura en caché (frente al precio normal) | Empate (IC95) | La caché gana desde |
|---|---:|---:|
| 1,25 / 0,025 | 3,1 (3,1 a 3,2) | 4 preguntas |
| 1,25 / 0,05 | 3,3 (3,2 a 3,3) | 4 |
| 1,25 / 0,1 | 3,6 (3,6 a 3,7) | 4 |
| 1 / 0,1 | 2,8 (2,8 a 2,9) | 3 |
| 1 / 0,25 | 4,5 (4,3 a 4,7) | 5 |
| 1 / 0,5 | no hay | nunca |

Con escritura 1,25 y lectura 0,1, el ahorro de E es del 34 % con 2 preguntas y del 12 % con 3. Con 4 preguntas ya cuesta un 6 % más, y con 10, un 69 % más.
BM25 de dos documentos aguanta hasta 6 preguntas; la caché gana desde la 7.

**Dicho como porcentaje:** con lectura a 0,1, E deja de compensar si más del **64,9 %** de la entrada del rival sale de caché (IC95: 64,1 a 65,7).
Los cálculos anteriores daban 56,2 % (LXII) y 57,9 % (LXV) con otros textos; los he reproducido desde sus agregados. La cifra depende de cuánto se recorta.

**Límite a favor de E:** en la tarifa consultada, la caché solo actúa desde 512 a 4.096 tokens según el modelo, y caduca a los 5 minutos o a la hora. Con contextos cortos o preguntas espaciadas puede no aplicarse.

## 4. Precio y tamaño

**Precio.** Tarifas públicas de un proveedor, consultadas el 23 de diciembre de 2026. Se aplican los tokens del Qwen 0,5B: es un supuesto, porque otro modelo cuenta y contesta distinto.

| Entrada / salida (USD por millón) | Ahorro sin caché | Ahorro por millón de preguntas | Empate con caché |
|---|---:|---:|---:|
| 0,10 / 0,50 | 44,6 % | **58 USD** | 2,8 preguntas |
| 2 / 10 | 53,2 % | 1.386 USD | 3,3 |
| 4 / 20 | 53,5 % | 2.784 USD | 3,3 |
| 8 / 40 | 53,6 % | 5.581 USD | 3,2 |

- Por debajo de **0,017 USD por millón** la CPU del selector cuesta más que los tokens que ahorra. Para un ahorro del 20 % hacen falta unos 0,027.
- **El problema del precio bajo es la cantidad, no el porcentaje.** Si ajustar el selector a un cliente costase 5.000 USD (supuesto), a 2 / 10 harían falta 3,6 millones de preguntas para recuperarlo, y a 0,10 / 0,50, 86 millones. LXII ya mostró que un selector ajustado en otro banco no cumple las metas sin reajuste.

**Tamaño medido.** Por cuartos del banco, el ahorro total sube del 50,8 % (670 tokens de media) al 58,0 % (1.777 tokens). Los aciertos perdidos quedan entre el 3,6 y el 4,7 % en todos.

**Tamaño extrapolado (supuesto: se recorta el mismo porcentaje).** El ahorro porcentual se estanca cerca del 58,5 % desde 64.000 tokens. No hay datos de calidad con esos tamaños.

**Respuestas largas.** Con salida a 5 veces el precio de la entrada, el ahorro cae por debajo del 20 % si la respuesta pasa de unos 400 tokens con un contexto de 1.187, o de unos 1.360 con uno de 4.000. Aquí las respuestas estaban limitadas a 32 tokens.

**Modelo propio en lugar de API.** En 26 preguntas, E ahorró un **33 %** de CPU total (23 a 43 %), menos que en tokens, porque generar la respuesta pesa mucho. Muestra pequeña y Mac muy cargado.

## 5. Reintentos

Reintentar es pagar otra llamada con todo el contexto.

| Cuándo se reintenta con E | Reintentos | Ahorro total | Aciertos (sin reintentar: 1.334) | Aciertos perdidos (sin reintentar: 141) |
|---|---:|---:|---:|---:|
| La respuesta dice que no consta | 3,9 % | 50,2 % | 1.335 | 139 |
| La respuesta se corta a 32 tokens | 39,6 % | 15,0 % | 1.275 | 64 |
| Aparece una palabra ajena al texto | 50,2 % | 3,3 % | 1.221 | 50 |
| Detector perfecto (irrealizable) | 4,4 % | 49,8 % | 1.475 | 0 |

- **Ninguno de los tres avisos sencillos sirve.** El barato no recupera casi nada; los otros dos gastan el ahorro y bajan los aciertos, porque el contexto completo confunde a este modelo.
- El ahorro desaparece si se reintenta el **54,2 %** de las veces; para conservar un 20 %, como máximo el **34,2 %**.

## 6. Errores añadidos

Con el modelo de 0,5B, E gana más aciertos de los que pierde, así que en saldo no añade errores. Un modelo grande probablemente no ganará tanto. Si las ganancias desaparecen y las pérdidas siguen, este es el valor de un error que anula el ahorro:

| Entrada (USD por millón) | Si pierde el 4,4 % (lo observado) | Si pierde el 1,15 % (solo donde falta evidencia) |
|---:|---:|---:|
| 0,10 | 0,13 céntimos | 0,5 céntimos |
| 2 | **3,2 céntimos** (IC95: 2,7 a 3,8) | **12 céntimos** (9 a 17) |
| 10 | 16 céntimos | 60 céntimos |

En LXII sale lo mismo por otro camino: 5 pérdidas en 150 preguntas anulan el ahorro a 3,1 céntimos por error.

## 7. Clasificación de palabras (LXV, LXVI y LXVII)

Es otro producto: textos de 117 tokens y acceso al interior del modelo. Solo hay agregados, sin datos por caso, así que no hay intervalos.

- Los reintentos ya estaban cobrados: 30,4 % en LXVI, y 19,3 y 23,6 % en LXVII. El ahorro se anularía al 82 %.
- Para superar el 60 % de ahorro solo se puede reintentar el 22 %; los 50 repartos de LXVII no lo logran de media.
- **El importe es mínimo:** 0,14 USD por cada 1.000 palabras a 2 USD por millón, y 0,8 aciertos perdidos. Cada error de más de 17 céntimos lo anula, sin contar las ganancias.
- No sirve con un proveedor que no dé acceso al estado interno.
- La cascada prudente de LXIII, sin pérdidas, gasta un 18,7 % **más** que la referencia.

## 8. Cuándo NO compensa

1. Varias preguntas sobre el mismo documento en poco tiempo: desde 4 con las tarifas consultadas.
2. Más de un 60 a 65 % de la entrada ya sale de caché, con lecturas al 10 % del precio o menos.
3. Basta la calidad de BM25 de dos documentos: es más barato y no necesita ajuste.
4. Ya se filtra por documentos: lo que añade E no llega al 20 %.
5. Un error cuesta más que unos céntimos y el modelo ya responde bien con todo el contexto.
6. Modelos muy baratos con poco volumen: 58 USD por millón de preguntas no pagan el ajuste.
7. Respuestas largas con contextos cortos.
8. Hay que garantizar que no se pierda ningún acierto.

**Dónde sí tiene sentido probarlo:** preguntas sueltas, cada una con documentos distintos, contexto de varios miles de tokens, respuesta corta y modelo de precio medio o alto.

## 9. Límites

- **Todas las respuestas son de un modelo de 0,5B** que se pierde con contextos largos. Es lo que más puede cambiar el resultado, y a peor para E.
- Banco histórico ya explorado; no es validación externa. Conocía los agregados publicados antes de escribir el criterio.
- Hay muchas comparaciones y los intervalos no están corregidos por ello.
- Los pesos originales del selector no están guardados. Cronometré su código original con clasificadores del mismo tipo y tamaño; su calidad no se usa. Los 26 ms del filtro previo vienen de otra máquina.
- No están los archivos por pregunta de LXII, LXV, LXVI y LXVII; de ellos solo uso agregados de la matriz.
- No se cuentan recuperación de documentos, latencia, ajuste ni mantenimiento.
- El criterio preveía completar los tres brazos en CPU. Por la carga del Mac, el contexto completo se quedó en 26 preguntas; E y el recorte sí llegaron a las 150. La enmienda está fechada en `CRITERIO.md`.
- Al repetir E en CPU, 121 de 150 respuestas son idénticas y el acierto cambia en 6 (3 a favor y 3 en contra). Parte de los aciertos «perdidos» puede ser ese ruido.
- La auditoría daba 968 aciertos al contexto completo y aquí salen 966: es la normalización de texto.

## 10. Antecedentes: no hay novedad que reclamar

- [arXiv 2607.15516](https://arxiv.org/abs/2607.15516) ya plantea que comprimir según la pregunta rompe la caché, con su modelo de costes.
- [arXiv 2603.23525](https://arxiv.org/abs/2603.23525) ya mide el coste total, con salida incluida, en un ensayo aleatorizado: comprimir demasiado puede encarecer.
- [arXiv 2604.02985](https://arxiv.org/abs/2604.02985) estudia desde qué longitud compensa comprimir en modelos propios.
- Tarifas: [precios](https://platform.claude.com/docs/en/about-claude/pricing) y [caché](https://platform.claude.com/docs/en/build-with-claude/prompt-caching).

La búsqueda fue breve y solo leí los resúmenes.

## 11. Siguiente paso

Repetir con un modelo de 7B o mayor, 1.000 preguntas nuevas y cinco brazos: completo, completo con caché, BM25 de dos documentos, filtro de documentos y E. Hay que registrar la factura real.
**E se abandona como producto propio** si no ahorra un 20 % frente al filtro de documentos con la misma calidad, o si pierde más del 1 % de los aciertos.

## Archivos

- `CRITERIO.md`: criterio y enmienda.
- `codigo/`: `comun.py`, `cpu_selector.py`, `gen_cpu.py` y `analisis.py`. Semilla 20261223, 10.000 remuestreos.
- `resultados/resultados.json`: todas las cifras. `analisis.log`: lo mismo en texto.
- `resultados/cpu_*.jsonl`: respuestas en CPU. `cpu_selector.json`: tiempos por pregunta.
- `SHA256SUMS`: huellas de estos archivos y de las entradas usadas.
