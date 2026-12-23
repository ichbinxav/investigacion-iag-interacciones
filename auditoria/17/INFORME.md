# Auditoría 17: interacciones_recuperadas (XXXIV a XLIV)

## Veredicto
La teoría de XLIV aguanta y la he mejorado. Las tablas de ahorro cuentan menos de lo que dicen: en RESUMEN.md los rivales de XXXV y XXXVII están mal elegidos, y uno de los ahorros (12,3 %) desaparece.

## Fallos

**Grave. XXXVII: el «12,3 % eligiendo la mejor en cada fuente» es falso.** Sale de quitar dos de las diez reglas del propio programa: leer una a una y «context» (`XXXVII/bench.csv`).
- Con las diez, la mejor por fuente suma 175.498 lecturas. El método gasta 175.677: pierde por un 0,1 %.
- «21,2 % menos que la mejor regla fija» tampoco: la mejor fija es «context», con 188.087. El ahorro es **6,6 %**.
- Lo que sí queda: sin saber cuál es la mejor en cada fuente, empata con ella.

**Media. XXXV: el 18,98 % y el 10,48 % son contra rivales flojos.** El método ajusta dos tamaños (según el último bit) y a los rivales solo se les dejó uno. Su propia tabla ya traía uno con dos (`split2`), y no se contó.
- Eligiendo el rival solo con el tramo de ajuste: 19.773 frente a 21.338, **7,3 %**.
- El 83 % de ese ahorro sale de una sola fuente (bike). Sin ella es 1,8 %.

**Media. XLII: «sin ventaja significativa» no dice nada.** Con 7 fuentes, el menor p posible es 2/128. Multiplicado por las 15 comparaciones da 0,234. La prueba no podía salir positiva nunca (`XLII/paired.py`).

**Media. XXXIX y XL: el selector de políticas aporta muy poco.** Frente a usar siempre el árbol, ahorra un 2,3 % en XXXIX, un 1,15 % en XL y un 0,08 % en las tres fuentes nuevas de XL. Casi todo el ahorro frente a repetir viene del árbol y del refuerzo selectivo.

**Leve.**
- `programas/xliv_repite.py` usa coma flotante y para a los 50 s: apoya la tabla, no la demuestra.
- RESUMEN.md no dice que las pruebas exactas de XLIV (los JSON) sí vienen en el ZIP, y con ellas se puede comprobar casi todo.

## Lo que está bien
- XXXVI (39 % y 34 %) y XXXVIII (17,3 % y 55 %): las cifras salen de sus tablas.
- XLII, valor 1 + 1/(3(f+1)): repetido para f de 0 a 3.
- XLIV, demostración de estabilización: leída paso a paso, y no encuentro errores. Con un programa propio (juego resuelto en coma flotante) salen las cinco constantes estables, **incluidas las de 5 y 6 posiciones**, que faltaban por repetir: 92/189 y 8/15.
- XLIV, cotas de 128: reproducidas con sus programas y archivos. Las celdas sin fallos de 5 y 6 posiciones, también.

## Mejoras medidas
Sobrecoste óptimo para 128 posiciones y ancho 16:

| Fallos permitidos | Antes | Ahora |
|---|---|---|
| 1 | 19,52 % a 58,00 % | **21,04 % a 54,67 %** |
| 2 | 12,92 % a 37,50 % | **14,02 % a 34,86 %** |
| 3 | 9,69 % a 28,13 % | **10,52 % a 26,14 %** |

La estrategia queda a menos del 5 % del óptimo desde 12 fallos; antes, desde 14.

- **Cota inferior.** Dos cambios: los bloques se sortean contando ya el separador, y pasan de 6 a 7 posiciones. Solo el primero sube la constante de 0,3877 a 0,3897; con los dos llega a 0,4208. Cálculo con enteros.
- **Cota superior.** La estrategia elige su árbol según el símbolo anterior; antes lo ignoraba. La constante baja de 1,125 a 1,0456 para dos o más fallos y de 1,16 a 1,0933 para un fallo. Comprobado con fracciones y en 1.248 ejecuciones sin fallos inyectados: el coste real nunca pasó de lo que dice la cuenta.
- **Comprobar:** `verifica_cotas.py` (superior, ensayo, inferior). Tarda unos segundos por parte.
- **XXXV corregida:** `rivales_XXXV.py`, con los rivales que faltaban.

## Para la IAG
**Ayuda**
- La regla de parada de XXXVIII y XL: no dar algo por sabido hasta que toda alternativa contradiga al menos f+1 observaciones, y repetir solo donde falta. Vale para que PHI CORE decida qué experimento repetir.
- Elegir método por su coste pasado: no gana al mejor, pero lo iguala sin saber cuál es.
- El límite: buscar y certificar cuesta siempre más que certificar. Sirve de vara para medir un explorador.

**No ayuda**
- Los ahorros de lecturas: son simulados, sobre bits ya conocidos, y dependen de preguntas «¿hay algún uno aquí?» que PHI CORE no tiene.
- Nada de esto aprende leyes nuevas. No lo he probado dentro de PHI CORE.

## Lo que falta
- La cota inferior con bloques de 8 o más: con 33 patrones no superó a la de 7 y con más no cabía en el tiempo.
- La superior no está cerrada: dentro de esta familia no puede bajar de 1,0217.
- No repetidas desde sus datos: XXXVI (se podía, pero es larga) y XXXVII a XLII (faltan datos que hay que descargar). De ellas solo he recalculado tablas. XXXIV: las primeras 42 líneas de 65 salen iguales; el resto no cupo en el tiempo.
- No verificadas con programa las celdas de XLIV con f = 1 y 2 para 5 y 6 posiciones.
- El motor de XLIV (sumas ponderadas) y su PDF: no mirados. Novedad: sin buscar, no había red.
