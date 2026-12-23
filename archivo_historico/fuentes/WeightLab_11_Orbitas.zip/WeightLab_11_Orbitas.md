# WeightLab 11 · Órbitas

20 de diciembre de 2026 · Informe privado · Barrido de almacenamiento y calidad

**Resultado del barrido.** En la primera muestra, el modelo de 4,0 bits obtuvo la menor perplejidad y fue el único del barrido original que cumplió el límite del 2 %. En el segundo lote, su variación fue de +3,64 % frente a GPTQ. El resultado se mantuvo por encima del umbral al omitir por turnos cada uno de los ocho fragmentos del segundo lote. El equilibrio que da la misma prioridad a los bytes y a la calidad se situó en 3,3 bits. La sección 7 detalla las cinco variantes exploratorias adicionales, incluidas dos maneras de mejorar la primera medición a 3,9 sin aumentar el tamaño.

## 1. Tres decisiones diferentes


| Criterio | Tope en bits | Bits efectivos | GB | PPL | Variación¹ | Límite superior² |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Menor tamaño observado al 2 % | 4,0 | 3,999988 | 3,808 | 20,5694 | −1,67 % | +6,76 % |
| Menor tamaño con respaldo simultáneo | — | — | — | — | — | — |
| Menor perplejidad | 4,0 | 3,999988 | 3,808 | 20,5694 | −1,67 % | +6,76 % |
| Equilibrio sin restricciones | 3,3 | 3,299857 | 3,141 | 22,8643 | +9,30 % | +17,52 % |
| Equilibrio que pasa el 2 % observado | 4,0 | 3,999988 | 3,808 | 20,5694 | −1,67 % | +6,76 % |

¹ Variación de perplejidad respecto de GPTQ, el control de 4 bits con menor pérdida media de la primera muestra. Se exige un resultado estrictamente inferior a 21,337860. Un signo positivo indica empeoramiento. GB decimales. El guion indica que ningún candidato satisfizo el criterio.

² Límite superior aproximado al 95 % con ajuste simultáneo de candidatos y controles mediante remuestreo por ventana. No es un certificado universal. La primera muestra tiene ocho ventanas y ya se utilizó en otros ensayos.

**Mínimo estadístico.** No se pudo demostrar con este procedimiento que un candidato se mantenga por debajo del 2 % al generalizar.

**Candidatos que pasan puntualmente en ambos lotes.** Ninguno de los que se repitieron.

El compromiso minimiza la distancia al ideal de menor almacenamiento y menor pérdida logarítmica tras normalizar ambas variables por su rango observado. Con un peso del 25 %, 50 % o 75 % para el almacenamiento, el tope elegido es, respectivamente, 4,0, 3,3, 2,9 bits. Estos pesos son preferencias explícitas. Las consecuencias se pueden explorar en la vista interactiva.

**Qué puede cambiar la conclusión.** La condición es PPL del modelo dividido por la menor PPL de las referencias, estrictamente por debajo de 1,02. Si otro método de cuatro bits obtuviera en exactamente estas posiciones una PPL de 20,166118 o menor, el candidato de 4,0 dejaría de cumplir el criterio, salvo redondeo en la última cifra. Frente al propio BF16, el cambio de ese candidato fue +5,14 %.

El modelo de 3,3 reduce el tamaño un 17,50 % frente al de 4,0. A cambio, su perplejidad aumenta un 11,16 % respecto de ese modelo. Si el 2 % es obligatorio, el equilibrio sin restricciones queda descartado.

## 2. Qué se midió

Se recodificaron las 196 proyecciones y las dos matrices del vocabulario directamente desde Qwen2.5‑7B‑Instruct BF16. Se contaron los 7.615.616.512 parámetros originales de los 339 tensores. La evaluación incluye 28 bloques, atención causal, proyecciones MLP, sesgos, normalizaciones, entrada, salida y las 152.064 clases. La lectura se realizó por capas en CPU con productos en FP32. La tasa incluye configuración, tokenizador, estructura de formato, matrices pequeñas, tablas, escalas, permutaciones e índices. Los elementos comunes ocupan 408949525 bytes por modelo y están incluidos en cada fila. No se cuenta el software genérico de inferencia.

La calibración usó 768 entradas de WikiText‑2 raw en inglés. Cada prueba aporta 1.024 predicciones agrupadas en ocho contextos independientes en la ejecución, sin filtrar palabras por frecuencia. El segundo lote usa textos distintos del primero. Ninguno es una validación de terceros. Los tres archivos de índices y sus comprobaciones se documentan en ControlMuestras.md.

| Referencia | Bits efectivos³ | PPL principal | Aciertos de 1.024 | PPL adicional | Aciertos de 1.024 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen BF16 | 16,0000 | 19,5629 | 449 | — | — |
| GPTQ | 5,85679 | 20,9195 | 445 | 19,3213 | 452 |
| AWQ | 5,85201 | 22,4665 | 428 | 20,2986 | 451 |
| GPTQ-E8 | 3,96149 | 21,9237 | 427 | 20,2547 | 446 |

³ BF16 se expresa por su tasa de pesos. Las dos referencias oficiales conservan entrada y salida FP16. Se contabilizan sus archivos safetensors con cabeceras, sin sumar los JSON externos. GPTQ‑E8 es un control de tasa efectiva que mantiene el núcleo GPTQ y las tablas de Órbitas 10. Se usa una sola referencia por lote, elegida por menor NLL global. No se ha demostrado que sea la mejor implementación de cuatro bits existente. El nuevo lector GPTQ reprodujo sin diferencias las pérdidas y las predicciones nominales archivadas del primer lote.

## 3. Las 16 medidas del modelo completo


| Tope | Bits reales | Bytes | PPL | Frente a GPTQ | Frente a AWQ | Frente a GPTQ‑E8 | Aciertos | Pareto |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2,5 | 2,499863 | 2379749505 | 25,1447 | +20,20 % | +11,92 % | +14,69 % | 412 | Sí |
| 2,6 | 2,599838 | 2474921477 | 25,0912 | +19,94 % | +11,68 % | +14,45 % | 415 | Sí |
| 2,7 | 2,699859 | 2570136331 | 24,9949 | +19,48 % | +11,25 % | +14,01 % | 413 | Sí |
| 2,8 | 2,799862 | 2665334520 | 24,8890 | +18,98 % | +10,78 % | +13,53 % | 409 | Sí |
| 2,9 | 2,899842 | 2760510267 | 24,2586 | +15,96 % | +7,98 % | +10,65 % | 416 | Sí |
| 3,0 | 2,999806 | 2855671157 | 24,2642 | +15,99 % | +8,00 % | +10,68 % | 419 | — |
| 3,1 | 3,099834 | 2950893646 | 23,6488 | +13,05 % | +5,26 % | +7,87 % | 419 | Sí |
| 3,2 | 3,199825 | 3046079865 | 23,1952 | +10,88 % | +3,24 % | +5,80 % | 430 | Sí |
| 3,3 | 3,299857 | 3141305470 | 22,8643 | +9,30 % | +1,77 % | +4,29 % | 433 | Sí |
| 3,4 | 3,399830 | 3236475250 | 22,7738 | +8,86 % | +1,37 % | +3,88 % | 429 | Sí |
| 3,5 | 3,499831 | 3331671316 | 22,9307 | +9,61 % | +2,07 % | +4,59 % | 435 | — |
| 3,6 | 3,599807 | 3426844158 | 22,8171 | +9,07 % | +1,56 % | +4,07 % | 434 | — |
| 3,7 | 3,699829 | 3522059495 | 22,3252 | +6,72 % | −0,63 % | +1,83 % | 432 | Sí |
| 3,8 | 3,799682 | 3617115335 | 22,0418 | +5,36 % | −1,89 % | +0,54 % | 440 | Sí |
| 3,9 | 3,899996 | 3712609219 | 21,7148 | +3,80 % | −3,35 % | −0,95 % | 440 | Sí |
| 4,0 | 3,999988 | 3807796987 | 20,5694 | −1,67 % | −8,44 % | −6,18 % | 447 | Sí |

No se impuso monotonía a la perplejidad. Se eligió una de dos codificaciones E8 por grupo de 512 canales con realimentación triangular del error. El incremento de precisión favorece primero los bloques iniciales y reserva el sobrante para la parte final. La columna Pareto incluye las soluciones que ninguna otra iguala o mejora en las dos métricas con al menos una mejora estricta. Una sola asignación por presupuesto no abarca todas las maneras posibles de repartir esos bits. El fichero grid.csv incluye las variaciones sin redondear.

**Cómo interpretar el ahorro.** El modelo de 4,0 ocupa 3,8078 GB con sus archivos auxiliares, un 31,70 % menos que los pesos oficiales de GPTQ, que ya suman 5,575 GB sin añadir sus JSON. Respecto del control GPTQ‑E8 de 3,9615 bits, que también cuenta su información auxiliar, necesita 36,65 MB más. La mejora observada en ese caso se obtiene con algo más de espacio. Las cifras no son una medida de VRAM ni de latencia.

## 4. Comprobación en otro lote

Se eligieron los casos antes de mirar sus resultados en el lote adicional. La regla figura en confirm.md. El segundo umbral es 19,707689 respecto de GPTQ. Los límites de la extensión se ajustan simultáneamente al subconjunto repetido y a sus tres controles.

| Tope | PPL adicional | Variación | Límite superior 95 % | Aciertos | Pasa en ambos lotes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 3,3 | 22,1131 | +14,45 % | +21,44 % | 447 | — |
| 3,9 | 20,9407 | +8,38 % | +14,01 % | 444 | — |
| 4,0 | 20,0239 | +3,64 % | +7,51 % | 444 | — |

No se puede extraer un mínimo del segundo lote entre todas las tasas porque solo se repitió esta selección. Mantener el umbral en dos mediciones puntuales no garantiza no inferioridad en producción.

**Qué pasa al juntar los textos.** En un resumen posterior, las 2.048 posiciones de ambos lotes dan una PPL de 20,2948 para 4,0 y de 20,1045 para GPTQ. La diferencia es +0,95 %. Se promedian pérdidas en nats antes de exponenciar. El límite superior unilateral aproximado al 95 % es +5,55 % al considerar las tres tasas repetidas y los tres controles. El cálculo de pooled.json condiciona a esa selección. No corrige haber elegido los tres modelos con la muestra inicial. Agrupar los textos no resuelve el incumplimiento del segundo lote ni permite establecer un mínimo conjunto entre 16 configuraciones.

## 5. Sensibilidad al texto


| Tolerancia | Menor tope observado | Menor tope con límite superior admisible |
| --- | ---: | ---: |
| 0 % | 4,0 | — |
| 0,5 % | 4,0 | — |
| 1 % | 4,0 | — |
| 2 % | 4,0 | — |
| 5 % | 3,9 | — |

En el umbral cero se admite igualdad. Para los demás se exige mejora estricta sobre el límite. El procedimiento principal utiliza 20.000 réplicas pareadas por fragmentos con semilla 20261220. La auditoría adicional enumera todas las multiplicidades enteras de las ocho ventanas. Hay 6.435 vectores de recuentos no negativos cuya suma es ocho. Para cada vector de recuentos se suman los 8! divididos por los factoriales de los recuentos. La suma de esas multiplicidades es 8⁸ = 16.777.216. Cada modelo usa el mismo vector en cada comparación.

| Selección en la primera muestra | Veces que se mantiene al remuestrear |
| --- | ---: |
| Menor perplejidad | 99,94 % |
| Equilibrio | 44,79 % |
| Mínimo del 2 % o ausencia | 58,14 % |

La enumeración elimina el error Monte Carlo dentro del esquema de remuestreo, pero no amplía el conjunto de textos. La fracción de réplicas que no encuentra ningún candidato admisible al 2 % es 14,23 %. En outcomes.json y resampling.json se registran las bandas, el cambio de ganador y el efecto de omitir cada ventana.

## 6. Dónde se pierde la calidad

Cambié solo la matriz de salida y conservé exactamente los estados finales de la muestra principal. Cuando todo lo demás está en BF16, la salida comprimida lleva la perplejidad de 19,5629 a 19,7595 (+1,00 %). Al recuperar la salida BF16 en los candidatos, su carga aumenta en 850,62 MB. Estas variantes de diagnóstico quedan fuera del barrido principal.

| Tope inicial | PPL comprimida | PPL con salida BF16 | Efecto de comprimir salida | Ventanas a favor de BF16 | Interacción en nats |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2,5 | 25,1447 | 24,8278 | +1,28 % | 8/8 | 0,00269 |
| 3,3 | 22,8643 | 22,6370 | +1,00 % | 7/8 | −0,00001 |
| 3,9 | 21,7148 | 21,4799 | +1,09 % | 8/8 | 0,00088 |
| 4,0 | 20,5694 | 20,3632 | +1,01 % | 6/8 | 0,00008 |

La columna de efecto compara la salida comprimida con la salida BF16 sobre el mismo estado. El término de interacción es la diferencia entre el efecto en pérdida logarítmica de comprimir la salida con el resto comprimido y el mismo efecto con el resto en BF16. En contraste.md se demuestra la descomposición exacta. La parte anterior a la salida incluye los embeddings. No se pueden separar estos de los 28 bloques mediante esta prueba.

A 3,9 bits, ni siquiera restaurar la matriz BF16 completa al final reduce la perplejidad por debajo de 21,3379. Hay que revisar el reparto de precisión antes de esa proyección si se mantiene la misma familia de técnicas.

## 7. Exploración posterior entre 3,9 y 4,0

Tras ver la curva primaria se localizaron los cambios de 3,9 a 4 en los bloques 24, 25 y 26, numerados desde cero. El estudio complementario contiene dos nuevas asignaciones al mismo tope y tres tasas intermedias. Las primeras comparten con el modelo de cuatro bits los 22 primeros bloques y el último. Atención prioriza esta operación en todos los bloques restantes. Intercambio altera el orden relativo de prioridad de los bloques 23 y 25. Las tasas intermedias incorporan las mejoras de 3,9 a 4 en orden de profundidad. Estas pruebas no sustituyen los resultados de la rejilla fijada de antemano.

| Variante | Bits reales | GB | PPL principal | Variación | PPL adicional | Variación | <2 % ambas |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3,9 · Atención | 3,899937 | 3,713 | 21,3230 | +1,93 % | 20,2702 | +4,91 % | — |
| 3,9 · Intercambio | 3,899990 | 3,713 | 21,0574 | +0,66 % | 20,2458 | +4,79 % | — |
| 3,925 | 3,924954 | 3,736 | 21,4232 | +2,41 % | 20,7430 | +7,36 % | — |
| 3,950 | 3,949991 | 3,760 | 21,1621 | +1,16 % | 20,6466 | +6,86 % | — |
| 3,975 | 3,973991 | 3,783 | 21,0697 | +0,72 % | 20,2696 | +4,91 % | — |

Al cambiar la prioridad de los bloques 23 y 25, se quitaron aproximadamente 54,23 MB al primero y se añadieron 54,18 MB al segundo. Una pequeña parte del resto se usó en el 26. El archivo completo ocupa 5.387 bytes menos. Frente a la versión original de 3,9, la variación de PPL fue −3,03 % en la primera muestra (7/8 ventanas favorables) y −3,32 % en la segunda (8/8). Es una comparación de repartos completos. No establece por sí sola el efecto causal aislado del bloque 25.

Los cinco modelos se compararon con los mismos controles originales de cada lote. El archivo refine.json informa de los límites superiores simultáneos de cada lote con las tasas exploratorias incluidas. Ese ajuste no corrige la elección a posteriori del diseño. El recorrido complementario repitió también el candidato de 4,0 y obtuvo una diferencia máxima de 0 nats por posición respecto del recorrido principal. Los límites de tamaño y las decisiones exactas se documentan en extra_plan.json.

## 8. Verificación y límites

El barrido compartió únicamente prefijos de decisiones idénticos. En el barrido principal bastaron 270 evaluaciones de bloque de las 448 que habrían requerido las ejecuciones por separado. Es un ahorro de trabajo aritmético en el barrido. No se midió una aceleración industrial. Al reconstruir desde sus flujos individuales los pesos del modelo de menor PPL y repetir 128 posiciones por separado, las 128 predicciones coincidieron y la máxima desviación de pérdida fue 4.008e-08 nats. El verificador independiente comprobó los 16 presupuestos enteros y sus decisiones internas.

Se redujo el tamaño de los lotes tras un agotamiento de memoria y se retomaron los cálculos desde estados completos. README.md describe los cambios técnicos y la regeneración. No hay medición directa de VRAM, julios ni velocidad de servicio. No se probaron código, razonamiento, multilingüismo ni seguimiento de instrucciones. Ningún aumento de PPL equivale directamente a una pérdida porcentual de inteligencia.

## 9. Novedad y decisión

Mantendría privado el trabajo y no solicitaría una patente amplia por el barrido. [GLQ](https://pypi.org/project/glq/0.8.44/) ya combina E8 y tasas fraccionarias, [GAMMA](https://arxiv.org/abs/2605.18475) explora presupuestos múltiples y [EP4835741A1](https://patents.google.com/patent/EP4835741A1/en) describe asignaciones por capas. [Nautilus](https://adalabucsd.github.io/papers/2022_Nautilus_SIGMOD.pdf) también comparte cómputos entre candidatos y [MorphServe](https://juncheng.seas.harvard.edu/papers/mlsys26-morphserve.pdf#page=16) estudia el orden de sustitución de las capas. Los anexos Propiedad.md y Prefijos.md explican por qué la prioridad científica y la libertad de explotación siguen abiertas. La búsqueda es preliminar. No se ha publicado ni depositado nada.

El siguiente experimento útil sería comparar a los mismos bytes el orden de promociones por profundidad con uno aprendido por sensibilidad, en más documentos reservados y otra familia. Para justificar una aplicación industrial habría que medir también el tiempo real de búsqueda, la memoria de trabajo y la latencia de servicio contra un motor optimizado.
