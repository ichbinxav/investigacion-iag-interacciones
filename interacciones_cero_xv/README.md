# Interacciones Cero XV · familias y selección compartida

Desde esta carpeta ejecutar bash reproducir.sh /ruta/absoluta/WL7 con la rama completa, g++, NumPy, SciPy y una CPU AVX512VNNI bajo el contrato numérico de XI. Se probaron los componentes individualmente. generar.py transforma la fuente de XIV e incorpora lote.inc. No se entrena ningún selector.

## Qué cambia

Se vuelven a usar las envolventes bidimensionales de XIV, las 64 semillas y las cotas dirigidas de XI. La unidad de descarte es una familia de hasta 256 filas. Si el techo de la familia queda estrictamente por debajo del tercer suelo, no se abre para esa consulta. También se busca por bisección un sufijo completo de familias descartables. Ambas pruebas se realizan antes de recuperar los códigos de esa familia. El índice sí necesita recorrer los pesos para construirse una vez.

Se mantiene un top 3 independiente para cada estado. Una familia se omite físicamente cuando todas las consultas pendientes pueden descartarla. Si cualquiera la necesita, el bucle recorre sus códigos una vez y reutiliza el vector de bytes en los acumuladores del lote. Se calculan productos enteros incluso en carriles inactivos de esa familia, pero sus resultados se ignoran. El acceso conjunto corresponde a la unión de las familias solicitadas. Compartir un recorrido no reduce automáticamente el número de familias necesarias para una sola consulta.

El segundo cambio es un byte con signo por coordenada residual, frente a los cuatro bits de XIV. El código ocupa 512 bytes por fila, el doble. Se elige una escala s por fila a partir del mayor módulo residual acotado y se redondea al entero q más cercano entre −127 y 127. Si s se anula se usa q cero. Para el estado se mantiene el entero z de XIV y su escala t. Con v=x−hu, A=w−m−au, E=A−sq y r=v−tz, se tiene

    w·x = m·v + a(u·v) + h(w·u) + st(q·z) + sq·r + E·v.

Los últimos dos términos se acotan superiormente por ‖sq‖ ‖r‖ + ‖E‖ ‖v‖. Se calculan intervalos exteriores del error real de los códigos seleccionados. VNNI calcula q·(z+128) y se resta 128 suma(q). El módulo de los intermedios es inferior a 512·127·(255+128), dentro de int32. Las sumas de cuadrados de códigos tampoco desbordan. Para los supervivientes se usa el orden de intervalos con desempate entero de XI. Las garantías se limitan al top 3 matemático sobre los operandos FP32 finitos bajo esas condiciones. No es una prueba formal del código máquina ni de las capas previas.

## Protocolo

63 prefijos históricos de WikiText-2 con WeightLab safe 70M. Se procesan 16 tokens iniciales y se realimenta el primer candidato en 32 decisiones voraces. Se invierte el orden de motores entre las dos particiones. La misma caché incremental se implementa por secuencia, sin compartir estados entre motores. El control directo es NumPy FP32 por lotes de ocho, con tres máximos sucesivos, sin ordenar el vocabulario entero. El último lote tiene siete secuencias reales. Las comparaciones con XIV usan huellas de IX previamente contrastadas con el barrido exacto de XI. El control FP32 puede ordenar de forma diferente por redondeo.

En resultados.json, seconds es el tiempo de generación incluida la selección, head es solo la selección. Los valores XV y XIV en la raíz son los costes adicionales de preparar cada índice, incluida la lectura del eje común. No se vuelve a cargar el modelo entre pruebas. Se suman ambas particiones y se añade la preparación una sola vez. Un hilo, una pasada, sin intervalos de confianza. No se miden latencia de espera para reunir un lote, ancho de banda real ni consumo eléctrico.

counts registra productos completos, filas de código recorridas por el bucle externo, pares estado-fila activos, familias abiertas y filas eliminadas por el primer corte de cada estado. Para XIV solo se guardan las dos primeras posiciones. Los contadores son lógicos. No confundirlos con accesos físicos a RAM.

## Resultado de esta ejecución

| Motor | Generación | Índice | Total |
|---|---:|---:|---:|
| Directo FP32 por lotes | 21,316 | 0 | 21,316 |
| XIV individual | 17,232 | 0,663 | 17,895 |
| XV individual | 17,453 | 0,663 | 18,116 |
| XV por lotes | 15,949 | 0,663 | 16,612 |

En esta ejecución el lote ahorró 22,07 % del tiempo total frente al directo y 7,17 % frente a XIV individual. La mejora frente a XIV mezcla dos cambios. Sin lote XV fue ligeramente más lento. No se afirma que cualquier lote, equipo o consulta individual gane.

Las 2.016 decisiones de XV en ambos modos coincidieron en sus tres puestos con las huellas históricas. El control FP32 difirió en 28 ternas y 24 primeros tokens durante generación libre. Una primera diferencia puede cambiar los estados de todos los pasos posteriores. No interpretar esos números como discrepancias aisladas de redondeo.

XV ejecutó 167.650 productos completos frente a 2.043.520 de XIV. Para una sola secuencia se visitaron 99.829.248 códigos de 101.283.840 disponibles después de las semillas, algo más que en XIV. En lote se recorrieron 12.776.192 códigos en el bucle compartido. Se omitieron por completo 525 de las 50.432 familias posibles sumando todos los lotes. La mayor parte de la mejora viene de reutilizar lecturas, no de eliminar familias. El coste sigue siendo lineal en el peor caso.

adversarial.py compara con una referencia Python de enteros. Sobre 126 matrices con empates, cancelaciones y magnitudes extremas se ejecutaron lotes de 1, 7 y 8 alternando el signo del estado. Son 2.016 salidas de prueba, con repeticiones intencionales y 13.197 comparaciones resueltas mediante enteros, sin discrepancias. No son 2.016 matrices distintas.

alinear.py mantiene idéntico el estado por cada paso, realimentando la respuesta de XV. En alineado.json el orden de tiempos es FP32, FP64 y XV. Se mide solo la selección, con la matriz doble ya expandida.

Con estados alineados, el control FP32 difirió en tres ternas y un primer puesto. El control FP64 coincidió en todas las ternas. Tiempos de selección de 6,002 s, 8,052 s y 0,542 s respectivamente. La equivalencia con el orden exacto no implica equivalencia bit a bit con BLAS FP32.
