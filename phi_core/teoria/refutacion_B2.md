# Refutación B2: resultados 30 a 34

Revisé las pruebas a mano, repetí casi todas las cifras y escribí programas propios (`refuta_B2_30.py` a `refuta_B2_34.py`). Nada se ha probado dentro de PHI CORE. Las búsquedas en la red fueron pocas: "no conocido" solo significaría "no lo encontré".

| n | aguanta | novedad | utilidad |
|---|---|---|---|
| 30 | corregido | variante de algo conocido | no aporta (hoy) |
| 31 | sí | variante de algo conocido | probar |
| 32 | corregido | variante de algo conocido | probar |
| 33 | corregido | variante de algo conocido | probar |
| 34 | corregido: el teorema 3 es falso y se quita | variante de algo conocido | probar, sin el teorema 3 |

## 30. Relojes
- **Pruebas:** los teoremas 1 a 6 son correctos. El 5 y el 6 son casi inmediatos. Comprobación exhaustiva repetida: 60.776 máquinas, 0 fallos.
- **Rival débil.** Se comparó solo con L*. Añadí un aprendiz de autómatas con pesos (rango de la matriz de Hankel), que no busca relojes. Mismos mundos, semillas, tope y criterio de parada. Mediana de pasos:

| mundo | relojes | autómata con pesos | L* |
|---|---|---|---|
| suma, 60 estados | 10.336 (máx. 148.940) | 9.577 (máx. 11.479) | 79.514 |
| suma, 210 | 10.690 | 23.593 | 161.665 (no repetido) |
| suma + día, 180 | 12.313 (9/10) | 13.535 (10/10) | 129.158 (no repetido) |
| suma + día, 630 | 18.789 | 30.667 | 361.183 (no repetido) |
| puerta, 60 | 88.102 | 22.522 | 27.535 |

  La ventaja de 8 a 19 veces queda entre 0,9 y 2,2 veces, y en la puerta los relojes pierden por 4. A favor de los relojes: el rival falló palabras largas en 1 de 10 mundos en suma 210, en día 630 y en puerta (peor acierto 0,45, 0,50 y 0,83); los relojes no.
- **Matiz al "basta conmutar":** el estado es función de los estados de bloque, pero esa función y la salida también hay que aprenderlas. Jugar solo con un bloque no siempre enseña su tabla: si la salida es f1·f2 y f2 vale 0 al inicio, el bloque 1 solo se ve como constante.
- **Conocido:** Labbaf, Groote, Hojjat y Mousavi (FoSSaCS 2023) ya aprenden componentes intercalados partiendo el alfabeto y juntando bloques. Beimel y otros (J. ACM 2000) es la base del rival.
- **Uso:** pide unos 10.000 pasos sin ruido; el núcleo gasta 300.

## 31. Preguntas que abren preguntas
- **Pruebas:** T1 a T5 correctas. T1 es una identidad (se resta H a la ecuación de Bellman). En T2 debe leerse "como mucho una clase": si todas las leyes son falsas pueden caer todas. T4 vale para cualquier método que no conozca la clave.
- **Duda del reinicio, resuelta en parte.** Di a las otras reglas el mismo reinicio que al plan. Con 12 estados y la verdad en la lista: regla de PHI 251 a 180, horizonte 3 de 75 a 23, plan 12. El reinicio explica buena parte de la ventaja sobre horizonte 3, pero no la ventaja sobre la regla de PHI. Mis mundos de 12 estados no son los mismos del autor, por eso las medias difieren.
- **Cifras:** 27.294 preguntas y 0 violaciones; 65.536 parejas con máximo 3; tabla de cerraduras idéntica. No repetí la prueba dentro del PHI real, que el autor ya da por no concluyente.
- **Conocido:** experimentos de Moore (1956) y series que separan máquinas. No encontré enunciada igual la versión de k leyes sin suponer nada del mundo, pero sale de repetir la cota de dos.

## 32. Metas propias
- **Pruebas:** T1, T2, T3a, lema, T4 y T5 correctos. T1 y T2 son cortos.
- **T3b es falso con sus definiciones.** El texto dice que hay un número finito de planes; al encadenar dos se puede salir del conjunto. Contraejemplo, planes de hasta 2 pasos, 3 estados, acciones a y b, inicio 0. Ley 1: en 0, a lleva a 0 y b a 1; en 1 y 2 todo lleva a 0. Ley 2: en 0, a lleva a 1 y b a 0; en 1 y en 2, a lleva a 0 y b a 1. Todos los pares están zanjados, pero "pasa por 1 y luego 0" se logra en la ley 1 solo con "ba" o "bb" y en la ley 2 solo con "aa": no hay plan común. Pasa en 5.952 de 10.245 parejas de leyes con todos los pares zanjados. Se arregla admitiendo todos los planes finitos, sin tope de longitud.
- **Cifras:** todas repetidas e iguales.
- **Conocido:** el criterio de meta fértil es muy cercano a "Decision Region Determination" (Javdani y otros, 2014; antes Golovin y otros, 2010): probar hasta que todas las hipótesis vivas compartan una decisión válida. No se cita, y debería ser el rival.
- **Uso:** en mundos corrientes empata o pierde un poco; gana en el mundo construido para ello. Sirve para actuar, no para predecir.

## 33. Lenguaje entre dos máquinas
- **Pruebas:** las desigualdades de T1 a T5 son correctas. Repetidas: 26.563 listas, 1.052.053 repartos, 0 fallos.
- **El titular es falso.** "Divide las observaciones por 2^k como mucho" solo vale para D+1. En 36 de las 247 listas de 3 puntos, un bit divide D por más de 2 (por ejemplo, de 3 a 1 o de 1 a 0).
- **La regla C(g) < p·D compara garantías flojas, no costes.** Supone que, si la pista falla, se tira lo ya respondido. Aprovechándolo, en 536 de los 608 casos con C < D seguir la pista no empeora el peor caso ni siendo falsa, así que conviene escuchar con cualquier p > 0. La regla la rechazaría si p es pequeña. Ejemplo: "uno en el punto i", C = 1 y D = N-1; preguntar el punto y seguir cuesta N-1 en total.
- **Cifras del universo de juguete:** idénticas. No repetí la tabla de códigos que salen solos.
- **Conocido:** C(g) es la dimensión de enseñanza; T1 es simular todos los consejos. No encontré escrita la fórmula (D+1)/M.

## 34. Enseñar una pieza
- **El teorema 3 es falso.** Dice que bastan W mensajes para que llegue toda pieza. Si f y g comparten mensaje y f es más barata, el alumno elige siempre f: g no llega nunca, aunque disten más de 2c. La prueba usa el teorema 1 al revés, porque ese teorema pide que todo rival sea más CARO que la pieza enseñada. Además, a un alumno fijo cada mensaje le hace elegir una sola pieza, así que hacen falta tantos mensajes como piezas. Ejemplo: costes 0 y 1, c = 0; W = 1, pero se necesitan 2. Por fuerza bruta, W no basta en 328 de 609 casos, incluso con alumno y maestro iguales, y el mínimo es siempre el número de piezas.
- **Por qué no lo vio su comprobación:** `34_exhaustivo.py` comprueba el coloreado de un grafo, no si el alumno aprende. Los "4.620 casos sin fallos" no apoyan el teorema.
- **Lo que queda en pie:** T1, 1b, 1c, T2, T4 y el corolario. T1 es una desigualdad triangular y T2 sale de ella. En T1 un empate es fallo y en T4 lo decide el orden; conviene unificarlo.
- **Cifras:** repetidas e iguales en los dos grupos; de las piezas que el alumno no puede escribir repetí 36 y no 60 (falsas: 83 %, 17 % y 0 %).
- **Rival que falta:** la tabla entera son 64 bits. Dentro de una misma máquina se puede comparar g con f en todos los puntos, y eso cuesta lo mismo que calcular el sello. Ahí el sello sobra.
- **Conocido:** enseñanza con preferencias (Gao y otros), K-dimensión, y huellas para elegir en una lista de candidatos (Muchnik, Slepian y Wolf).
- **Uso:** probar solo pasar piezas entre lenguajes, comparando en todos los puntos, frente a no pasarlas.
