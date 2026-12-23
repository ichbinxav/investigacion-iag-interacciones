# Refutación B5: resultados 45 a 49

Repasé las demostraciones paso a paso, repetí parte de las cifras y busqué contraejemplos con programas propios (`refuta_B5_*.py`). La búsqueda en la red fue corta (siete consultas): "no encontrado" no significa inédito.

| n | aguanta | novedad | utilidad |
|---|---|---|---|
| 45 | corregido | variante | probar |
| 46 | corregido | variante | no aporta |
| 47 | sí | variante | probar |
| 48 | sí | variante | probar |
| 49 | corregido | variante | probar |

## 45. Acciones largas: corregido
- **Falla el teorema 1 tal como está escrito.** Promedia sobre las metas con un mismo orden de visita, así que supone que el buscador no usa la descripción de la meta. Si la usa, es falso: en el toro 20×20, conociendo las coordenadas de la meta, se llega en 10,0 pasos imaginados de media, y el teorema exigiría 200. La misma hipótesis falta en el teorema 2.
- **Corrección:** añadir "la meta solo contesta sí o no". Entonces la prueba es correcta. Pero la lectura "una acción larga es solo un pronóstico de qué metas se piden" no vale para submetas guiadas por la meta, que es el uso principal de una jerarquía. `planifica.py` sí aprovecha un coste graduado cuando lo hay.
- Teoremas 3, 4 y 5: no encontré fallo. Repetí la cantidad conservada en los mundos exhaustivos.
- **El suelo n/2 en mundos que se agotan** no está probado en el texto. En todos los casos que calculé se cumple.
- **La conjetura resiste.** Basta el estado (estados sin ver, usos de cada letra), y el óptimo adaptativo se calcula en tiempo polinómico. Insistir coincide con él, salvo redondeo, con b=2 hasta n=40, b=3 hasta n=14 y b=4 hasta n=8 (tamaños sueltos, no todos).
- Conocido: varias colas alternadas con prioridad a los operadores que progresan es habitual en planificación (Richter y Helmert, 2009).

## 46. Memoria con índice: corregido
- Teoremas 1 y 2, lemas y proposiciones 3 y 4: correctos. En el teorema 1, el ejemplo «mundo p» no es de salida 0/1 si k>2; se arregla tomando una h que separe dos colores.
- **El rival medido era flojo.** Comparaba punto a punto. Con una máscara de 48 bits por color, el mismo recorrido completo da las mismas piezas:

| biblioteca | recorrido del autor | recorrido con máscaras | índice (cifra del autor) |
|---|---|---|---|
| 1.000.000 al azar, k=4 | 497 ms | 6,8 ms | 0,9 ms |
| 59.994 fórmulas, k=8 | 38 ms | 0,40 ms | 0,8 ms |

- La ventaja de unas 800 veces queda en unas 8 con un millón de piezas, y desaparece con 60.000. Construir el índice (30 s frente a 2,4 s) se amortiza tras unas 4.700 búsquedas, no 43. El índice no lo volví a cronometrar: los tiempos son de momentos distintos.
- El teorema 2 no afecta al algoritmo propuesto, que admite falsas alarmas.
- Pariente conocido: cotas de espacio y lecturas para búsqueda con comodines (partial match).

## 47. Catas: aguanta
- Teoremas 1 a 4 y corolarios: sin fallo. Repetí cinco casos del juego completo y la prueba en PhiCore (6 de 111 frente a 59 de 111).
- **Rival que faltaba:** mirar los 3 puntos que más veces han fallado, con el fallo entero. Da 6,5 golpes de media (máximo 8) frente a 5,6 (máximo 6) en mundos generados igual, con otras semillas. En la práctica, casi todo el mérito es de guardar el fallo entero; la regla de las catas añade la garantía.
- Con un solo punto visto, contar frecuencias da 42 golpes: ver el fallo entero sí importa, como dice el teorema 4.
- La hipótesis de los puntos débiles comunes sigue sin medirse en piezas reales. Si falla, no aporta nada.

## 48. Deshacer: aguanta
- Teoremas 1 a 5: sin fallo. Repetí las 30.336 comprobaciones y la tabla de la alarma, con las mismas cifras.
- **Matiz al título.** «Reconocer con certeza cuesta lo que ahorra» vale sin promesas (T1) o en el peor caso de botones muertos (T2). Con la promesa de T3, la certeza sale barata.
- **Alarma con 40 semillas nuevas:** núcleo 38 de 40 falsas alarmas y acierto 0,683; vigilar solo lo visto, 0 de 40 y 0,893. Con 5 % de ruido: 37 de 40 y 0,715; 0 de 40 y 0,853. En mundos quietos empata exactamente con no vigilar.
- **Junto a `automatas`, que faltaba:** 3 mundos de parejas, 150 observaciones, sin compilar y con 0,3 s: `automatas` solo 0,512; con `vuelta`, 0,687. Falsa alarma en 3 de 3 en ambos. Es muy poca muestra y perjudica a `automatas`, pero indica que la falsa alarma no es solo de este lenguaje. Compilado no acabó en 38 s.
- Pariente conocido: autómatas de permutación (Rivest y Schapire) y expertos que callan.

## 49. Ley o intención: corregido
- Teoremas 1 a 5: sin fallo. Repetí el exhaustivo.
- **La conjetura del exceso es falsa.** Como la torsión es uniforme, solo importa cuántas salidas manda f a cada acto, así que basta una f por partición de k. Contraejemplos, comprobados también sin esa reducción:
  - k=6, espera 8, f=(0,0,0,0,1,2), metas de 4 salidas: exceso 2/15, por encima de 1/9.
  - k=5, espera 6, f=(0,0,0,1,2), metas de 3 salidas: exceso 4/25, por encima de 3/25. Con la espera 8 que midió el autor no se ve.
  - Con k=7 y espera 12 llega a 0,196; la conjetura decía 0,102.
- **Consecuencia:** el umbral m/k+(k−2)/k² no protege frente a reflejos no reversibles. Con la prueba normal (umbral 0,01), los cuatro casos que probé dan entre 0,5 % y 3 % de falsos fines con 20 torsiones, y entre 7,5 % y 27,5 % con 60. Más datos lo empeoran.
- **Corrección:** limitar la garantía a leyes ciegas y reflejos biyectivos, o calcular el exceso exacto para el k y la espera usados.
- Conocido: la prueba de la variable controlada (teoría del control perceptivo) ya perturba y mira qué se conserva.
- En PHI CORE son 5 mundos por fila y casi toda la mejora viene de sostener el mando, que además hizo dar por fiables leyes malas.

## Lo que no hice
No repetí las tablas de 45 con n=400 ni los siete mundos, el paseo ni las 60 semillas de 48, ni la parte de PHI CORE de 49. No probé nada con el núcleo completo compilado.
