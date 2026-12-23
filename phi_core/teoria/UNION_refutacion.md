# Refutación de UNION.md

**En una frase.** Las cuentas de T1 a T4 aguantan dentro de sus hipótesis. No aguanta la lectura: «cerrada» no es un aval de la ley, es un empate en cada contexto que hubo que repetir. Las piezas tampoco se encadenan como dice el texto, y la mayor parte del ahorro medido no viene de lo nuevo.

Leí UNION, 54 y 61 (salvo el final), la mayor parte de 53, las partes de B6 y B8 sobre 53, 54, 61 y 63, y los programas `nuc.py` y `v.py`. No repetí las tablas del lenguaje pequeño.

## 1. Lo que cae

**1. Los ecos paran justo en empate, y la «Cadena» pide mayoría estricta.**
Con salida binaria, un contexto con déficit d > 0 baja de uno en uno y se deja de repetir al llegar a 0. Ahí N(g) = N(contraria), siempre (simulado: 20.000 de 20.000). Consecuencias:
- En esos contextos los datos no favorecen a g frente a lo contrario. Una ley que solo difiera de g en contextos cerrados con ecos tiene *exactamente* la misma pérdida. Solo la separa el precio.
- La Cadena exige mayoría estricta con r miradas, y su cota de Hoeffding exige r fijado de antemano. Con la parada de T3 no se cumple ninguna de las dos cosas. La Cadena vale con un examen aparte, repetido un número fijo de veces; no sale del cierre.
- Pasar a mayoría estricta en un contexto cuesta de media (d+1)/(1−2ε). Con d = 1 es **el doble** del precio anunciado.

**2. T1 no cubre los ecos.** Su cota de |Y|−1 nats pide r_c fijado de antemano. En los ecos r_c depende de lo que va saliendo. Con paradas cualesquiera es falsa: por el logaritmo iterado, r·KL supera cualquier valor fijo alguna vez, y basta parar entonces. Para la parada concreta de T3 no he encontrado fallo (con ε = 0,1 y una primera mirada sale de media unos 0,21 nats), pero hay que demostrarlo aparte. «Por muchos ecos que haya» debe decir «si su número no depende de las salidas».

**3. El programa no cumple el teorema que lo justifica.**
- T3(b) dice que una ley cierta cierra con probabilidad 1. El programa pone un tope de 4 ecos. Desde d = 1, la probabilidad por contexto es q + (1−q)q², con q = 1−ε:

| ruido | un fallo | 10 contextos fallados | 22 contextos fallados |
|---|---|---|---|
| 0,1 | 0,981 | 0,83 | 0,66 |
| 0,15 | 0,958 | 0,65 | 0,39 |
| 0,2 | 0,928 | 0,47 | 0,19 |
| 0,3 | 0,847 | 0,19 | 0,03 |

 La regla «D > 0 tras el tope: seguir inventando» da falsas alarmas a menudo aunque la ley sea perfecta.
- El corolario habla de *los mismos datos*. La sección 5 manda no pasar los ecos a `ajusta`. Entonces D = 0 se calcula con unos datos y la ley se eligió con otros. El corolario sigue descartando las leyes más largas con los datos ampliados, pero nadie ha comprobado las **más cortas** con esos datos. «Es la mejor con esos datos» (sección 3) no se sigue.
- En `v.py` los ecos sí entran en el ajuste. Las tablas del lenguaje pequeño miden un diseño distinto del que se recomienda.

**4. C1 es falsa, con el propio modelo del documento** (excepción fija, a = 0, o ruido ε).
Contexto A: g salió 1 vez y la contraria 3 (déficit 2). No puede ser excepción fija, porque g ya salió. Contexto B: 0 y 1 (déficit 1), y puede serlo. C1 manda repetir B. Miradas medias hasta cerrar uno, con ε = 0,1 (programación dinámica cortada a 22 miradas):

| probabilidad previa de excepción | repetir A | menor déficit |
|---|---|---|
| 0,1 | 2,50 | 2,49 |
| 0,3 | **2,50** | 3,17 |
| 0,5 | **2,50** | 3,41 |

 El déficit solo no basta: importa si g ha salido alguna vez.

**5. C2 no dice nada nuevo.** Con un número finito de contextos y una parte de preguntas al azar, cada uno se acaba viendo muchas veces y cierra: es trivial. Si hay tantos contextos que casi no se repiten, es falsa: una de cada cuatro preguntas cae en un contexto nuevo y, según el propio T3(b), el déficit crece como εn/4.

**6. La medida principal mezcla dos efectos.** «Pasar de 15 a 4» junta el suelo y el eco. Con 120 observaciones, el suelo solo, sin repetir nada a propósito, baja de 15,5 a **5,9**. El eco baja de 5,9 a **4,0**. El suelo es lo que el documento reconoce como conocido. Y 5,9 ya cabe en las 6 fichas abiertas. Con ruido 0,2 el eco pesa más: 8,3 a 5,0. Además el ruido se daba conocido, y T2 lo necesita para calcular Λ cuando D > 0.

**7. Dos frases contradicen sus propios números.**
- «El cierre comprado deprisa se equivoca algo más que el que llega solo». Solo es cierto frente a «discrepa» (0 de 159). Frente a preguntar al azar es al revés: 19 de 206 (9 %) con eco, 32 de 112 (29 %) al azar.
- «Cada ficha multiplica las leyes por entre 2 y 14». Con 8, 8, 85, 197, 1.176 y 4.536 los factores son 1; 10,6; 2,3; 6,0 y 3,9.

**8. El «acierto» del núcleo real no es acierto en ese mundo.** En las excepciones fijas, `nuc.py` compara con la ley base *sin* las excepciones. Repetí las tres semillas (cambian algo, porque el núcleo va por tiempo):

| semilla | coincide con la ley base | acierta en el mundo | acierto de la ley base en el mundo |
|---|---|---|---|
| 0 | 0,92 | 0,89 | 0,88 |
| 1 | 0,73 | 0,73 | 0,85 |
| 2 | 0,86 | 0,85 | 0,86 |

 En la semilla 0 la ley «con defecto» predice el mundo un poco mejor que la «cierta». Que el núcleo diga «fiable» con fallos sí se mantiene.

## 2. Palabras más grandes que su contenido

- **«Saber cuándo ninguna ley más larga puede ganar»**: es cierto para los datos ya vistos, y casi inmediato (si g ya da la salida más vista en todas partes, nadie falla menos). No habla de los datos siguientes: con uno más, D puede volver a ser 1.
- **«Todo método abre todas las de precio < M* − Λ»**: solo para métodos que no saben nada de las leyes sin abrir. T4 descarta familias enteras sin abrirlas, o sea, usa justo ese saber. No hay contradicción, pero la cota de T2 no limita a un buscador que use T4.
- **«Unión»**: une dos notas. Quince quedan fuera por confesión propia, y 44, 51, 35, 56 y 63 entran como comentario.
- El documento avisa bien de casi todo lo demás: cierre no es verdad, no mejora el acierto, son 9 pasadas.

## 3. Novedad

- Suelo, A*, Wald, ruina del jugador y error puro: conocidos, y el documento lo dice. La prueba de falta de ajuste con réplicas es de manual ([Penn State](https://online.stat.psu.edu/stat462/node/113)).
- Falta citar una familia cercana: **repetir etiquetas ruidosas eligiendo cuáles** ([Ipeirotis, Provost, Sheng y Wang](https://archive.nyu.edu/bitstream/2451/29799/2/CeDER-10-03.pdf)), que ya estudia cuándo compensa repetir.
- Lo que no he visto publicado es usar D = 0 para parar una búsqueda de leyes por longitud y ponerle el precio D₀/(1−2ε). Hice dos búsquedas y solo miré resúmenes: «no visto» no es «inédito». Es una combinación corta de piezas conocidas.

## 4. Lo que queda en pie

1. T1 con recuentos no elegidos según las salidas; T2 para búsqueda a ciegas; T3 (a), (b) sin tope, (c) y (d); T4. Repasados a mano, sin fallo.
2. El corolario, para leyes de precio igual o mayor y con los datos con que se calcula D.
3. La separación entre azar y excepciones fijas al repetir fallos. Viene de la 54 y es lo más útil.

## 5. Arreglos

1. Llamar a D = 0 «sin pruebas en contra», no «cerrada».
2. Sustituir el tope fijo por una prueba conjunta: comparar cuántos ecos devuelven la razón a g con lo que daría el azar (el intervalo de la 54). Así un solo contexto rebelde no obliga a seguir.
3. Al llegar a D = 0, volver a puntuar con los ecos incluidos las leyes **más cortas** ya abiertas.
4. Repetir primero los contextos donde g nunca ha salido si se buscan excepciones, y aquellos donde ya salió si se quiere cerrar barato.
5. En el experimento de la sección 9, añadir una cuarta versión: **suelo sin ecos**. Sin ella no se sabrá si el eco aporta algo. Medir el acierto contra el mundo, no contra la ley base.

## 6. Repetir

`/private/tmp/claude-501/s/366774785156/scratchpad/union_refuta/` (temporal): `a.py` (tope, empates y C1) y `n.py` (acierto real del núcleo).
