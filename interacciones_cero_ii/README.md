# Interacciones Cero II · 23 de diciembre de 2026

Pruebas reproducibles sobre imágenes, sensores y la matriz completa de salida de Pythia-70M en el formato safe de WeightLab 7. El principio común es conservar una cota para cada respuesta aún posible y detenerse en cuanto ninguna de las lecturas pendientes pueda cambiar la decisión. Cada aplicación necesita sus propias hipótesis. No hay un mínimo universal por entrada.

## Reproducción

Desde la raíz, ejecutar `bash interacciones_cero_ii/reproducir.sh`. Probado en Linux x86-64, Python 3.12, g++ con OpenMP, unzip, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8 y zstandard 0.25.0. No desactivar las aserciones. Se regenera datos.json y pesos.json. control.py imprime los conteos de mínimo y mínimo más uno. El ensayo usa la copia de IX en archivo_historico/originales y un subconjunto reproducible de WeightLab_7.zip (SHA-256 original a65dc1ba449b231991c95622cc0b2466c8577d2e7edb2f1f50afbb5b6239f7c8). Los bloques wl7_00 a wl7_09 forman el ZIP reducido con pesos, estados, fuentes, compilación y NOTICE.txt. LICENSE-Pythia acompaña al paquete. Las pruebas son internas con datos históricos.

## 1. Imágenes fuera del diccionario

Cero I identificaba imágenes dentro de un catálogo con seis píxeles. Aquí se pide otra salida, la clase que devolvería un clasificador de diez centroides. Las primeras 1.200 imágenes fijan plantillas redondeadas. Las 597 restantes no intervienen en ellas. Ya se habían examinado en Cero I. El orden de lectura usa el rango de cada coordenada entre plantillas. El selector no se entrena.

Para cada clase i maximizar 2 pᵢ·x − ||pᵢ||² equivale a minimizar distancia cuadrática. Por cada rival j, la menor contribución pendiente de un píxel entre 0 y 16 es min(0,32(pᵢₖ−pⱼₖ)). Sumarlas da una cota inferior exacta del margen para la caja independiente. Se para si la clase gana incluso en el peor caso, exigiendo margen positivo si j tiene índice menor. Las operaciones son enteras. Esta prueba admite imágenes nuevas en el rango. Es la primera parada posible en el orden usado, sin demostrar que el orden sea óptimo.

Se leyeron 20.156 de 38.208 píxeles. Cero discrepancias contra el clasificador completo, que falló 75 etiquetas. También hubo cero discrepancias con 1.000 imágenes de ruido generadas con semilla fija. No se ha reconstruido la imagen.

## 2. Sensores con momentos de IX

El lector conoce huecos, cuenta, suma y suma cuadrática de cada bloque cerrado de 15 minutos. Con m valores restantes, suma S y suma cuadrática Q, los extremos reales posibles son (S ± √((m−1)(mQ−S²)))/m. Se usa el verificador entero histórico. Los vecinos solo sirven para ordenar consultas. No se imputan etiquetas. La comparación contra la serie completa se hace fuera del selector.

| Umbral W | Secuencial I | Sin bloque futuro | Ambos vecinos | Mínimo retrospectivo IX |
|---|---:|---:|---:|---:|
| 7.000 | 21.823 | 19.656 | 19.417 | 10.952 |
| 8.000 | 9.666 | 8.986 | 8.862 | 4.971 |
| 9.000 | 4.269 | 3.957 | 3.881 | 2.152 |

En cada hueco entre valores consultados se interpola linealmente para buscar la excepción al lado de la media. En los extremos se usan medias de bloques vecinos. La versión sin bloque futuro sustituye la media siguiente por la del bloque actual. Todas las variantes dieron cero discrepancias en 2.049.280 registros válidos por umbral. El coste excluye producir los resúmenes y conocer las ausencias. No es una medición de energía ni una prueba física en tiempo real.

## 3. Resultado matemático para maximización con intervalos

Sean puntuaciones reales en intervalos independientes [Lᵢ,Uᵢ]. Una consulta de coste uno revela una puntuación. Ordenar por las parejas (valor,−índice) para resolver empates. Si una cota inferior vence a todas las superiores rivales, parar. En caso contrario, abrir el mayor extremo superior y repetir.

**Proposición.** Si C es el mínimo número de revelaciones que certifica al ganador en la realización conocida, el algoritmo hace entre C y C+1 consultas. Esta formulación no presupone novedad bibliográfica.

**Prueba.** Sea g el ganador real. Todo rival abierto tenía cota superior por encima de la puntuación real de g, pues mientras g no se abre su extremo superior es al menos esa puntuación, y después vale exactamente esa puntuación. Un máximo superior ya resuelto causaría parada. Por independencia, cada uno de esos rivales debe abrirse en cualquier certificado, incluso conociendo el valor de g. Solo la propia consulta de g puede sobrar. La parada certifica la respuesta, así que nunca se usan menos de C. El argumento requiere costes unitarios e intervalos sin acoplamiento adicional.

**Cálculo independiente de C.** Si se abre g, pagar uno y abrir los rivales cuyo máximo supera el valor de g. Si se omite g, su mínimo debe superar todas las puntuaciones reales rivales. En tal caso basta abrir los rivales cuyo máximo vence ese mínimo. Tomar la opción factible de menor coste. Todas las comparaciones incluyen el desempate. El cálculo usa los valores reales después de decidir y solo sirve de auditoría.

**Control.** Para tres intervalos, enumerar los 8.000 triples de ternas L≤valor≤U con enteros entre 0 y 3. control.py enumera también subconjuntos de consultas. En 7.397 casos hubo igualdad y en 603 se pagó una más. Por ejemplo, con intervalos [2,3] y [0,2.5] y valores 2 y 1, el algoritmo abre el primero y después el segundo. Abrir únicamente el segundo ya certifica al primero.

## 4. WeightLab 7

La referencia es la cabeza safe ya cuantizada y decodificada a FP32, 50.304 × 512. La tarea es conservar el índice de mayor logit para el estado recibido. Se construye una aproximación por fila con códigos int8 y escala. Cauchy-Schwarz da |x·w − x·q| ≤ ||x||₂ ||w−q||₂. Se añade 0,0001 por redondeo, se calcula en FP64 y se comprueba la inclusión en todos los intervalos observados. La prueba matemática es de aritmética real. No se ofrece una prueba formal del redondeo de cada biblioteca. La matriz completa de referencia se evalúa por separado en lotes para auditar, sin entregarle sus resultados a resolver.

| Estados históricos | Errores iniciales | Errores finales | Aperturas exactas | Mínimo del modelo |
|---|---:|---:|---:|---:|
| devStates, 1.024 | 101 | 0 | 105.277 | 105.277 |
| 70teacher, 512 | 50 | 0 | 43.385 | 43.385 |

Se alcanzó C en los 1.536 estados. No se afirma que sean estadísticamente independientes. El coste total incluye 77.266.944 puntuaciones aproximadas y 148.662 refinamientos. El código de investigación expande los códigos a FP64 y mantiene la referencia en memoria. No demuestra una aceleración. El óptimo solo cuenta refinamientos para estos intervalos independientes.

La representación auxiliar requeriría 26.560.512 bytes además del respaldo. Los bloques de salida WL7 ya ocupaban 12.788.838 bytes sin contar índice. La prueba de compresión reversible por planos de bytes sobre la matriz expandida dio 84.648.754 frente a 103.022.592 bytes FP32 con identidad bit a bit. **No se ha mejorado el tamaño de WL7.** El siguiente ensayo debe usar directamente sus códigos empaquetados y medir tiempo y memoria incluyendo el respaldo. No se han certificado perplejidad, calidad lingüística ni el modelo original previo a WL7.
