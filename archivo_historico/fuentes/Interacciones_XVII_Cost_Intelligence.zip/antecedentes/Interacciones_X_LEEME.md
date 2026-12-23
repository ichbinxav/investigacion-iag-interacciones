# Interacciones X · Notas para replicar

El PDF contiene las demostraciones, el alcance de las garantías y los resultados. El ZIP incluye resultados originales, código y etiquetas binarias transformadas. Trabajar desde la carpeta descomprimida, en un entorno de Python 3.12. Mantener activas las aserciones. SHA256SUMS enumera los ficheros antes de cualquier regeneración.

## Sin red

Con NumPy instalado, ejecutar en este orden.

1. python3 comprobar.py verifica los siete recorridos con otra implementación, reconstruye todas las etiquetas y prueba el efecto de un contador erróneo. Salida de referencia en comprobar.txt.
2. python3 plan.py contrasta la partición rápida con la búsqueda cuadrática en los cortes permitidos.
3. python3 robusto.py reproduce los árboles y costes con una excepción adicional. Se generan robusto.csv y riesgo.csv.
4. python3 varias.py comprueba exhaustivamente variaciones en listas pequeñas y evalúa presupuestos de hasta 16 cambios. En varias.csv la columna worst_B1 mantiene fijo el tamaño elegido para una nueva excepción, mientras que worst vuelve a elegirlo para cada presupuesto usando la parte de selección.

En ordenes.npz cada clave de prueba contiene dos listas binarias, la original de prueba y la ordenada por el predictor. Las claves que llevan una v adicional al principio son listas de selección. Para vuelos, por ejemplo, se usan vuelos180 y vvuelos180. No contienen las variables auxiliares ni bastan para volver a aprender el orden. Las simulaciones de recuentos se hacen con acceso al vector binario. El árbol solo recibe el resultado de cada consulta. La clasificación se comprueba después contra toda la lista.

## Reentrenamiento desde fuentes externas

Se usaron NumPy 2.3.5, pandas 2.2.3, SciPy 1.17 y scikit-learn 1.8. Las descargas de datos se guardan en la carpeta superior y se comprueban por SHA-256 en datos.py. Un cambio en un archivo de origen requerirá verificar su procedencia y contenido. Las tablas del informe son estáticas.

1. python3 bicis.py contrasta 2011 con 2012 y genera bicis.csv. La variable horaria casual no se ofrece al programa porque junto con el total daría la respuesta por diferencia.
2. python3 cotas.py aprende desigualdades empíricas y genera cotas.csv. Las violaciones y los casos omitidos son métricas diferentes.
3. python3 estudio.py compara cuatro órdenes y calcula particiones con precios 8, 64 y 512. Genera prueba.csv, seleccion.csv, tramos.csv y estres.csv. Las columnas de coste incluyen el precio por contador. naive_missed evalúa un corte distinto del de cotas.py, el mínimo de la puntuación entre los positivos de selección. Es un control sin garantía.
4. python3 replay.py regenera ordenes.npz con los órdenes elegidos a precio 64. Los empates y el ajuste de modelos pueden variar con versiones de las bibliotecas. Repetir después los cuatro pasos sin red. La permutación forestal y los árboles usan semilla 413.
5. python3 compilar.py requiere el paquete typst 0.15.2 y fuentes Libertinus Serif y DejaVu Sans. El informe está escrito en Interacciones_X.typ.

## Procedencia y transformaciones

- G. Hébrail y A. Bérard, Individual Household Electric Power Consumption, UCI, https://doi.org/10.24432/C58K54 . Potencia activa expresada en vatios redondeados, casos completos y orden temporal.
- J. Blackard, Covertype, UCI, https://doi.org/10.24432/C50K5N . Indicador de la clase 4 con 54 características disponibles.
- H. Fanaee-T, Bike Sharing, UCI, https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset . Archivos de hora y día con las categorías originales.
- Los tres conjuntos de UCI se ofrecen con licencia CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ .
- Bureau of Transportation Statistics, nycflights13, https://nycflights13.tidyverse.org/reference/flights.html . Exportación Rdatasets indicada en datos.py. Casos con demoras de llegada y salida disponibles, ordenados por fecha y salida programada. El vuelo VX 399 citado corresponde a rownames 55986. Se utilizan etiquetas binarias de demora con tres umbrales.

El uso de una fuente de recuentos fieles es un supuesto del experimento. Sin esa fuente ni una relación garantizada, un grupo pendiente debe seguir abierto. La prueba de robustez cuantifica el coste frente a cambios de etiqueta de 0 a 1 sobre un orden fijo. No cubre fallos en los propios recuentos ni desplazamientos arbitrarios de población.
