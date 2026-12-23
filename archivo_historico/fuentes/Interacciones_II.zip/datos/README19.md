# WeightLab 19 · Qwen2.5-7B-Instruct

## Auditoría

Ejecutar python compare19.py con NumPy en el directorio descomprimido para recalcular resultados desde las pérdidas por token. Ver results19.txt y pack19.log. Para repetir todo usar bash run19.sh en un directorio limpio con CPU AVX512-BF16, g++, OpenMP, curl, Python 3.11+, SciPy y NumPy. Reservar 20 GB de disco, 10 GB de RAM o más y 5 GB de espacio temporal. El modelo binario se regenera en /tmp/WeightLab19.bin. Este paquete incluye el código y las medidas, sin los pesos de varios GB. run19.sh descarga los fragmentos BF16 originales y AWQ desde Hugging Face. En el ensayo se reutilizaron los fragmentos de WeightLab 18 y se completó el vocabulario de entrada. El cuerpo se reanudó tras el bloque 15 por terminación con código 137. El cambio al reanudar libera matrices temporales que ya no se usan.

## Qué se ha implementado

Adaptación experimental en CPU de la idea de QTIP, https://github.com/Cornell-RelaxML/qtip y https://arxiv.org/abs/2406.11235. No reproduce sus resultados ni sus kernels CUDA. Se aplica una transformación de Hadamard aleatorizada a grupos contiguos de 128 entradas por fila. Se cuantiza el vector rotado con Viterbi de dos estados efectivos, K bits de entrada por peso, LUT uniforme de 2^(K+1) niveles, escala FP16 común y estado inicial cero. Los niveles posibles de cada transición corresponden a una clase módulo cuatro. En la decodificación se invierte la transformación. Difiere de QTIP oficial en tamaño del trellis, rotación, terminación, tabla y ausencia de BlockLDLQ y entrenamiento de extremo a extremo. Producto de matrices con operandos BF16 y acumulación FP32. Se reconstruyeron pesos en memoria durante la evaluación. La comprobación de empaquetado vuelve a decodificar ocho grupos por porción y verifica tamaño total. No se ha ejecutado inferencia directamente desde el binario ni medido velocidad de despliegue.

En todas las variantes económicas, bloques 1 a 4, atención y vocabulario a 4 bits salvo la excepción compartida. Resto de MLP a 3 bits con una fila de cada 16 en promedio a 4 en la proyección down. Fixed toma las primeras filas de cada porción. Las cinco ramas siguientes se comparan contra esa base.

1. Adaptive escoge las filas con mayor reducción de error cuadrático de activaciones en ajuste. Es asignación estática después de calibrar.
2. Paths usa dos supervivientes entre bloques. Para cada ganancia 0,94 y 1,06 sobre la actualización residual se escoge el predecesor de menor coste acumulado de distancia a los estados normalizados BF16. Se elimina el resto de historiales. No hay garantía de optimalidad global ni búsqueda de todos los códigos de pesos.
3. Distill corrige la rama adaptativa con un paso escalado del gradiente de KL entre las distribuciones completas BF16 y estudiante en las 216 posiciones de ajuste. Solo ajusta ganancias en la representación final. No entrena todos los pesos internos.
4. Shared usa una base común de rango 32 con decodificadores por bloque ajustados por regresión regularizada. Para sufragarla se reducen a 3 bits las últimas 12800 filas de la cabeza de salida. El efecto de ambos cambios se mide conjuntamente.
5. Cancel proyecta el error acumulado sobre la actualización de cada canal con regularización y recorte a ±0,2. Para una actualización U y error E, minimizar ||E+gU||²+λg² da g=−〈U,E〉/(||U||²+λ). La mejora local en ajuste no garantiza una mejora sobre texto nuevo.

## Evaluación

Se utilizan las mismas ventanas cortas de WikiText que en WL18. 216 predicciones para ajuste, 48 para desarrollo, 144 históricas con filtro de entrada y 528 adicionales después de excluir dos ventanas de 24 entre las 24 adicionales que comparten secuencias de ocho tokens con otras. Son datos exploratorios reutilizados. Cada posición se puntúa sobre 152064 clases. La métrica es exp(media de la pérdida logarítmica natural). Se eligen factor de logits y variante según desarrollo. Se informa también la evaluación bruta con factor 1. Los intervalos remuestrean 22 ventanas emparejadas, 10000 réplicas, sin cubrir la incertidumbre de ajuste. El oráculo escoge retrospectivamente por token la mayor probabilidad correcta entre factores y variantes económicas. Es una cota para mezclas convexas de esas salidas congeladas.

GPTQ es la medida oficial de pesos GPTQ obtenida en WL15 en las 144 predicciones históricas y no tiene barrido de temperatura en este ensayo. AWQ se ejecuta desde Qwen/Qwen2.5-7B-Instruct-AWQ en las dos muestras mediante un lector propio de su formato GEMM y tablas FP16. TC4 es la adaptación local a 4 bits con escalas incluidas. La referencia de cada comparación es el menor valor de las disponibles. No se demuestra cuál es la mejor técnica mundial. GPTQ y AWQ son nominalmente de 4 bits y conservan pesos a mayor precisión. No se confunde el coste de archivo con RAM ni caché KV.

## Antecedentes

- https://arxiv.org/abs/2610.09212
- https://arxiv.org/abs/2605.10655
- https://arxiv.org/abs/2603.25385
- https://patents.google.com/patent/US20220174281A1/en
- https://www.epo.org/en/news-events/in-focus/digital-innovations/patentability-digital-inventions

La búsqueda es preliminar. No se acredita novedad, actividad inventiva ni libertad de explotación.

## Conclusiones de la ejecución

El desarrollo eligió Paths con factor 0,85. En prueba histórica se obtuvo 51,044 frente a GPTQ 42,652 (+19,67 %), y en la prueba adicional 82,598 frente a TC4 71,754 (+15,11 %). En esta última la diferencia relativa frente a AWQ ajustado es +11,52 %. Sin calibración de logits las diferencias frente al mejor control son +26,72 % y +18,26 %. La incertidumbre del ajuste y la reutilización del corpus impiden concluir equivalencia.

El camino elegido usa la misma ganancia 0,94 en los 28 bloques. Se puede reproducir con un único escalar. La diferencia respecto a Adaptive es pequeña y no demuestra ventaja de la búsqueda frente a un control de ganancia constante. La corrección compartida y la destilación tampoco aportan una mejora demostrada sobre Adaptive. No atribuir el cambio respecto a WL18 exclusivamente al método porque aumenta el presupuesto de 2,5 a 3,5 bits. Incluso el oráculo retrospectivo requiere conocer las etiquetas y no constituye una estrategia de inferencia.

Se verificó un archivo binario de 3329046016 bytes para 7615616512 parámetros, 3,497073 bits por parámetro. La huella SHA-256 figura al final de pack19.log.
