# Top 3 con intervalos y decisiones exactas

Este módulo ordena matemáticamente productos escalares reales entre filas y un estado de 512 componentes, todos finitos en IEEE binary32. Los empates favorecen el índice menor. Se puede usar tanto para el barrido completo como para los candidatos de un índice.

## Contrato de integración

Incluir `top.hpp` con C++17, AVX512F, enteros de 128 bits de GCC, `-ffp-contract=off`, sin fast-math ni reasociación. Antes de llamar, verificar datos finitos y `xi::Top::environment_ok()` en el mismo hilo. Mantener el redondeo al más próximo y los modos FTZ y DAZ desactivados. Cada índice se ofrece una vez. Las filas y el vector del estado deben permanecer inmutables y accesibles durante toda la consulta.

    xi::Top top;
    for (int i=0; i<n; ++i) top.add(i,W+512*i,x);
    double cota=top.floor();
    int ganador=top.id(0);
    int comparaciones_ambiguas=top.fallbacks();

`id(0)`, `id(1)`, `id(2)` devuelven los índices en orden. Si todavía faltan elementos se devuelve −1 para cada puesto ausente. `floor()` da una cota inferior del tercero actual y vale −∞ si hay menos de tres filas. Su valor no tiene que crecer monótonamente, pero el máximo histórico de cotas inferiores sigue siendo válido al añadir filas. Un bloque se puede omitir si su techo riguroso queda **estrictamente** por debajo de esa cota. Para omitir un empate se necesitaría razonar también sobre los índices. Este módulo certifica las filas que se le entregan. La validez de una poda anterior requiere su propia demostración.

## Por qué basta el filtro rápido

El producto de dos valores binary32 finitos se representa exactamente en binary64. Sus significandos multiplicados ocupan como máximo 48 bits. Un producto distinto de cero tiene módulo entre 2⁻²⁹⁸ y 2²⁵⁶, con límite superior estricto. La suma absoluta está por debajo de 2²⁶⁵. Por tanto ni los productos ni las sumas llegan a desbordar, y ninguna suma parcial no nula es subnormal en binary64, pues sigue siendo múltiplo de 2⁻²⁹⁸.

Sea A la suma exacta de módulos y S el producto escalar exacto. Se calculan simultáneamente ŝ y m, las versiones binary64 de S y A. Cada término pasa por 64 adiciones en una de ocho vías como máximo y por hasta siete sumas de reducción. Para u=2⁻⁵³ y γ=71u/(1−71u), al multiplicar los factores de redondeo a lo largo de cada ruta y sumar errores absolutos se obtiene

    |ŝ−S| ≤ γ A
    |m−A| ≤ γ A
    |ŝ−S| ≤ γ m/(1−γ) < 2⁻⁴⁴ m      si m > 0.

Escalar m por 2⁻⁴⁴ es exacto. Los extremos de ŝ ± 2⁻⁴⁴ m se expanden una posición representable hacia fuera, suficiente para cubrir el redondeo de la última operación. Si m es cero, todos los términos valen cero. El orden entre intervalos disjuntos es inequívoco.

## Resolución de solapamientos

Para una fracción almacenada f y exponente sesgado e, la magnitud de un valor binary32 es I·2⁻¹⁴⁹. I=f para e=0, e I=(2²³+f)·2^(e−1) para 1≤e≤254. Los productos comparten el factor positivo 2⁻²⁹⁸. Se comparan directamente sus sumas enteras con signo. Cada producto ocupa menos de 2^(48+506) y 512 términos tienen suma absoluta menor que 2⁵⁶³. Nueve palabras de 64 bits, 576 bits en total, dejan margen para el signo.

Durante la acumulación cada palabra temporal de 128 bits recibe productos con desplazamiento interno máximo de 63. Antes de propagar acarreos su módulo es inferior a 2^(48+63+9)=2¹²⁰. El acarreo de la palabra anterior queda por debajo de 2⁵⁷ en módulo, así que los cálculos intermedios también caben. Dividir la diferencia entre el acumulador y sus 64 bits bajos por 2⁶⁴ produce un acarreo entero exacto incluso para números negativos. Al final se invierte el bit de signo de la palabra superior para comparar lexicográficamente de mayor a menor peso. En igualdad se usa el índice. Las sumas exactas se guardan mientras la fila permanezca entre las tres mejores.

La inserción ordenada mantiene el top 3 tras cada fila por inducción. El contador mide comparaciones que necesitan enteros, no filas ni errores.

## Prueba reproducible

Desde esta carpeta ejecutar con Python 3, NumPy y g++ en el procesador compatible.

    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python verificar.py
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python verificar.py --ubsan

El puente se compila en una carpeta temporal. La referencia de Python usa cocientes enteros exactos para cada valor y no reutiliza la descodificación de bits de C++. Comprueba los tres índices y la cota inferior del tercero. Se cubren subnormales, valores extremos, ceros, empates, cancelaciones de términos enormes hasta diferencias de 2⁻²⁹⁸, filas aleatorias, entradas de menos de tres filas y patrones de bits dispersos. En ambas ejecuciones se completaron 708 casos con 7.488 filas y 4.097 comparaciones que necesitaron resolución entera. No hubo discrepancias ni avisos de comportamiento indefinido. Es una verificación experimental de la implementación, no una prueba formal del código máquina.
