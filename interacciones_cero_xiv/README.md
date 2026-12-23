# Interacciones Cero XIV · envolventes en dos regiones

Ejecutar bash reproducir.sh /ruta/absoluta/WL7 con la rama completa, mismos requisitos de CPU, IEEE y datos que XI. Se probaron los componentes individualmente. El guion recompila XIII como control y generar.py deriva xiv.cpp de su fuente. No se ajustan parámetros con ejemplos. Se mantiene la aritmética de intervalos de XI para los productos y el desempate entero.

## Derivación y ejecución

Se ordenan las coordenadas según la dispersión de los pesos de salida y se aplica la misma permutación al eje y a cada consulta. Se separan las primeras 256 de las restantes. En la notación de XI, N₁ y N₂ acotan las normas residuales de la consulta en cada región. Rᵢ₁ y Rᵢ₂ acotan las de la fila. Cauchy por partes da para h positivo

    wᵢ·x ≤ D + h Hᵢ + N₁ Rᵢ₁ + N₂ Rᵢ₂.

Para todo sufijo S que empiece en un límite de 256 filas se guarda la envolvente

    F_S(s,t) = max_{i en S} (Hᵢ + s Rᵢ₁ + t Rᵢ₂).

El máximo conjunto conserva la relación entre ambas regiones en cada fila. Es más ajustado o igual que maximizar cada término por separado, antes de redondeos e interpolación. F es convexa y creciente en cada coordenada. Sobre la celda de (N₁/h,N₂/h), las cuatro esquinas con pesos bilineales forman una combinación convexa que reproduce el punto. Por convexidad, interpolar sus valores acota F por arriba.

Se tabulan 9 por 9 puntos de paso 1/32 hasta 1/4 por eje. Se eleva cada valor a cero como mínimo y se guarda en binary32 redondeando hacia arriba. El máximo acumulado desde el final incluye todos los bloques posteriores. Las tablas de sufijos consecutivos solo pueden decrecer. Así una búsqueda binaria encuentra un corte certificado sin visitar todos los bloques. Se busca tras las 64 semillas y se vuelve a intentar con el suelo actualizado al llegar a las posiciones 2048, 16384 y 45056 del índice. Una poda anterior sigue siendo válida al mejorar el tercer candidato.

Para evitar subestimar, los pesos de cada eje se calculan multiplicados por h, con diferencias redondeadas hacia arriba. Los productos de h binary32 por enteros hasta 8 y los escalados por 32 son exactos en binary64. Se combinan cuatro valores no negativos con operaciones hacia arriba, dividiendo una sola vez por h, también hacia arriba. Si h no es positivo, el punto excede la tabla, hay pesos negativos o la esquina superior no es finita, se desactiva el corte. Solo se poda por inferioridad estricta. El resto del contrato figura en las pruebas de XI. No hay demostración mecanizada del código máquina.

## Ensayo individual en WeightLab 7 safe 70M

En resultados.json el orden de tiempos es XIII y XIV. sums suma comparaciones enteras, códigos tocados, productos completos, filas descartadas por la envolvente, evaluaciones de la envolvente, cortes de al menos mil y descartes decididos inmediatamente después de las semillas. Se usa una pasada CPU alternando el orden de los motores. Solo se cronometra la selección de los tres primeros tokens y se realimenta el primero. Las huellas coinciden con IX y las decisiones con XIII.

| Magnitud | XIII | XIV |
|---|---:|---:|
| Evaluaciones de envolvente | 392.547 | 51.770 |
| Bytes de tablas de envolvente | 102.440 | 63.828 |
| Filas descartadas por el corte | 1.307.904 | 1.454.592 |
| Cortes de al menos mil | 423 | 516 |
| Códigos tocados | 99.895.712 | 99.784.144 |
| Productos completos | 2.043.522 | 2.043.520 |
| Selección en segundos | 1,644 | 1,623 |
| Construcción en segundos | 0,312 | 0,655 |

En 2.016 decisiones se descartaron inicialmente 881.664 filas, unas 437 por consulta. Las tablas de XIV requieren cuatro esquinas por evaluación frente a dos de XIII. El ahorro del 86,81 % se refiere a evaluaciones, no a bytes físicos, tiempo ni al índice entero. El conjunto de cambios evita un 0,112 % adicional de códigos respecto de XIII. Sigue leyéndose el 98,52 % de los códigos disponibles. La pequeña diferencia de velocidad no demuestra una aceleración reproducible y no cubre la construcción en este ensayo. Mantener el control para producción hasta replicar.

En contraste.json se usaron las posiciones 80 a 95 de los 63 textos históricos. Se verificó el top 3 con barrido completo. XIV leyó menos códigos en 18 casos, los mismos en 44 y más en uno. counts indica códigos, productos completos, filas cortadas y evaluaciones. No son textos inéditos.

El programa adversarial.py cotejó 126 casos con enteros Python. extremos.py probó 729 puntos sintéticos en las celdas y sus vecinos FP32, con 676 descartes de todo el sufijo. En estas pruebas se colocaron deliberadamente ganadores en las semillas. No se extrapola esa tasa a la IA real.
