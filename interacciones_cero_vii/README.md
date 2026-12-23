# Interacciones Cero VII

Desde este directorio, sin -O, con Python y NumPy ejecutar

    python pruebas.py ../archivo_historico/originales/Interacciones_IX.zip
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python tokens.py /ruta/WL7

Preparar WL7 como en Cero V con setup.sh y SciPy. Se reutilizan los prefijos históricos fresh de IV. Sin entrenamiento. No es una prueba ciega.

## Ranking simultáneo

Cada índice tiene intervalo cerrado independiente y consultarlo revela su valor exacto. Se compara el par (valor, −índice). El objetivo es entregar los k mejores en orden. ranking.solve compara la mayor cota pendiente con el mejor valor abierto. Si gana un abierto se emite. Si gana una cota y su suelo supera al segundo techo, se emite sin consulta. En otro caso se abre y se mantiene en un montículo. Cada emisión es correcta por dominancia. Tiempo O(n log n) y espacio O(n).

Todo perdedor abierto es obligatorio. Al abrirlo aún quedaba algún ganador pendiente, y su techo superaba la clave real del último ganador. Cambiar solo el perdedor a su techo cambia el ranking. A la inversa ningún perdedor no abierto supera ese límite, por la regla de emisión. Así el exceso es a lo sumo k y es cero si no se abrió ningún ganador. Este límite no afirma que k sea ajustado.

Mínimo retrospectivo exacto. Fijados los perdedores obligatorios, el máximo externo restante es front al terminar. Desde el último ganador hacia arriba, cada ganador tiene dos estados, intervalo original o punto revelado. Se permite una transición si su suelo supera el techo del siguiente. La independencia hace la condición necesaria y suficiente. Se conserva el coste mínimo por estado, O(k) tras identificar perdedores. Se requieren los valores reales para auditar, nunca se pasan a solve salvo mediante read. En 2000 casos pequeños con empates se coteja con todos los subconjuntos y extremos. hist cuenta excesos desde cero.

## WeightLab

32 secuencias de 16 tokens, ocho pasos voraces cada una, k=3. La primera opción alimenta el paso siguiente. Se evalúan inicialmente las 50304 filas redondeadas a FP16 y expandidas a FP32 para cálculo. Cauchy acota la corrección por norma del residuo multiplicada por norma del estado. Se añade 0,002 por redondeo, margen empírico verificado en cada puntuación contra el producto FP64 expandido. Esta comprobación exhaustiva pertenece a la auditoría. El producto por fila y el matricial pueden diferir en redondeo. La garantía matemática supone intervalos válidos y consultas exactas. El mínimo está condicionado a esos intervalos tratados como independientes.

inicial.json documenta la pasada exploratoria que abría cada candidato hasta dominar el cuarto techo con tres valores exactos. Sus tiempos incluyen conversiones por paso y no se comparan. tokens.json usa referencia FP64 preexpandida. setup incluye redondeo y cálculo de normas, partial_s incluye primera pasada y selección, full_s producto directo y ordenación. Se excluyen carga, estados internos y auditoría. Conviven matrices completas en RAM. Una sola ejecución CPU, sin afirmar aceleración integral.

## Sensores y agrupación

Se simula transmitir las tres alarmas por posición de IX con valores de 14 bits sin signo, seis bits altos ya transmitidos, ocho bajos consultables. Los valores son libres dentro de su banda. Una posición es obligatoria exactamente si su banda cruza al menos un umbral. Dos valores indistinguibles inicialmente producen respuestas distintas, y una lectura resuelve todas sus alarmas dependientes. Esto da mínimo +0 en consultas individuales. No cubre correlaciones arbitrarias entre posiciones.

Para minimizar bits con cabecera de 32 bits por petición y tramos contiguos de hasta 64 posiciones, el último paquete óptimo empieza y acaba en posiciones obligatorias y cubre un sufijo de ellas. Solapes se pueden recortar sin perder cobertura. Probar cada inicio posible y sumar el óptimo del prefijo da el mínimo global por inducción en O(64m) para m obligatorias. Puede convenir incluir posiciones intermedias opcionales. Se cuenta el envío inicial completo. Se excluyen coste de captura local, huecos conocidos y protocolo adicional. No se optimiza el formato inicial ni se compara con enviar directamente alarmas calculadas en origen.
