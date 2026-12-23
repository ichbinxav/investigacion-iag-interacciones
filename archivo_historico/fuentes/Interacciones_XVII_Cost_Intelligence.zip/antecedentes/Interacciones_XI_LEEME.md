# Interacciones XI · Reproducción

Cada decisión accede a las señales auxiliares de todas las filas y a la variable reservada solo en las posiciones elegidas. Los archivos se cargan completos para simular una fuente de respuestas individuales y para contrastar el resultado final. No hay consultas colectivas de la etiqueta, predicción de un futuro arbitrario ni certificación física de los sensores.

## Prueba rápida sin conexión

Descomprimir el paquete y situarse en esa carpeta. Con Python 3 y NumPy ejecutar sin la opción -O para mantener activas las comprobaciones.

1. python3 verificar.py reconstruye la clasificación en seis escenarios de dos estaciones. Solo tras resolver las consultas elegidas se compara con todas las etiquetas. Reproduce verificacion.txt y muestra que invertir un negativo omitido deja las respuestas consultadas idénticas.
2. python3 control.py verifica el criterio matemático para varias fórmulas frente a la enumeración completa en familias pequeñas.
3. Los ficheros SHA256SUMS permiten comprobar la integridad del contenido original antes de regenerarlo.

## Reproducción completa

El ensayo usó Python 3.12, NumPy 2.3.5 y pandas 2.2.3. Se requiere acceso a internet y escritura en la carpeta superior para guardar los datos originales. Las descargas de datos se verifican por SHA-256. Los enlaces y huellas están en datos.py, meteo.sha256 y saale.sha256. Las tablas de Interacciones_XI.typ son estáticas. Para compilar con typst 0.15.2 y las fuentes DejaVu Sans y Libertinus Serif se puede ejecutar python3 compilar.py.

1. python3 ejecutar.py genera las pruebas adaptativas de margen fijo. Se pueden indicar uno o varios de los nombres Chicago Jena Energia Vuelos tras el comando. Chicago significa T3 de 2019 y Replica T2 del mismo año. La columna real es el número de expresiones compatibles tras abrir la referencia, no una entrada de selección. before_fallback excluye las consultas de la revisión íntegra si se activa. Los ficheros NPZ contienen posiciones consultadas desde cero, etiquetas, predicciones positivas y, cuando procede, posiciones obligatorias condicionadas al modelo.
2. python3 certificados.py calcula y verifica las nueve pruebas de tamaño mínimo. En estos archivos basta el conjunto obligatorio o una etiqueta adicional. Si en otros archivos se necesitan varias adicionales el programa lo advierte. La función verificar solo utiliza las señales, el margen y las etiquetas reveladas.
3. python3 dos_lados.py prueba la cota adaptativa con una puntuación fija y vuelve a ejecutar nueve escenarios. En frontera.txt se indica mínimo, coste, pasos binarios y banda tras la bisección. Los radios están en unidades enteras internas. Para el producto eléctrico, 254635000 equivale a 254,635 W. Los resultados con multiplicador 10 se muestran como sensibilidad y no como tolerancias físicas acreditadas.
4. python3 automatico.py repite la selección de expresión y radio con semillas 413 a 422. python3 unidades.py repite el cálculo eléctrico sin sumar ni restar magnitudes distintas. Las 1.024 observaciones iniciales están incluidas en el coste. La versión sin restricciones dimensionales de automatico.py permite puntuaciones sin interpretación física. Las etiquetas weak y conflict indican que se repasó toda la variable.
5. python3 transferir.py comprueba los cortes de Chicago T3 en T2. python3 externa.py ensaya la primera señal meteorológica en Beutenberg. python3 redundancia.py ensaya las dos señales en ambas estaciones. Primero ejecutar ejecutar.py Jena para que esté disponible la copia 2009–2016. En estos ensayos de transferencia los extremos de la primera señal se congelaron según los archivos de detalle de la ejecución original. Los resultados de la segunda señal también se pueden comparar por separado. Los umbrales son inclusivos.
6. python3 reducir.py reconstruye estaciones.npz. Los campos, en ese orden, son humedad relativa, presión de vapor de saturación, punto de rocío y presión de vapor real, multiplicados por 100. Se preserva el orden de los archivos. Filas con entradas negativas o ausentes de humedad o presión de saturación no entran en la prueba. No se eliminó ninguna fila por el objetivo ausente o negativo si ambas señales estaban disponibles. Los totales son filas, no incidentes independientes.

## Datos y atribución

- Divvy System Data, Chicago, https://divvybikes.com/system-data . T2 y T3 de 2019. Se emplean los tiempos y tres identificadores como auxiliares y la duración como objetivo. Los ficheros originales no se redistribuyen.
- Max Planck Institute for Biogeochemistry, Jena, meteorología histórica. Copia 2009–2016 distribuida a través de https://www.tensorflow.org/tutorials/structured_data/time_series . Observaciones 2017–2025 de las estaciones Beutenberg y Saaleaue, https://weather.bgc-jena.mpg.de/weather_data.html . Licencia CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ . Se distribuye una selección de cuatro columnas enteras en centésimas y sin fechas. Se han retirado filas con indicadores de ausencia según el criterio anterior.
- G. Hébrail y A. Bérard, Individual Household Electric Power Consumption, UCI, https://doi.org/10.24432/C58K54 . CC BY 4.0. Potencia activa observada en kW. Se ofrecen voltaje, intensidad y potencia reactiva.
- Bureau of Transportation Statistics, nycflights13, https://nycflights13.tidyverse.org/reference/flights.html . Exportación Rdatasets con retrasos de salida y llegada disponibles, orden por fecha y hora de salida programada.

Los costes no incluyen ordenar todas las auxiliares, obtener las señales redundantes ni comprobar el archivo durante el estudio. Las condiciones del modelo no se heredan automáticamente al pasar a otros periodos. No se han enviado datos ni resultados a una revista.
