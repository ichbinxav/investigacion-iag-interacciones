# WeightLab 5 · Cuánto se conserva al comprimir pesos y claves de atención

**Borrador científico privado · 20 de diciembre de 2026**

## Resumen

No se ha alcanzado el objetivo de 2,5 bits efectivos por parámetro con menos del 2 % de aumento de perplejidad. El mejor control de ese tamaño sigue siendo WeightLab 4 C. En un ensayo distinto, una optimización discreta de las claves de atención redujo un 14,43 % la perplejidad respecto del redondeo simple con el mismo formato de 2 bits en seis capas. La diferencia frente a claves de 4 bits sigue siendo grande. Los resultados justifican investigar la transferencia del ajuste entre consultas. No acreditan una ventaja comercial, un récord o prioridad científica.

## 1. Auditoría y criterio

Se revisaron los archivos anteriores de investigación y sus controles. WeightLab 3 ya identificó la limitación del vocabulario en Pythia-410M. El núcleo fijo por sí solo exigía 2,917 bits por parámetro del modelo. En WeightLab 4, Pythia-70M C dio 123,53 frente a GPTQ local 120,59 y E8 protegido 110,14 en 6.144 predicciones. Qwen2.5-0.5B tampoco satisfizo el objetivo. Por ello se mantiene como referencia de pesos el E8 protegido de 3,92072 bits, el control local más exigente de esa comparación. La superioridad frente a los mejores métodos externos permanece sin evaluar.

Para las mismas etiquetas se computa Δ = 100[exp(media de pérdidas del candidato menos las de referencia) − 1]. Por monotonía, Δ < 2 equivale exactamente a diferencia de pérdidas inferior a log(1,02) ≈ 0,019803 nats. El criterio conservador exige que también el extremo superior del intervalo quede por debajo del umbral. Los intervalos son percentiles pareados del 95 % con 20.000 remuestreos de ventanas, sin corrección por selección o multiplicidad. Las ventanas no son documentos independientes garantizados. No hubo prerregistro ni réplica independiente. Ninguna conclusión de no inferioridad se basa solo en la estimación puntual.

## 2. Pesos completos de Pythia-70M

Se contaron los bytes de los archivos que lee el decodificador para 70.426.624 parámetros, incluidos escalas, tablas almacenadas, proyecciones, permutación, índices, cabeceras y correcciones. Arquitectura, código y tokenizador compartidos se separan de los pesos. Se conserva el cuerpo de E8 protegido. La permutación usa frecuencias de las primeras 8.000 filas de entrenamiento de WikiText-2 con suavizado. Se distribuye el presupuesto por bloques de 1.024 filas según una aproximación exponencial de la distorsión. Se preserva una dirección principal de salida. B añade compensación triangular sobre activaciones ortogonales a esa dirección. Sin entrenamiento completo.

Calibración en 12 ventanas de validación, seis para la compensación, y desarrollo en ocho diferentes. Se evaluaron las últimas 16 de 64 ventanas equiespaciadas del test de WikiText-2, separadas de las 48 de WeightLab 4. Son 2.048 predicciones. B3 ganó en desarrollo con 122,73 frente a 123,14 de A3. La inversión en prueba obliga a considerar A3 exploratoria.

| Variante | Bytes | Bits/peso | PPL | Δ frente a E8 | IC 95 % de Δ | Top 1 | KL desde original |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original FP16 | 140,853,248 | 16.00000 | 110.45 | -5.33 % | [-7.15, -3.38] | 26.81 % | 0.0000 |
| E8 protegido | 34,515,406 | 3.92072 | 116.67 | +0.00 % | [0.00, 0.00] | 26.27 % | 0.0829 |
| A3 | 26,215,118 | 2.97786 | 118.56 | +1.62 % | [0.18, 3.29] | 26.32 % | 0.1025 |
| B3 | 26,241,394 | 2.98085 | 119.80 | +2.68 % | [0.63, 5.08] | 25.98 % | 0.1028 |
| C de WeightLab 4 | 22,002,487 | 2.49934 | 130.20 | +11.60 % | [5.42, 18.73] | 24.61 % | 0.2073 |
| B25 | 21,404,361 | 2.43139 | 136.95 | +17.39 % | [10.20, 26.64] | 25.15 % | 0.2635 |
| B25 reparado | 21,770,398 | 2.47297 | 131.62 | +12.82 % | [8.50, 18.13] | 25.15 % | 0.2141 |

La prueba externa usa los primeros 256 textos admisibles de LAMBADA con palabra final de un token y 32 tokens de contexto. Solo puntúa el último token. Es un diagnóstico abreviado y no comparable a la clasificación oficial. Se consideran raras las 186 etiquetas con frecuencia observada ≤5 en la muestra de entrenamiento.

| Variante | PPL rara | Δ rara | Δ resto | Aciertos externos /256 | Δ PPL externa |
|---|---:|---:|---:|---:|---:|
| Original FP16 | 719.19 | -11.84 % | -4.65 % | 26 | -16.28 % |
| E8 protegido | 815.77 | +0.00 % | +0.00 % | 24 | +0.00 % |
| A3 | 925.93 | +13.50 % | +0.51 % | 21 | +9.73 % |
| B3 | 981.75 | +20.35 % | +1.07 % | 20 | +5.83 % |
| C de WeightLab 4 | 1354.61 | +66.05 % | +7.25 % | 13 | +43.62 % |
| B25 | 2371.73 | +190.73 % | +7.22 % | 16 | +62.22 % |
| B25 reparado | 1602.69 | +96.46 % | +6.74 % | 16 | +41.00 % |

Los tokens raros son el 9,08 % de la muestra y explican aproximadamente el 71 % del incremento de pérdida de A3. La reparación de B25 utilizó 366.037 bytes para sustituir seis residuos nulos de salida por signos y escalas. Bajó la PPL de 136,95 a 131,62 y la rara de 2.372 a 1.603. Se diseñó tras observar el test y todavía pierde frente a C. La limitación es parcialmente atribuible a los saltos de coste del formato. El modelo continuo de asignación ignora esos saltos.

## 3. Estructura matemática de modelos mayores

Se estudiaron bloques iniciales de 256×256 de las proyecciones de consulta de las seis primeras capas. Predecir una capa con el promedio de las otras o su vecina, incluso usando una ganancia regularizada estimada en columnas pares, no aportó reducción apreciable del error en impares frente a predecir cero. El promedio Haar de bloques 2×2 retuvo cerca del 25 % de la energía, próximo a la permutación aleatoria.

| Energía en ocho modos de la primera capa | SVD ordinaria | Corte de Schmidt por índices altos y bajos | Corte permutado |
|---|---:|---:|---:|
| Pythia-70M | 15,31 % | 13,46 % | 11,16 % |
| SmolLM2-360M | 64,44 % | 20,05 % | 12,00 % |
| Qwen2.5-0.5B | 88,75 % | 48,90 % | 11,96 % |

En el corte se reagrupan índices de base 16 y se normalizan los valores singulares al cuadrado como probabilidades. Se registran rango efectivo y entropía de Rényi de orden dos. Es álgebra clásica. Hay estructura espectral, pero esta reorganización no supera a la SVD ordinaria a igual rango. No son pruebas de calidad del modelo completo en las dos familias mayores. La hipótesis de una estructura jerárquica general sigue abierta.

## 4. Claves de atención · una prueba distinta

La propuesta ordena los umbrales de cambio de cada código para minimizar exactamente la divergencia KL de una consulta al modificar una coordenada de todas las claves visibles, manteniendo fijas las demás. Recorre las 64 coordenadas una vez. No utiliza consultas futuras para ajustar los códigos. Teoria.md demuestra el resultado, cuenta clases funcionales de claves y presenta contraejemplos. Se comprobó el mínimo por enumeración en 150 casos pequeños. No es una prueba de calidad de una red completa.

Primero se compararon consultas restringidas a un prefijo de 112 posiciones, sin añadir nuevas claves. Se usaron cuatro ventanas de exploración y doce de seguimiento. En 24 ventanas adicionales de extra.npy, 576 combinaciones de ventana, cabeza y capa, las capas 0, 2 y 5 dieron un resultado revelador. Ajustarlas todas redujo la KL futura media de 21,26 a 7,60, pero elevó la mediana de 0,61 a 1,27 y el error relativo medio de salida de 0,591 a 0,629. Corregir solo la capa 5 redujo ese error a 0,530. El primer token separado a 8 bits tampoco resolvió el problema en el piloto. Las conclusiones dependen de la métrica.

Después se midió la predicción real sobre 24 ventanas distintas de test.npy, usadas en rondas previas de pesos. Se puntuaron las 16 posiciones de consulta posteriores al prefijo, 384 etiquetas. Los pesos y valores se mantuvieron sin cuantización adicional. Se usaron cálculos FP32 sobre pesos FP16 y se conservó el prefijo original en todas las capas antes de comprimir sus claves. Se descartó la primera implementación multicapa por recalcular también posiciones del prefijo. Los resultados corregidos están en allcache.npy. Para la última capa aislada solo importan las salidas posteriores.

| Capas con claves comprimidas | Redondeo 4 bits | Redondeo 2 bits | Ajuste a 2 bits | Δ frente a 2 bits | Δ frente a 4 bits |
|---|---:|---:|---:|---:|---:|
| Última | 74,43 | 79,68 | 75,36 | −5,42 % [−8,32, −2,49] | +1,25 % [−1,73, +4,39] |
| Seis, ajuste en la última | 78,93 | 130,76 | 124,53 | −4,76 % [−7,86, −1,52] | +57,78 % [37,95, 82,29] |
| Seis, ajuste en todas | 78,93 | 130,76 | 111,89 | −14,43 % [−22,94, −4,59] | +41,77 % [22,20, 66,22] |

PPL original 74,02. En el ensayo completo se empaquetaron y verificaron los códigos. Para cada cabeza se necesitan 112×64×2/8 + 2×64×2 = 2.048 bytes contando escala y mínimo FP16 por canal, equivalentes a 2,286 bits por elemento de clave. A cuatro bits son 3.840 bytes. Se excluyen del ahorro los valores, tokens nuevos y buffers. En las seis capas se pasa de 184.320 a 98.304 bytes de claves del prefijo. La prueba simula la lectura mediante reconstrucción y mantiene matrices densas auxiliares. No es una medición de memoria residente. El diagnóstico de prefijo fijo usa 1.920 bytes porque una traslación se cancela en softmax si todas las claves visibles la comparten.

## 5. Ejecución y límites

En CPU Intel Xeon Platinum 8573C, un hilo, 21 muestras por método de tres ejecuciones cada una, la primera proyección MLP de 2.048×512 en B3 ocupó 507.957 bytes frente a 4.194.304 en FP32. La multiplicación fusionada rANS/E8 tardó 7,39 ms frente a 11,40 ms al reconstruir y multiplicar, y 0,160 ms con la matriz residente. El error relativo frente al mismo peso decodificado fue inferior a 5·10⁻⁷. La ruta directa requiere tabla temporal y un vector auxiliar. Es unas 46 veces más lenta que mantener la matriz densa residente. El ensayo no mide generación completa. Los máximos de RSS de los procesos de evaluación rondaron 118–127 MiB e incluyen estructuras de comparación, por lo que no demuestran ahorro de RAM de producción.

Sin GPU ni telemetría energética disponible. No se midieron VRAM, julios, velocidad de generación, contexto largo ni capacidades de razonamiento o código. No se verificaron los niveles de pesos de 2, 1,5 o 1 bit. La cuenta de clases no establece una tasa mínima universal.

## 6. Decisión editorial y próximos pasos

El resultado más defendible es la diferencia entre ajuste óptimo de una consulta y transferencia a otras, junto con el algoritmo discreto y el control multicapa. Antes de someter un artículo hacen falta una segunda arquitectura completa, contextos largos, referencias modernas, repetición por documento y medición del coste de escribir la caché. Los antecedentes de KIVI, QuIP#, EntroPack y las transformaciones dependientes de consultas obligan a delimitar la contribución. La novedad del procedimiento concreto no está verificada. Mantener el trabajo privado hasta evaluar protección. No se ha publicado ni solicitado patente.

El ZIP contiene el lector, los seis modelos comprimidos, los experimentos, Teoria.md, IP.md, Matriz.csv, Busquedas.txt, roadmap.md, las huellas y las instrucciones. Las fuentes y sus enlaces se encuentran en la matriz y en IP.md. La revisión de patentes es preliminar.
