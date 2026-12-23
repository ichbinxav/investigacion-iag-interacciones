# ¿Se multiplican los ahorros? Menos lecturas + menos bits + parada temprana

## Respuesta
**Sí se puede llegar al 50 % juntando ahorros, pero no siempre, y solo del coste que depende de leer.** Todo lo medido son lecturas y bits simulados. No hay energía, tiempo ni dinero.

- **Regla:** no se suman, se multiplica lo que queda. Tres ahorros del 21 % dan el 50 %. Uno solo del 21 % más otro igual dan el 37 %.
- **Simulación** (mezcla de casos; cada lectura cuesta 12 más sus bits): los tres juntos ahorran un **71,7 %** frente a un método fijo bien ajustado. Frente a la parada temprana sola, que es conocida desde 1945, ahorran un **48,9 %**. Frente al mejor método sin parada, un **40,9 %**.
- **Dígitos reales de scikit-learn:** los tres juntos ahorran entre el **47 % y el 54 %** frente a leerlo todo, y entre el **9 % y el 33 %** frente al mejor método sin parada. El tercer ahorro no añadió nada: dos ajustados juntos dieron casi lo mismo que tres.
- **No se llega** si más de la mitad del gasto es fijo, si los casos son ambiguos, si dos ahorros recortan la misma sobra o si se compara con quien ya usa esas técnicas.
- **Certificado:** hay que hacer **uno para el conjunto**. Juntar piezas certificadas por separado rompió la garantía en la simulación: 3,2 % de fallos donde se prometía el 1 %.

## Qué certificado se da
| | Suficiencia («con esto basta») | Minimalidad («con menos no se puede») |
|---|---|---|
| Simulación | DEMOSTRADO, riesgo ≤ 1 %, si el modelo de ruido es correcto | DEMOSTRADO **en coste medio**, para casos justos y esos cuatro canales y seis precisiones. Lo conseguido queda un 23 % por encima del suelo si a = 12 |
| Dígitos | Riesgo de exceso de fallo ≤ 3 % con 95 % de confianza en cada ajuste, si los casos futuros vienen del mismo origen | **Ninguno.** No sé si se podría leer aún menos |

## Las cuentas

**1. Gasto fijo (DEMOSTRADO).** Sea φ la parte del coste que ningún ahorro toca y r₁, r₂, r₃ lo que deja cada ahorro del resto. Si cada uno actúa sobre un factor distinto del coste (coste variable = lecturas × coste por lectura) y no cambia los otros, queda φ + (1−φ)·r₁r₂r₃. Para ahorrar la mitad hace falta r₁r₂r₃ ≤ (0,5−φ)/(1−φ). Con φ ≥ 0,5 no basta ningún ahorro que deje algo de coste variable.

| Parte fija | Ahorro necesario en cada uno de los tres | Con un choque de 1,2 |
|---|---|---|
| 0 % | 20,6 % | 25,3 % |
| 20 % | 27,9 % | 32,1 % |
| 40 % | 45,0 % | 48,2 % |
| 50 % o más | imposible | imposible |

Si los ahorros actúan sobre partidas distintas (uno en leer, otro en transmitir), no se multiplican: se suman, cada uno pesado por su partida.

**2. La misma sobra no se recorta dos veces (DEMOSTRADO).** Si toda combinación válida necesita al menos m y el punto de partida es C, nunca queda menos de m/C, diga lo que diga el producto. Ejemplo: se leen 60 veces y bastaban 30. Ajustar deja 0,50. La parada deja 13,66/60 = 0,228. El producto promete 0,114, pero juntas siguen dejando 0,228: el doble.

**3. Repartir el riesgo cuesta (DEMOSTRADO para el umbral).** La parada usa el umbral A = ln((1−α)/α). Con tres certificados separados de riesgo α/3, el umbral sube un 24,1 % para α = 1 % y un 8,0 % para uno entre un millón. MEDIDO: 13,34 lecturas en vez de 10,87, un 22,8 % más.

**4. Suelo para cualquier mezcla (DEMOSTRADO; resultado de tipo conocido).**
*Hipótesis:* dos respuestas posibles, H₊ y H₋. En cada paso se elige una acción u (canal y bits) según lo ya visto. Las lecturas son independientes dada la acción. Hay un número finito de acciones, con coste c_u > 0 y divergencia finita D_u = KL(H₊‖H₋). El fallo es ≤ α < 1/2 en ambas y el coste medio es finito.
*Resultado:* coste medio bajo H₊ ≥ (1−2α)·ln((1−α)/α) / max_u(D_u/c_u). Bajo H₋ vale lo mismo con KL(H₋‖H₊).
*Demostración:*
1. Sea S la suma de los logaritmos de verosimilitud hasta parar. El número medio de pasos es finito, porque cada uno cuesta al menos min c_u > 0.
2. Cada paso suma de media D_u, dado el pasado. Con finitas acciones de divergencia y primer momento absoluto finitos, la parada opcional da E₊[S] = E₊[ΣD_u].
3. ΣD_u = Σ(D_u/c_u)·c_u ≤ max(D_u/c_u) × coste.
4. S es el logaritmo de verosimilitud de todo lo observado. Resumirlo en «respondió H₊ o no» no aumenta la divergencia, así que E₊[S] ≥ kl(p, q), con p ≥ 1−α y q ≤ α.
5. En esa zona kl(p, q) es mínimo en p = 1−α, q = α, y vale (1−2α)·ln((1−α)/α). Se despeja el coste. ∎

*Caso pequeño:* una lectura de sí o no que acierta con probabilidad 1−α tiene justo esa divergencia. El suelo es 1 lectura, y con 1 basta.
*Límite:* es un suelo para la **media**, no para cada caso, y no cubre los ambiguos.

**5. La parada cumple el 1 % (DEMOSTRADO; conocido, Wald).** Con umbral A y sin tope de lecturas, la probabilidad de cruzar por el lado equivocado es ≤ e^(−A) por la de cruzar por el bueno, y por tanto ≤ 1/(1+e^A) = α. Con señal más fuerte tampoco empeora: con el mismo ruido, todas las lecturas empujan más hacia el lado correcto.

## Prueba 1: simulación
Decidir el signo de una señal con cuatro canales de calidad distinta (0,50; 0,45; 0,40; 0,35 desviaciones). Punto de partida, ya ajustado: 30 lecturas de 12 bits en rueda. L usa el mejor canal; B elige entre 1 y 12 bits; P para cuando hay evidencia suficiente. Coste por lectura: a + bits, y 1 más si hay parada (**supuesto**, no medido). Mezcla: 50 % casos justos, 30 % fáciles, 20 % ambiguos (sin señal).

Fracción del coste que **queda** (MEDIDO):

| a | Casos | L | B | P | L+B | L+B+P | Choque | Frente al mejor solo | Frente a L+B |
|---|---|---|---|---|---|---|---|---|---|
| 0 | mezcla | 0,733 | 0,131 | 0,576 | 0,097 | 0,098 | **1,77** | 0,75 | 1,00 |
| 4 | mezcla | 0,733 | 0,412 | 0,565 | 0,312 | 0,206 | **1,20** | 0,50 | 0,66 |
| 12 | mezcla | 0,733 | 0,642 | 0,554 | 0,479 | 0,283 | 1,08 | 0,51 | 0,59 |
| 48 | mezcla | 0,733 | 0,867 | 0,540 | 0,636 | 0,367 | 1,07 | 0,68 | 0,58 |
| 12 | justos | 0,733 | 0,642 | 0,474 | 0,479 | 0,241 | 1,08 | 0,51 | 0,50 |
| 12 | fáciles | 0,733 | 0,642 | 0,241 | 0,479 | 0,128 | 1,13 | 0,53 | 0,27 |
| 12 | **ambiguos** | 0,733 | 0,642 | **1,221** | 0,479 | 0,617 | 1,07 | 0,96 | **1,29** |
| 48 | **ambiguos** | 0,733 | 0,867 | **1,192** | 0,636 | 0,803 | 1,06 | 1,09 | **1,26** |

«Choque» = lo que queda ÷ lo que prometía el producto. Hasta 1,1 lo llamé «se multiplican» antes de medir. Las 16 filas están en "resumen.txt".

- **Por qué chocan bits y parada** cuando a es pequeño: con 1 o 2 bits por lectura, el control de parada (1 por lectura) pesa casi tanto como la lectura.
- **Los casos ambiguos hacen perder:** sin señal, parar pronto gasta más que un número fijo de lecturas. Hace falta un tope con salida «no lo sé», que no he probado.
- **Menos bits exige más lecturas:** con 1 bit hacen falta 35 en vez de 22; con 3 bits, 23. El ahorro neto existe solo si el bit pesa en el coste.
- **Suelo (casos justos):** queda como mínimo 0,040 / 0,129 / 0,196 / 0,263 para a = 0 / 4 / 12 / 48. Lo conseguido es 0,086 / 0,176 / 0,241 / 0,314. Con a = 48 nadie pasará del 73,7 % de ahorro medio en este problema.
- **Fallos en examen:** todas las opciones fijas y con parada, por debajo del 1 % (máximo 0,96 %).
- **Apilar sin reajustar rompe la promesa del 1 %:** 3,23 % con 1 bit, 1,44 % con 2 y 1,07 % con 3 (este último no se distingue del 1 % con 40.000 casos).

## Prueba 2: dígitos reales, 20 repartos
Lecturas de píxeles (64 por imagen, 4 bits). L lee solo píxeles elegidos; B baja a 1–3 bits; P para si la ventaja del dígito ganador es clara. Clasificador lineal sencillo, con 92,6 % de acierto. Fallo = la referencia acertaba y el método no.

| a | L | B | P | L+P | L+B | L+B+P | Ahorro de los tres | Repartos con ≥ 50 % | Frente a L+B |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0,688 | 0,762 | 0,921 | 0,532 | 0,597 | 0,530 | 47,0 % | 8 de 20 | 0,91 |
| 4 | 0,688 | 0,881 | 0,829 | **0,479** | 0,658 | 0,485 | 51,5 % | 11 de 20 | 0,75 |
| 16 | 0,688 | 0,952 | 0,774 | **0,447** | 0,687 | 0,456 | 54,4 % | 12 de 20 | 0,67 |

- **Ahorros modestos que llegan al 50 % (MEDIDO):** con a = 4, un 31 % y un 17 % por separado dan un 52 % juntos. Se ayudan un poco: con los píxeles buenos primero, la parada actúa antes.
- **El tercero estorba (MEDIDO):** con a = 4, añadir B empeoró 4 repartos y mejoró 2. DEDUCIDO: probar 576 ajustes en vez de 144 obliga a un certificado más exigente, y eso se come la ganancia.
- **Garantía:** exceso de fallo medio del 0,6 %; máximo, 2,0 % (prometido, 3 %).
- **Apilar sin recertificar** quedó en 0,42 de coste y como mucho un 2,5 % de fallo. Aquí no se rompió, pero nadie lo garantizaba.
- **Los cálculos suben (MEDIDO en un reparto):** rehaciendo la cuenta en cada escalón hacen falta 118 productos por clase, frente a 64. Se ahorran lecturas, **no cálculos**.

## Criterio escrito antes de medir
| Exigencia | Simulación, mezcla | Dígitos, los tres |
|---|---|---|
| ≥ 50 % frente al punto de partida | Sí, los cuatro costes | De media sí con a = 4 y 16; no con a = 0 |
| ≥ 50 % frente al mejor ahorro solo | Solo a = 4, por muy poco (0,498, por debajo del ruido) | No |
| ≥ 50 % frente al mejor método sin parada | No | No |

## Qué significa para el producto
1. Preguntar primero qué parte del gasto es fija. Si pasa del 50 %, no prometer la mitad.
2. Ajustar y certificar todo junto, con pocas opciones. Vender una pieza que optimiza la combinación es más defendible que vender tres piezas sueltas (CONJETURA comercial).
3. Ofrecer el suelo cuando haya modelo del ruido: dice cuánto queda por ganar. Sin modelo, solo hay certificado de suficiencia.
4. Poner tope y salida «no lo sé» para los casos ambiguos.

## Límites
- La simulación supone conocer el mejor canal y el ruido. Averiguarlo cuesta lecturas que **no** están descontadas; tampoco las etiquetas usadas en dígitos (1.200 por reparto).
- Los costes a y el 1 por parada son supuestos. El suelo no cobra la parada, así que es prudente.
- Los 20 repartos comparten las mismas 1.797 imágenes: no son 20 pruebas independientes. El punto de partida «64 píxeles a 4 bits» es débil; el rival serio es L+B.
- **Incumplí el límite de cálculo:** la tanda principal tardó unos 74 segundos en vez de menos de 30. No la repetí.
- numpy dio avisos numéricos en los dígitos. Comprobé un reparto: todas las puntuaciones son finitas.

## Antecedentes
- Parada secuencial: Wald, 1945 (CONOCIDO, de memoria).
- Elegir qué medir en cada paso: Chernoff, 1959, y [Naghshvar y Javidi](https://projecteuclid.org/journals/annals-of-statistics/volume-41/issue-6/Active-sequential-hypothesis-testing/10.1214/13-AOS1144.pdf). Un [trabajo de 2026](https://arxiv.org/pdf/2610.42133) da una cota del mismo tipo. Visto solo en el buscador.
- Con señal débil, 1 bit conserva 2/π de la información: [ejemplo](https://arxiv.org/pdf/2012.10780). Visto solo en el buscador. Aquí, con señal 0,5, medí 0,618.

No presento nada de esto como nuevo.

## Archivos
"CRITERIO.md", "mezcla.py", "digitos.py", "resume.py", "cuenta.py", "comprueba.py", "corre.sh"; salidas "simulado.jsonl", "digitos.jsonl", "resumen.txt", "cuenta.txt".
