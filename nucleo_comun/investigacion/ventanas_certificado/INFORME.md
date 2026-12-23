# Descubrir frente a certificar: enunciado general y sus límites (23-12-2026)

## Respuesta
1. **El teorema de XLIV no depende de los intervalos ni de las preguntas «¿hay algún uno?».** Vale para cualquier problema finito con preguntas repetibles y hasta f respuestas falsas. El sobrecoste relativo de descubrir frente a certificar baja como 1/(f+1). Multiplicado por f+1, acaba siendo **periódico** en f, no siempre constante. [DEMOSTRADO]
2. **La forma literal, «una constante dividida por f+1», es falsa en general.** Hay un contraejemplo de 4 estados y 3 preguntas. Es cierta si el certificado entero mínimo coincide con el fraccionario, y eso ocurre en XLIV. [DEMOSTRADO]
3. **«Menos del 5 % es imposible con 128 posiciones y dos fallos» es correcto y se queda corto.** Hay una prueba a mano de media página (sección 4). Con cálculo exacto, el mínimo con dos fallos sube del 12,92 % al **14,02 %**, y la imposibilidad del 5 % pasa de f ≤ 6 a **f ≤ 7**. [DEMOSTRADO, la segunda parte con ayuda de cálculo]
4. **No es una barrera para todo.** Con la estrategia de XLIV, el 5 % se puede prometer desde f = 22. De f = 8 a 21 no se sabe. No hay una constante válida para todos los problemas: puede ser cero o tan grande como se quiera.
5. **Qué significa.** Se compara con alguien que ya conoce la respuesta. No dice que no se pueda ahorrar frente a otro método, ni en promedio con datos favorables.

«Teorema general» se ha entendido como el «teorema central» de XLIV. En la sección 6 se relaciona con los otros dos resultados generales: ventanas y Q_f = C_(f+1) + f.

## 1. Modelo
- X es un conjunto finito de estados y F(x) lo que hay que averiguar, con F no constante. Q es un conjunto finito de preguntas; cada una tiene una respuesta verdadera q(x), cuesta 1 y se puede repetir.
- El estado no cambia. Como mucho f respuestas son falsas, elegidas por un adversario. d = f+1.
- Dos estados con F distinta se diferencian en alguna pregunta. Los estados que responden igual a todo se funden en uno.
- La política acierta siempre. Puede sortear; el adversario fija x antes del sorteo. Se cuenta el coste **limpio**, el de la ejecución sin fallos.
- Una pregunta *separa* x de y si q(x) ≠ q(y). C_d(x) es el menor número de preguntas, con repetición, que separa x al menos d veces de cada y con F(y) ≠ F(x). C = C_1.
- C*(x) es lo mismo con cantidades fraccionarias y d = 1. Su dual: pesos u_y ≥ 0 con suma máxima, tales que ninguna pregunta separa de x un peso mayor que 1. Llamamos u(q) al peso que separa q.

R_d es el mejor peor cociente E[coste]/C_d(x).

**Lema 0.** Una transcripción limpia de x permite parar si y solo si separa x al menos d veces de cada y con F distinta. [DEMOSTRADO]
*Prueba.* Si y se separa como mucho f veces, y explica lo visto con esas mentiras. Si todos se separan d veces, ninguno lo explica. ∎

## 2. Teorema 1: fórmula exacta
Un árbol *reducido* solo hace preguntas que dividen a los estados aún posibles sin fallos y termina en conjuntos S donde F es constante. H es la ruta hasta S. K_d(S,H) es el menor número de preguntas, constantes en S, que hay que añadir a H para cumplir el Lema 0 (infinito si no se puede).

> **Teorema 1.** El coste limpio óptimo es el del juego finito en que se sortea un árbol reducido y se paga |H| + K_d(S,H). [DEMOSTRADO]

*Prueba.*
- *Nadie paga menos.* Se fija el sorteo y se siguen las ejecuciones limpias. Sean H las preguntas que dividieron a los candidatos y S los que quedan. Las demás preguntas eran constantes en S. Por el Lema 0, el total es al menos |H| + K_d(S,H).
- *Se alcanza.* Se recorre el árbol y se completa. Si lo recibido coincide con la transcripción limpia de algún candidato, el Lema 0 da la respuesta correcta. Si no, ha habido una mentira: se repite cada pregunta 2f+1 veces y se decide por mayoría. Ese gasto no ocurre en la ejecución limpia.
- Cada pregunta divide de verdad, así que hay un número finito de árboles y el juego tiene valor. ∎

Con costes positivos distintos por pregunta, la prueba es la misma sumando costes.

## 3. Teorema 2: qué pasa al aumentar los fallos
Sea A_d el valor del juego con pago (coste − d·C*(x))/C*(x).

> **Teorema 2.** En todo problema del modelo [DEMOSTRADO]:
> - (a) 0 ≤ A_d ≤ D para todo d, con D una constante del problema. Además R_d − 1 = O(1/d).
> - (b) Si hay que identificar x (F(x) = x), A_d es exactamente periódico en d desde cierto punto.
> - (c) Si hay que identificar x y C(x) = C*(x) para todo x, entonces C_d = dC, R_d = 1 + A_d/d y A_d no crece y **acaba constante**. Es la estabilización de XLIV.
> - (d) Para F cualquiera, A_d se acerca a una función periódica con error O(1/d), y d(R_d − 1) también.

*Prueba.*

**Cota inferior.** H más lo añadido separa d veces, luego |H| + K_d ≥ d·C*(x). Por eso A_d ≥ 0.

**Hojas con un solo estado.** El programa fraccionario tiene solución racional. Hay, pues, un p con C_p(x) = p·C*(x). Añadir ese plan sube de d a d+p, así que K_(d+p) ≤ K_d + p·C*(x). La cantidad a_d = K_d − d·C*(x):
- no crece al avanzar de p en p;
- nunca baja de −|H|;
- solo toma valores múltiplos de 1/p.

Por tanto acaba constante en cada clase de d módulo p.

**(b)** Si hay que identificar x, todas las hojas son de un estado. Hay un número finito de árboles y estados, luego la matriz del juego acaba siendo periódica, y su valor también. El periodo divide al mínimo común múltiplo de los p.

**(a)** Se toma un árbol que identifica x del todo. Completar cuesta como mucho C_d(x) ≤ d·C*(x) + constante, porque redondear hacia arriba una solución fraccionaria suma como mucho |Q|. Los pagos quedan acotados. Al dividir por C_d(x) ≥ d sale O(1/d).

**(c)** Aquí p = 1. De d·C* ≤ C_d ≤ d·C sale C_d = dC. La matriz no crece con d y acaba constante.

**(d)** En una hoja S con varios estados, el pago queda acotado o crece como una constante por d. Hay árboles con todos los pagos acotados: los que identifican x. En una mezcla óptima, los demás pesan en total O(1/d), porque el valor está acotado. Pasar ese peso a un árbol acotado cambia el valor en O(1/d). Entre los árboles acotados vale el argumento de (b). Con C_d en lugar de d·C*, la diferencia entre ambos es acotada y también acaba periódica. ∎

### Contraejemplo a «siempre constante»
Estados 0, 1, 2, 3. Tres preguntas: «¿está en {1,2}?», «¿en {1,3}?», «¿en {2,3}?». Cada par de estados lo separan exactamente dos de las tres. Si se hacen a, b y c veces, cada suma de dos debe llegar a d. Luego C_d = ⌈3d/2⌉ y C* = 3/2, mientras que C = 2.

Sirve la misma lista para todos los estados, así que R_d = 1. Pero A_d vale **1/3 si d es impar y 0 si es par**, para siempre. Dividir por d·C, como hace XLIV, daría cocientes menores que 1. [DEMOSTRADO]

### Cuándo se puede prometer un ε
En el caso (c), A_d/d no crece. Hay, pues, un umbral exacto: la promesa «como mucho ε de más» es posible desde un cierto d y nunca antes. Ese d está entre A_∞/ε y A_1/ε, redondeados hacia arriba. [DEMOSTRADO]

### No hay constante universal
- **Puede ser cero.** A_d = 0 si y solo si existe un árbol cuyo coste es d·C*(x) para todo x. Es así porque los pagos no son negativos.
- **Puede ser enorme.** Un único objeto en una de n cajas, mirando una caja cada vez: C_d = d y **A_d = (n−2)(n+1)/(2n)** para todo d. *Prueba.* Encontrarlo en el intento t ≤ n−1 deja t−1 lecturas sobrantes, porque alguna caja sigue sin mirar. Si queda la última caja, sobran n−2: las n−1 respuestas «no» ya descartan una vez cada alternativa. Todos los árboles son iguales salvo el orden, y el orden al azar iguala la media. ∎ Bajar del 5 % exige unas 10·n repeticiones. [DEMOSTRADO]

## 4. Teorema 3: el desperdicio, y la prueba a mano del 5 %
> **Teorema 3.** Sea u una solución dual para x. Toda transcripción limpia G con la que se pueda parar cumple |G| ≥ d·Σu + Σ_(q en G) (1 − u(q)). Con u óptima, el exceso sobre d·C*(x) es al menos el **desperdicio** Σ(1 − u(q)), para todo d ≥ 1. [DEMOSTRADO]

*Prueba.* |G| = Σ(1 − u(q)) + Σu(q). La segunda suma es Σ_y u_y·(veces que G separa x de y) ≥ d·Σu. Cada término del desperdicio es ≥ 0. ∎

En XLIV, u marca cada uno y, en cada racha de ceros, posiciones a distancia de al menos B. Si la racha no pasa de B, marca una sola posición, la que se quiera. Desperdician todo su coste:
- un «sí» sobre dos o más unos;
- un «no» que no cubre la marca.

> **Corolario (a mano).** Con preguntas de anchura máxima B ≥ 2 sobre n ≥ 2 posiciones y t = ⌊(n+1)/3⌋, para todo f ≥ 0:
>
> R − 1 ≥ t / ((2n − t)(f+1)).
>
> Con n = 128 es 43/213/(f+1): **6,73 % con dos fallos y 5,05 % con tres**. [DEMOSTRADO]

*Prueba.*
1. Se ponen t parejas separadas por unos; lo que sobra también son unos. Cada pareja es 00 o 11 a cara o cruz.
2. Toda pregunta que toca un separador recibe «sí», valga lo que valga la pareja. Las que caben en una pareja no tocan otra.
3. Se fijan el sorteo de la política y las demás parejas. Hasta la primera pregunta interna a una pareja, el historial es el mismo con 00 y con 11, así que esa pregunta es la misma. Existe, porque hay que distinguir los cuatro valores posibles de la pareja.
4. Si pregunta por las dos posiciones, con 11 el «sí» contiene dos unos: se desperdicia 1. Si pregunta por una sola, con 00 se marca la otra posición: se desperdicia 1. En media, al menos 1/2 por pareja.
5. El certificado medio es 3/2 por pareja más uno por cada una de las n−2t posiciones restantes: n − t/2.
6. El exceso medio es al menos t/2 y el certificado medio con fallos es d(n − t/2). El peor cociente no es menor que el cociente de las medias. ∎

**Consecuencia.** El límite aparece incluso *en promedio* para esa población concreta (parejas iguales entre unos).

### Cota mejor, con cálculo exacto
Se usa el mismo argumento con bloques de k posiciones y un reparto de casos más dañino. El exceso estable en un bloque es: número de «sí» con dos o más unos + en cada racha de ceros, (número de «no») − (veces que se cubrió la posición menos cubierta). Es el máximo desperdicio al elegir la marca. Los bloques se suman porque una pregunta interna solo pertenece a uno y los separadores gastan preguntas propias.

El valor «con separador» divide por E[C]+1, que es lo correcto al pegar bloques. XLIV pegaba repartos óptimos para el bloque suelto.

| k | valor suelto | en XLIV | valor con separador |
|---:|---:|---:|---:|
| 2 | 1/3 | igual | 1/5 |
| 3 | 3/8 | igual | 1/4 |
| 4 | 9/20 | igual | 9/29 |
| 5 | 92/189 | igual | 7/20 |
| 6 | 8/15 | igual | 53/136 |
| 7 | no calculado | no estaba | 0,420843 |

> **Con B ≥ 7 y n = 128:** R − 1 ≥ 0,4208/(f+1), con 16 bloques de 7 y 16 separadores. [DEMOSTRADO con ayuda de cálculo]

Los mínimos nuevos están redondeados hacia abajo.

| Fallos | Mínimo XLIV | Mínimo nuevo | Máximo de XLIV |
|---:|---:|---:|---:|
| 1 | 19,52 % | 21,04 % | 58,00 % |
| 2 | 12,92 % | **14,02 %** | 37,50 % |
| 3 | 9,69 % | 10,52 % | 28,13 % |
| 7 | 4,85 % | **5,26 %** | 14,07 % |
| 8 | 4,31 % | 4,67 % | 12,50 % |

Sin fallos sigue siendo mejor la cota de XLIV (R ≥ 2,2756). Su estrategia da 9/(8(f+1)) desde f = 2, así que garantiza el 5 % desde f = 22 (4,89 %). No he repetido esa cota superior.

## 5. Relación con certificados y árboles de decisión
- Si las preguntas leen bits, C_1 es la complejidad de certificado y C* la **fraccionaria**, igual a la sensibilidad por bloques fraccionaria. [CONOCIDO: aparece en [Relations between monotone complexity measures](https://arxiv.org/pdf/2406.07859), visto solo en el buscador]
- Aquí C* tiene una lectura directa: es el coste **por fallo tolerado**, porque C_d/d tiende a C*. [DEMOSTRADO] Repetir d veces el certificado normal puede ser un derroche. Con tres unos y umbral dos bastan ⌈3d/2⌉ lecturas en vez de 2d.
- Que el óptimo de un programa entero acabe siendo lineal más periódico al crecer su lado derecho es [CONOCIDO] desde Gomory ([artículo que lo generaliza](https://arxiv.org/pdf/2011.01067), visto solo en el buscador). La parte de hojas del Teorema 2 es un caso suyo con prueba corta. El paso al juego es sencillo. No lo presento como gran novedad.
- Comparar cada entrada con su certificado es la «complejidad de instancia» de [Grossman, Komargodski y Naor](https://eccc.weizmann.ac.il/report/2019/113/download) (visto en el buscador) y [Liu y Mande](https://arxiv.org/abs/2309.15026) (leído un resumen automático de la página). Ellos no tratan fallos en lo que he visto.
- Árboles con un número total de mentiras: [Kenyon y Yao, 1990](https://www.cs.princeton.edu/research/techreps/TR-263-90) (visto en el buscador).
- No he encontrado el Teorema 2 ni el 3 escritos así. Han sido cinco búsquedas: no prueba que sean nuevos.

## 6. Encaje con los otros resultados de Interacciones
- **Q_f = C_(f+1) + f** (cada pregunta lee un subconjunto de canales libres). El certificado es el mismo para todos los estados, luego una lista fija óptima ya certifica y el sobrecoste limpio es **cero** para todo f. El sumando f viene de fallos reales, que aquí no se cuentan. [DEMOSTRADO]
- **Ventanas.** Es el Teorema 1 con f = 0, F = decisiones de las ventanas, sin sorteo y midiendo la diferencia en vez del cociente. G(n) no se deduce de lo de aquí. Con fallos, su certificado deja de ser d·C (ejemplo ⌈3d/2⌉), así que no se puede copiar G(n) cambiando C por d·C.
- **Qué separa los casos.** Con preguntas que leen valores de canales libres, nada se desperdicia. Con «¿hay algún uno?», una respuesta útil para buscar puede no servir para certificar.

## 7. Uso para el motor
- **Contabilidad:** coste = d·C* + desperdicio + redondeo. Las partes se pueden medir por separado en cada ejecución. [DEDUCIDO]
- **Regla de diseño:** entre preguntas parecidas, elegir la que menos desperdicie en los casos probables. No está probada con datos. [CONJETURA]
- **Promesas:** no prometer un porcentaje sobre el certificado para cualquier entrada. Prometer frente a un rival concreto, o en promedio sobre una población fijada antes.
- No implica nada sobre compresión de modelos.

## 8. Comprobaciones [MEDIDO]
- `juego.cpp` y `juego.py`: valores exactos de los bloques. Coinciden con los de XLIV para 2–6; los de 5 y 6 no se habían repetido. Guardar solo lo que importa del historial reduce los estados de k = 6 de 23,5 millones a 13.162. Los pesos de las cotas son enteros y la cota se calcula con enteros.
- `contraste.py`: segundo método, con historial completo. Da la misma fracción para k = 3, 4 y 5. **k = 7 solo tiene un método.**
- `general.py`: 40 problemas al azar de 4 estados, d de 1 a 26. Los 40 salen periódicos desde d = 1 (38 con periodo 1 y 2 con periodo 2), y ninguno contradice (c). Confirma el contraejemplo y la fórmula de las cajas para n = 3 y 4. Son casos muy pequeños.
- `bloque128.py`: composición de los bloques y tabla de 128.
- Para repetir: `clang++ -O2 -std=c++17 -shared -fPIC juego.cpp -o juego.so` y después `juego.py k g segundos`.

## 9. Abierto
1. Valor exacto con 128 posiciones: con dos fallos está entre 14,02 % y 37,50 %. Bloques de 8 o más subirían el mínimo; no se han calculado por la batería.
2. Si se puede prometer el 5 % con f de 8 a 21.
3. Desde qué d empieza el periodo en general. El Teorema 2 dice que existe, no cuándo.
4. Si en (d) la periodicidad es exacta para F cualquiera; aquí solo se prueba en el límite.
5. Segundo método para k = 7 y lectura por un matemático de fuera.
6. Coste cuando los fallos ocurren de verdad: todo lo anterior es coste limpio.
