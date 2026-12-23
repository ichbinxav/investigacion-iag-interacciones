# Interacciones Cero XIII

Desde esta carpeta ejecutar bash reproducir.sh /ruta/absoluta/WL7 en el entorno de XI. Se probaron los componentes individualmente. generar.py produce xiii.cpp a partir del código de XI. No hay entrenamiento. Se usa el filtro de cuatro bits de XI, que fue más rápido que el progresivo de XII.

## Envolvente del sufijo

Partimos de la prueba de XI. Para el estado x se calculan h, N y D. Si h es positivo, el techo de la fila i es D + h H_i + N R_i, donde H_i acota por arriba la proyección sobre el eje común y R_i es un radio superior de la fila residual.

Para cada inicio de bloque de 256 guardamos una tabla de 65 números. Incluye todas las filas desde ese punto hasta el final. El máximo se calcula hacia atrás para no repetir el recorrido. Con j entre 0 y 64,

    F(j/128) = max_i (H_i + (j/128) R_i).

El máximo de funciones afines es convexo. Para k ≤ 128 N/h ≤ k+1, multiplicar la cuerda que une ambos extremos por h da el techo conjunto

    D + ((k+1)h − 128N) F(k/128) + (128N − kh) F((k+1)/128).

Si ese techo está estrictamente por debajo del tercero ya certificado, se termina la búsqueda. Solo se han consultado dos entradas del resumen para esa decisión. Si h no es positivo o N/h excede 1/2, se prescinde del corte. Se mantienen los bloques de 256 de XI y el control por 16 solo en las últimas 4096 filas. Se ordenó usando la proyección y un coeficiente de radio 3/32. Este cambio influye en el rendimiento y no es necesario para la prueba.

Las entradas se redondean hacia arriba y se sustituyen por cero si son negativas al interpolar. Los coeficientes se evalúan hacia arriba. Los productos de h, almacenado originalmente en binary32, por enteros hasta 65, y el escalado binario de N son exactos en binary64 en el dominio de XI. Si la elección de celda por división diera un coeficiente negativo, el código desactiva el corte. Se mantiene la comparación exacta de XI y su contrato de ejecución. No hay verificación mecánica del compilador.

## Ensayo individual

63 prefijos históricos, 32 decisiones voraces por prefijo del WL7 safe 70M. En resultados.json setup y times siguen el orden XI y XIII. sums recoge comparaciones enteras, códigos tocados, productos completos, filas descartadas por el corte final, evaluaciones del resumen y cortes de mil o más. tail da mínimo, mediana y máximo por partición. Se alterna el orden de los dos motores y se cotejan los tres primeros índices y la huella histórica de IX.

- El corte final evitó 1.307.904 filas de forma acumulada, entre 320 y 2.368 por consulta. En 423 de 2.016 evitó mil o más.
- Los otros filtros de XI ya descartaban muchas de esas filas. Los códigos tocados pasaron de 99.997.536 a 99.895.712 de 101.283.840 posibles tras las semillas. La mejora neta es 101.824. Se hicieron 2.043.522 productos completos.
- La selección ocupó 1,974 s en XI y 2,012 s en XIII, sin incluir la construcción. Un ensayo en CPU sin evidencia de aceleración. Los 197 resúmenes ocupan 102.440 bytes adicionales. No se midió consumo eléctrico ni generación completa.
- Las 126 pruebas adversariales del filtro coincidieron con enteros. En 195 casos sintéticos junto a las fronteras de interpolación se verificó la misma respuesta que con el barrido exacto, con 194 cortes de todo el sufijo de 4.096 filas. Se diseñaron con ganadores en las semillas. No representan la distribución de WeightLab.

El corte agrupa candidatos reales pero se activa tarde. Para reducir el recorrido dominante hace falta una cota más informativa que la de proyección y radio común.
