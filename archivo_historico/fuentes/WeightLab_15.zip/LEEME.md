# WeightLab 12 · Qwen2.5-7B-Instruct

Ensayo exploratorio privado de recompresión a partir de Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4. El objetivo es una perplejidad de prueba inferior a 1,02 veces la de la referencia y un máximo de 2,5 bits por parámetro original. La referencia se ejecuta con el mismo lector que los candidatos. No se usó un segundo motor independiente ni el modelo BF16.

## Reproducción

Con Python 3, NumPy, SciPy, g++ con soporte _Float16 y OpenMP, curl, Linux x86-64 y conexión a Hugging Face, ejecutar bash run.sh en un directorio dedicado. Reservar 8 GB de disco temporal y varios GB de RAM. El script baja los fragmentos públicos necesarios del repositorio main. Comprobar los SHA-256 de los intervalos en download.log frente a los del experimento antes de comparar versiones. Se incluyen las cabeceras g1 y g2. Tras cada bloque, lab.py guarda un punto de control y elimina sus fragmentos de matrices de entrada. En un directorio limpio no se requieren pesos preexistentes. Para revisar las métricas guardadas basta con python summarize.py y python rates.py. audit.py verifica la conversión y el empaquetado de una muestra mientras el fragmento L26_2 sigue disponible. Puede recuperarse con python -c "from source import *; list(map(fetch,spans(26)))". No se incluyen los pesos completos.

## Datos y limitaciones

El conjunto de secuencias de WeightLab anterior se reutiliza en cal7.npy y test7.npy. Se toman dos intervalos de calibración y cuatro de evaluación, cada uno de 25 identificadores, para predecir 24 tokens. Selección determinista de la primera subsecuencia por fila con todos los identificadores de entrada por debajo de 24576. Es una selección sesgada por vocabulario que permite leer solo las filas necesarias de la tabla de entrada. No se suprimen posiciones dentro de cada intervalo. Se evalúan los 28 bloques completos y la cabeza de salida de 152064 clases. Las 96 predicciones de prueba sirven para detectar fallos grandes. No establecen equivalencia dentro del 2 % ni representan el uso general de un asistente. Los resultados no son directamente comparables con los de 1,5B.

## Métodos

El lector valida g_idx consecutivo y ceros GPTQ simétricos. Usa productos FP32 con pesos reconstruidos y atención causal con RoPE. No reproduce el redondeo exacto de un motor de inferencia FP16. Los candidatos parten de las matrices GPTQ descomprimidas, por lo que acumulan el error de la primera cuantización. Las matrices de entrada y salida también se comprimen en los candidatos.

1. uniform es el control fijo de dos bits con cuatro niveles centrados entre enteros.
2. geometry compara por grupo dos rejillas, una con cero y otra desplazada medio paso. Un ajuste de escala por mínimos cuadrados elige la menor suma de errores cuadrados. Se puede almacenar la elección en el signo de la escala FP16.
3. mixed conserva esa selección y asigna tres bits a Q, K, V, O y las primeras 8192 entradas de cada proyección descendente MLP. El resto queda a dos bits. La asignación es una heurística fija, sin aprendizaje por sensibilidad.
4. shared suma un vector de compensación común a cada par de bloques, ajustado con el primer bloque del par.
5. iter parte de mixed y ajusta por canal una ganancia y un desplazamiento con tres actualizaciones locales frente a las activaciones GPTQ de calibración. Las correcciones anteriores se propagan a los bloques siguientes. No hay retropropagación global.
6. sparse añade a iter una máscara que descarta correcciones cuyo error cuadrático local no se reduce más del 15 %. Se contabilizan incluso los ceros.

Las tres últimas variantes comparten las matrices de mixed. La estadística de prueba no interviene en la actualización. Cada etapa se compara con su referencia y las variantes se informan por separado.

## Almacenamiento

rates.py cuenta todos los parámetros, la tabla completa de entrada aunque se consulte parcialmente, la salida, los sesgos y normalizaciones FP16, una escala de 16 bits por 64 pesos a dos bits o 128 a tres, las correcciones y 65536 bytes reservados para cabeceras. No se incluye el tokenizador común. Son tamaños de formato calculados y verificados con una muestra, sin serialización integral del modelo. La memoria temporal FP32 no está comprimida. El checkpoint original GPTQ conserva ambas tablas de vocabulario a 16 bits. Las cifras de tamaño no son medidas de latencia, memoria de trabajo ni rendimiento en GPU.

## Antecedentes

AAAC ya selecciona entre dos tablas de cuantización por grupo y codifica la elección en el signo de la escala. https://openreview.net/pdf/a73f51b3586274ec07c0da0420c03803f7983dcc.pdf

CN121902876A describe índices de tablas y centroides para comprimir pesos por grupos. https://patents.google.com/patent/CN121902876A/en

La búsqueda es preliminar y no cubre todas las familias de patentes ni la libertad de explotación. No se ha identificado una reivindicación concreta con novedad y actividad inventiva demostrables.

## Archivos de resultados

scores.npz incluye identificadores, pérdida y acierto por token. El orden de ejes es variante, ventana, posición. Las primeras dos ventanas se reservan para ajustar los parámetros auxiliares. La comparación principal usa las cuatro últimas. La variante candidata se selecciona entre todas las comprimidas por menor pérdida de calibración. Esta selección está sesgada hacia el ajuste, por eso se separa la prueba. Se informa también de la mejor cifra observada en prueba si difiere.

corrections.npz contiene los parámetros de las tres ramas de corrección, guardados por separado del modelo. Los índices pares de bloque generan el vector compartido de cada pareja. iter y sparse guardan ganancia y desplazamiento en ese orden. Los tamaños calculados por rates.py corresponden a una sola variante.

drift.csv mide por bloque, con índice inicial cero, la mediana y el percentil 10 del coseno entre cada vector residual y el de la referencia en las posiciones de prueba, junto con la mediana y el máximo de la razón de normas. Para regenerarlo ejecutar python drift.py tras lab.py. Los archivos layer*.npz son temporales y no se distribuyen.

Los intervalos SHA-256 de download.log están expresados en bytes con extremo derecho excluido. run.sh necesita suficiente espacio en el directorio de trabajo y se recomienda guardar el registro original antes de repetir. La selección de la escala firmada se comprueba por reconstrucción en audit.py, sin escribir los 7.615 millones de códigos. Para reproducir la prueba de auditoría antes de ejecutar lab.py, descargar los fragmentos de la capa 26 según la instrucción anterior.

## Comprobación adicional

isolate.py intercambia únicamente la matriz de salida entre la referencia y sparse. only_head mantiene las activaciones GPTQ y comprime la cabeza a dos bits. only_body mantiene la cabeza FP16 y usa el resto de sparse, incluidas las entradas comprimidas. Son controles diagnósticos fuera del criterio de tamaño. No se usaron para escoger al candidato.
