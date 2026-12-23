# Interacciones LXI • evidencia, coste y transferencia

Informe privado. El resultado más defendible es una mejora sobre el selector de enlaces de LX en HotpotQA. De 1.205 preguntas finales con documentos ya recuperados, p995 conserva todos los títulos de apoyo en 1.200, frente a 1.087 con LX. Usa 774.661 tokens frente a 805.052 con LX y 1.711.692 con todo. La diferencia frente a LX en tokens es 3,78 %. El ahorro del 54,74 % utiliza como referencia el contexto íntegro. El primer umbral previsto, p99, solo consiguió 98,76 % de cobertura. p995 estaba previsto como alternativa. El resumen de LX de 91,2 % procede de otras preguntas.

| Vía local adoptada | Resultado | Qué no sabemos |
|---|---|---|
| 1. Selección de evidencia | 99,59 % de cobertura con el segundo umbral | Generalización a búsquedas abiertas, idiomas y dominios distintos |
| 2. Calidad y recuperación adaptativa | En 100 preguntas el lector pasa de 19 a 22 aciertos | Equivalencia de respuestas generativas, citas y costes de reintento |
| 3. WeightLab | Qwen 7B cuantizado completo recorrido en CPU. El redondeo conjunto de activaciones pierde | Calidad sobre un banco extenso, GPU y nueva cuantización completa de pesos |
| 4. Certificación y coste | 600 simulaciones de señal y selector local reproducible con costes parametrizados | Ahorro facturado, protección industrial y novedad |

## Por qué importa el comparador

En el primer tramo de 100 preguntas un lector extractivo conservó los 23 aciertos completos y añadió cinco con el filtro individual boost. En el tramo de 100 del selector de parejas se conservaron los 19 y se añadieron tres con p995. En este último, 15 predicciones cambiaron, F1 medio pasó de 33,57 a 37,67 sobre 100. Un control de tres documentos consiguió 23 aciertos y p99 obtuvo 24. Seleccionar más evidencia no necesariamente mejora un lector sensible a distractores. Con 19 aciertos originales y cero pérdidas, el límite superior unilateral al 95 % bajo independencia es todavía 14,6 % de esos aciertos. La muestra no permite anunciar equivalencia. Ver results4200.csv, results6200.csv y metrics.log.

En 21 preguntas del primer tramo se ejecutaron los pesos de LLMLingua-2 en un modo propio de ranking documental. El control retuvo todos los apoyos en 10 y acertó dos respuestas, frente a 21 y cuatro de boost. El contexto completo acertó tres. La comparación es parcial, usa otra unidad de selección y no mide la implementación oficial. No se completó el clasificador y la infraestructura de recuperación de Adaptive-RAG. No queda demostrada superioridad sobre ambos.

## Cambio de dominio

Con p995 congelado, en las primeras 300 preguntas de 2Wiki la cobertura fue 293/300 y la reducción de 308.288 a 193.703 tokens, un 37,17 %. Siete activaron el respaldo por títulos duplicados. Con dos apoyos se conservaron 236/237 y con cuatro 57/63. Se adaptó luego un modelo con 600 ejemplos y 600 de calibración. En otras 1.000 preguntas la referencia congelada cubrió 982, la adaptación conservadora 995 y la más agresiva 985. Los ahorros fueron 37,02 %, 33,51 % y 51,97 %. El umbral conservador retuvo las 221 preguntas de cuatro apoyos y perdió cinco de las 779 de dos. Estos cambios de comportamiento justifican medir por subgrupo.

En las primeras 50 preguntas del tramo de 1.000, el lector acierta 5 con todo y los mismos 5 con local995. La variante local99 obtiene 6. El control de respuesta tiene una tasa de acierto demasiado baja para certificar calidad comercial. Las entradas de los dos bancos están en inglés. No se midieron tokens internos de razonamiento, llamadas evitadas ni latencia de servicio.

## Tope individual y transferencia adicional

El diagnóstico posterior hard.py ordena por la puntuación p995 y empaqueta bajo el mismo límite por petición que los controles simples. Conservó los apoyos de 1.181/1.205 (98,01 %), con 796.452 tokens (53,47 % menos). Bajo ese mismo límite LX alcanzó 1.087 y BM25 801. El corte fijo impide conservar la garantía de rango. Este diagnóstico fue posterior y debe replicarse.

En otra evaluación de 2Wiki se entrenó con los primeros 2.500 ejemplos ya explorados, se calibró con los siguientes 1.500 y se evaluó sobre otros 1.500. La variante principal mix11 combina por media geométrica la puntuación individual y la de parejas. Los sufijos 7, 11 y 15 designan posiciones de orden en la calibración. Los porcentajes siguientes se refieren a esta tercera partición. Ver hybrid.log para el número de preguntas repetidas y desglose.

| Método | Preguntas completas | Ahorro de tokens |
|---|---:|---:|
| full | 1500 / 1500 | 0.00 % |
| frozen | 1469 / 1500 | 38.42 % |
| mix11 | 1482 / 1500 | 53.98 % |
| mix7 | 1493 / 1500 | 52.62 % |
| mix15 | 1479 / 1500 | 54.39 % |
| pair7 | 1484 / 1500 | 53.34 % |
| pair11 | 1482 / 1500 | 53.82 % |
| pair15 | 1481 / 1500 | 54.07 % |
| doc7 | 1488 / 1500 | 51.45 % |
| doc11 | 1487 / 1500 | 52.23 % |
| doc15 | 1483 / 1500 | 53.03 % |

Las variantes alternativas se informan completas para evitar seleccionar retrospectivamente una ganadora. No se ha medido calidad generativa en esta partición.

## Archivos de decisión

- Manuscrito.md recoge el argumento matemático, los supuestos y la bibliografía.
- WeightLab.md documenta el modelo completo, el contraejemplo y la prueba de señales.
- Piloto_IP.md separa economía hipotética, revisión de antecedentes y piloto aún sin contratar.
- Reproduccion.md contiene los pasos y dependencias. El paquete conserva el núcleo usado aquí y los resultados individuales de LXI. Los históricos y pesos grandes se mantienen por separado.

Recomendación de producto. Ensayar el selector en paralelo con un asistente documental interno que ya disponga de documentos candidatos y registros de costes. No ofrecer todavía un compromiso de ahorro ni de calidad. La prioridad es medir pérdidas de aciertos en un generador real y coste neto frente al sistema del cliente.
