# WeightLab 20 · Qwen2.5-7B-Instruct

## Auditoría y ejecución

Desde el directorio descomprimido, python report20.py y python audit20.py con NumPy imprimen los cálculos por rama a partir de las pérdidas por posición. Los archivos principales son results20.txt, audit20.txt y scores20.npz. La semilla para el remuestreo de ventanas es 20. Para repetir todo usar bash run20.sh en una carpeta limpia con CPU AVX512-BF16, g++, OpenMP, curl, Python 3.11+, SciPy y NumPy. Reservar 24 GB de disco, unos 10 GB de RAM o más y 2 GB temporales libres. Se usan nombres fijos en /tmp y no deben coexistir dos ejecuciones. Los pesos completos no están incluidos. El script los lee por rangos desde Qwen/Qwen2.5-7B-Instruct en Hugging Face, y genera WeightLab20.bin en el directorio de trabajo. En la ejecución de investigación se reutilizaron los rangos BF16 originales de WeightLab 19. El empaquetado con python pack20.py sin argumento calcula longitud y SHA-256 por streaming y verifica cuatro grupos por porción, sin guardar una copia binaria permanente. No se ha medido la inferencia directa sobre el archivo.

## Protocolo

Los 28 bloques del modelo de 7615616512 parámetros se ejecutan con productos BF16 y acumulación FP32. Las 512 secuencias de 33 tokens de WikiText validación de WeightLab 17 aportan 16384 posiciones predictivas de 32 tokens por secuencia. Se obtienen estadísticas de los canales de entrada a las proyecciones qkv, o, gate/up y down desde una pasada con pesos BF16. Se guardan los RMS de cada familia y los estados finales en el directorio temporal durante la ejecución. Se mantienen los 216 ejemplos de ajuste corto para regresión y destilación. Existe solapamiento entre ambos conjuntos de ajuste. Ningún octeto consecutivo de tokens de train.npy se repite en desarrollo o prueba. El conjunto de 16384 se utiliza para las estadísticas internas y no para entrenar todos los códigos por gradiente.

Se usan 48 posiciones de desarrollo para elegir el factor multiplicativo de logits y la variante. Se comparan 144 posiciones históricas con filtro de entrada y 528 adicionales de las 576 de la misma serie, eliminando ventanas con ocho tokens consecutivos compartidos con otras ventanas. El contexto es de 24 tokens. Todas las muestras de prueba ya se usaron en entregas anteriores y los resultados siguen siendo exploratorios. Los intervalos son percentiles 2,5 y 97,5 de 10000 réplicas emparejadas de 22 ventanas. No cubren la selección del método, comparaciones múltiples ni la variabilidad entre corpus.

Los resultados previos de GPTQ oficial de WL15 cubren solo las 144 posiciones históricas. Las pérdidas de AWQ oficial, TC4v1 y BF16 y los estados BF16 de teacher20.npy se recuperan de WL19. TC4v2 se ejecuta en esta prueba. Los controles locales usan 4,126 bits efectivos. GPTQ y AWQ tienen 4 bits nominales y conservan tablas a mayor precisión. No son resultados de una competición mundial exhaustiva.

## Cambios frente a WeightLab 19

TC3.5 conserva 4 bits en entrada, salida, atención y los cuatro primeros bloques. En el resto de MLP usa 3 bits y protege a 4 un dieciseisavo de las filas de down. Utiliza las filas seleccionadas previamente en WL19. En cada grupo de 128 usa transformación aleatoria de Hadamard, cuatro estados, cuatro clases módulo cuatro, cuantiles gaussianos y escala FP16 refinada por mínimos cuadrados. Se evalúan niveles próximos mediante una tabla de 8193 posiciones. Se midió el error de reconstrucción en filas de cuatro matrices up antes de fijar el parámetro 1,35. Esta versión propia de CPU se inspira en QTIP y CurveTQ. No es el código oficial.

Diag preacondiciona columnas con la raíz del RMS relativo, recortada y redondeada en logaritmo base dos en un byte. Reparte las filas de down según la reducción del error ponderado. Es una aproximación diagonal de sensibilidad de entrada. No estima el Hessiano de la KL del modelo entero ni implementa YAQA completo. El contraste con TC3.5 cambia tanto las columnas como las filas protegidas.

Short y Full aplican además la misma transformación en la capa de salida. Para aislar la ampliación se usan respectivamente 216 y 16384 posiciones de ajuste de BF16 solo para esta transformación. La base para ambos es Diag.

Gains ajusta 28 coeficientes conjuntamente mediante regresión regularizada para aproximar el estado final del profesor. Se guardan las actualizaciones residuales en media precisión y se añade al final la suma ponderada de estas. Es una combinación de las trayectorias congeladas, sin repropagar un cambio por los bloques siguientes. El ajuste usa exclusivamente las primeras 216 filas. Los coeficientes se limitan a ±0,12.

KL parte de Full y compara tres códigos por fila de salida. Se modifica la escala previa por los factores 1, 0,91 y 1,10. El código de cada fila se guarda en dos bits. Se consideran las 152064 clases en las 216 posiciones de ajuste. Los pesos internos permanecen congelados.

## Cota de la destilación

Para cada posición sean p la distribución BF16, q la distribución del alumno antes de la modificación y d el cambio de logits. El cambio exacto de KL es log(sum_i q_i exp(d_i)) − sum_i p_i d_i. Como log(t) ≤ t−1 para t positivo, el cambio está acotado superiormente por sum_i [q_i expm1(d_i) − p_i d_i]. Esta última expresión es separable por fila del vocabulario. Al escoger para cada fila el candidato que minimiza su contribución media, con d=0 disponible, la suma media es no positiva. Esto garantiza que la KL media de ajuste no aumenta en aritmética exacta a la escala de logits original. No cubre perplejidad, ejemplos nuevos, otras temperaturas o modificaciones simultáneas del cuerpo. La desigualdad es clásica. La ejecución comprueba el signo y la cota hasta tolerancia de redondeo.

## Antecedentes para analizar

- https://arxiv.org/abs/2406.11235
- https://arxiv.org/abs/2505.22988
- https://arxiv.org/abs/2610.09212
- https://arxiv.org/abs/2608.12026
- https://arxiv.org/abs/2602.02546
- https://patents.google.com/patent/US20260087370A1/en
- https://patents.google.com/patent/US20210295173A1/en

Búsqueda preliminar. No se demuestra novedad, actividad inventiva ni libertad de explotación. Queda por comparar la selección de códigos con las reivindicaciones de cada familia de patentes y contrastar su utilidad en corpus externos.

## Veredicto final con controles equivalentes

Consultar verdict20.txt o ejecutar python verdict20.py. El informe inicial results20.txt excluye la repetición posterior a cuatro bits con ponderación y destilación. El control de fair20.py cuantiza todas las matrices a cuatro bits con las mismas estadísticas de entrada de la pasada BF16 y evalúa las cabezas Full y KL. Los 28 bloques se ejecutaron íntegros. El cálculo BF16 se reanudó desde estados guardados tras los bloques 19 y 25, con lectura por porciones de down y ejecución final en serie para reducir el uso de memoria.

La selección de desarrollo fue KL, factor 0,85, sin usar la nueva referencia de cuatro bits para modificar el candidato. El coste comprobado del flujo es 3329919104 bytes, 3,4979903 bits por parámetro, con hash en pack20.log. El modelo elegido obtuvo 40,103 y 67,379 en las muestras histórica y adicional. Los mejores controles de 4 bits con calibración obtuvieron 38,861 y 64,806. Diferencias +3,19 % y +3,97 %. Sin calibrar +4,46 % y +5,08 %. No se alcanzó el 2 %. La diferencia frente al control KL en las 22 ventanas adicionales da un intervalo exploratorio de −0,15 % a +8,46 %. No se acredita equivalencia. La reducción en KL de ajuste de 0,117177 a 0,115327 no mejoró la perplejidad adicional frente a Full. La ganancia principal corresponde al paso de TC3.5 a Diag. No se ha aislado cuánto proviene de la selección de filas frente al escalado.

La comparación frente a modelos comerciales no es exhaustiva. La próxima validación requiere congelar la receta, probar contextos largos no utilizados durante el desarrollo y medir la ejecución directa del formato.
