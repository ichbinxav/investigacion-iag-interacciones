# Interacciones VI · 21 diciembre 2026

## Límite universal

Fijamos una función escalar, un dominio producto y un subconjunto fijo de coordenadas que se leerán exactamente. Buscamos el número mínimo de coordenadas con error absoluto uniforme a lo sumo ε usando cualquier decodificador. Si un algoritmo exacto omite una fila en una tabla binaria que responde siempre cero, no distingue esa función de otra que solo vale uno en la fila omitida. Para ε < 1/2, la primera requiere cero variables y la segunda todas, porque al omitir cualquier bit se confunde esa fila con un vecino. En una tabla de N filas, aun con azar y éxito de al menos 2/3 en cada función, se necesitan al menos N/3 consultas esperadas en la función cero. Acoplando las dos ejecuciones con los mismos dados, para cada fila la diferencia entre las probabilidades de contestar cero es al menos 1/3 y está acotada por la probabilidad de visitarla. Se suma sobre filas.

## Un caso exacto sin recorrer la tabla

Supuesto adicional. La respuesta es constante más una suma de m funciones arbitrarias sobre pares disjuntos de bits. Se conocen las cuatro cifras de cada bloque. El signo de las diferencias mixtas es libre. Se paga lo mismo por cada bit y se admite toda entrada binaria.

Para cada pareja calcular D, máximo menos mínimo, y R, el menor entre la peor amplitud por filas y la peor por columnas. Si se conservan 0, 1 o 2 bits la mínima amplitud residual es D, R o 0. El error óptimo es la mitad de la suma de esas amplitudes. En efecto, en cada grupo de lecturas iguales el punto medio de los extremos es óptimo. Por independencia del dominio pueden realizarse simultáneamente todos los máximos locales de amplitud, y los extremos de la suma se obtienen sumando extremos. La garantía cubre también entradas que nunca aparecen. El mínimo podría bajar si se restringe el dominio.

Llamar a=D−R y b=R a las ganancias sucesivas. En bloques con a≥b ordenar las dos ganancias de mayor a menor, primero a en empates dentro del bloque. Cada prefijo es factible y óptimo en su tamaño. Denotar P sus sumas acumuladas.

En el resto a<b. Si dos bloques están a medias, completar el de mayor a a costa del otro mejora estrictamente la ganancia porque su b supera ambas a. Queda a lo sumo uno a medias. Ordenar estos bloques por D decreciente, con índices desde 1 y sumas Q. Con 2q bits la mejor ganancia es Q(q). Con 2q+1 bits es el mayor de

- Q(q) + máximo de a fuera de los q primeros.
- Q(q+1) − mínimo de b entre los q+1 primeros.

Para demostrarlo se fija el bloque parcial y se toman los q mayores D restantes. Si está fuera de los q primeros se aplica la primera expresión. Si está dentro se sustituye por el siguiente y se aplica la segunda, que también admite dejar ese siguiente a medias. Las expresiones se evalúan con máximos de sufijo y mínimos de prefijo.

Para cada longitud de este segundo grupo se busca en P el primer prefijo que alcance, junto con la ganancia anterior, la suma de D menos 2ε. Se elige el menor total de bits. Esto demuestra optimalidad. Con ordenación por comparación y búsqueda binaria el coste es O(m log m) y la memoria O(m). La implementación usa enteros de 64 bits dentro de los rangos probados. Lee las reglas locales completas. No recupera una función desconocida a partir de unas pocas consultas.

## Pruebas y uso

Ejecutar python3 prueba.py desde esta carpeta y después python3 prueba.py desde residual/. Volver a la raíz y ejecutar python3 verificar.py. Python 3.12, NumPy 2.3.5 y scikit-learn 1.8.0. Los TXT guardan resultados de la ejecución original. Los tiempos dependen del equipo, excluyen generación, entrenamiento y comprobaciones. Se verificaron 500 casos por enumeración de los tres tamaños locales y dos modelos por programación dinámica. En verificacion.txt las columnas son variante, margen, mínimo de entradas, mejor error con ese tamaño, mejor error con una menos, error certificado de la selección entregada y número de sensores representados.

Datos de L. Candanedo, Appliances Energy Prediction, UCI, https://doi.org/10.24432/C5VC8G bajo CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . Se seleccionaron ocho temperaturas interiores en milésimas de grado, en orden de fecha. Los dos CSV de temperaturas son idénticos. Cada fila de selección corresponde a una pareja consecutiva en orden T1 T2 T3 T4 T5 T7 T8 T9, primero el instante actual y luego hacia atrás cada diez minutos hasta 144 instantes. Se conserva la cantidad de la primera columna y, si vale uno, un 1 en la segunda elige la primera entrada del par. La medida de T1 actual se mantiene aparte en el segundo ensayo.

Objetivo a una hora. Primeras 15.788 filas para ajuste, 3.942 predicciones posteriores con historia disponible. La primera versión usa indicadores de nivel sobre la mediana y fracasa ante persistencia. Tras ver ese resultado se ensayó la variación respecto a la temperatura actual con bits de subida respecto a diez minutos antes. Los coeficientes del ajuste ridge se redondearon a millonésimas. Esta segunda comparación es exploratoria porque se reutilizó el periodo de prueba. En el modelo residual se suma la temperatura actual a la estimación del cambio. Las garantías son respecto del predictor redondeado, nunca respecto del futuro físico. Un menor número de entradas no implica un menor número de sensores.

## Novedad y uso industrial

La optimización es un caso de mochila de elección múltiple con pesos 0,1,2. Para presupuesto fijo ya existe una solución más general en tiempo O(n + w_max^4). Aplicada con búsqueda binaria del presupuesto da también O(n log n). Véase https://doi.org/10.4230/LIPIcs.ESA.2026.29 . No se reivindica prioridad. La contribución potencial es una derivación directa fácil de verificar, pendiente de revisar frente a métodos especializados y de medir frente a implementaciones competitivas.

Un piloto industrial debería comparar coste evitable de medición, procesamiento y calibración con el coste de desviaciones adicionales, integración y mantenimiento. Validar en una planta distinta y fijar márgenes antes del ensayo. El caso HPCL publicado por AspenTech sobre sensores virtuales es un antecedente comercial relacionado, no una prueba de nuestro algoritmo. https://home.aspentech.com/-/media/aspentech/home/resources/case-study/pdfs/fy25/q5/at-4331_cs_hpcl_real_time_quality_control_v3.pdf
