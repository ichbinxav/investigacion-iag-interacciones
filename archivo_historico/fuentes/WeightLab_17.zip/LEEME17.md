# WeightLab 17 · Qwen2.5-7B-Instruct desde BF16

## Qué mide esta prueba

Se ejecuta el modelo de 28 bloques con las proyecciones cuantizadas directamente desde los fragmentos BF16 originales de Qwen/Qwen2.5-7B-Instruct. El centro de esta prueba es la rama protegida de WeightLab 16. Conserva los cuatro primeros bloques en 4 bits, los demás en 2 con excepciones a 3 bits para V y para O hasta el bloque 16, los embeddings a 2 y la cabeza a 3. La escala de 16 bits por 128 pesos usa su signo para seleccionar una rejilla. Se han usado productos BF16 con acumulación FP32 en CPU AVX512-BF16. Los resultados no son idénticos al producto FP32 de WeightLab 16. No se repite el paso de 16384 posiciones para GPTQ y para BF16. Se usa el control oficial GPTQ de WeightLab 15, cuyos objetivos coinciden exactamente, y el profesor BF16 del ensayo 16. El primero tiene 4 bits nominales en el cuerpo y 5,86 efectivos contando las tablas FP16.

Se procesan 512 secuencias de WikiText validación de 33 tokens. Cada una aporta 32 pares de contexto y siguiente token, 16384 posiciones distintas en total. El archivo train.npy define los datos exactos. La tokenización es una implementación reducida del BPE Qwen para este texto que coincide en los primeros 6144 tokens verificados contra la tokenización anterior. No se han certificado todas las posiciones con el tokenizador oficial. No hay secuencias contiguas de ocho tokens en común con las seis ventanas de prueba. Los prefijos y las palabras pueden repetirse. Los ejemplos no son 16384 documentos independientes.

Los 16384 estados del cuerpo alimentan el diccionario con el siguiente token real. Las 216 posiciones independientes de ajuste del estudio 16 proporcionan los estados originales de BF16 usados por gated y las probabilidades del profesor para aprender la mezcla. Dos ventanas de desarrollo (48 posiciones) sirven para ajustar la interpolación y elegir candidato. Las seis ventanas finales contienen 144 predicciones ya usadas en WeightLab 15 y 16. La selección de estas ventanas restringe el vocabulario de entrada, como documenta WeightLab 16. El cálculo de las probabilidades usa todas las 152064 clases de salida. Los resultados son exploratorios y no demuestran calidad general. El presupuesto abarca el modelo y los auxiliares, no la RAM temporal.

## Cinco vías

1. **Tamaño del diccionario.** Cada posición se representa con 128 coordenadas pseudoaleatorias por bloque, con semilla fija. Las claves y consultas se centran y normalizan. Las ramas n1024, n4096 y n16384 usan prefijos crecientes. La media del centrado se estima con los 16384 ejemplos de calibración incluso en las variantes pequeñas. Se recuperan los 64 vecinos con mayor coseno por capa y se aplica softmax de 24 veces la similitud. Se suman pesos para etiquetas iguales. Se evalúa una mezcla lineal con el modelo, ajustando su peso de 0 a 0,95 en pasos de 0,05 sobre desarrollo. El control unigram usa la frecuencia global de las etiquetas y ningún estado.
2. **Compresión.** Las claves se normalizan y cuantizan por fila a enteros con signo de 8 bits. La escala común por fila se cancela al normalizar las claves para calcular el coseno. Las medias y las etiquetas también se contabilizan. fp16 usa las muestras guardadas en media precisión antes de normalizar. La puntuación recorre los mismos ejemplos en las dos ramas.
3. **Selección por token.** route utiliza la capa de mayor similitud máxima entre las capas 1, 4, 14 y 28. Se incluyen controles con una sola capa. La rama neural aprende pesos continuos para las cuatro capas. Los sondeos de otras capas son diagnósticos y no se almacenan en el modelo candidato.
4. **Protección de salida.** Se eligen 40 columnas por energía de error de cuantización multiplicada por la energía de las activaciones originales de ajuste. Se cobra una segunda copia BF16 completa de esas columnas aparte de sus códigos de tres bits. No se materializa un único fichero de pesos. cols.npy conserva los índices para recuperarlas de la fuente. hybrid combina esta predicción con el diccionario.
5. **Mezcla no lineal.** Se interpolan las dos distribuciones de la red, con y sin protección de columnas, y las cuatro de vecinos. Se utilizan cinco estadísticas por capa y las dos probabilidades máximas del modelo. La rama fixed aprende seis pesos constantes. neural usa una capa de 40 neuronas tanh con proyección aleatoria fija y una salida softmax entrenable. La pérdida de entropía cruzada se ajusta con L-BFGS sobre las 128 primeras opciones del profesor BF16 renormalizadas por posición, que cubren en promedio el 87,57 % de su masa. El resto de clases no participa en el ajuste de esa pérdida. El cálculo de perplejidad toma el siguiente token observado bajo la distribución completa. No se utiliza la etiqueta de consulta para seleccionar vecinos ni calcular pesos de mezcla.

memory17.py mide por separado la recuperación en las últimas 1024 posiciones de calibración excluidas del índice para esa prueba. Las columnas de memory.log indican índice de bloque, número de claves, cobertura de la etiqueta entre los 64 vecinos, tasa de acierto del primer vecino y probabilidad media asignada a la etiqueta. No se debe mezclar esta métrica con la perplejidad de las seis ventanas finales.

## Reproducción

Consultar summary17.txt, results17.json y los registros. Con Python y NumPy, python summary17.py revisa los resultados guardados. Para reproducir la inferencia usar Linux x86-64 AVX512-BF16, g++, OpenMP, NumPy, SciPy, curl, acceso a Hugging Face y un directorio dedicado con espacio para fragmentos temporales. No se requieren credenciales. El script de reproducción está pensado para una extracción limpia. Las descargas se hacen por intervalos desde main, por lo que conviene comparar sus hashes con los registros de esta ejecución. stage17.py completa las filas de embeddings que requiere train.npy. El ajuste gated, las referencias y los estados del profesor de WeightLab 16 son archivos de entrada. Las tablas de salida y el cuerpo completo se excluyen. El programa comprueba cada bloque mediante un marcador y conserva dos estados alternos. Los cuatro primeros estados de evaluación se mantienen por separado.

## Antecedentes para revisión

- https://arxiv.org/abs/1911.00172 · kNN-LM y mezcla con un almacén externo.
- https://arxiv.org/abs/2109.04212 · eficiencia de recuperación en modelos con vecinos.
- https://arxiv.org/abs/2105.13022 · adaptación de la recuperación en traducción.
- https://arxiv.org/abs/2410.20022 · elección dinámica de capa.
- https://arxiv.org/abs/2410.13056 · precisión mixta por canal.
- https://patents.google.com/patent/US20240289558A1/en · recuperación de vecinos y combinación de probabilidades en evaluación de modelos.
- https://www.epo.org/en/news-events/in-focus/digital-innovations/patentability-digital-inventions · criterios europeos.

La búsqueda es preliminar. La coincidencia de elementos técnicos no demuestra infracción ni resuelve la novedad de la combinación concreta. No es un análisis jurídico de reivindicaciones.

## Resultado y límite empírico

La elección en desarrollo fue fp16 con 408,37 en prueba y 2,49555 bits estimados. El híbrido obtuvo 369,79 y 2,49951 bits al comparar retrospectivamente. El objetivo era bajar de 43,5054. Véanse summary17.txt y audit17.txt.

En cada posición t, para pesos no negativos que suman uno, la probabilidad asignada al token correcto por la mezcla es como máximo la mayor probabilidad que asigna cualquiera de sus componentes. Por tanto exp(media de −log(max_i p_i(y_t)))) es una cota inferior de perplejidad incluso con selección perfecta a posteriori. Para las dos salidas y cuatro recuperadores INT8 da 121,95. Añadiendo los doce recuperadores de otros tamaños y precisión da 96,31, incluso sin cobrar el espacio extra. Esta prueba solo cubre mezclas convexas de esas distribuciones fijas en estas ventanas. Cambiar pesos internos, recalibrar logits o construir nuevos predictores queda fuera de la cota. Para repetir la auditoría se generan primero las características y los archivos probe con run17.sh.
