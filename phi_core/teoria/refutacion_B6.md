# Refutación B6: notas 50 a 54

Repasé todas las demostraciones a mano. No encontré ningún teorema falso. Lo que cae son lecturas prácticas, una constante y una conjetura (que resulta cierta y fácil). Programas: `refuta_B6_50.py` a `refuta_B6_54.py`. Fueron pocas búsquedas en la red: "no encontrado" no quiere decir "inédito". Nada de esto demuestra una mejora de PHI CORE.

| nota | aguanta | novedad | utilidad |
|---|---|---|---|
| 50 quórum | corregido | variante | probar |
| 51 precio de una propiedad | sí | variante | probar, con otro método |
| 52 forma del catálogo | corregido | variante | no aporta |
| 53 examen de orden k | sí | variante | probar |
| 54 eco del fallo | sí | variante | probar |

## 50
- T1 a T7: correctos. T1 a T4 y T6 son juego de suma cero, recubrimiento y recuento de árboles.
- **La conjetura es cierta y se prueba en tres líneas**, así que el tope (N-1)log2 m de T5(b) sobra con planes largos. Plan: N-2 entradas al azar y luego una lista universal U que logra la meta en toda ley sin trampas, desde cualquier estado alcanzable. Sin trampas, U siempre llega. Con trampas, los estados distintos de la meta que aún llegan a ella son como mucho N-2, así que hay camino de N-2 pasos o menos y el prefijo lo acierta con probabilidad >= m^-(N-2). Con la cota de abajo, v = m^-(N-2) exacto. Comprobado con todas las tablas de N=3 (m=2 y 3) y N=4 (m=2), y 1.500 al azar de N=5.
- El ahorro "3 veces menos" no es del quórum: seguir una ley viva cualquiera cuesta 2,34, el voto 2,15 y el quórum 2,29. Cifras repetidas, idénticas (K=40, 3 flechas, sin trampas). La tabla con trampas no la repetí.
- `persigue`: ejecuté `quorum` con el núcleo real en 4 mundos míos de 7 estados. Parando a la primera señal >= 0,9 (12 a 24 observaciones), el plan falló en 1 de 4. En total, 10 señales y 2 fallos, cuando se prometía 10% como mucho. Es un indicio (poco tiempo por lenguaje, portátil muy cargado), pero apunta a que los pesos no son honrados con pocos datos.

## 51
- T1, T2 y T3: correctos. T3 comprobado en casos que faltaban: n=4 con k=3 y 4, ningún conjunto de precio-1 certifica (todos probados); n=5, k=2, ninguno de 400 al azar.
- T4(a) es conocido, T5 y T6 son consecuencias directas.
- **La constante de T7 se mejora**: una ley 0/1 de orden k en c variables queda fijada por sus valores en las entradas con k unos o menos; hay como mucho 2^M(c,k), no 2^(2^c). Con k=3 y n=30 bastan unas 1.000 parejas, no más de 10.000.
- **El enchufe tiene un rival conocido mucho mejor**: comparar parejas que difieren en muchos mandos a la vez y buscar por mitades (aprendizaje de juntas). Con 30 mandos, hasta 5 que influyen: 76 observaciones de media (peor 108) con k=2, contra 780; 137 (peor 235) con k=3, contra 1.560. Fallos: 0 y 2 de 400. Cabe en 300 observaciones.

## 52
- T1 a T7: correctos. Repetido el exhaustivo: 2.490, 9.240 y 60.723 casos sin fallos; 1.089 atascos de 32.970. No repetí los catálogos grandes.
- **La lección práctica cae.** T6 solo limita descartar por grupos. Un índice invertido (para cada pregunta y respuesta, qué leyes la dan, en bits) sirve con preguntas cualesquiera, sin árbol ni saludo: 1,4 microsegundos con 1.825 leyes y 8 datos, contra 184 de la lista. En el catálogo al azar, 15 contra 677. La tabla del saludo tarda 0,06, diferencia que no se nota. El índice sí crece con N, pero a razón de bits.
- Lo que queda del saludo es elegir preguntas que separen bien (1,00 leyes contra unas 4 con 8 datos). Con 24 datos al azar ya queda 1,04. No compensa atar las primeras preguntas de todos los universos.

## 53
- T1 a T6: correctos; T4 y T5 son casi inmediatos. Repetido el caso de rivales que comparten hueco: 143/601 contra 7/17, igual.
- Probé el enchufe tal como sería (64 candidatas al azar), 30 universos por fila. Preguntas: mediana / percentil 75 / peor (251 = no vista en 250).

| zona y orden | mitad según g, sin repetir | examen |
|---|---|---|
| 1/16, orden 2 | 8 / 13 / 25 | 6 / 9 / 15 |
| 1/64, orden 2 | 7 / 16 / 27 | 8 / 14 / 25 |
| 1/256, orden 2 | 14 / 41 / 99 | 20 / 31 / 62 |
| 1/16, orden 3 | 12 / 21 / 63 | 9 / 16 / 180 |

- La ventaja sobre dos líneas de código es pequeña y solo en la cola. Con zonas raras, 64 candidatas a menudo no contienen ninguna de la zona. Probar primero el reparto a medias.

## 54
- Teoremas 1 a 6 y corolario: correctos. El intervalo binario es Cover y Hart en otra forma.
- Repetido `exacto`: 0 violaciones. Cobertura en 40 mundos adversos míos (12 a 50 contextos, dos o cuatro salidas): nunca por debajo de 0,985 con 0,95 pedido. Es conservador.
- "2 ecos contra 47" no cuenta buscar los fallos. En observaciones totales con ruido 0,05 son 42 contra 94: ventaja real de unas 2 veces. Con ruido 0,01, 101 contra 462.
- No pude repetir la prueba con el núcleo real: no acabó en 38 segundos con la carga del portátil. Sigue siendo una semilla por mundo.
