# Interacciones LXIII — recuperación y auditoría (21/12/2026)

Copia de trabajo independiente del original. Se recuperó la ejecución interrumpida/en curso y su salida final: las 28 capas de Qwen2.5-7B-Instruct (WeightLab 12 F cuantizado) finalizaron en 694,663 s de pared y 1966,283 s de CPU; el log está en wl12/run63c.log. Se conservaron los intentos previos, el historial y los resultados negativos.

## 1. Auditoría de LXII
ZIP original: 109 entradas, CRC correcto. Las 5076 preguntas documentales dan 5.222.281 tokens completos, 2.567.574 seleccionados, 5052 evidencias completas (99,53 %). La selección reduce 50,83 %. En las 150 filas de generación histórica con FLAN-T5-Small: 155310→76412 tokens de entrada, 838→759 de salida; 1000,474935→574,810168 s CPU incluyendo selector; 33→46 coincidencias exactas, 18 ganancias y 5 pérdidas. No se repitió la inferencia FLAN: se recomputaron los resultados individuales archivados. En las 20 preguntas de LLMLingua-2 oficial, 9964 tokens y 2 aciertos; LXII y el selector sencillo de presupuesto igualado: 7708 y 5 aciertos ambos. No demuestra superioridad general.

## 2. Ensayo recuperado 7B
Opinión léxica inglesa Hu–Liu/NLTK, 2000 palabras distintas, 1000 por clase, 400 calibración/1600 evaluación, semilla 6301. El motor ejecutó capas completas sobre pesos cuantizados previamente por WeightLab, en CPU. Clasificación restringida a dos etiquetas +/− mediante logits, no generación libre, no GPU, no BF16 completo ni ChatGPT/Claude comercial. El protocolo original precede a la puntuación; se conservan los hashes.

| Política | Aciertos /1600 | Aciertos originales perdidos | Entrada | Reducción | Reintentos |
|---|---:|---:|---:|---:|---:|
| Prompt largo (12 parejas de ejemplos) | 912 | 0 | 187200 | 0% | 0 |
| Prompt corto (3 parejas; control sencillo) | 1408 | 20 | 72000 | 61,54% | 0 |
| Sin ejemplos | 1082 | 461 | 33600 | 82,05% | 0 |
| Cascada calibrada por margen | 1264 | 9 | 107919 | 42,35% | 307 |
| Cascada conservadora | 919 | 0 | 222228 | −18,71% | 1284 |

Las ganancias del prompt corto (516) no compensan las 20 pérdidas en un objetivo de conservación estricta por pregunta. El prompt largo es un control de pocos ejemplos, no un baseline óptimo industrial; la variante corta sencilla tampoco es una invención. La cascada conservadora conserva los aciertos observados pero gasta más; no certifica universalmente. Con precios hipotéticos sin caché, corto ahorra 59,50%, cascada 40,32%, conservador aumenta coste 20,75%. Con caché de prefijo y descuento hipotético 90%, los cambios son +43,45%, +23,94% y −36,88%. No son facturas.

Se exploró además cascada de tres etapas sin ejemplos→corto→largo, ajustada solo en 400 ejemplos: 1264 aciertos, 11 pérdidas, 26,51% ahorro de entrada. Umbral retrospectivo corto→largo que captura todas las pérdidas de evaluación: 695 reintentos, ahorro máximo observado 18,10% dentro de esa familia de umbrales; no es una política deployable, pues usa etiquetas de test. Un caso 2Wiki binario preseleccionado: 517→180 tokens, predicción no→sí correcta; no evidencia estadística.

## 3. Nueva auditoría de presupuesto documental
2WikiMultiHopQA, 2000 preguntas adicionales (filas 10576–12575, no incluidas en las 5076 de LXII; la cohorte ya existía en una auditoría histórica LXI). LXII congelado. Ajuste 750 preguntas filas 4000–4749, calibración 750 filas 4750–5499, ninguna etiqueta de test usada para seleccionar documentos. Se ensayaron variantes de umbral por doc/pareja y APS/ponderación de coste, riesgo nominal 0,005 bajo intercambio estadístico; no garantía individual. Se conservan protocolo y script.

| Método | Tokens entrada | Evidencia completa /2000 | Ahorro vs todo |
|---|---:|---:|---:|
| Todo | 2089091 | 2000 | 0% |
| LXII congelado | 1036503 | 1989 | 50,38% |
| Parejas calibradas | 1047982 | 1997 | 49,84% |
| APS mezcla | 1081192 | 1994 | 48,25% |
| Nuevo APS ponderado por coste | 1069198 | 1995 | 48,82% |

El control de parejas calibradas domina la nueva ponderación de coste. No se proclama una victoria. El éxito de selección documental no implica respuesta correcta del generador. El objetivo estricto (>50% y sin pérdidas de respuestas) no se ha cumplido.

## 4. Optimizador económico y caché
Replay de las 150 respuestas históricas, no llamadas API en vivo. Costes hipotéticos $2/M entrada, $0,2/M lectura cacheada, $2,5/M escritura (definido en el módulo, no aplicada en este replay), $8/M salida y $1/h CPU selector. Gate elige compresión solo si el coste de entrada esperado más el overhead es menor, con autorización externa; no resuelve certificación semántica. Cobertura de caché especificada exógenamente. Costes incluyen selector; no integración, energía, fallos de producción, etc.
- Sin caché: +49,50% ahorro estimado, cinco pérdidas.
- Caché original 50% que se pierde al comprimir: siempre comprimir +9,73%, gate +19,76%, tres pérdidas.
- Caché original 80% que se pierde: siempre comprimir −71,08%, gate +1,94%, una pérdida.
- Caché 80% preservada: +46,38%, cinco pérdidas.
Estos son cálculos hipotéticos con salidas históricas, no ahorro monetario neto demostrado.
La memoria exacta (core63.py) tiene TTL, separación por tenant/ACL/versión/modelo/parámetros; se probó con repeticiones artificiales, no memoria semántica ni sistema de producción.

## 5. Originalidad, competencia y protección
Antecedentes próximos: US20250335492A1 (selección conformal multietiqueta en RAG), US20260147799A1 (optimización documental bajo presupuesto de tokens); guías EPO 2026, G-II 3.3.1 (métodos matemáticos, efecto técnico). No se acredita novedad ni actividad inventiva. No se recomienda patente amplia; revisión profesional antes de divulgar detalles. LLMLingua-2 se ejecutó en LXII; no se pudo completar su nueva ejecución 7B, ni Adaptive-RAG, CAS, TRAQ u otros sistemas avanzados. La regla de margen es conocida; ventaja de presupuesto óptimo propia no acreditada.

## 6. Reproducción y conservación
Archivos originales LXII, LXI y auditoría comparativa anteriores anidados sin cambios. LXIII contiene código original, salida recuperada y scripts de auditoría. El modelo cuantizado no se duplica: recuperar las siete partes WeightLab_12_F_01_de_07.zip a _07_de_07.zip de los archivos guardados y colocarlas como /tmp/lxi12/p1.zip…p7.zip (o indicar PARTS). WEIGHTS.sha256 valida los archivos internos en el lector. La ruta absoluta histórica es configurable editando scripts en una copia. El motor requiere Linux x86-64, compilador C++/OpenMP, AVX2/FMA, NumPy/SciPy; leer wl12/LEEME.md. plan.json ya contiene los ids; ejecutar desde wl12: bash build.sh y python run63.py (usar entorno original para rendimiento comparable). Para repetir la puntuación sin los pesos: desde LXIII, python score63.py, python cascade_frontier.py, python cache_router.py, python audit.py. Para repetir el banco documental: obtener el parquet 2Wiki de la fuente y revisión documentadas en LXII, guardarlo en /tmp/wiki.parquet, instalar numpy/pandas/scipy/pyarrow/tokenizers/tiktoken; python budget_audit.py. Puntuación y datos archivados permiten inspeccionar resultados sin descargar los pesos. Rutas y dependencias heredadas pueden requerir ajustes.

## 7. Próximo experimento (no ejecutado)
Generación libre en modelos 7B+ con 2000 preguntas como mínimo, separación por fuente/tiempo, y conjunto bloqueado. Comparar misma versión/modelo/temperatura/presupuesto con todo el contexto, recuperación neuronal, LLMLingua-2 oficial, Adaptive-RAG y un selector sencillo con presupuesto y caché propios. Registrar EM/F1, calidad semántica revisada ciega, pérdidas por pregunta, abstenciones, nuevos tokens y llamadas de verificación, caché lectura/escritura, latencia, memoria GPU, energía y coste real. Exigir cero pérdidas observadas para la meta estricta, no confundirlo con garantía universal. Mantener ramas Context, Memory, Cache, Weights, Compute, Agents, Routing, Certification, Optimizer, sin degradar las líneas Sensing y matemáticas. No presentar el SDK como certificado universal o producto industrial listo.
