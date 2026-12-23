# Revisión: patrones, detector, recálculo y mezcla (23-12-2026)

## Resumen
- **Los cuatro trabajos se entregaron; no hay ninguno en null.** Leí enteros los cuatro informes y sus programas.
- **Las demostraciones centrales aguantan.** No encontré fugas entre datos de ajuste y de examen.
- **Una afirmación es falsa:** recálculo dice que ahorrar la mitad «exige» que cambie como mucho el 29,3 % de las filas. Con el 30 % y guardando solo el mejor medí un 53,6 % de ahorro.
- **Una explicación dudosa resultó buena:** en mezcla, el tercer ahorro estorba por la corrección de los 576 ajustes. Lo comprobé.
- **Ningún trabajo demuestra ahorro de energía o dinero.** El único ahorro de tiempo frente a un rival serio es un 14 %, en un caso pequeño, y ese rival no usa la parada a medias, publicada en 1985.
- **Minimalidad:** hay certificados del mínimo por caso (votos, vecino más cercano) y un suelo en coste medio (simulación). Ningún método probado alcanza el mínimo en general.

## Comprobaciones propias
Programas "rapido.py" y "tercero.py", lanzados con turno; salidas "rapido.txt" y "tercero.txt". No repetí los experimentos completos ni los tiempos.

| Qué | Resultado (MEDIDO) |
|---|---|
| Comparar con un umbral (T3 de patrones), hasta 6 bits | Peor media 1,97 bits; siempre menos de 2 |
| Transmitir con tolerancia (T5 de patrones) contra fuerza bruta | 0 discrepancias en 300 casos |
| Guardar solo el mejor, cambia el 30 % de filas | Ahorro 53,6 %; la fórmula da 49,0 %; 0 errores |
| Lo mismo con el 40 % | 43,0 %; la fórmula da 36,0 % |
| Tres ahorros en dígitos, corrección por 576 ajustes | Queda 0,4854: 4 repartos peores y 2 mejores que con dos ahorros |
| Los mismos tres, corrección por 144 | Queda 0,4694: 0 peores y 4 mejores |
| Dos ahorros, corrección por 576 | Queda 0,4900: 4 peores y 0 mejores |

## Patrones
1. **T1 a T6 se sostienen** con sus hipótesis. T3 y T5 ya tienen comprobación en casos pequeños: la de esta revisión.
2. **«Menos no se puede sale limpio en cinco» es un hueco.** Solo precisión y transmisión llevan demostración completa. Frecuencia de medida y resumen llevan una frase. Y «parar antes» choca con su propio T1, que admite que el mínimo por caso puede ser difícil de calcular.
3. **Dato alterado sin avisar.** Los píxeles van de 0 a 16 y el programa recorta el 16 a 15. Afecta al 98 % de las imágenes y al 9 % de los píxeles. No invalida la comparación, porque todos los métodos usan lo mismo, pero «0 decisiones distintas» se refiere a los datos recortados. Mezcla hace igual.
4. **El rival no está en igualdad.** Se ajustó con ≤ 1 % de error y en examen lo pasa en 6 de 10 tareas (máximo 2,5 %). El 10 % de ventaja depende mucho de las tareas 1 y 9: sin ellas es del 4 % (22,6 frente a 23,4).
5. **La cita de Raza y otros es fiel.** Abrí el artículo: 99,7 % de mensajes suprimidos, vida triplicada, y la causa es la radio a la escucha y el mantenimiento de la red.

## Detector
1. **Las cuatro demostraciones se sostienen.** El total y el periodo siguiente son aproximados, como dice.
2. **El examen usa el mismo generador que el ajuste.** Solo cambian semillas y parámetros. Además, el generador y el detector comparten la misma memoria de 200 resultados, así que lo «repetido» coincide por construcción. El 99,2 % no dice nada de registros reales.
3. **«Evitable» es bruto.** No descuenta el remedio: en el propio programa, preguntar si algo cambió cuesta 0,25 de una lectura. El 40-60 % simulado no es ahorro neto.
4. **Supone que lo evitable se suma operación a operación.** Si A solo servía a B y B sobra, A también sobra; ni el generador ni la etiqueta 0/1 recogen esas cadenas.
5. El 299 vale para la regla «cero fallos», con comprobaciones perfectas y un grupo fijado antes.

## Recálculo
1. **La parada es correcta** y el mínimo por consulta también. El 5,2 compara solo términos: contando también las comparaciones de la propuesta serían unas 6,7 veces (DEDUCIDO: 5,2/0,78).
2. **El 29,3 % es falso como límite.** La fórmula supone que, si cambia la fila ganadora, hay que rehacerlo todo. No hace falta: si alguna fila cambiada queda a distancia igual o menor que la antigua, esa gana. La fórmula es un suelo del ahorro para quien guarda solo el mejor, no un techo. Su propia tabla lo contradice: con el 30 % de cambio, la caché incremental gasta el 30,9 %, es decir, ahorra un 69 %.
3. **El rival deja fuera la técnica conocida.** Caché incremental más parada a medias *es* la propuesta. Frente a un rival que junte esas dos técnicas publicadas no habría ahorro (DEDUCIDO; busqué poco y no encontré esa unión descrita tal cual). El informe admite que no es nuevo, pero el titular del 79,5 % se lee como ventaja propia.
4. El ajuste se hizo solo con el 1 % de cambio; las demás filas usan esa configuración.
5. Las «consultas nuevas» son copias de las mismas con ±1 de brillo por píxel. El informe no lo dice.

## Mezcla
1. **La cuenta con gasto fijo, el suelo y la garantía de la parada se sostienen.**
2. **Falta el rival que más importa.** Los tres ahorros se comparan con la parada sola en rueda de cuatro canales. Con sus datos, frente a la parada *en el mejor canal* el ahorro es del 34 % (a = 12) y del 12 % (a = 48), no del 48,9 %. Frente a la mejor pareja de ahorros, 23 % y 12 %.
3. **El suelo queda cerca solo si leer es caro.** Lo conseguido está un 23 % por encima con a = 12, pero 2,2 veces por encima con a = 0.
4. **El punto de partida en dígitos está inflado.** De los 64 píxeles, 3 son constantes y 10 valen cero en al menos el 99 % de las imágenes. Parte del 51,5 % es dejar de leer píxeles vacíos.
5. **El 3 % de exceso de fallo es mucho** para una referencia que falla el 7,4 %. Lo medido fue 0,6 % de media.
6. La cita de 2026 trata límites para pruebas secuenciales, pero su resumen no habla de costes por acción: «cota del mismo tipo» queda sin comprobar.

## Contradicción aparente entre trabajos
Patrones dice que los ahorros «no se multiplican»; mezcla, que «se multiplica lo que queda». Son compatibles: se multiplican solo si cada ahorro actúa sobre un factor distinto y no cambia los demás. Pagando solo por bits, ambos ven el choque: 2,2 y 1,77. **Para el producto: no prometer el producto de los ahorros sin medir la combinación.**

## Qué corregir antes de usar estos resultados
1. Recálculo: cambiar «exige» por «esta política garantiza», y presentar el 79,5 % como lo que aporta una técnica conocida.
2. Mezcla: añadir la comparación con la parada en el mejor canal.
3. Patrones y mezcla: declarar el recorte de 16 a 15.
4. Patrones: demostrar los cinco mínimos o rebajar la frase.
5. Detector: probar con un generador hecho por otra persona o con un registro real, y dar lo evitable neto.

## Fuentes
- Leído en parte: [Raza y otros, 2012](https://es-static.fbk.eu/people/raza/Papers/percom12.pdf).
- Resumen consultado: [arXiv 2610.42133](https://arxiv.org/abs/2610.42133).
- Vista solo en el buscador: [Yi y otros, 2003](https://home.cse.ust.hk/~yike/topk/icde03.pdf); existe y trata de guardar candidatos de reserva.
- No comprobadas: las demás citas de los cuatro informes.
