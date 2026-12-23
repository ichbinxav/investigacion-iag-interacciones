# Interacciones Cero XVI · listas invertidas por dirección

Desde esta carpeta ejecutar bash reproducir.sh /ruta/absoluta/WL7 en la rama completa con el entorno CPU de XI. Se probaron los componentes por separado. build.sh genera los dos motores a partir de la fuente de XIV y usa el comparador exacto de XI. Se leen los pesos y el eje u existentes sin entrenar ni ajustar con ejemplos de texto.

## Dos recorridos

A (motor.py) agrupa las filas después de las primeras 64 en familias de hasta 64 elementos. Para cada uno de 33 valores de la razón entre la norma residual del estado y su proyección, guarda una lista de familias ordenada por techo decreciente. El estado elige una lista y se recorren las familias más prometedoras primero. Cuando el techo cae por debajo del tercero certificado se descarta todo lo que queda. Dentro de cada familia hay un segundo control en grupos de 16.

B (variante.py) crea listas para grupos de 16 y consulta el extremo inferior de la lista. Marca de golpe grupos que no necesitan verificación y avanza en orden físico por el resto. Actualiza el corte cada 2.048 filas. Lee una máscara auxiliar de grupos, así que no debe confundirse el corte con acceso sublineal garantizado. La lista contiene una clave double y un identificador por familia y celda. La memoria y el coste de ordenación son mayores en B.

Ambas variantes evitan permutar las columnas y calcular su dispersión al construir. Conservar el orden físico inicial también cambia el reparto entre bloques. Los ensayos comparan implementaciones completas y no aíslan el efecto de cada cambio.

## Por qué es seguro detenerse

Con la notación de XI, para h positivo el techo de la fila i es D + h H_i + N R_i. Todos los R_i son no negativos. Para cada grupo G se almacena con redondeo hacia arriba

    L_j(G) = max_{i en G} (H_i + (j/128) R_i).

Se elige una celda j con j h ≥ 128 N. Esta desigualdad se comprueba después de elegir la celda para evitar errores de redondeo. h es binary32 y j ≤ 32, por lo que ambos lados pueden escalarse exactamente en binary64 en el dominio de XI. El techo conjunto D + h L_j(G) cubre a todos los miembros y es monótono a lo largo de la lista. Si no hay celda válida se desactiva la poda por lista. Los descartes son estrictos, y un tercero ya certificado sigue proporcionando una cota inferior válida tras abrir otras filas. La exactitud se refiere al orden matemático de productos FP32 finitos de 512 componentes, bajo PRUEBA.md de XI. No constituye verificación formal de hardware o de las capas internas.

## Prueba individual

63 prefijos históricos de WikiText-2, 16 tokens iniciales y 32 decisiones voraces por prefijo. Medición en CPU con BLAS a un hilo y sin lotes. Se invierte el orden de los motores entre particiones. La preparación parte de W y u en memoria, excluye carga común. seconds incluye la selección y la generación. head identifica solo la selección. Los dos primeros campos de counts son códigos visitados y productos completos. Los restantes indican filas omitidas por el corte de lista o sufijo y consultas de resúmenes para XVI o XIV. No se midieron para XV.

| Motor | Construcción (s) | Selección (s) | Generación más construcción (s) |
|---|---:|---:|---:|
| XIV | 0,681 | 1,952 | 18,857 |
| XV individual | 0,684 | 2,058 | 19,047 |
| XVI A | 0,340 | 2,339 | 18,825 |

XVI A visitó 99.948.720 códigos frente a 99.784.144 en XIV, sobre 101.283.840 disponibles sin las semillas. La pequeña diferencia de tiempo total no demuestra aceleración. El cuello de botella permanece. Todas las huellas de los tres primeros puestos coinciden con IX, previamente verificada contra XI.

En pares.json se alternan XIV y XVI B para los mismos estados y solo se cronometra la selección. Los tiempos suman 1,698 y 1,690 s. Incluyendo la construcción, 2,444 y 2,014 s. Esta ventaja se concentra en la preparación. El ensayo no mide generación completa de B. Se visitaron 99.930.880 códigos en B. No se recomienda sustituir XIV para reducir lecturas individuales.

En contraste.json se cambió el prefijo a las posiciones 96 a 111 de los mismos textos y se cotejó con el barrido exacto. XVI A leyó menos códigos que XIV en seis casos, más en 34 e igual en 23. Cada variante superó 126 casos adversariales contra enteros de Python y 612 comprobaciones sintéticas de frontera contra el barrido sin poda, incluidas familias incompletas.
