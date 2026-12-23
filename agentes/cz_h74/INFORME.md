# H67–H74: cocientes rápidos, objetivos e irreversibilidad

Revisión del 23/12/2026 en un Apple M5 con otros agentes en marcha. Los tiempos tienen ruido. Los recuentos no. El criterio se escribió antes de medir (`CRITERIO.txt`).

## Lo principal

1. **Todo se repite.** Longitudes, clases, expansiones, lecturas y aceptaciones salen idénticas en las ocho pruebas.
2. **La tabla de ahorros del cociente está mal atribuida.** El 60,32 % y el 64,82 % del resumen maestro salen de `report.txt`, que usó el rival lento (`fastquot_v1.cpp`, un vector por estado). El resumen dice que son de la versión comprimida CSR. El CSV de esa versión, `fastquot_final.csv`, está en el mismo ZIP y da otra cosa:

| Copias por estado | Mapa, publicado | Mapa, CSV con CSR | Rejilla, publicado | Rejilla, CSV con CSR |
|---|---|---|---|---|
| 4 | +1,50 % | −111,78 % | +18,87 % | −143,47 % |
| 16 | +21,99 % | −113,37 % | +30,98 % | −120,38 % |
| 64 | +46,58 % | −79,34 % | +52,75 % | −37,71 % |
| 256 | +60,32 % | +21,16 % | +64,82 % | +23,00 % |

   `report.py` lee `fastquot.csv`, que no viene en el ZIP. En mi máquina, con CSR y las mismas semillas, salió −77,9 / −20,1 / +28,0 / +66,1 % en mapas y −115,2 / −45,5 / +17,3 / +60,2 % en rejillas. El signo con 64 copias depende de la máquina. Con 4 y 16 copias pierde en las dos.
3. **La búsqueda bidireccional clásica deja atrás a la poda por dominancia de H70**: 17,8 veces más rápida en mapas, 7,2 en rejilla 5×5 y 3,2 en rejilla 7×7.
4. **El cociente exacto es muy frágil.** Cambiar una sola transición de 4.096 lleva la mediana de 16 clases a 1.024, es decir, sin compresión.

## Cociente (H71) contra rivales

Semillas nuevas 7400000–7400039, 9 tipos de mundo y 4 cantidades de consultas. Rivales sin cociente: BFS directa, caché CSR del autor y política compacta de un byte (completa o a demanda). También añadí un cociente con refinamiento más rápido, a favor del autor.

| Consultas | Cociente del autor: gana / empata / pierde | Cociente rápido: gana / empata / pierde |
|---|---|---|
| 50 (las del autor) | 0 / 0 / 9 | 0 / 0 / 9 |
| 1.000 | 0 / 0 / 9 | 2 / 1 / 6 |
| 20.000 | 8 / 0 / 1 | 2 / 1 / 6 |
| 200.000 | 1 / 8 / 0 | 0 / 6 / 3 |

- Con 50 consultas y 256 copias, la BFS directa tarda 4,1 µs en mapas y 6,4 µs en rejillas. El cociente tarda 149 y 287 µs. El README ya decía que la BFS ganaba, pero no cuánto.
- El cociente del autor se amortiza frente a la BFS directa a partir de unas 840–7.700 consultas en sus mundos. Es una estimación por recta entre 1.000 y 20.000 consultas.
- Las tareas del autor son muy cortas: 0,84–0,91 pasos de media, porque un tercio de los estados cumple cada meta.
- En la rejilla 15×15 con metas de una casilla (9,7 pasos), la BFS es lenta: 109.573 µs con 1.000 consultas. Ahí la caché compacta sin cociente tarda 419 µs y el cociente del autor 2.232 µs.
- Con 200.000 consultas la BFS se extrapoló desde 1.000 y los intervalos son muy anchos.

**Fragilidad** (30 mundos por caso, mediana de clases con una transición cambiada): 16 → 1.024, 25 → 1.600 y 225 → 3.600. Es el máximo posible en los tres.

## Objetivos y memoria (H68/H74)

- Se repite la mejora del tramo final del modo 4 frente al 3 (publicado 25–47 %, aquí 34–56 %). La caché completa sigue ganándole en ese tramo.
- El modo 6 supera a la caché original con 256 copias (publicado 16,96 y 13,98 %, aquí 54,3 y 60,3 %). Frente a precalcular en las clases (modo 1) no hay ventaja clara en total, y en el tramo final pierde un 26–34 %.
- Los 11 aciertos de 11 no miden aprendizaje: solo hay tres metas y las tres aparecen antes de la tarea 39.
- Con los CSV publicados, el modo 6 cuesta entre 12,6 y 59 veces lo que la BFS directa en total.
- El modo 7, control del 6, reconstruye la lista de adyacencia para cada meta. Eso infla la ventaja del 6 sobre el 7.
- El tramo final dura 0,07–0,6 µs y el reloj de este Mac avanza cada 0,042 µs. Aquí esos porcentajes son poco precisos.

## Acciones irreversibles (H70)

| Mundo (semillas nuevas) | Dominancia, ms | Caché directa, ms | BFS que mira la meta al generar, ms | Bidireccional, ms |
|---|---|---|---|---|
| Mapa de 24 | 65,21 | 42,94 | 36,33 | 3,67 |
| Reinicio de 14 | 2,35 | 0,72 | 0,59 | 0,71 |
| Rejilla 5×5 | 22,29 | 16,60 | 16,49 | 3,10 |
| Rejilla 7×7, paseos 8–14 | 114,07 | 143,89 | 121,99 | 35,11 |

- La longitud mínima coincide tarea a tarea en los 140 mundos (7.000 tareas), no solo sumada.
- La dominancia reduce expansiones de verdad: 4.701 frente a 9.332 en mapas. La bidireccional baja a 1.209.
- El control `forward` es débil: comprueba la meta al sacar el estado, no al generarlo. Con ese arreglo y sin memoria hace 9.264 expansiones, frente a 9.332 de la caché directa. La ventaja publicada de la caché directa viene del arreglo, no de recordar.
- La poda por dominancia es la idea clásica de las anticadenas.

## Compresión de rutas (H67)

30 semillas nuevas. Modo 42 frente a un índice BFS de 3.000 estados con búsqueda inversa:

| Elementos | Movimientos, 42 / índice / óptimo | Tiempo total µs, 42 / índice |
|---|---|---|
| 7 | 385 / 271 / 268 | 108 / 86 |
| 8 | 703 / 336 / 333 | 113 / 94 |
| 9 | 836 / 403 / 397 | 761 / 307 |

El modo 42 pierde a la vez en longitud y en tiempo total en los tres tamaños. A su favor, en las últimas 11 consultas con 9 elementos tarda 1,2 µs frente a 52, así que compensaría en tiempo con unas cien consultas, siempre con rutas el doble de largas.

## Transferencia y datos reales (H72)

- Se repite: 5.000 de 5.000 aceptadas en pares equivalentes y 0 de 5.000 en alterados. Con semillas nuevas, los alterados aceptaron 134 de 5.000 (2,7 %), todas correctas. «Se rechazan todas» vale solo para aquellas semillas.
- La BFS directa por tarea tarda 1,17 ms frente a 10,17 del refinamiento conjunto. El coste de crear la biblioteca fuente queda fuera del cronómetro del autor.
- **Idea medida:** elegir el plan antiguo por lo que se observa a dos pasos y comprobarlo ejecutándolo. En pares alterados reutiliza el 80,2 % de los planes [77,7, 82,8], todos óptimos, donde el certificado global reutiliza el 2,7 %. Tarda 0,775 ms frente a 0,784 de la BFS: no hay ventaja de tiempo.
- Datos reales: las reducciones de lecturas se repiten (23,04 / 42,76 / 42,66 %) y el método sigue siendo más lento que el cálculo denso y que cKDTree.

## Aprendizaje activo tipo L*

Transiciones distintas leídas para 50 tareas, 30 mundos por fila:

| Mundo | Cociente | Activo | BFS directa | Planes correctos del activo |
|---|---|---|---|---|
| Mapa ×256 | 16.384 | 501 | 654 | 100 % (99,9 % óptimos) |
| Rejilla ×256 | 25.600 | 809 | 220 | 100 % (99,9 % óptimos) |
| Rejilla 15×15 ×16 | 14.400 | 316 | 14.118 | 2,5 % |

El activo ahorra lecturas en los mundos del autor. En la rejilla grande fracasa: confunde las casillas interiores y no detecta su error. No da certificado. El cociente sí.

## Qué sirve para una IAG

- **Sirve:** el certificado por preimagen para acciones sin inversa, el cociente exacto cuando hay copias exactas y miles de consultas, y comprobar cada plan al ejecutarlo.
- **No sirve todavía:** el cociente exacto en un mundo con ruido o excepciones. Además necesita la tabla completa de transiciones, y las copias exactas las puso el diseñador.
- **Siguiente paso razonable:** cocientes aproximados con comprobación por plan, medidos contra la BFS directa y la bidireccional.

## Sin comprobar

- Con qué máquina y compilador se midió lo publicado.
- Si algo de esto es nuevo en la literatura.
- El certificado global frente al plan comprobado en mundos con planes largos.
- Memoria y energía.

## Reproducir

`rival_cociente.cpp` se compila con `-I` a la carpeta del H74. Los programas Python reciben esa carpeta como primer argumento. `tmmintrin_arm.h`, renombrado a `tmmintrin.h`, permite ejecutar H67 en ARM.
