# WeightLab 18 · Ensayo exploratorio

El archivo scores18.npz guarda pérdidas por posición. Para verificarlas y recalcular la selección ejecutar python report18.py. Para repetir el modelo usar bash run18.sh en una copia limpia con CPU AVX512-BF16, g++, OpenMP, curl, Python 3.11+, NumPy y SciPy y unos 18 GB de disco. El ensayo original descargó por los dos extremos en paralelo. Se incluyen los registros y huellas de los rangos de Qwen/Qwen2.5-7B-Instruct bajo Apache 2.0. No se incluyen los pesos completos. Las tablas de entrada solo se leen en los rangos usados, pero se presupuestan completas. Se ejecutan los 28 bloques y las 152064 clases. Las multiplicaciones principales redondean operandos a BF16 con acumulación FP32. La referencia BF16 es esta implementación propia.

## Protocolo

Se reutilizan 216 posiciones de ajuste y 48 de desarrollo de la serie anterior. Esta pasada interna no usa las 16384 entradas del diccionario de WL17. Prueba histórica de 144 posiciones con entradas filtradas y contraste adicional de las 24 colas de 24 predicciones de las mismas filas fuente de WikiText test7.npy. Es un contraste dentro del mismo corpus. Las posiciones no son independientes. La referencia GPTQ de WeightLab 15 solo cubre las 144 históricas, con tablas de vocabulario FP16 y 5,86 bits efectivos. La otra referencia cuantiza a 4 bits con el código local y escalas de grupo. No es una comparación exhaustiva de motores.

Por cada rama se informa el resultado bruto y una segunda medida multiplicando los logits por un factor elegido en 48 posiciones de desarrollo. Se elige entre las cinco ramas por esa misma medida de desarrollo. El oráculo toma la menor pérdida por token entre las seis ramas económicas y los ocho factores, incluyendo variantes que un usuario no podría elegir con antelación. Es una cota para mezclas convexas de esas salidas fijas, sin implicaciones universales.

## Ramas y coste

La base conserva los primeros cuatro bloques en 4 bits. En los demás usa 2 bits con V a 3 y O a 3 hasta el índice 15. Entrada a 2 y salida a 3. Grupos de 128 con escala de 16 bits cuyo signo identifica la rejilla. Se estiman bytes de códigos y escalas, vectores BF16, 65536 bytes para cabeceras y los datos auxiliares pertinentes en FP16. Las ramas se cuentan por separado. Los ficheros aux contienen todas juntas para auditoría. No es un modelo empaquetado ni una medición de memoria durante inferencia.

1. Cancelación tras cada bloque mediante ganancia diagonal acotada y sesgo amortiguado para compensar el error acumulado frente al profesor.
2. Sobre 1, reescalado de la activación del producto gate/up con transformación inversa de las columnas down antes de cuantizar. Puede absorberse en up en aritmética exacta. Es una aproximación local a la optimización conjunta y no entrena las dos matrices simultáneamente.
3. Sobre 2, protección por canal usando RMS y correlación con una proyección de la representación del token siguiente en ajuste. Las etiquetas de evaluación solo sirven para puntuar.
4. Sobre 1 y el escalado predictivo de 3, rotación por parejas para equilibrar varianzas con ángulo estimado de covarianzas. Sustituye el reescalado específico de 2.
5. Sobre 4, regresión regularizada del residual con proyección aleatoria de 32 columnas compartida en todos los bloques y decodificador local.

Los contrastes miden combinaciones. No se identifica el efecto causal aislado de cada ingrediente. Los cosenos de body18.log son diagnósticos en la muestra histórica.

## Antecedentes para examinar

- https://arxiv.org/abs/2607.14630
- https://arxiv.org/abs/2405.16406
- https://arxiv.org/abs/2410.06040
- https://arxiv.org/abs/2603.25385
- https://patents.google.com/patent/US20260127438A1/en
- https://patents.google.com/patent/WO2020003043A1/en

Búsqueda preliminar. No determina patentabilidad ni libertad de explotación.
El contraste limpio descarta ventanas adicionales que compartan ocho tokens consecutivos con el ajuste, desarrollo, histórico o una ventana adicional ya aceptada. El intervalo exploratorio remuestrea ventanas emparejadas con 10000 réplicas y no incluye incertidumbre del ajuste.

## Segundo ensayo exploratorio

Tras observar los resultados del primer ensayo se añadió una corrección de la representación justo antes de la capa de salida. Usando las 216 posiciones de ajuste se calcula una regresión diagonal y una regresión regularizada sobre similitudes centradas para reconstruir los estados finales normalizados BF16. Se añaden al coste las claves, coeficientes y parámetros en media precisión. El cálculo usa los fragmentos BF16 originales de la cabeza cuantizados de nuevo a tres bits en cada rama económica. Para auditar ejecutar python reportfix.py. Se reutilizan las muestras, por lo que este segundo ensayo requiere confirmación independiente. No se combinó con el diccionario de WL17.

Resultado principal de la rama compartida elegida en desarrollo en las 144 posiciones históricas, con ajuste de escala, 1208,30. Con la corrección adicional, 993,52 frente a 42,65 de GPTQ. En 528 posiciones adicionales filtradas, 2194,28 frente a 468,90 del control local de 4 bits. El objetivo no se cumple.
