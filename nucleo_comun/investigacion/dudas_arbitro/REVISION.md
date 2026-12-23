# Revisión de «Dudas pendientes» (23-12-2026)

## Respuesta
Hay cuatro trabajos y ninguno es null. **No he encontrado ninguna demostración falsa.** Lo que falla son recuentos, frases y alcance:

1. **preguntas:** el recuento «24 completas y 5 en parte» no cuadra con su propia tabla. La nº 8 (5 % sobre el certificado) deja abiertos los fallos de 8 a 21, como reconoce la tabla B, fila 19. Serían como mucho 23 completas y 6 en parte.
2. **cifras:** la frase de contexto dice «14 % menos que un filtro sencillo», pero calla que otro filtro sencillo es más barato. BM25 con dos documentos cuesta un 28 % menos que el selector (el selector cuesta un 39,6 % más). La frase no se debe usar tal cual.
3. **novedad:** la cota de Walsh se simplifica. Con la tabla de códigos, 24 y 25 filas quedan descartadas en una línea y solo 26 necesita la enumeración.
4. **huecos:** la reconstrucción de XXXIII aguanta una prueba más dura que la suya. La de XLIII sigue siendo una conjetura, y una de sus pistas es más débil de lo que parece.

Dos dudas quedan resueltas:
- **39 o 38 fallos con ventaja 3:** es el tope de votos. Con tope 40 salen 39; con tope 50 o sin tope, 38 [MEDIDO].
- **El 0,42084 «con un solo método»:** ya hay un segundo cálculo, en `../ventanas_arbitro/bloque7.txt`, y da 0,420843002682, lo mismo. Usa los mismos pesos, que es lo que necesita la cota inferior. Refuerza el caso f = 13.

## 1. preguntas
| Afirmación | Veredicto | Motivo |
|---|---|---|
| XLIV: brecha ≤ 5 % para f ≥ 13 | Se sostiene | (14+9/8)/(14+0,42084) = 1,04883. La cota superior 9/(8d), para d ≥ 3, está en la página 6 de XLIV; he leído su argumento, no he repetido sus 289 desigualdades. Con f = 12 sale 5,247 % y no decide |
| Azar en los bordes: entre G/2 y G, y G/2 si n = w | Se sostiene | Seguida paso a paso. Cada bloque es una ventana con un solo uno; su uno hay que leerlo y antes salen (w−1)/2 ceros de media. No es nuevo: es el argumento de `ventanas_azar`, y el informe lo dice |
| Cinco casos con n > w por encima de G/2 | Se sostiene en parte | He rehecho a mano 3/5 (n = 3, w = 2), lector y adversario. Los otros cuatro son de un único programa lineal en decimales; las fracciones están reconocidas, no demostradas |
| El error de pesos y la calidad se separan con calibración | Se sostiene, con menos alcance | 18 de 18 consta en `errores.txt`. Pero siempre se compara un método **sin** calibrar con otro calibrado. No prueba que falle para ordenar **dos métodos calibrados**, que es lo que cierra la tabla C |
| LV: ampliaciones con máscaras nuevas | Se sostiene | Condicionado al pasado, cada máscara distingue con probabilidad ≥ ½, y cuatro mentiras tapan como mucho cuatro. Es la suma de riesgos de siempre. No respalda el 0,0903 % |
| Entre 23 y 25 lecturas | Se sostiene | Tabla de Brouwer releída: A(24,10) = 136–268, A(25,10) = 196–466, A(26,10) = 384–836 |
| 29 respondidas: 24 completas y 5 en parte | Falso | Véase arriba. Además, la nº 14 se midió con un examen ya usado y la tabla B (fila 3) pide confirmarla |

## 2. cifras
| Afirmación | Veredicto | Motivo |
|---|---|---|
| WL28: 337,3 frente a 374,7 MB, 0,77 % del modelo, KL 0,51 y 1,23 | Se sostiene | Bytes rehechos y KL conforme a la sección 66. A la frase le falta decir que Q5_K es **una reimplementación nuestra**. El 1,23 lo empuja el ruso (2,24): sin él es 1,04 [1,00; 1,07] |
| Contexto: 59,12 %, 1.334/966 y 123/116 | Se sostiene | Coinciden con `cuentas.txt` y el estudio de coste; no he releído las respuestas una a una |
| Frase de contexto: «14 % frente a un filtro sencillo» | Hueco | Omite BM25 y que la calidad igual al filtro no está demostrada (−0,6 puntos [−4,0; +2,9]) |
| Votos: 3,40 votos, 39 fallos, 69 % menos | Se sostiene | Repetido con código propio. Si solo se exige menos del 1 % de fallos, el rival es 7 votos fijos y el ahorro es del 51 %: hay que dar los dos |
| Núcleo y sorteo a igual riesgo: 2,939 y 2,948 | Se sostiene, descriptivo | La interpolación cuadra. Falta decir que, reparto a reparto, la razón media es 0,982 (1,8 % a favor del núcleo) y no 0,3 %. Con repartos que comparten casos, ninguna demuestra ventaja |
| Cambio de rival, 1−(1−s)a/b | Se sostiene | Álgebra elemental |
| Recta entre dos reglas | Se sostiene | Vale para el riesgo **medio**. No sirve si se exige un límite por caso o por grupo |
| F: 22,3 % y 16,9 % | Se sostiene | 3.395,4 + 2·447,1 = 4.289,7 MB; 3.331,8/4.289,7 = 0,777. Solo tamaño |
| Precisión certificada: 2,2 % menos o 0,9 % más | Se sostiene | Rehecho: 4,4007 frente a 4,5 y 4,3599 bits de media |

**Frase de contexto corregida:** «En 3.205 preguntas con un modelo de 0,5B, elegir frases cuesta un 54 % menos que enviar todo sin caché, con precios supuestos. Frente al filtro previo de documentos ahorra un 14 %, sin demostrar igual calidad. BM25 con dos documentos es aún más barato, pero contiene la solución 6 puntos menos; en coincidencia exacta no hay ventaja demostrada».

## 3. novedad
| Afirmación | Veredicto | Motivo |
|---|---|---|
| Rivest, teorema 2 | Se sostiene, con matiz | Leído en el original. Da el peor caso exacto **de su algoritmo**. Que nadie lo mejore no lo enuncia así: se deduce de que en n ≡ 0 o w hay que leerlo todo y de que el coste óptimo no baja al crecer n |
| La regla de la derecha es la de Rivest | Se sostiene | Prueba correcta. Hecha la comprobación que faltaba: 98.178 cadenas (w de 1 a 6, n hasta 13), 0 secuencias distintas y 0 máximos fuera de la fórmula |
| Ciclo w+1 por función generatriz | Se sostiene | Rehecha: 1+z−z(1−(−z)^w) = 1−(−z)^(w+1) |
| 35 casos | Se sostiene | Salida leída, 0 discrepancias; no repetida |
| Walsh: dos y tres cambios cuestan lo mismo | Se sostiene | Con tres cambios, los ceros caen en una sola pareja de signos y quedan ≥ 2f+1 filas |
| MacWilliams descarta 24, no 25 ni 26 | Sin comprobar; mejorable | No he repetido los repartos. Más corto: un [25,9,9] daría, con un bit de paridad, un [26,9,10], y la tabla fija 9 para [26,9]. Caen 24 y 25 [DEDUCIDO de una tabla externa] |
| Pseudodeterminismo | Se sostiene | Pasaje leído en arXiv 2211.05170: robustos «automáticamente» |
| Ventanas con umbral intermedio, quizá nueva | Sin comprobar | Una búsqueda mía tampoco la encuentra. No prueba nada |

**Sobre la cita 2610.10829.** Hay que añadir a Rivest, pero no quitar esta. Su resumen compara el coste de verificar en orden con el certificado mínimo y da un factor menor que dos. En ventanas no se parece; en la forma de contar, sí.

## 4. huecos
| Afirmación | Veredicto | Motivo |
|---|---|---|
| Regla de XXXIII: 5.438 de 5.438 | Se sostiene como ajuste | Declara que ajustó con los mismos bloques. Mi prueba aparte está debajo |
| 302.852 lecturas, 5,05 veces, 6,95 % | Se sostiene | 302.852/59.975 = 5,050; 21.042/302.852 = 6,948 % |
| Coste esperado y cota | Se sostiene | Combinatoria correcta |
| Al menos un 19 % más sabiendo P | Se sostiene | 69.046/57.986 = 1,191. Es una media para grupos uniformes de tamaño fijo, no para otros diseños de grupos |
| Juego finito, no crece, estable desde D₁ = 136 | Se sostiene | Pruebas A1–A3 y B seguidas enteras. La fórmula de completar (A2) coincide con un programa entero en 300 de 300 casos al azar con n ≤ 8. Es un refinamiento de XLIV |
| 13 casos sin subidas; 5.986/5.301 | Se sostiene | Salida leída; el pegado de bloques es correcto |
| Hubo una versión anterior de XLIV | Se sostiene | El PDF trae la columna «Antes», y 490,24, 742,34 y 3.783,85 menos 128(2f+1) dan 106,24, 102,34 y 71,85. La pista 5 («v1») se refiere a `kernel.hpp`, del motor de sumas, no a la teoría: no cuenta |
| Esa versión era XLIII | Sin comprobar | El informe la llama conjetura; ningún documento la nombra |

**Prueba nueva de XXXIII [MEDIDO].** He comparado los ceros releídos con su media y varianza exactas, separando por número de positivos. El informe solo dio totales, y su tabla de residuos tenía un −2,6 sin comentar en los bloques vacíos de China.

| Fuente | P = 0 | 1–7 | 8–63 | ≥ 64 |
|---|---:|---:|---:|---:|
| China | −1,80 | −0,48 | 0,10 | −0,49 |
| Jacksboro | −1,53 | 0,42 | 2,05 | — |
| Topobathy | −0,06 | 0,06 | 0,27 | — |

Son diferencias en desviaciones típicas. El −2,6 venía de estimar la media y la varianza con cuatro sorteos. Queda −1,80 y un 2,05 suelto entre diez grupos: compatible con el azar.

## Límites
- `comprueba.py` → `comprueba.txt`, lanzado con el turno. No he ejecutado modelos ni recalculado intervalos.
- Web leída: tabla de Brouwer, [26,9] en codetables, MDPI 4950 (tablas hasta n = 20) y ficha de 2610.10829, con herramienta que resume; Rivest 1977 y el pasaje de 2211.05170, en su texto.
- Sin comprobar: la enumeración de Walsh con 26 filas, las 78 lecturas y el resto de la clasificación de novedad.
