# Interacciones XII · Identificación exacta con excepciones localizadas

Ejecutar python3 ensayo.py con NumPy en esta carpeta. Salida de referencia en verificado.txt. Análisis exploratorio con archivos previamente estudiados. Ningún coste incluye obtener las variables auxiliares ni ordenar o procesar todas las filas. Los objetivos completos se usan para simular respuestas individuales y auditar después. No hay contadores de positivos disponibles para la decisión.

## Prueba

Sea H un conjunto de vectores binarios distintos sobre posiciones conocidas. D(H) vale cero si hay un solo vector. En otro caso es uno más el mínimo, sobre posiciones que separan candidatos, del mayor coste de las dos ramas tras consultar la etiqueta. Todo algoritmo determinista debe elegir una primera pregunta y afrontar la rama más cara. Recíprocamente, elegir la mejor pregunta y repetir alcanza esa cota por inducción. Es el problema clásico del árbol de decisión mínimo. Las posiciones con la misma partición son intercambiables.

Si en B se permiten etiquetas independientes arbitrarias y fuera se exige coincidencia con algún miembro de H, el mínimo de consultas en el peor caso es |B| + D(H restringido al complemento de B), eliminando duplicados. Se alcanza resolviendo ambas partes por separado. Para la necesidad, fijar las respuestas en B a cero. Cada hoja alcanzable debe haber consultado B entero, pues invertir cualquier respuesta no consultada preserva el modelo. Suprimir esas preguntas deja un árbol para la proyección y prueba la suma. Esto identifica conductas en el archivo. Dos causas indistinguibles en él no se pueden separar. Si incluso una excepción puede aparecer en cualquier posición, la trayectoria sin excepciones exige consultar todas.

## Experimentos

En centésimas de mbar se probaron 2200, 2400 y 2500. Los cortes de rocío en centésimas de grado provienen del estudio previo. Los rivales usan el producto humedad por presión de saturación o el punto de rocío, con desplazamientos de 0, ±1, ±2 y ±4 centésimas. B incluye discrepancias entre ambas reglas centrales y observaciones a distancia de hasta dos centésimas de cualquiera de sus umbrales. Es una elección de diseño sobre datos ya explorados. El algoritmo compara todos los pares de ramas con programación dinámica. Su coste puede ser exponencial en el número de candidatos. La garantía depende de la familia. En tres pruebas la familia rígida falla. En las seis la ampliada reproduce los datos. Comparar también la regla central fija más la consulta de B, más barata en estos archivos al presuponer la regla exterior.

Las pruebas de simetría intercambian factores o sumandos, controles algebraicos elementales. El contraste entre estaciones de residuos mayores de 0,02 mbar sirve de diagnóstico descriptivo y no demuestra cambios de ley. La búsqueda de coeficientes de alquileres incluye los enteros entre −3 y 3. No se halló evidencia de prioridad científica.

## Procedencia

Max Planck Institute for Biogeochemistry, Beutenberg y Saaleaue, 2017–2025. https://weather.bgc-jena.mpg.de/weather_data.html . CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ . De Interacciones XI, cuatro columnas en centésimas, humedad relativa, presión de saturación, punto de rocío y presión real. Se excluyeron 222 filas con entradas inválidas. Bike Sharing, H. Fanaee-T, UCI, https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset , CC BY 4.0. Se usa solo hour.csv. Antecedentes en https://www.csc.kth.se/~viggo/wwwcompendium/node256.html y https://jmlr.org/papers/v11/el-yaniv10a.html .
