# LII · Localizar cambios dispersos con comprobación del soporte

| Afirmación | Estado |
|---|---|
| 372 mapas exactos aceptados en 500 señales de 15 cambios del ensayo L | Reproducción del simulador y nueva búsqueda adaptativa. Se rechazaron 128 mapas. |
| Riesgo de aceptar un soporte equivocado ≤ 0,453 % por intento | Demostración condicionada al modelo. No asegura cobertura ni es un riesgo condicionado a la aceptación. |
| En otra campaña, límite superior del error entre aceptados de 0,242 % al 95 % | Simulación IID con 1.238 mapas aceptados de 2.500 nuevas señales. Depende de la mezcla de averías. |
| Parada general fiable en instrumentos reales | Pendiente. Este módulo es exclusivamente sintético. |

## Restricciones

Las 256 coordenadas representan cambios firmados continuos de un estado estable respecto a una referencia. Trabajamos en unidades del error diferencial máximo ε, normalizando ε=1. Cada componente no nula tiene módulo entre 80 y 120. Los pesos admitidos son 0, 1/6, …, 1. Fuera de cuatro respuestas arbitrarias el error absoluto por suma es ≤1. Cada fila es una operación solamente con acceso directo a la diferencia o a una referencia disponible para el mismo patrón adaptativo. Si se mide también la referencia son hasta 112 sumas. En un montaje con referencia estática desconocida, fabricar estas sumas adicionales podría ser imposible.

## Método

Se dividen 256 posiciones en 19 grupos. Una lectura de cada grupo da peso 1 a una mitad y 1/2 a la otra. Con un cambio aislado, las posibles respuestas en valor absoluto son [39,61] o [79,121]. Otra lectura asigna pesos distintos dentro de la mitad candidata. Hay a lo sumo siete posiciones por mitad. Ante incoherencias se subdivide y se vuelve a medir. Si una respuesta supera 980 en módulo, el programa la trata como sospechosa y gasta otra lectura. Es una heurística que favorece el escenario de picos de 1.000. Una colisión de cambios puede imitar perfectamente una respuesta sencilla, o incluso la ausencia de cambios.

Al alcanzar el límite o terminar la exploración, las filas sobrantes de la primera fase se usan para afinar amplitudes. La columna prefix indica cuándo terminó la exploración, sin descontar las filas sobrantes. Se ajusta por mínimos cuadrados en el soporte propuesto, y se recortan las amplitudes a la banda admisible o a cero. No se entrega k al algoritmo. Se congelan mapa y amplitudes antes de sortear filas frescas independientes de la señal, estimación, errores y datos previos. Un rechazo significa que se necesita otra adquisición si se requiere un mapa. No significa ausencia de cambios.

## Prueba de validación

Sea v la propuesta congelada y x la verdad. Si difieren los soportes, alguna componente de w=x−v tiene módulo ≥80. En una fila de validación, dados los demás pesos, las siete posibles respuestas ideales sobre w distan al menos 80/6 entre vecinas. A lo sumo una puede caer en el intervalo de radio 6,6 centrado en cero (longitud 13,2). Por tanto cada fila ideal falla en caer en ese intervalo con probabilidad ≥6/7. Fuera de cuatro averías totales, una fila ideal fuera del intervalo provoca un residuo observado de módulo >5,6. La prueba es válida incluso si los errores de validación se eligen conociendo las filas. Las averías de la primera fase no pueden depender de las máscaras futuras.

En m comprobaciones, si se toleran t desacuerdos observados, aceptar una propuesta equivocada exige como máximo t+4 filas ideales fuera del intervalo. Por independencia condicional, el riesgo por intento de aceptar un mapa equivocado queda acotado por

    D(m,t) = Σ para j=0,…,t+4 de C(m,j) 6^j / 7^m.

La misma prueba limita la aceptación con error máximo de amplitud superior a 79,2ε. Es una cota demasiado gruesa para garantizar una reconstrucción fina o el RMSE exigido en óptica. El diseño principal exige nueve de nueve residuos ≤5,6 en módulo. D(9,0)=0,004529732 redondeado hacia arriba. Rechaza incluso ante un único pico en la auditoría si el residuo supera la tolerancia. Se pueden consumir m−t acuerdos para aceptar o t+1 desacuerdos para rechazar sin observar más filas, pues la decisión ya no cambia. Es equivalente a evaluar las m propuestas, por lo que la cota sigue vigente. Probar varios mapas con los mismos datos invalidaría la prueba. Para intentos frescos múltiples se debe presupuestar el riesgo acumulado.

## Evaluaciones

Los datos anteriores de L se habían visto. Se eligió una configuración tras explorar tamaños de grupo y otros reconstructores en simulaciones de desarrollo. Ni el diseño ni esta auditoría cuentan con prerregistro externo. Se midió exactitud de las posiciones, sin exigir recuperar las amplitudes exactas.

| Cambios | L, mapas correctos aceptados | LII, mapas correctos aceptados |
|---|---:|---:|
| 0 | 500 | 500 |
| 1 | 500 | 500 |
| 3 | 344 | 493 |
| 7 | 16 | 473 |
| 15 | 0 | 372 |

Cada fila tiene 500 casos, mitad con cuatro picos iniciales de 1.000 y mitad con cuatro respuestas de validación sustituidas por la predicción allí donde mayor era la discrepancia. Esta segunda modalidad oculta errores, pero también facilita aceptar un mapa correcto. Se reprodujeron las mismas señales de L, con otros patrones y realizaciones de ruido uniforme en [−1,1]. LII usa información previa más específica y relaja la cota de riesgo frente a L. A 15 cambios aceptó 180/250 y 192/250 respectivamente, sin errores aceptados. La contraprueba con cuatro picos durante la auditoría rechazó los 500 mapas de 15 cambios, incluidos 384 inicialmente acertados.

La confirmación posterior usa 2.500 nuevas señales de 15 posiciones uniformes sin repetición, signos aleatorios, módulos uniformes de 80 a 120 y elección equiprobable entre esos tres mecanismos. Hubo 599/850, 639/845 y 0/805 aceptaciones respectivamente, todas con soporte correcto. Con n=1.238 aceptaciones IID, cero errores da un límite binomial superior unilateral al 95 % de 1−0,05^(1/n)=0,002417 en esa población. Esto supone que las realizaciones pseudoaleatorias representan ensayos independientes. No cubre cambios en la distribución, ni un adversario general, ni un dispositivo real.

El ensayo secuencial flexible usa otras 500 señales por modo y un presupuesto de 42+14, con t=4. D(14,4)≈0,009085. Se aceptaron 121, 316 y 319 mapas correctos, con medias de 48,558, 51,024 y 52,644 sumas, incluyendo las abstenciones y excluyendo el coste de resolverlas después. Se simula el bloque completo para que los fallos tardíos puedan depender de todas las discrepancias, y se cuenta solo el prefijo consultado. El control de 32+24 con t=4 recupera la cota anterior de L de 6,99 × 10⁻⁹ por intento, pero no aceptó ningún mapa en estos tres escenarios. No se obtuvo una mejora uniforme a idéntico riesgo.

## Replicación

Desde code, con Python y la versión de NumPy en requirements.txt, ejecutar en orden

    python evaluate.py
    python summarize.py
    python flexible.py
    python confirmation.py

trials.csv contiene resultados individuales y summary.csv agrega por escenario. summarize.py contrasta todas las aceptaciones y recuentos de posiciones del comparador con original_L.csv. flexible.csv y confirmation.csv guardan los otros ensayos. Los cronometrajes incluyen simulación y dependen de la máquina. No deben utilizarse como coste de adquisición real. El método reutiliza la validación independiente y el argumento de separación de L. No hay reivindicación de novedad mundial.
