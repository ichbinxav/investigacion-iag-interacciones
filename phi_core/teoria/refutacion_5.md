# Refutación 5: notas 17, 18, 19 y 20

**En una frase.** Las demostraciones de las cuatro notas aguantan; caen la ventaja y el enchufe de 17, la conjetura de coste de 19 y la garantía del enchufe de 20. La costura (18) pasa mundos que no hizo su autor.

Programas: `refuta_5_17.py`, `refuta_5_18.py`, `refuta_5_19.py`, `refuta_5_20.py`. Muestras pequeñas (portátil cargado): se dice cuántas en cada caso. Las pruebas las repasé a mano; no volví a lanzar las comprobaciones exhaustivas de los autores.

## 17. Testigos: corregido. No enchufar
- T1 a T4 y la cota `suelo`: sin fallo en las pruebas.
- **La ventaja con memoria era un rival flojo** (apartar 1/3 y repartir alfa entre 7 paradas). Con los mismos mundos, 60 vidas por tipo, certificado final:

| método | reparable | fuera del lenguaje |
|---|---|---|
| testigo | 0,722 | 0,388 |
| apartar 1/3, alfa/7 (rival de la nota) | 0,494 | 0,256 |
| apartar 2/3, alfa/7 | 0,708 | 0,391 |
| ajustar con 7 episodios, congelar, examinar una vez con 16 | **0,818** | **0,483** |

  Con igual número de miradas es un empate. Si solo se certifica al final, gana un corte único. Los cortes en 5 y en 9 también ganan (0,820 y 0,801; 0,464 y 0,476), así que no depende de haber elegido el 7. Al testigo le queda poder mirar en todo momento.
- **El enchufe empeora la decisión.** Exige acierto >= 0,6 en absoluto. En una tabla con la mitad de respuestas al azar, la ley hallada es perfecta (8 de 8 entradas) y el núcleo dice «fiable» en 3 de 3; el testigo dice «no lo sé» en 3 de 3, con cotas de 0,31 a 0,40. Es justo lo que la nota dijo que tumbaría su conjetura. Al revés, con salida al azar pero sesgada al 90 % dice «fiable» en 2 de 3 por una ley constante que no mejora a la frecuencia; el núcleo, en 0 de 3. Son 6 mundos, pero la causa está en la regla: hay que comparar con la ley ignorante, no con 0,6.
- Conocido: T1 y T2 son cambios de medida; T3, desigualdad triangular más Ville; T4 es el argumento «idénticos hasta que se separan», usado en criptografía (lo digo de memoria: mi búsqueda no dio con la fuente). Acotar el error por desacuerdo sin etiquetas: arXiv 2306.00312.

## 18. Costura: aguanta. Probar
- T1 a T5: sin fallo. T1, T2 y T5(a) son cortos.
- Mundos míos, 299 observaciones, acierto núcleo -> con costura:

| mundo | n | núcleo | con costura |
|---|---|---|---|
| 5 estados y 5 rectas sin separarlas a mano | 2 | 0,19-0,25 | 1,00 |
| 3 rectas con ruido 0,3 (tolerancia 0,6) | 5 | 0,17-0,68 | 0,99-1,00 |
| dos mandos reales, 3 planos | 5 | 0,08-0,32 | 1,00 |
| una recta que manda 1 de cada 16 veces | 5 | 0,78-1,00 | 1,00 |
| control de una ecuación | 5 | 1,00 | 1,00 |
| *incumple:* la salida anterior entra en la ecuación | 5 | 0,14-0,48 | 0,17-0,47 |

  De 5 rectas solo salieron 2 mundos de 5 por el límite de tiempo. Con semillas nuevas de su familia «máquina» (300 a 302): 1,00 en las 3, frente a 0,16-0,36.
- Lo malo: en la familia que incumple dice «fiable» en 5 de 5 con aciertos de 0,17 a 0,47 (el núcleo también), y en un mundo baja de 0,36 a 0,27. `ajusta` no respeta `segundos`: pasa el límite entero a cada lenguaje y además hace su propio cálculo. En la familia «raro», las casillas ya daban 1,00.
- Conocido en gran parte: identificar sistemas afines conmutados y aprender autómatas híbridos de trazas agrupa trozos, ajusta una ecuación a cada grupo y aprende la máquina de modos (Medhat y otros usan una máquina de Mealy; arXiv 2301.03915 y 2507.16426). Lo propio es κ con los dos mínimos y meter lenguajes sin modificar.

## 19. Cizalla: corregido. Probar
- T1 a T7: sin fallo. T6 comprobado con un cierre mío: valen {0,1}|{2} y {0,2}|{1}, y {0}|{1,2} no.
- **La conjetura del coste es falsa.** Dice que T50 crece como mucho como N·raíz(2m). Hay que llenar las tablas de los trozos, de n_j·m casillas: eso crece como m, no como raíz(m). En 3x3, aun sabiendo el corte, hacen falta unos 3,7·m pasos, y el cociente crece como 0,29·raíz(m). Medido, 5 mundos por fila:

| m | cociente cizalla | cociente sabiendo el corte |
|---|---|---|
| 9 | 1,39 | 1,10 |
| 49 | 2,35 | 2,35 |
| 144 | 3,37 | 3,37 |

  Forma que sí puede valer: el mayor de N·raíz(2m) y de las casillas del trozo mayor. No está demostrada.
- Repetido: 200 pasos, 0,976 frente a 0,120 y 0,241, igual que la nota. En el núcleo, 4 semillas nuevas: 0,093-0,143 pasa a 0,937-1,000.
- No inventó cortes en una suma módulo 25 ni en una cascada (6 mundos por caso, 3 tamaños).
- Frágil: con 1 % de ruido suelto ve el corte en la mitad de los mundos (0,583 con 300 pasos); con 3 %, en ninguno, y el selector de variables le gana (0,263 frente a 0,171). Si una sola combinación de mandos de 81 rompe la partición, la ve en 1 de 6.
- Conocido en parte: Hartmanis-Stearns, y aprender autómatas producto o por componentes (arXiv 1705.02850, 2405.08647, 2504.16624). Los que vi parten por salidas visibles o por sincronización; con un solo símbolo barajado y datos pasivos no encontré antecedente, con pocas búsquedas.

## 20. Libro de cuentas: corregido. No aporta hoy
- T1 a T6: sin fallo.
- **El enchufe no cumple T1.** T1 apunta el mínimo de b entre todas las leyes compatibles; el enchufe apunta la base de la ley hallada. Contraejemplo: la meta queda resuelta con 3 observaciones, siguen vivas dos leyes con b=1 y b=4, la verdadera es la primera y se halló la segunda. En 2000 universos gasta 6000 contra una base de 2000 y rompe la garantía por 3776; con el mínimo, el exceso es 0. La nota avisa del caso «ley falsa», pero anuncia el límite del 10 % sin esa condición.
- Con ruido, sus propias cifras (120,3 simulada frente a 86,4 real) hacen que un 10 % permitido sea en realidad un 53 %.
- Vidas repetidas con 25 semillas: mismas conclusiones. El libro no gana en promedio en ningún mundo, y donde no hay nada que aprender gasta el margen entero (1,101).
- `examina` da un número fijo de observaciones: ahí no puede mejorar nada, como admite la nota.
- Conocido: exploración conservadora. arXiv 2106.11692 ya calcula el presupuesto «necesario y suficiente» que deja la política base, así que esa parte de T2 tampoco es nueva como idea. T4 es Kraft.
