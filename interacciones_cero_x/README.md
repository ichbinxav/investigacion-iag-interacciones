# Interacciones Cero X · relevo para Claude

Ejecutar bash reproducir.sh /ruta/WL7 con la preparación de IX. Mismos requisitos de CPU AVX512VNNI, aritmética IEEE sin fast-math, Python sin -O y prefijos históricos. Se probaron los componentes individualmente. Sin ajuste de parámetros por aprendizaje.

## 1. Compartir la lectura y reducir los productos enteros

La versión IX usaba dos vectores de bytes por estado. En X se extrae de x la componente que sigue la dirección u del formato original. Se reutiliza cada fila compacta para ocho estados independientes del mismo paso. No requiere que u sea unitario. Si una fila es W=sq+du+E, h=u·x y v=x−hu, entonces

    W·x = s(q·v) + (d+s(q·u))h + E·x.

Se guarda el coeficiente entre paréntesis. Se aproxima v por az, con a=max|v|/127 y z entero redondeado. Un solo producto VNNI por fila y estado, más corrección del sesgo 128. Cota de la discrepancia en aritmética real

    ‖sq‖ ‖v−az‖ + ‖E‖ ‖x‖.

El tercer suelo procede de productos completos como en IX. Se termina el recorrido si todos los estados del lote descartan por norma el sufijo. Una fila candidata se verifica sobre los pesos originales. La cota es válida para cualquier h si se usa el mismo en ambos términos. El código usa un margen de 0,0001 para el dominio de IX. Los productos de bytes no desbordan, pues 512·255·64 < 2^24. Se conservan el umbral de empate y respaldo entero de IX. No se ha verificado formalmente la compilación ni el error de redondeo de todas las operaciones del nuevo filtro.

## 2. Qué miden los controles

bench.json times está en segundos de pared, orden X, IX, directo FP64 AVX512, lote NumPy FP32 con selección parcial. counts registra visitas externas al bucle de filas compactas y productos completos incluyendo semillas. No son bytes físicos ni fallos de caché. Los últimos siete estados de audit se rellenan con una repetición solo en X, incluida en tiempos y contadores, excluida al comparar. El orden de medición rota por paso. fp32_diff compara el orden de los primeros tres candidatos de NumPy con el directo doble. Puede incluir diferencias de redondeo o desempate. No indica necesariamente cambios del primer token.

Sobre 2016 decisiones, X tardó 0,689 s en selección, IX 1,634 s, directo doble 7,560 s y NumPy simple 6,707 s. Cero discrepancias entre X y doble. Tres diferencias del control simple. 12.779.520 visitas al índice en 256 lotes de 50.240 filas compactas posibles cada uno. Sigue visitándose el 99,36 % por lote. No se ha eliminado el barrido para consultas nuevas ni se ha probado aceleración para una secuencia aislada.

complete.json incluye prefill de 16 tokens, capas y generación de 32 tokens por prefijo. 63 secuencias. Se cotejan huellas con controls.json de IX. X suma 16,560 s, IX 17,650 s. Añadir 0,833 s comunes de montaje del índice y 0,036 s adicionales de X. Se excluye carga común de WL7. Una pasada con orden alternado, sin intervalos de confianza. Algunas tareas CPU coincidieron con las mediciones. No extrapolar a GPU.

## 3. Exactitud sin tolerancia

exact.rank es independiente del índice. Para cualquier matriz y vector finitos IEEE binary32 convierte cada patrón en un entero multiplicado implícitamente por 2^-149. Para exponente codificado e entre 1 y 254 y fracción f, el entero absoluto es (2^23+f)·2^(e−1). Para e=0 es f. Así todos los productos comparten 2^-298 y el orden exacto es el de las sumas enteras, con índice menor primero en empates. No hay redondeo ni desbordamiento de enteros Python. Rechaza infinitos y NaN. Se contrasta con fracciones en 500 ensayos y cancelación extrema. Es más lento y recorre todas las filas. Usar rank directamente para esta garantía. dispatch usa el filtro para el lote habitual. No se garantiza la aritmética de capas anteriores.

## 4. Dependencias que cruzan grupos

graph.solve admite un grafo acíclico binario con implicaciones i→j (x_i ≤ x_j) numerado topológicamente. Se propagan unos hacia sucesores y ceros hacia predecesores. Cada vértice se fija una vez. Tiempo O(V+E) y memoria O(V+E) para un orden que recorra los vértices una vez. La consulta de cada cero maximal y cada uno minimal es obligatoria porque puede cambiar aisladamente. Esas consultas también bastan por propagación. Esto da el mínimo retrospectivo exacto. Se contrastó con enumeración en 150 grafos pequeños.

Prueba sintética conectada de 1024 por 1024 con implicaciones hacia abajo y derecha. El recorrido general por mitades requiere 5853 consultas. La variante staircase empieza arriba a la derecha, avanza a la izquierda tras un uno y hacia abajo tras un cero. Elimina una columna o fila por lectura, máximo 2047, observado 2047 frente a mínimo retrospectivo 1305. No se presume que todos los sistemas tengan esta estructura. Las dependencias globales arbitrarias siguen abiertas a gran escala.

## 5. Reutilización completa de la respuesta

reuse.py prueba si el menor salto entre los cuatro primeros valores anteriores supera 2 max_i ‖W_i‖ ‖x_nuevo−x_anterior‖ más margen. Entonces ni el orden de los tres primeros ni la frontera pueden invertirse por Cauchy. Se da al diagnóstico la ventaja de conocer los márgenes de referencia. Se pueden saltar 504 de 504 estados perturbados artificialmente un paso FP32 en una coordenada, pero cero de 441 transiciones reales. Por ello no se añade esta comprobación al motor cronometrado.
