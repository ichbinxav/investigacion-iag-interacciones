# Qué se certifica en Cero XI

La tarea consiste en ordenar los tres mayores productos escalares reales de una matriz y un vector representados como binary32 finitos. Gana el identificador de fila menor en caso de empate. No incluye el redondeo de los estados que entrega otra capa. Dos motores que usan aritmética aproximada distinta no tienen por qué coincidir con este orden.

## Identidad de la poda

Se eligen un centro m, un vector u y escalares a por fila y h por consulta. No es necesario que u tenga norma uno ni que a y h sean proyecciones exactas. Los números elegidos se almacenan en binary32. Escribamos para una fila w

    v = x − hu
    A = w − m − au
    E = A − s q
    v = t z + r

La escala s es no negativa, q usa impares de −15 a 15 y z enteros de −127 a 127. Sean D una cota superior de m·v + max|a| |u·v|, L y H cotas de w·u, y N una cota superior de la norma de v. Por expansión y Cauchy,

    w·x ≤ D + max(hL,hH) + N ‖A‖
    w·x ≤ D + max(hL,hH) + s t (q·z) + ‖sq‖ ‖r‖ + N ‖E‖.

Son cotas diferentes para la misma fila. Primero se usan bloques de 256 y después de 16. Los máximos de H y ‖A‖ y el mínimo de L cubren todo un bloque. Si h>0 obtenemos una cota alternativa más estrecha en algunos bloques. Sea R_i la cota superior almacenada de ‖A_i‖ y λ=1/8. Se guarda B=max_i(H_i+λR_i) redondeado hacia arriba. Entonces

    hH_i + NR_i ≤ hB + (N−λh)R_i.

Si el último coeficiente es negativo usamos el mínimo de los R_i, en otro caso su máximo. Aquí R_i es el propio número superior almacenado, no la norma real. Así no se requiere una cota inferior de la norma. El mínimo de dos techos sigue siendo techo. La ordenación inicial de filas solo afecta a la eficiencia.

Para las filas restantes se usan dos códigos de cuatro bits por byte. Si b=(q+15)/2 y y=z+128,

    q·z = 2 b·y − 15 suma(y) − 128 suma(q).

Los términos intermedios están acotados en módulo por 2·15·255·512 + 15·255·512 + 128·15·512, muy por debajo del límite de int32. Se usan productos VNNI no saturados. La aproximación elige candidatos. No sustituye sus valores por aproximaciones en el ranking final.

## Redondeo

En filtro.cpp las operaciones que construyen techos usan AVX512 con redondeo hacia +∞ y los suelos hacia −∞. Los productos de dos binary32 finitos se representan exactamente en binary64. Para las diferencias A, E, v, r se llevan intervalos. Para la norma se eleva al cuadrado el extremo de mayor módulo con redondeo hacia arriba y se suman los cuadrados y se toma raíz en la misma dirección. Para multiplicar un intervalo por un número negativo se intercambian sus extremos. Las escalas, centro, eje, orden, a y h pueden obtenerse con redondeo ordinario porque la identidad anterior se aplica a los valores efectivamente escogidos. El término λh es exacto al ser h binary32 y λ potencia de dos. Las estimaciones de índice no usan un margen empírico.

La matriz y el estado son finitos en binary32, la dirección satisface |u_j|≤1 y a,h se ponen a cero si su cálculo preliminar tiene módulo ≥10^30. Cada componente de A o v está acotada por 2·maxFP32+10^30 y la escala s es como máximo 0,17 veces ese límite salvo redondeo a binary32. Por ello s cabe en binary32. Con 512 dimensiones, todos los cuadrados, productos y sumas de cotas quedan holgadamente dentro del rango de binary64. Las entradas nulas admiten t=1. Se rechazan modos numéricos no admitidos en C++.

Se comprueban 64 filas inicialmente. Solo se descarta un bloque o una fila si el techo es estrictamente inferior al extremo inferior del tercero retenido. Añadir más filas no reduce la puntuación real del tercero. Cuando los intervalos de dos filas retenidas no separan sus valores, el comparador usa enteros exactos de 576 bits. La prueba de sus márgenes y capacidad se detalla en exacto/README.md. No se presupone que una separación aparente en coma flotante sea un desempate válido.

## Dominio de la implementación

motor.Index exige 512 componentes, entre 80 y 2^30 filas en múltiplos de 16 y una dirección finita con componentes entre −1 y 1. Se deben mantener inmutables la matriz del índice y los datos de cada consulta. universal.ExactRank extiende a dimensiones menores con ceros y combina el top 3 del prefijo con las filas sobrantes mediante aritmética entera. Un perdedor del prefijo no puede ascender al añadir filas. Para otras dimensiones o para forzar accelerate=False se usa la referencia entera de X. El contrato cubre como mínimo tres filas. Compilación y entorno según exacto/README.md. No hay prueba mecanizada del compilador, la CPU ni la biblioteca Python.

## Qué impide podar con un solo eje

Consideremos una familia de índices que solo publica una proyección a_i de w_i−m sobre un eje unitario u y la norma ρ_i del resto. Las direcciones ocultas pueden variar independientemente en el espacio ortogonal. Para x=hu+v, con v ortogonal, el techo

    m·x + a_i h + ρ_i ‖v‖

es alcanzable, orientando todo el resto hacia v. Si un perdedor supera en ese techo al tercero verdadero, dejar su dirección sin restringir permitiría alterar la respuesta sin modificar los datos consultados. Por tanto hay que obtener información adicional sobre esa fila bajo este modelo. También se puede restringir a muchas filas de una sola vez mediante un resumen conjunto más rico. El argumento no cubre todos los índices ni exige leer físicamente cada fila de una matriz fija.

frontera.py estima esta barrera con extremos en doble precisión y holgura 10⁻⁶ en otros puntos de los mismos textos históricos. Las posiciones 64 a 79 crean 63 consultas distintas en lugar de las posiciones 0 a 15. Es un diagnóstico, no una prueba de imposibilidad para WeightLab. La prueba del techo alcanzable utiliza vectores reales y resúmenes exactos, no la rejilla discreta de binary32.
