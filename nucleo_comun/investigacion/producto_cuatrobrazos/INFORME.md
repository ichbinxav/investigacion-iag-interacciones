# Prueba de cuatro brazos en 5 GB y en este Mac (23-12-2026)

## Respuesta

**Se puede hacer con Qwen2.5-1.5B-Instruct y 1.700 preguntas de MuSiQue, que ya está en el disco.** Pico de 3,9 GB; con 1 GB de reserva, hay que tener 4,9 GB libres. **Hoy hay 2,2 GB: falta liberar unos 2,7.**

| Brazo | Pesos | Contexto | Bytes de pesos |
|---|---|---|---:|
| **00** Base | originales, 16 bits | los 20 párrafos | 3.087 MB |
| **10** Solo WeightLab | nuestros, 4 bits (comps4) | los 20 párrafos | 1.143 MB |
| **01** Solo Interacciones | originales | nuestro selector | 3.087 MB |
| **11** Las dos | nuestros | nuestro selector | 1.143 MB |
| **BB** Control, fuera de los cuatro | GPTQ-Int4 oficial | la mejor regla sencilla | 1.150 MB |

Tres cambios respecto a comparar sin más «las dos» con la base:

1. **«Las dos» debe compararse también con «solo Interacciones».** Leer menos mejora a los modelos pequeños y puede tapar el daño de comprimir. En el 0,5B taparía hasta 14 puntos.
2. **Hace falta el quinto brazo.** Sin él, un éxito solo diría que comprimir y leer menos funciona, no que haga falta lo nuestro.
3. **La muestra se calcula para decidir, no para medir la interacción.** Con 1.700 preguntas solo se vería una interacción de unos 4 o 5 puntos.

**Mi pronóstico (CONJETURA):** «las dos» pasa frente a la base; «lo nuestro hace falta» no pasa por el lado de los pesos, porque comps4 ocupa solo un 0,6 % menos que GPTQ.

**No es una idea nueva:** ya hay un estudio publicado que mide comprimir pesos, comprimir el texto y las dos cosas (sección 6).

---

## 1. Por qué estas piezas

**Modelo: 1.5B.**

| Opción | Problema o ventaja |
|---|---|
| 0,5B | No pide descarga, pero con todo el contexto solo acierta el 30 % en el banco antiguo. Sirve para ensayar, no para decidir |
| **1.5B** | Original de 3.087 MB, licencia Apache 2.0. Cabe |
| 3B | Original de 6.172 MB: no cabe. Además, su licencia es «qwen-research», no Apache |
| 7B | No cabe |

Tamaños y licencias leídos en las fichas públicas: [1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct), [su GPTQ](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GPTQ-Int4), [3B](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct). Revisiones que hay que fijar: `989aa798…` y `4f5a0e31…`.

**Datos: MuSiQue.** Las filas de 2Wiki y HotpotQA ya se han usado o apartado (`../../../MATRIZ_INTERACCIONES.md`, línea 718). MuSiQue ya está partido en desarrollo y examen cerrado (`../../datos_nuevos/LEEME.md`). [Licencia CC BY 4.0](https://github.com/StonyBrookNLP/musique).

**MEDIDO en la mitad de desarrollo** (no he abierto el examen):
- 9.901 preguntas de 20 párrafos.
- Elegidas para que no compartan ninguna subpregunta, quedan **1.707**. De ahí la muestra de 1.700. La mitad de examen tiene un tamaño parecido; hay que comprobar el número al abrirla.
- Todo el contexto son 2.434 fichas de media (máximo 4.962). Lo necesario, 298: el techo de ahorro es del 88 %.

**Conflicto que debe resolver el dueño:** ese examen está reservado para la versión 2 del núcleo. Lo limpio es congelar las dos cosas y abrirlo una sola vez para ambas. Si la versión 2 lo abre antes, esta prueba necesita otros datos.

**Selector.** El histórico E no sirve tal cual: sus planes venían ya calculados y el programa guardado solo los lee. Hay que usar uno que parta del texto (la versión 2 del núcleo), congelado con la mitad de desarrollo. La regla sencilla de BB se ajusta con los mismos casos y el mismo riesgo.

**Vocabulario.** Queda original en 10, 11 y BB. Comprimirlo en unos sí y en otros no regalaría la ventaja.

## 2. Disco, tiempo y memoria

| Momento | En disco | Total |
|---|---|---:|
| Datos | ya están (271 MB) | 0 nuevo |
| Original | 3.087 MB | 3.087 MB |
| Nuestros pesos internos | 676 MB | 3.763 MB |
| Resultados y textos | 100 MB como mucho | **3.863 MB** |
| GPTQ oficial | se lee de internet a memoria, sin guardarlo, como ya se hizo con EXL3 | 0 |

Si se prefiere guardar el GPTQ, el pico es de 5.013 MB. Descargar y liberar disco necesita permiso del dueño. No he hecho ninguna de las dos cosas.

DEDUCIDO: 1.310.195.712 pesos internos × 4,125 bits = 675,6 MB; con la tabla (466,7 MB) y las normas, 1.142,6 MB. Frente al GPTQ, un 0,63 % menos.

**Tiempo (estimado, se mide antes de congelar):**
- Comprimir: el 0,5B tardó 50 minutos. El 1.5B tiene 3,7 veces más pesos y matrices más anchas: entre 3 y 6 horas.
- Responder: 5 brazos × 1.700 preguntas. Con el Mac libre, unas 5 horas; con la carga de hoy (70–80), varias veces más.
- Memoria: 3,1 GB de pesos más unos 73 MB por conversación. Sobra con 24 GB.

**Cada proyecto ahorra en un sitio distinto (DEDUCIDO).** WeightLab quita 1.945 MB de pesos y 0 fichas. Interacciones quita fichas y, por conversación, como mucho 73 MB. Con un solo usuario la memoria la decide WeightLab; con pago por ficha, todo lo decide Interacciones.

## 3. Qué se mide

| Medida | Cómo | Papel |
|---|---|---|
| **Acierto** | La respuesta contiene la solución o un alias, con palabra entera. Hasta 64 fichas: con 32 se cortaba el 38 % en el banco antiguo | Principal |
| Coincidencia exacta y F1 | Las del banco | Control, no decide |
| Rotación | Aciertos de la base que se pierden y que se ganan | Se publica siempre |
| Fichas de entrada y salida | Recuento exacto, con las del selector si las gasta | Decide |
| Bytes de pesos | Suma del archivo real | Decide |
| Tiempo | Brazos 00 y 01 alternados | Descriptivo |

**Lo que no se podrá decir:** nada de velocidad ni de energía de WeightLab. Sus pesos se descomprimen para ejecutarlos: no hay programa rápido para ese formato en este Mac.

Respuesta siempre la más probable, lotes fijos de 2 y los mismos lotes en todos los brazos. Cambiar el lote ya cambió 14 de 64 respuestas en un ensayo anterior.

## 4. Pasos y criterios

**Paso 0. Ensayo en el 0,5B.** Hecho en pequeño (sección 5).

**Paso 1. ¿Sirve el modelo?** 200 preguntas de desarrollo, sin gastar examen.
- Con solo los párrafos necesarios debe acertar el 40 % o más, y con todos el 20 % o más. Si no, **se para**: la prueba no diría nada. (Umbrales elegidos por mí.)
- Se miden tiempo y discordancia. Si entre 11 y 01 discrepa más del 25 % de las preguntas, la potencia baja del 80 %: se decide **antes** de abrir si se acepta.

**Paso 2. Comprimir.** Control en textos de desarrollo: la KL de comps4 no debe ser peor que la del GPTQ oficial. Si lo es, hay un error que buscar.

**Paso 3. Congelar y abrir una vez.** Huellas de pesos, selector, regla sencilla, preguntas y programa. Margen: **3 puntos**. Intervalos emparejados por pregunta, un solo lado, 5 %.

| Puerta | Condición |
|---|---|
| **A** | 11 no pierde 3 puntos frente a 00 |
| **B** | 11 no pierde 3 puntos frente a 01 (aísla el daño de comprimir) |
| **C** | 11 no pierde 3 puntos frente a 10 (aísla el daño de leer menos) |
| **D** | 01 usa como mucho el 80 % de las fichas de 00, con el intervalo entero |
| **E** | 11 frente a BB: o usa al menos un 5 % menos de fichas sin perder 3 puntos, o acierta más sin gastar más fichas. Cada opción al 2,5 % |

### Qué decide cada resultado

| Resultado | Decisión |
|---|---|
| Pasan A, B, C, D y E | Seguir con las dos piezas propias. Repetir en el 7B, que es lo caro |
| Pasan A–D, falla E | Combinar sirve, pero con **GPTQ y la regla sencilla**. No invertir más en lo propio para este uso |
| Falla B; 01 no pierde 3 puntos frente a 00 y pasa D | **Solo Interacciones.** Probar 5 bits antes de descartar comprimir |
| Falla C o D; 10 no pierde 3 puntos frente a 00 | **Solo WeightLab.** El selector no compensa con este modelo |
| Pasa A y falla B | Es la trampa del punto 1: no combinar aunque «las dos» iguale a la base |
| Falla todo | Nada que vender con este tamaño. No extrapolar al 7B |
| Una puerta «falla» y el intervalo cruza los −3 puntos | Se dice «no demostrado», no «hace daño». No se añaden preguntas |

La interacción se publica con su intervalo y solo se afirma si excluye el cero.

## 5. Lo medido hoy

**Relectura de respuestas ya guardadas del 0,5B** (`discordancias.txt`):

| Comparación | Preguntas | Aciertos | Discrepan |
|---|---:|---:|---:|
| Selector E frente a todo | 3.205 | 41,6 % y 30,1 % | 20,3 % |
| E frente a filtro sencillo | 400 | 40,0 % y 40,7 % | 11,8 % |

**Miniensayo real de los cuatro brazos** (`analiza4.txt`), con 18 preguntas del banco antiguo y GPTQ oficial en lugar de comps4:

| | 00 | 10 | 01 | 11 |
|---|---:|---:|---:|---:|
| Aciertos de 18 | 6 | 5 | 9 | 8 |

- El circuito funciona y las fichas de entrada son idénticas al cambiar de pesos.
- Interacción medida: 0, con dispersión enorme (0,77). **18 preguntas no demuestran nada de calidad.**
- Aunque el total apenas cambia, solo 1 o 2 de las 18 respuestas quedan escritas igual al comprimir. Por eso hay que publicar la rotación.

El primer turno de cálculo no llegó en 9 minutos; el segundo, sí.

## 6. Antecedentes (CONOCIDO)

- [Evaluación de optimizaciones, 2025](https://arxiv.org/html/2508.00305v1). Mide 4 bits, compresión del texto y las dos en Llama 3.1 8B y Mistral-Nemo 12B, también en HotpotQA y 2Wiki. **Es esta prueba, sin intervalos en las tablas que leí.** De sus cifras DEDUZCO la interacción en HotpotQA: +0,006 en Llama (0,111 − 0,104 − 0,117 + 0,116) y −0,001 en Mistral. En 2Wiki, con Llama, +0,013; ahí la cifra conjunta la leí a través de un resumen automático.
- [Cuantización y búsqueda de documentos, 2024](https://arxiv.org/html/2406.10251v3) (leído por resumen automático). En modelos de 7B y 8B, el daño de comprimir al añadir documentos depende del modelo y de la tarea.
- [Estudio de compresión de textos, 2025](https://arxiv.org/abs/2505.00019) (solo el resumen). Comprimir con moderación a veces mejora el acierto en contextos largos.

Lo que añadiría nuestra prueba: decisiones con riesgo fijado, el control BB y la comparación que evita la trampa. No es novedad matemática.

## 7. Demostraciones

Y_ab vale 1 si el brazo ab acierta (a: pesos comprimidos; b: contexto reducido) y Δ es la diferencia media.

### T1. Qué no necesita cuatro brazos — DEMOSTRADO
**Hipótesis.** El selector ve solo la pregunta y los documentos, no el modelo. Los pesos no dependen de la pregunta.
**Enunciado.** Las fichas de entrada dependen solo de b y los bytes de pesos solo de a. En ambas medidas la interacción es exactamente 0.
**Prueba.** Si f_ab = g(b), f₁₁ − f₁₀ − f₀₁ + f₀₀ = g(1) − g(0) − g(1) + g(0) = 0. Igual si depende solo de a. ∎
La calidad, la salida y el tiempo sí pueden interactuar. Comprobado en el miniensayo: mismas fichas en las 18.

### T2. La trampa de comparar solo con la base — DEMOSTRADO
**Enunciado.** Sea g = Δ(01,00) la mejora por leer menos y h = −Δ(11,01) el daño de comprimir. Entonces Δ(11,00) = g − h, y la puerta A sola, incluso con infinitos datos, acepta cualquier daño h < g + m, con m el margen.
**Prueba.** Δ(11,00) = Δ(11,01) + Δ(01,00). Y g − h > −m equivale a h < g + m. ∎
**Con cifras:** en el 0,5B g = 11,5 puntos; con m = 3 se aceptaría un daño de hasta 14,5.
**Simulado** (1.500 preguntas, g = 10): con un daño de 6 puntos, la puerta A sola aprueba el 98,6 % de las veces; con A y B, el 0,0 % (4.000 repeticiones).

### T3. La interacción es más ruidosa — DEMOSTRADO
**Enunciado.** Sea I = Y₁₁ − Y₁₀ − Y₀₁ + Y₀₀, d_R = P(Y₁₁ ≠ Y₀₁) y d_F = P(Y₁₀ ≠ Y₀₀). Entonces Var(I) ≤ E[I²] ≤ 2(d_R + d_F), y la segunda cota se alcanza.
**Prueba.** I = u − v, con u = Y₁₁ − Y₀₁ y v = Y₁₀ − Y₀₀. Como (u − v)² ≤ 2u² + 2v² (equivale a (u + v)² ≥ 0) y u², v² son los indicadores de discrepancia, basta tomar medias. Hay igualdad si u = −v siempre. ∎
Comprobado en los 16 casos posibles: 0 fallos. El peor caso pide cuatro veces la varianza de una comparación simple con igual discordancia.

### T4. No hay que corregir por exigir varias puertas — DEMOSTRADO; conocido
**Enunciado.** Si cada puerta aprueba algo falso con probabilidad ≤ α y «combinar» exige pasarlas todas, se combina indebidamente con probabilidad ≤ α.
**Prueba.** Si la condición j es falsa, {pasan todas} ⊆ {pasa j}, con probabilidad ≤ α. ∎
Vale sin independencia. La puerta E tiene dos opciones, y por eso reparte: 2,5 % + 2,5 %. Hay tres recomendaciones posibles (las dos, solo una, solo la otra): el riesgo de alguna equivocada es ≤ 15 % por suma, no 5 %.
El 5 % de cada puerta es aproximado, por la normal. Simulado justo en la frontera: 4,8 %.

### Muestra — DEDUCIDO (aproximación normal, diferencia real 0)
Para una puerta, n = 6,18·d/m², con d la proporción que discrepa.

| Discrepan | Preguntas para el 80 % de potencia, margen 3 | Potencia con 1.700 |
|---:|---:|---:|
| 15 % | 1.031 | más del 90 % |
| 20 % | 1.374 | 87 % |
| 25 % | 1.718 | 80 % |
| 30 % | 2.061 | 73 % |

La potencia de pasar varias puertas a la vez es menor: en la simulación (1.500 preguntas, 20 % de discordancia, sin mejora por contexto) A y B juntas pasan el 47 %. **Si el contexto no aporta nada, el resultado más probable es «no demostrado».** Con una mejora de 10 puntos, el 83 %.

## 8. Lo que queda abierto

1. **Liberar unos 2,7 GB** y permiso para descargar 3,1 GB más la lectura de 1,15 GB.
2. **Quién abre el examen de MuSiQue** y cuándo.
3. El selector que entra en 01 y 11: depende de que se congele la versión 2.
4. La discordancia y el acierto del 1.5B en MuSiQue. Mis cálculos usan el 0,5B y otros datos.
5. Si el resultado se mantiene en el 7B. Esta prueba no lo dirá.
6. Los tiempos son estimaciones.

Programas: `comun4.py`, `discordancias.py`, `gptq4.py`, `analiza4.py`, `musique4.py`. Respuestas nuevas: `gptq_E.jsonl` y `gptq_full.jsonl`.
