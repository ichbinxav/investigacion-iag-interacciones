# H65 y las dos H66: qué queda en pie

Clave `h65_h66`. Criterio escrito antes de medir en `CRITERIO.txt`. Tablas completas en `RESULTADOS.txt`.

## En pocas líneas

- Todo se repite: 540/540 filas de H65, 540/540 de H66-A (salvo tiempos), `reward_results.json` byte a byte y 2.400/2.400 filas del motor C++ de H66-B.
- **H65 aguanta mejor de lo que decía su propio informe.** Guardar las ramas de búsquedas anteriores ahorra un 21–29 % de operaciones frente al mejor índice fijo que supe montar. Pero las tablas de estabilizadores de H66-B lo superan en un 40 % con 8 elementos y en un 65 % con 9. Con 7 pierden un 15 %.
- **El "certificado" de H66-A es la búsqueda hacia atrás de siempre**, recorrida en otro orden. Su ahorro casi desaparece si a la búsqueda normal se le prohíbe deshacer el último paso.
- **La recompensa no aporta.** Elegía entre tres opciones casi iguales (margen máximo 0,18 %). No deshacer el último paso ahorra un 16,6 % sin aprender nada.
- **H66-B es lo más fuerte**, pero es una técnica conocida (Schreier-Sims con palabras) y no aprende. Su versión que sí aprende (modo 82) empeora.

## H65: reutilizar ramas

Moneda: composiciones + inversiones + pasos de ejecutar la solución. 40 mundos nuevos por tamaño, 50 metas. Todos los rivales calibrados en otros 10 mundos. Ahorro con intervalo del 95 % por mundos.

| Elementos | H65 original | H65 mejorado | Índice fijo | Índice perezoso | Estabilizadores |
|---|---:|---:|---:|---:|---:|
| 7 | 1.576 | **1.369** | 1.744 | 2.238 | 1.581 |
| 8 | 3.726 | 3.227 | 4.242 | 5.574 | **1.926** |
| 9 | 9.975 | 8.412 | 11.805 | 15.465 | **2.958** |

- H65 mejorado = la misma idea, sin deshacer el último paso y con el índice inicial recalibrado (250 / 650 / 1.600 entradas).
- Frente al índice fijo ahorra 21,46 % [16,33, 27,83], 23,93 % [21,74, 26,10] y 28,74 % [26,95, 30,61]. Gana en 120 de 120 mundos.
- H65 tal como se publicó también gana al índice fijo: 9,62 / 12,16 / 15,50 %.
- En las 11 últimas tareas solo hay ventaja clara con 8 elementos (22,37 %). Con 7 y 9 el intervalo contiene el cero. El beneficio está en pagar menos preparación.
- Sus rutas son más largas (743 pasos frente a 403 con 9). La ventaja se pierde si cada solución se ejecuta unas 3,4 / 5,4 / 11 veces.
- Escribe entre 1,7 y 2,1 veces más caracteres de claves y rutas que el índice fijo. El contador de operaciones no lo recoge.

**Pegas del original.** El rival `equal` estaba obligado a construir de golpe todas las entradas que H65 acaba teniendo. Eso infla el 21,70 / 23,06 / 27,86 % publicado. El informe original avisa de que ese rival no está optimizado para el total. Los tiempos publicados no eran concluyentes y el informe también lo dice.

## H66-A: certificado y recorrido

**Prueba de equivalencia.** La biblioteca empieza por la bola de anchura alrededor de la identidad. Los generadores van con sus inversos, así que esa bola es cerrada por inversión. Entonces {T·u : u en la bola de radio r} es justo el conjunto que visita la búsqueda hacia atrás desde T hasta profundidad r. Comprobado además en 120 de 120 mundos (radio 3). El certificado T = x·u⁻¹ es correcto, pero no explora nada distinto mientras no se sale de esa bola.

Ahorro de operaciones del recorrido en las 11 últimas, caché aprendida, 40 mundos nuevos:

| Elementos | Frente a la búsqueda publicada | Frente a la que no deshace el último paso | Tiempo frente a la misma búsqueda en árbol simple |
|---|---:|---:|---:|
| 7 | 4,31 % | −0,29 % [−2,89, 2,08] | −2,88 % [−6,03, 0,03] |
| 8 | 12,22 % | 2,96 % [0,23, 5,58] | 1,35 % [−3,08, 5,75] |
| 9 | 14,47 % | 1,95 % [−0,67, 4,53] | 2,25 % [−2,53, 7,37] |

El 19–39 % de tiempo publicado venía de no mantener una tabla de repetidos. Una búsqueda en árbol sin esa tabla empata. El propio informe ya reconocía que la caché estática con la misma carga de caracteres gana en el tramo final.

## Recompensa

40 repeticiones completas con mundos nuevos y 20 sorteos de exploración en cada una:

| Opción | Ahorro frente al mejor brazo fijo elegido en entrenamiento |
|---|---:|
| Selector por recompensa | −0,03 % [−0,04, −0,02] |
| Selector que ve todos los costes | 0,10 % [0,09, 0,11] |
| Elegir siempre lo mejor a posteriori | 0,18 % [0,16, 0,19] |
| Búsqueda sin deshacer el último paso | **16,57 % [16,56, 16,59]** |

- El selector gana en 309 sorteos, pierde en 391 y empata en 100 de 800.
- Los 528 problemas publicados salen de 24 mundos. No son 528 datos independientes.
- El experimento no permite juzgar si la recompensa sirve: no había casi nada que elegir.

## H66-B: tablas por estabilizadores

Compilado en este Mac con una capa SSSE3→NEON y sin tocar `lab.cpp`. 100 mundos nuevos por tamaño. Rival reforzado: índice plano con punteros al padre en vez de cadenas y tamaño calibrado hasta la tabla completa.

| Elementos | Total frente a rival reforzado | Final frente a rival reforzado | Total / final frente a la versión de punto a punto (modo 51) |
|---|---:|---:|---:|
| 7 | 34,46 % [29,07, 39,37] | 16,57 % [13,71, 19,33] | 16,48 / 32,44 % |
| 8 | 81,74 % [79,97, 83,13] | 49,55 % [46,79, 52,18] | 42,59 / 33,63 % |
| 9 | 88,32 % [87,82, 88,85] | 80,42 % [79,09, 81,71] | 31,14 / 44,75 % |

- El rival final publicado estaba recortado: la calibración escogió siempre el tamaño máximo permitido (2 veces la referencia). Con tamaños mayores, el ahorro final baja de 61,78 / 72,79 / 92,94 % a 16,57 / 49,55 / 80,42 %. Sigue ganando.
- La comparación justa para "nuestro añadido" es el modo 51, que ya es la idea clásica con bloques de una posición. Ahí la mejora es del 16–45 %, no del 90 %.
- **Aprender perjudica.** El modo 82 frente al 72: −196 / −561 / −498 % en total y −23 / −18 / −13 % en el tramo final.
- Rutas más largas: 1.407 pasos frente a 404 con 9 elementos. En operaciones, la ventaja sobre el índice fijo se pierde a partir de 1,8 / 4,6 / 10 ejecuciones por solución.
- Si se repiten metas ya vistas, manda la tabla completa. Recorriendo todos los estados, 72 da −88,09 / 30,59 / 60,98 % en este Mac (publicado: −62,64 / 55,14 / 74,68 %).
- Busqué fallos en grupos que no son "todas las permutaciones": 7 familias, 274 mundos y ningún fallo recorriendo cada grupo entero. También repetí los 3.834.360 pares mundo-estado, todos correctos.
- Límite del programa C++: la clave usa base 9, así que solo vale hasta 9 elementos. Con 10 se saldría de la tabla (índice 90 en 81 huecos). Mi versión JS sí resuelve 10 elementos: unas 4.240 operaciones frente a unas 25.000 de H65 mejorado (6 mundos, sin calibrar; solo orientativo).

## Demostraciones revisadas

- **H31**, (n−k)! completaciones: correcta. Ojo: si se sabe que la permutación es par, con n−2 imágenes vistas queda determinada (comprobado para n = 5, 6 y 7).
- **H38/H45/H49**, ruta más inversa de rama: correcta. Necesita acciones reversibles.
- **H59**, comprar o alquilar: correcta, coste menor que el doble del óptimo. Es el problema clásico del alquiler de esquís. La regla aleatoria clásica baja el peor caso de 1,98 a 1,57 en media (B = 50, r = 1, s = 0).
- **Cobertura de H66-B**: correcta. El producto de tamaños igual a n! (o n!/2) basta. No llegar no prueba que falte algo.

## Qué sirve para una IAG

- Sirve: guardar también lo descubierto por el camino, no solo la respuesta; comprobar cada solución ejecutándola; y buscar la estructura del problema antes que acumular memoria.
- No sirve como prueba de inteligencia: las acciones son conocidas, exactas y reversibles, y la transferencia es siempre dentro del mismo mundo.
- La lección más clara: conocer la estructura ganó a la memoria aprendida con 8 y 9 elementos, y un arreglo de una línea ganó a la recompensa.

## Cambios respecto al criterio y dudas

- Con 9 elementos la calibración de H65 empezó en 250 entradas, no en 1, por tiempo. El óptimo quedó dentro de la rejilla.
- La máquina iba muy cargada (carga cercana a 30). Los tiempos son orientativos; las operaciones son exactas.
- Todos los mundos usan el generador de números sencillo del autor. No probé otro.
- Schreier-Sims, Minkwitz y alquiler de esquís los cito de memoria. Novedad: sin comprobar.

## Archivos

`metodos.js` (E1–E3), `rival.cpp` y `neon/` (E4), `analiza.py`, `grupos.csv`, `datos/`.
