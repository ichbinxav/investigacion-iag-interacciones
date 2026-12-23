# WeightLab 16 · Protección de los primeros cuatro bloques de Qwen2.5-7B-Instruct

Este ensayo privado evalúa el modelo completo de 7.615.616.512 parámetros desde pesos BF16. Se leen fragmentos de los cuatro ficheros safetensors de https://huggingface.co/Qwen/Qwen2.5-7B-Instruct . El programa ejecuta los 28 bloques mediante NumPy, multiplicaciones FP32, RMSNorm, RoPE y atención causal con 28 cabezas de consulta y 4 de claves y valores. Se calculan las probabilidades para las 152.064 clases de salida. No hay generación interactiva ni medición de tokens por segundo. El modelo original BF16 y la referencia local de 4 bits son ramas del mismo cálculo. La comparación GPTQ adicional reutiliza las pérdidas de WeightLab 15 sobre los mismos objetivos, verificando los identificadores. No se recuantiza ninguna matriz de GPTQ.

## Experimento

La muestra consta de 17 ventanas de 25 identificadores, con 24 objetivos por ventana. Las 9 primeras sirven para ajustar las correcciones (216 posiciones), las 2 siguientes para elegir temperatura por KL respecto de BF16 (48 posiciones) y las 6 últimas para evaluar (144 posiciones). Se seleccionó de cada fila elegible el primer fragmento cuyas 24 entradas están por debajo de 24576. Se cargan solo las primeras 24576 filas de la tabla de entrada y se contabiliza la tabla completa. El filtro afecta a la representatividad. Las seis ventanas finales se usaron en WeightLab 15. No constituyen una prueba independiente del programa de investigación y no se usan para ajustar los parámetros de esta ejecución. Las seis primeras filas elegibles del antiguo conjunto de prueba se incorporan al ajuste, por lo que las métricas históricas de otras particiones no se deben comparar directamente.

## Cinco vías y controles

1. **Protección inicial.** protected usa 4 bits para las proyecciones de los bloques 1–4. low aplica allí la regla de los demás bloques. La única diferencia del cuerpo entre low y protected es la protección inicial. El coste de low es menor, así que este contraste no demuestra optimalidad a igualdad de bytes.
2. **Redistribución de precisión.** En el resto se usan 2 bits con 3 bits para V y para O hasta el bloque 16 incluido. Entrada a 2 bits, salida a 3 bits. Se trata de una asignación fija guiada por los ensayos previos. No se ha estimado la sensibilidad individual de todas las matrices en este ensayo.
3. **Vía paralela.** early48 y early216 predicen la representación final BF16 a partir de las salidas normalizadas de los primeros cuatro bloques comprimidos. La salida de estos dos controles aislados prescinde del resto del cuerpo, aunque el ensayo calcula todas las capas y el presupuesto las cuenta. late216 usa el último bloque. gated y unbounded sí utilizan también el cuerpo completo.
4. **Ampliación de la representación.** El diccionario crece de 48 a 216 posiciones de entrenamiento. El salto residual de unbounded conserva las 3584 coordenadas finales y suma una predicción del error desde el inicio. gated usa un coeficiente de paso por canal con ajuste regularizado y una corrección desde los cuatro bloques iniciales y el último. La corrección sigue siendo de rango limitado. El vector total ya no se restringe al espacio generado por 48 ejemplos.
5. **Partida directa BF16.** Las cuatro ramas se calculan desde el mismo original. bf16 preserva todas las matrices, q4 cuantiza todas a cuatro bits con el mismo cuantizador de grupos que low y protected. Los sesgos y las normalizaciones mantienen BF16. La rama constant utiliza solo la media de los estados finales BF16 del ajuste, sin contexto, con la cabeza comprimida.

En bypass.py se ajusta sobre entradas normalizadas una regresión ridge dual con intercepto y penalización 0,12. Si G es la matriz de productos centrados, la corrección es la media objetivo más G por los coeficientes aprendidos. Se guardan en FP16 las claves, la media y los coeficientes. Los productos se acumulan en FP32. La escala de logits se elige entre 0,25, 0,5, 0,75, 1, 1,25, 1,5 y 2 mediante mínima divergencia KL de BF16 a cada candidato sobre desarrollo. Las referencias bf16 y q4 conservan escala uno. Se publican las perplejidades antes y después de ese ajuste. La temperatura no altera la palabra de mayor probabilidad.

## Tamaño y verificación

Se compara para cada grupo de 128 valores una rejilla entera y una desplazada medio paso. La elección se guarda en el signo de la escala FP16. Se incluyen 16 bits por grupo y una reserva de 65536 bytes para cabeceras, además del tamaño real del adaptador NPZ y de la puerta por canal cuando corresponde. La comprobación de ida y vuelta sobre 229376 valores mide exactitud de la recuperación de los valores ya cuantizados. No se ha escrito un modelo completo empaquetado. Las estimaciones excluyen el tokenizador común y la memoria temporal de inferencia. El presupuesto máximo es 2379880160 bytes.

## Archivos y réplica

Desde la carpeta del ensayo ejecutar python stats.py para leer las métricas guardadas con NumPy. scores16.npz contiene identificadores, pérdidas y divergencias por temperatura y posición, clases predichas y escalas seleccionadas. reference15.npz conserva la evaluación anterior con GPTQ. En body.log se indica el índice de bloque desde cero, segundos y cosenos medianos de prueba frente a BF16 en orden bf16, q4, low y protected. Para regenerar usar bash run.sh en una carpeta dedicada con Linux, Python, NumPy, SciPy, g++ con OpenMP y _Float16, curl, red hacia Hugging Face y espacio temporal suficiente. Los cuatro ficheros b1 a b4 son cabeceras parciales de los pesos. download.log conserva los intervalos de bytes con final excluido y SHA-256. Verificar los hashes del registro original antes de interpretar una repetición desde main, que puede cambiar. Se excluyen pesos completos y archivos temporales. El lector espera hasta que cada fragmento esté disponible. Si se interrumpe la red, inspeccionar los registros antes de reanudar.

## Revisión preliminar

- https://arxiv.org/abs/2603.25284 estudia el trato diferenciado de capas en cuantización.
- https://arxiv.org/abs/2602.02001 estudia cómo distribuir un presupuesto de rango para recuperar errores de cuantización.
- https://patents.google.com/patent/US20250384256A1/en describe precisión mixta según sensibilidad con métricas locales.
- https://patents.google.com/patent/US20260044735A1/en describe compensación con matrices de bajo rango.

Existen antecedentes para varias piezas. La combinación concreta de cuatro bloques y regresión residual no queda validada como invención por esta búsqueda. Estas publicaciones no demuestran por sí solas que exista una reivindicación vigente que cubra el prototipo. No es un dictamen de patentabilidad o libertad de explotación.

## Diagnóstico de salida

isolate16.py intercambia la cabeza de salida entre BF16 y las ramas comprimidas sin ajuste de temperatura. Los resultados se guardan en isolated16.json. El control que usa estados BF16 con salida a 3 bits no es un modelo de 2,5 bits. Los controles que mantienen la cabeza BF16 tampoco cumplen ese presupuesto.

## Resultado principal

El criterio de mínima KL de desarrollo elige gated. Con escala 1,25 alcanza 799,77 de perplejidad, 13 aciertos de 144 y 2,478 bits estimados. Sin calibración alcanza 705,14. El umbral exigido frente al GPTQ oficial es 43,51 y no se alcanza. El control early216 logra 756,72 y 15 aciertos utilizando solo las salidas iniciales para predecir. No se debe presentar ese control como inferencia que requiere los 28 bloques. La referencia local q4 resulta muy inferior a GPTQ en esta muestra. Partir de BF16 no basta para resolver el problema. No puede atribuirse el cambio frente a WeightLab 15 exclusivamente a BF16 porque también cambian el ajuste y la distribución de bits.

La protección aislada reduce la perplejidad sin calibrar de 26154,33 a 18442,14 pero mejora solo tres ventanas de seis. La vía paralela crece de 48 a 216 ejemplos y pasa de 1483,92 a 756,72. Un uso más amplio de ejemplos sigue pendiente de validación externa. Este ensayo no demuestra una ley de cancelación ni una invención patentable.
