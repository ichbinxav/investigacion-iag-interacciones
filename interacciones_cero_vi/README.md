# Interacciones Cero VI

## Garantía

Objetivo único de esta versión, identificar el índice del máximo, desempate por menor índice. Una consulta unitaria revela el ganador local y su valor. Cada grupo admite cualquier conjunto de configuraciones internas, incluso dependencias no lineales, con extremos alcanzados. Los grupos pueden combinarse libremente. Cada candidato pertenece a un grupo. Sin entrenamiento. Se requieren tres datos exactos por grupo, mínimo L y máximo U de la clave local (valor, −índice), y si la identidad local es fija.

Ordenar por U descendente. Parar cuando el mejor abierto vence a los U restantes o cuando un grupo fijo gana incluso en su mínimo. En otro caso abrir el primero. Coste O(G log G), memoria O(G), sin enumerar configuraciones.

Todo perdedor abierto es obligatorio. Antes de conocer al ganador su U superaba incluso el U del ganador. Después, solo se abre si puede vencer al resultado conocido. Dejarlo oculto permitiría alterar la respuesta cambiando solo ese grupo. Así solo puede sobrar la consulta ganadora, independientemente de cuántas variables internas haya.

## Detector exacto del exceso sin leer nada adicional

Si gana un grupo oculto, ya estamos en el mínimo. Si gana un grupo abierto w, omitirlo requiere identidad fija y que cada rival quede por debajo de Lw. Todo perdedor ya abierto es obligatorio. Si un rival abierto supera Lw es imposible omitir w. Si algún rival oculto tiene U superior a Lw, omitir w exigiría al menos otra apertura, sin ahorro. En cualquier otro caso con identidad fija basta quitar w. Esta equivalencia implementada en plan certifica +0 o +1 con la información disponible al parar. Una consulta ya pagada no se recupera.

Condición previa suficiente para +0 en todas las entradas, que el grupo de mayor L tenga identidad variable. Si gana, es obligatorio abrirlo. Si pierde, su suelo supera al del ganador, por lo que también es obligatorio abrir al ganador. Otra posibilidad obvia es un ganador fijo ya certificado. El +1 general es ajustado. Para dos valores con dominios {0,2} y {1,3}, si se lee primero el izquierdo, (2,3) exige ambos aunque 3 basta. Si se empieza por el derecho, (0,1) exige ambos aunque 0 basta.

El oráculo de auditoría calcula el mínimo entre abrir al ganador y todos los rivales que pueden vencer su clave real, u omitirlo cuando es posible y abrir todos los rivales que pueden vencer su suelo. La prueba sintética coteja también todos los subconjuntos y continuaciones en problemas pequeños.

## Reproducción

Desde interacciones_cero_vi ejecutar python prueba.py ../archivo_historico/originales/Interacciones_IX.zip con NumPy y scikit-learn. Añadir como segundo argumento el directorio WL7 preparado mediante setup.sh según Cero V para incluir pesos. Sin -O. resultados.json registra por fila problemas, grupos disponibles, consultas realizadas, mínimo retrospectivo, casos +0 y casos con mínimo positivo.

Simulación de lectura progresiva. Cada valor ya tiene pública su banda entera de ancho indicado. El motor solo recibe resúmenes derivados de bandas y una función de lectura. El banco de pruebas conoce la verdad completa para auditar. El coste excluye producir y leer las bandas y calcular los resúmenes. Agrupar cambia la unidad de consulta y puede transferir más datos.

UCI usa potencia.npy de IX sin huecos, bloques consecutivos de 1440 registros válidos y resto, además de un máximo global. Ancho 256. Digits de sklearn busca el primer píxel más brillante en orden de filas, anchos 4 y 5 con tope 16. WL7 safe 70M busca la columna de mayor peso por fila de salida, con clave FP32 ordenable, ceros unificados, 11 bits altos públicos y grupos de 16. El sufijo indica tamaño de grupo. No se evalúa clasificación de imágenes, generación, compresión ni las tres alarmas de V. Datos históricos y adquisición simulada. No se afirma novedad bibliográfica.
