# Interacciones Cero VIII

Desde este directorio preparar WL7 como en Cero V y ejecutar sin -O con NumPy y SciPy

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    for p in piloto bench rapido indice; do python "$p.py" /ruta/WL7 || exit 1; done
    python dependencias.py

## Qué se cuenta

Modelo WL7 safe 70M ya cuantizado. Se solicitan tres índices ordenados por paso y se realimenta el primero. 32 + 31 prefijos históricos de 16 tokens, 8 pasos por prefijo. Sin entrenamiento, sin conjunto ciego. Los scripts ejecutan también Cero VII y el producto matricial completo en doble precisión como controles. Se cotejan todos los intervalos finales y todos los top 3. En los datos no hay necesidad de desempatar con productos casi iguales fuera de la tolerancia observada. No ejecutar como certificado universal de aritmética flotante.

old y oracleVII corresponden a consultas exactas y mínimo con los intervalos de VII. full cuenta solo las llamadas de respaldo a la fila original completa en VIII. No equivale al coste total. El algoritmo obtiene antes información adicional de las filas, por lo que no rebaja el mínimo del mismo problema de VII. old_excess_cases_zero_full cuenta pasos donde VII excedió su mínimo y VIII no usó respaldo. Cada control exhaustivo se ejecuta después de decidir y queda fuera de partial. direct incluye producto FP64 expandido y ordenación completa estable. Tiempos en segundos CPU de pared, una pasada, sin carga ni generación de estados, sin medir memoria máxima. Se guardan representaciones redundantes. Hay ejecuciones que se solaparon. No inferir una aceleración industrial.

## Filtro

Sea u la media de filas normalizada, a=Wu, A=W−auᵀ y v=x−u(uᵀx). En aritmética real Wx=a(uᵀx)+Av. Para cada prefijo p el resto tiene módulo a lo sumo ‖A[p:]‖ ‖v[p:]‖ por Cauchy. Se eliminan techos estrictamente menores que el tercer suelo. sizes suma los supervivientes después de 448, 488, 506 y 510 coordenadas. El piloto pasa a ranking.solve de VII en ese punto. bench (resultados.json) añade las dos coordenadas finales con coeficientes FP16, acotando el error por la norma de la diferencia multiplicada por la norma del sufijo. Esta etapa usa las 512 dimensiones con precisión mixta en las filas supervivientes. rapido usa FP32 en las primeras 448 y recalcula 510 en doble solo para finalistas. Márgenes aditivos empíricos 0,002 en la vía simple y 1e-8 en doble, sin prueba formal del redondeo. Si se requiere garantía fuera de muestra hacen falta cotas dirigidas para todas las operaciones.

indice añade una entrada inicial a sizes, número de filas admitidas por el índice antes del primer barrido. Ordena por norma descendente al preparar pesos. Usa 64 semillas y su tercer suelo para buscar el corte por ‖W_i‖ ‖x‖. No hace falta puntuar las filas del sufijo excluido. El programa de auditoría mantiene vectores de cotas del tamaño del vocabulario. La primera pasada sigue siendo densa en los candidatos. No se optimizó la selección de semillas.

## Dependencias arbitrarias en soporte finito

dependencias.py acepta una tabla explícita completa de observaciones conjuntas posibles y etiquetas deterministas. No estima probabilidades. Para cada fila i, C_i es el menor número de columnas que la distinguen de todas las filas de etiqueta diferente. Si dos etiquetas no se distinguen, se rechaza la tarea. Para un subconjunto S compatible con las lecturas, definir V(S) como mínimo exceso máximo restante respecto a C_i, descontando el prefijo ya pagado.

    V(S) = −min_{i en S} C_i                    si la etiqueta es única
    V(S) = 1 + min_j max_b V(S con columna j=b) en otro caso

Solo se permiten divisiones no triviales y ramas no vacías. La primera lectura cuesta uno y el peor resultado selecciona una rama. Inducción sobre el tamaño de S prueba optimalidad entre políticas deterministas. V inicial cero equivale a mínimo por instancia simultáneo. Se verifican todas las filas en cada una de 300 tablas sintéticas. Coste exponencial, no se usa esta enumeración en WL7.

Para OR de n bits independientes cualquier política correcta debe seguir leyendo sobre ceros. Colocar el único uno en su última posición exige n lecturas frente a certificado de una. El exceso n−1 es inevitable en general. Esto impide prometer +0 o incluso +1 para dependencias y tareas arbitrarias.

## Resultado de indice

En 504 pasos, 25.353.216 pares fila-paso, 25.185.347 admitidos antes de la primera pasada y 1.984 finalistas de precisión mixta. Ningún respaldo completo en esta muestra. El cálculo parcial tardó 7,58 s más 0,20 s de preparación frente a 6,66 s directos. Cero discrepancias observadas. Dependencias, histograma de exceso óptimo máximo 0 en 9 tablas, 1 en 159 y 2 en 132.
