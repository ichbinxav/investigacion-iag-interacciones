# Protocolo de las dos pruebas prioritarias

**BORRADOR, no sellado.** 23 de diciembre de 2026. No se ha ejecutado, descargado ni reservado nada. Los campos marcados **[FIJAR]** deben rellenarse antes de sellar; después no se toca nada.

Cada cifra lleva su origen: **medida** (en el proyecto), **calculada** (aquí, con la fórmula a la vista) o **propuesta** (una elección, discutible).

## Resumen

| | A. Contexto | B. WeightLab |
|---|---|---|
| **Pregunta** | ¿Nuestro selector gasta menos que el mejor rival sin perder respuestas? | ¿Nuestro 7B comprimido predice mejor que EXL3 y llama.cpp con los mismos bytes, y funciona de verdad? |
| **Muestra** | 3.000 preguntas nuevas como mínimo | 507 documentos nuevos (169 en cada uno de 3 idiomas) |
| **Éxito** | No pierde más de 2 puntos de acierto y cuesta menos, con todo contado | Menos error a igual tamaño, sin gastar más memoria ni tiempo |
| **Riesgo principal** | Que un filtro de documentos entrenado empate | Hoy perdemos frente a EXL3 en 0,5B |
| **Primer paso, sin GPU grande** | Guardar un selector aplicable a preguntas nuevas | Ganar a EXL3 en 0,5B a igual tamaño |

**No recomiendo lanzar B en 7B hasta superar ese primer paso.** Con lo medido, lo esperable es perder.

## Reglas comunes

1. Todo se congela con huella SHA-256 antes de abrir el examen: código, modelos, datos, instrucciones, semillas y criterios.
2. **Tres conjuntos separados:** calibración, desarrollo y examen. El examen se abre una vez.
3. **Tres resultados posibles:** cumple, no cumple o no demostrado. No se añaden casos para salir de «no demostrado».
4. Se publican todos los rivales y todos los puntos medidos, también los que nos ganan.
5. Intervalos emparejados por pregunta o documento: 20.000 remuestreos, semilla 7, como en los registros previos del proyecto.
6. Un fallo técnico cuenta como fallo del método que lo sufre. Si falla la máquina, se repite el bloque entero para todos.
7. Si se cambia algo tras ver el examen, hacen falta datos nuevos.

---

# Prueba A. Contexto con respuestas finales

## A1. Qué se sabe

- **Frente a enviar todo,** ahorrar tokens es fácil. Con Qwen de 0,5B, la política E usó un 59,1 % menos de entrada (medida). El mérito principal es del filtro de documentos, y a un modelo tan pequeño el contexto largo lo confunde. No prueba nada sobre uno de 7B.
- **Frente al filtro de documentos,** que es el rival de verdad, el margen por demostrar es de un **12–22 % menos de tokens** en las muestras de 400 preguntas (medida, exploratoria, datos ya usados).
- **El control entrenado por documento,** si recibe nuestro presupuesto, elige lo mismo en 1.992 de 2.000 casos (medida).

## A2. Pregunta y candidato

**¿Consigue nuestra política las mismas respuestas que el mejor rival con menos coste total?**

Va **un solo candidato** al examen, elegido en desarrollo: selección por frases sobre los documentos filtrados. **[FIJAR: C, A o crossfit]**. Llevar varios obliga a repartir la confianza entre ellos.

## A3. Datos reservados

| Conjunto | Tamaño | Uso |
|---|---|---|
| Entrenamiento y calibración del selector | Unos 4.000 (con 600 + 600 no se alcanzaron las metas; medida) | Ajustar nuestro método **y los rivales entrenables**, con los mismos ejemplos |
| Piloto de desarrollo | 400 (propuesta) | Elegir candidato y puntos; medir discordancia, tiempo y coste |
| **Examen** | **3.000 o más** | Una sola vez |

- **No se puede reutilizar** el banco de 3.205 preguntas, ni 2WikiMultihop hasta el índice 10.575, ni HotpotQA hasta el 7.404. Ya se usaron.
- **Origen propuesto:** la mitad de un banco público no usado en el proyecto y la mitad de documentos recientes o de un cliente, posteriores al entrenamiento del modelo. Así se limita que el modelo ya sepa la respuesta. **[FIJAR: bancos, licencia y sorteo]**
- **Estratos escritos antes:** preguntas de uno y de varios pasos, preguntas que necesitan todo el contexto y preguntas sin respuesta en los documentos.
- Se eliminan duplicados y casi duplicados entre conjuntos. Las preguntas sobre un mismo documento cuentan como un bloque.
- Se mide también al modelo **sin contexto**: dice cuántas respuestas ya sabía.

## A4. Modelos

Los del paquete ya preparado: **Qwen2.5-7B-Instruct** como principal y **Mistral-7B-Instruct-v0.3** como réplica. Qwen2.5-14B queda como opción. Generación determinista, mismo motor y **mismo tamaño de lote para todos**: en nuestras pruebas, cambiar el lote cambió respuestas. El límite de salida se fija en el piloto; los 32 tokens usados antes pueden cortar respuestas.

## A5. Rivales

| Rival | Por qué |
|---|---|
| Contexto completo | Referencia de calidad |
| **Filtro por documento entrenado,** con su propio umbral | Es el rival más peligroso |
| El mismo filtro **a nuestro presupuesto** | Separa el mérito del selector del mérito del tamaño |
| **LLMLingua-2 oficial,** tres tasas | Compresor publicado. Solo se había probado en 20 preguntas |
| **Provence oficial,** dos umbrales | Poda publicada. Revisar antes licencia y código |
| Reordenador fuerte + corte **[FIJAR modelo]** | Práctica habitual |
| Prefijo estable con caché, sin recortar | Puede salir más barato que recortar |

Los rivales se ajustan con los mismos datos y el mismo esfuerzo. BM25 y TF-IDF sin entrenar van solo como suelo. Los sistemas adaptativos (Adaptive-RAG y similares) quedan para otra prueba y **no se podrá decir que se les gana**.

**Rival principal:** el de menor coste en desarrollo entre los que no pierden más de 2 puntos frente al contexto completo. Se congela antes del examen.

## A6. Métricas

**Principal:** respuesta correcta, sí o no. Vale la coincidencia normalizada con cualquier respuesta admitida, con palabras enteras. **[FIJAR: norma exacta]**

**Secundarias:** coincidencia exacta; F1; respuestas ganadas y perdidas por separado; acierto por estrato; evidencia conservada; respuestas inventadas cuando no hay respuesta. Una muestra al azar de discrepancias la juzgan dos personas sin saber de qué método viene.

La evidencia **no** sustituye a la respuesta: ya hubo aciertos perdidos con toda la evidencia presente.

## A7. Coste total contado

Por cada 1.000 preguntas:

> entrada nueva + entrada en caché + escritura de caché + salida + selector (máquina y tiempo) + reintentos + parte del entrenamiento y del etiquetado

- Dos tablas: **medida** (segundos de GPU y CPU, memoria, tokens) y **dinero** (precios con fecha y enlace). **[FIJAR: proveedor y tarifa]**
- **Caché:** tres casos, sin caché, con la que se mida de verdad y con prefijo compartido. Recortar puede perder toda la caché y salir más caro.
- **Entrenamiento:** se reparte entre un volumen declarado y se publica a partir de cuántas preguntas se recupera.
- Latencia p50 y p95 con el selector incluido.

## A8. Tamaño de la muestra

El criterio es «no perder más de un margen». Lo que manda es la **discordancia**: el porcentaje de preguntas donde un método acierta y el otro falla. Con confianza unilateral del 95 % y 90 % de potencia, si en realidad empatan:

> n ≈ 8,564 × discordancia / margen²

| Discordancia | Margen de 2 puntos | Margen de 1 punto |
|---:|---:|---:|
| 7,25 % | 1.552 | 6.209 |
| 9 % | 1.927 | 7.707 |
| 11,5 % | 2.462 | 9.848 |
| 16,3 % | 3.490 | 13.959 |

(Calculada. Las discordancias están medidas con Qwen de 0,5B; con uno de 7B pueden cambiar.)

- **3.000 preguntas** bastan para 2 puntos si la discordancia no pasa del 14 %.
- **Con 3.000 no se puede prometer 1 punto.** El margen propuesto antes en el proyecto era de 1 punto; exige unas 7.700 con la discordancia del 9 %.
- El piloto fija el tamaño. Con 400 preguntas la discordancia se conoce mal: se usa su **límite superior del 95 %**, no la media. Si da más del 14 %, se amplía la muestra **antes** de sellar.
- Si varias preguntas comparten documento, se aumenta según la correlación medida en el piloto.

## A9. Frontera de calidad y coste

Cada método se mide en **tres presupuestos como mínimo**, fijados en desarrollo. Se dibuja acierto frente a coste total. Solo el punto principal decide; los demás describen. Decir «dominamos la frontera» exigiría corregir por el número de comparaciones.

## A10. Criterios

**Cumple** si se dan las cuatro, con el modelo principal:
1. **Calidad frente al rival principal:** el límite inferior del 95 % (unilateral) de la diferencia de acierto está por encima de −2 puntos.
2. **Calidad frente al contexto completo:** la misma condición.
3. **Coste:** el intervalo del 95 % del coste total frente al rival queda entero por debajo de 1, y el ahorro central es de al menos un **10 %** (propuesta).
4. **Ningún estrato** pierde más de 5 puntos de forma demostrada (propuesta).

**No cumple** si el intervalo de calidad queda entero por debajo de −2 puntos, si el coste no baja de forma demostrada o si falla el punto 4. **No demostrado** en cualquier otro caso.

La réplica con Mistral se publica aparte. Si solo sale en un modelo, se dice «en Qwen2.5-7B».

**Se abandona la línea de selección por frases** si el filtro entrenado iguala nuestro coste y nuestras respuestas. En ese caso se vende el filtro sencillo con garantía.

## A11. Qué la bloquea hoy

| Bloqueo | Qué lo resuelve |
|---|---|
| **No hay selector guardado.** Se entrena dentro de un bucle y solo quedan sus elecciones para las 3.205 preguntas antiguas | Rehacerlo, guardarlo con huella y comprobar que reproduce esas elecciones |
| **No hay preguntas nuevas** | Permiso para descargarlas, licencia y sorteo |
| **Disco:** 2,1–2,2 GB libres en la lectura de hoy (el encargo hablaba de unos 4). El paquete pide 60–70 GB para modelos | Máquina con GPU |
| **GPU:** Leonardo no respondía y no hay ninguna ejecución | Acceso. Se solicitaban hasta 195,5 horas de GPU para 97 tareas; es el máximo pedido, no una medida |
| **Tiempo por pregunta con 7B desconocido.** Solo hay 1,138 s con 0,5B | Medirlo en el piloto |
| **Paquete incompleto:** no cuenta selección, caché ni facturas | Añadirlo antes de sellar |
| **Batería:** 12 % y cargando | No lanzar nada largo en el portátil |

---

# Prueba B. WeightLab con el modelo completo e inferencia real

## B1. Qué se sabe

| Medida | Resultado |
|---|---|
| Nuestro códec frente a EXL3, 0,5B, 193 artículos | **No ganamos.** Razón de KL 0,969 [0,953; 0,986] a 3 bits y 1,007 [0,987; 1,028] a 4, **gastando 0,100 bits más** |
| Lo mismo, llevado a igual tamaño (estimación) | 11,2 % y 15,5 % **más** error que EXL3 |
| Nuestro códec frente a GPTQ propio reforzado, 0,5B, 4 bits | −4,9 % de perplejidad [−5,2; −4,5] |
| WL20 en 7B, 3,498 bits | +3,97 % [−0,15; +8,46] frente a su control de 4 bits |
| WL28, solo la capa de salida del 7B | Mejora a Q5_K calibrado en seis idiomas; pierde frente a Q6_K calibrado |

**No existe hoy un 7B completo con nuestro códec ni un programa que lo ejecute.**

## B2. Puerta previa, en 0,5B

No se gasta en 7B hasta que, en documentos de desarrollo del 0,5B:
1. nuestro archivo ocupe **lo mismo o menos** que el de EXL3, y
2. el intervalo del 95 % de la razón de KL quede **entero por debajo de 1**, a 3 o a 4 bits.

Para empatar hay que bajar nuestro error a 0,90 (3 bits) y 0,87 (4 bits) veces el actual (calculada: 1/1,112 y 1/1,155). Si no se logra, la línea se queda en la capa de salida y en ayudar a elegir entre formatos existentes.

## B3. Pregunta y candidato

**¿Predice nuestro Qwen2.5-7B-Instruct comprimido más parecido al original que el mejor formato público con los mismos bytes, funcionando de verdad?**

**Un solo candidato y un tamaño principal [FIJAR: 3 o 4 bits por peso]**, el que pase la puerta. El objetivo de tamaño es el archivo del rival, no los «bits nominales».

## B4. Datos reservados

| Conjunto | Contenido |
|---|---|
| Calibración | **La misma para todos** los métodos que la admitan. **[FIJAR: textos y tamaño]** |
| Desarrollo | Elegir ajustes y medir la variación entre documentos |
| **Examen** | **507 documentos nuevos:** 169 en cada uno de 3 idiomas. **[FIJAR: idiomas]** |
| Bancos públicos | WikiText-2 completo, C4, MMLU, GSM8K y HumanEval, para comparar con lo publicado |

- Los textos de WL27, de WL28 y del examen de EXL3 ya se usaron y no valen.
- Un documento es una unidad; los casi duplicados cuentan como uno.
- Solo se promete algo sobre los idiomas y tipos de texto sorteados.

## B5. Rivales

| Rival | Condición |
|---|---|
| **EXL3 oficial** | Programa original, en GPU compatible. En 0,5B no se ejecutó el original |
| **llama.cpp oficial** | Con matriz de importancia, familias IQ y Q, y su reparto automático por tamaño (`--target-size`) |
| **GPTQ y AWQ oficiales** | Archivos publicados, sin tocar |
| Modelo original | Referencia de KL y de tareas |
| WL28 en la salida | Solo para separar cuánto aporta el cuerpo y cuánto la salida |

Tamaños ya anotados para el 7B, de donde salen los puntos de comparación:

| Archivo | GB |
|---|---:|
| GPTQ-Int4 | 5,60 |
| Q5_K_M | 5,44 |
| IQ4_XS | 4,22 |
| IQ3_M | 3,57 |
| IQ3_XS | 3,35 |

**Rival principal:** el mejor en desarrollo con un tamaño igual al nuestro. Si no existe el tamaño exacto, el rival puede ocupar menos, nunca nosotros más.

## B6. Métricas

**Calidad**
- **Principal:** KL frente al original, por documento, como razón con el rival.
- Perplejidad, documentos malos, MMLU, GSM8K y HumanEval, emparejadas por pregunta.
- Mismo motor de evaluación para todos. Si no es posible, medir antes la diferencia entre motores: en 0,5B fue del −0,011 %. Ojo: llama.cpp solo puntúa la segunda mitad de cada ventana.

**Funcionamiento real,** cada uno en su propio motor y en la misma máquina
- Memoria máxima servida, tiempo de carga, tiempo hasta el primer token, tokens por segundo con lote 1 y 16, y energía si el equipo la mide.
- Nuestro modelo debe ejecutarse **desde los pesos comprimidos**. Descomprimir a 16 bits al cargar no cuenta como ahorro de memoria.
- Repeticiones alternadas y mediana. **[FIJAR: número]**

El error de los pesos, el coseno y la divergencia en calibración **no** cuentan como calidad: ya nos engañaron antes.

## B7. Coste total contado

- **Bytes:** todo lo necesario para usarlo, incluidas escalas, tablas, vocabulario y capa de salida.
- **Comprimir:** horas de máquina, memoria máxima, disco temporal e **intentos descartados**.
- **Servir:** memoria, tiempo y energía por 1.000 tokens.
- **Punto de equilibrio:** cuántos tokens hay que servir para recuperar lo gastado en comprimir.

## B8. Tamaño de la muestra

En el examen de EXL3, la razón de KL varió entre documentos con una desviación de unos 0,150 (calculada desde sus registros, 0,5B). Con confianza bilateral del 95 % y 90 % de potencia:

| Diferencia que se quiere detectar | Documentos |
|---:|---:|
| 2 % | 591 |
| 3 % | 263 |
| 4 % | 148 |
| 5 % | 95 |

- **507 documentos** detectan una diferencia global de un **2,2 %**; 169 por idioma, de un 3,7 % en cada uno (calculada).
- **Por qué 169:** permite un documento malo por idioma y aún certificar menos del 5 % de documentos malos, con la confianza repartida entre hasta 29 idiomas ([compresion_calidad](../investigacion/compresion_calidad/INFORME.md)). Con solo tres idiomas hay más holgura.
- La desviación puede ser otra en 7B: se vuelve a medir en desarrollo antes de sellar.
- En MMLU, GSM8K y HumanEval el tamaño es el que es. Diferencias pequeñas quedarán como «no demostrado».

## B9. Frontera de calidad y coste

Tres tamaños, cerca de 3, 3,5 y 4 bits por peso, para nosotros, EXL3 y llama.cpp. Dos gráficos: KL frente a **bytes totales** y KL frente a **tokens por segundo**. Solo el tamaño principal decide.

## B10. Criterios

**Cumple** si se dan las cinco:
1. **Tamaño:** nuestro archivo completo ocupa lo mismo o menos que el del rival principal.
2. **Predicciones:** el intervalo del 95 % de la razón de KL queda entero por debajo de 1, **frente a EXL3 y frente a llama.cpp**.
3. **Calidad absoluta:** en cada idioma, la prueba certifica una subida media de pérdida menor del 2 %, con tope por documento de 0,10 nats, y menos del 5 % de documentos malos. Si un rival no la cumple a ese tamaño, también se publica.
4. **Tareas:** ninguna empeora de forma demostrada frente al rival.
5. **Uso real:** memoria máxima no mayor y velocidad no inferior al 95 % de la del rival (propuesta) en la misma máquina.

**No cumple** si nuestro archivo es mayor, si el intervalo de KL queda entero por encima de 1 frente a alguno de los dos, si alguna tarea empeora de forma demostrada o si falla el punto 5. **No demostrado** en los demás casos.

**Ganar en calidad pero no en velocidad** se publica así: «mejor archivo, no mejor servicio». No es éxito.

**Qué no se podrá decir aunque salga bien:** que el códec sea nuevo (combina piezas de la familia QTIP), que valga para otros modelos o que valga para idiomas no probados.

## B11. Qué la bloquea hoy

| Bloqueo | Qué lo resuelve |
|---|---|
| **Perdemos frente a EXL3 en 0,5B** | La puerta previa |
| **No hay motor** para nuestro códec con el modelo completo | Escribir el descodificador y comprobar que da los mismos resultados que el de referencia |
| **EXL3 necesita GPU** NVIDIA o AMD; el Mac no sirve | Máquina alquilada o cedida |
| **Disco:** 2,1–2,2 GB libres. La comparación de 7B pide 17,6 GB; el margen recomendado en el proyecto es de unos 32 | Máquina externa o disco |
| **Los pesos del 7B no están en este Mac** | Permiso para descargarlos |
| **Memoria:** 24 GB. El original en 16 bits cabe justo | Hacer el original y la compresión fuera |
| **Batería:** 12 % y cargando | Nada de cálculos largos aquí |

---

# Orden propuesto

1. **A, sin GPU:** rehacer y guardar el selector y comprobar que reproduce las elecciones antiguas.
2. **B, en 0,5B:** intentar la puerta previa.
3. **Decidir** máquina, presupuesto y descargas. Son decisiones del propietario; este borrador no las autoriza.
4. **Piloto de A** con 400 preguntas en 7B: fija discordancia, tiempo, coste y tamaño final.
5. **Sellar A** y ejecutarla una vez.
6. **B en 7B,** solo si se superó la puerta.

**Antes de sellar cada prueba:** rellenar todos los **[FIJAR]**, que otra persona revise criterios y código, y probar el proceso entero con datos de desarrollo.

# De dónde salen los datos

- `AUDITORIA_WEIGHTLAB.md`, secciones 59–71, y los `PREREGISTRO_*.md`: WL27, WL28, códec, EXL3 y estilo de los criterios.
- `politicas_contexto` y los informes LXII, LXIV y LXVIII: políticas, rivales y límites de contexto.
- `questions.jsonl.gz` del paquete IX_Lanzar: tokens y evidencias. Las discordancias las he calculado desde los registros emparejados con Qwen de 0,5B.
- [PATRIMONIO.md](PATRIMONIO.md): reglas de parada, garantías y negativos aplicables.
- Disco, memoria y batería: leídos hoy en este Mac.
