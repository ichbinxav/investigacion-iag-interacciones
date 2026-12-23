# Aprender qué información sobra también cuesta

## Respuesta

**Compensa cuando se admite algún fallo sin ver y habrá usos suficientes.** Una regla que lee menos solo se puede vigilar pagando, de vez en cuando, la lectura completa. Para prometer con confianza 1−δ «no habrá más de m fallos sin detectar», hay que vigilar una fracción de usos

> **f = 1 − δ^(1/(m+1))**, aproximadamente 3/(m+1) con confianza del 95 %.

Con esa fracción **basta** para cualquier orden de casos, aunque el entorno cambie (teorema 1). Con menos **no se puede**, salvo un ajuste exacto cuando hay pocos usos (teorema 2).

| Fallos sin ver admitidos (m) | 0 | 1 | 4 | 10 | 58 | 100 | 298 | 1.000 |
|---|---|---|---|---|---|---|---|---|
| Usos que hay que vigilar (δ = 5 %) | 95 % | 77,6 % | 45,1 % | 23,8 % | 4,95 % | 2,9 % | 1,0 % | 0,3 % |

- **Límite claro:** «cero fallos en toda la vida, con 95 % de seguridad» obliga a vigilar el 95 % de los usos. Aprendiendo de ejemplos eso no ahorra casi nada. Solo lo evita una demostración de que la información sobra, o una hipótesis más fuerte.
- **Inversión óptima si cada fallo tiene un precio D:** la vigilancia total crece con la raíz del número de usos H, y la pérdida frente a quien ya lo sabía todo es como mucho 2·√(H·(s+a)·D·k). Ningún método baja de ese orden √H (teoremas 3 y 4).
- **En la prueba con datos reales perdimos.** En imágenes de dígitos, vigilar siempre ahorró el 29,4 % de las lecturas; aprender al principio y desplegar, el 35,0 %. Si nada cambia, gana lo segundo. Lo nuestro aporta garantía cuando algo cambia.
- **Novedad: poca.** La raíz de H ya se conoce («apple tasting», 2000), y el teorema 1 es de la familia del muestreo de aceptación.

## 1. Planteamiento

Llegan H usos. Todo se mide en **una sola unidad aditiva** (lecturas, bits, euros o julios medidos):

- La referencia completa cuesta 1 y se toma como verdad.
- La regla corta ahorra s por uso.
- **Vigilar** un uso es resolverlo con la referencia y ver, de paso, si la regla habría fallado. Cuesta 1+a; a es lo que añade la comparación.
- Un **fallo sin ver** es un uso no vigilado en que la regla contesta mal.
- El fallo no se nota solo. Si se nota gratis, sobra casi toda la vigilancia.
- Cada caso puede depender del pasado, pero no de la moneda que decide si ese caso se vigila.

Una observación útil: el coste de la regla se ve gratis en cada uso; el error, no. Por eso lo caro de aprender es el riesgo.

## 2. Teorema 1: con esto basta (DEMOSTRADO; riesgo δ, sin suponer reparto de los casos)

**Regla.** Vigila cada uso con probabilidad f, con monedas independientes. En la C-ésima detección, vuelve para siempre a la referencia. Entre detecciones puede cambiarse de regla corta.

**Afirmación.** Para todo H, P(más de m fallos sin ver) ≤ P(Bin(m+C, f) ≤ C−1). Con C = 1 es (1−f)^(m+1).

**Demostración.**
1. Numera los usos en que falla la regla que está activa: fallo 1, fallo 2, etc. La moneda de cada uno es independiente de todo lo anterior, así que las monedas de los fallos sucesivos son Bernoulli(f) independientes. Si hay menos de m+C fallos, se completa la lista con monedas imaginarias.
2. Supón que hay más de m sin ver. Cuando ocurre el número m+1 se han detectado C−1 como mucho, porque con C se habría parado.
3. Si entre los primeros m+C fallos hubiera C o más vigilados, la C-ésima detección llegaría con m+C−C = m sin ver como máximo, y ahí se para. Contradicción.
4. Luego entre los primeros m+C hay C−1 vigilados o menos. Esa probabilidad es la binomial. ∎

Coste medio de vigilar: como mucho f·H·(s+a) frente a usar siempre la regla corta. Ahorro neto con una regla que no falla: **s − f(s+a)**. Es positivo si y solo si f < s/(s+a).

## 3. Teorema 2: con menos no se puede (DEMOSTRADO; exacto en vigilancia media)

**Hipótesis.** El método no sabe nada previo sobre dónde fallará la regla. Debe cumplir P(más de m sin ver) ≤ δ para toda sucesión de fallos, con m < H. Se cuenta la media de usos resueltos con la referencia cuando la regla nunca falla.

**Afirmación.** Sea g(j) = C(H−j, m+1)/C(H, m+1). El mínimo es el punto donde la interpolación lineal de g vale δ. Para m fijo y H grande, tiende a H·(1 − δ^(1/(m+1))).

**Demostración.**
1. Mientras no detecta nada, el método ve lo mismo que si la regla fuera perfecta. Sea S el conjunto que vigilaría en ese mundo.
2. Pon exactamente m+1 fallos en un conjunto T. Si S no toca T, hay m+1 fallos sin ver. Por tanto P(S∩T = ∅) ≤ δ para todo T.
3. Haz la media sobre todos los T de tamaño m+1: E[g(|S|)] ≤ δ.
4. g es convexa y decreciente. Su interpolación lineal ḡ cumple ḡ(E|S|) ≤ E[g(|S|)] ≤ δ, y eso acota E|S| por debajo.
5. Se alcanza: elige al azar uno de los dos tamaños enteros vecinos, vigila un subconjunto uniforme de ese tamaño y para en la primera detección. Con m+1 fallos o más, los m+1 primeros quedan todos sin ver con probabilidad ḡ = δ. ∎

**Casos pequeños (MEDIDO).** Un programa lineal sobre todos los subconjuntos, sin suponer simetría, da lo mismo que la fórmula en los 9 casos con H = 4, 6, 8 y m = 0, 1, 2. Por ejemplo, H = 4 y m = 0 da 3,8 vigilados de 4.

**Qué no dice.** Es minimalidad de la *vigilancia*. No demuestra que la regla corta lea lo mínimo posible para resolver el problema: ese es otro certificado.

## 4. Cuánto hace falta para un 50 % neto (DEDUCIDO, con δ = 5 %)

De s − f(s+a) ≥ 0,5 sale f ≤ (s−0,5)/(s+a). Si la regla ahorra el 60 % bruto:

| Coste extra de comparar | Vigilancia máxima | Fallos sin ver que hay que admitir |
|---|---|---|
| a = 0 | 16,7 % | 16 |
| a = 0,1 | 14,3 % | 19 |

Son fallos en toda la vida del despliegue, sean mil usos o un millón. Por eso los volúmenes grandes salen baratos y los pequeños, no. Si la regla ahorra menos del 50 % bruto, no hay forma de llegar.

El 5 % fijo que hoy audita el núcleo equivale, volviendo a la referencia al primer fallo, a prometer «no más de 58 sin ver». Bajar al 1 % equivale a 298. En votos esa auditoría cuesta unos 4,6 puntos de ahorro; con el 1 % serían cerca de 0,9 (DEDUCIDO, no probado).

## 5. Inversión óptima cuando cada fallo cuesta D

D es el coste neto de un fallo sin ver, en la misma unidad. Hay K reglas candidatas **fijadas antes**, y cada vigilancia dice cuáles habrían fallado. Se usa la viva que más ahorra y se elimina la que falle en una vigilancia. La referencia cierra la lista con ahorro 0. Sea k el número de candidatas que ahorran más que la mejor que nunca falla.

**Teorema 3 (DEMOSTRADO).** La pérdida media frente a la mejor regla que nunca falla, con ahorro s, es como mucho f·H·(s+a) + D·k·(1/f − 1). Con **f\* = √(D·k/(H·(s+a)))** queda por debajo de **2·√(H·(s+a)·D·k)**. Si f\* ≥ 1, no se usa la regla.

*Demostración.*
1. La mejor regla que nunca falla no se elimina, así que la activa ahorra siempre s o más. Cada uso vigilado pierde s+a como mucho.
2. En cada uso, dado el pasado, un fallo se ve con probabilidad f y no se ve con 1−f. Sumando: E[sin ver] = ((1−f)/f)·E[vistos].
3. Cada fallo visto elimina una de las k reglas anteriores: E[vistos] ≤ k. Se suma y se minimiza en f. ∎

**Sin conocer H (DEMOSTRADO).** Con f_t = min(1, √(c/t)) y c = D·k/(2(s+a)), la cota pasa a 2√2·√(H·(s+a)·D·k). Como f_t decrece, E[sin ver] ≤ (1/f_H)·k, y la suma de las f_t no pasa de 2√(cH). No saber cuánto durará el producto cuesta un factor √2 en la cota.

**Teorema 4 (DEMOSTRADO).** Con una sola candidata, que puede estropearse para siempre en un momento desconocido, y comparando con quien sabe cuándo ocurre, todo método pierde en algún caso al menos **min(¼·√(s·D·H), s·H/2, D·H/2)**.

*Demostración.*
1. Mundo 0: la regla nunca falla. Sea U la media de usos resueltos con la referencia; cada uno pierde s o más.
2. Si U > H/2, la pérdida pasa de sH/2. Si no, parte los usos en B = max(1, ⌈2U⌉) bloques de longitud L = ⌊H/B⌋ ≥ H/(2B). En algún bloque la media de usos con referencia es ≤ U/B ≤ 1/2.
3. Mundo b: la regla falla desde el inicio de ese bloque. Hasta la primera vigilancia dentro del bloque, todo se ve igual que en el mundo 0. Con probabilidad de al menos 1/2 no hay ninguna y se pierde D·L.
4. Si U < 1/2, B = 1 y la pérdida es ≥ DH/2. Si no, B ≤ 4U y la pérdida es ≥ DH/(16U). El máximo de sU y DH/(16U) es al menos su media geométrica, ¼√(sDH). ∎

En ese mismo mundo el teorema 3 vale con k = 1, porque tras detectar el fallo se usa la referencia. El hueco entre las dos cotas es un factor 8·√(1+a/s).

**Cuándo compensa (DEDUCIDO del teorema 3).** Sea F el coste fijo de diseñar y ajustar la regla, y A = (s+a)·D·k. Compensa con garantía si

> √H > (√A + √(A + s·F)) / s.   Sin coste fijo: **H > 4·(s+a)·D·k/s²**.

Con s = 0,5, a = 0,1, D = 50 y k = 1 son 480 usos. Es condición suficiente, no el umbral exacto. Si muchos aparatos comparten regla y comparación, H es el total de la flota: conviene aprender una vez para todos.

## 6. Pruebas

El criterio se escribió antes, en `CRITERIO.txt`. Una sola ejecución de 9 segundos; cifras en `resultado.json`.

| Prueba | Resultado (MEDIDO) | ¿Cumple? |
|---|---|---|
| Promesa del teorema 1: 12 combinaciones, 4 patrones de fallo, 2.000 repeticiones | Se incumple entre el 4,3 % y el 6,0 % de las veces; objetivo 5 %, margen de azar hasta 6,5 % | Sí |
| Mínimo del teorema 2 | 9 de 9 iguales | Sí |
| Cota del teorema 3: 24 escenarios sintéticos | 21 medias bajo la cota; 3 la pasan un 1,1 % como mucho | **No**, según lo escrito |
| Vigilancia óptima frente a fija del 1 % y del 5 % | Pierde menos en 23 de 24 frente a cada una | Informativo |
| Dígitos, 719 imágenes de examen: promesa de 14 fallos sin ver | 0 de 300 órdenes la incumplen | Sí |
| Dígitos: ahorro neto de lecturas frente al rival | 29,4 % frente a 35,0 % | **No: perdemos** |

- **Las tres medias por encima de la cota:** el valor exacto de la fórmula queda por debajo y la diferencia cabe en el ruido de 400 repeticiones. El criterio debió incluir margen de azar.
- **Por qué perdemos en dígitos (DEDUCIDO):** la regla elegida fallaba en 6 de 719 imágenes. Al primer fallo visto se abandona y el resto se lee entero: en el 5 % peor de los órdenes el ahorro es del 2,3 % o menos. El rival usa las primeras vigilancias para descartar de golpe todos los umbrales malos.
- **Límites de esta prueba:** los 300 órdenes salen de un único reparto de datos. Son lecturas de píxel, no energía ni tiempo.

## 7. Intentos de romperlo

- **El entorno cambia después de aprender.** «Vigilar al principio y desplegar» queda sin garantía: si la regla se estropea después, los fallos no tienen tope. El teorema 1 sí aguanta (patrón «cambio a mitad»: 4,3–6,0 %).
- **La regla falla poco, pero falla.** Con m = 100 y un fallo por mil, la vigilancia la retira tras unos 34.000 usos de media, aunque sea aceptable. Admitir C = 3 detecciones lo alivia y sube la vigilancia del 2,9 % al 6,0 %.
- **Quien causa los fallos ve la moneda.** La garantía se rompe. La elección debe ser impredecible.
- **La referencia se equivoca.** Solo se certifica coincidir con ella, no acertar.
- **Fallos que duelen distinto.** El teorema 1 los cuenta, no los pesa. Si uno puede ser gravísimo, m = 0 y no hay ahorro por esta vía.
- **Una señal dice dónde es probable fallar.** Subir ahí la vigilancia mantiene el teorema 1 si nunca baja de f. Bajar de f en el resto exige confiar en la señal.
- **La regla se retoca a mitad.** Es válido si el cambio ocurre antes de lanzar la moneda del uso siguiente y todos los fallos van a la misma cuenta m.

## 8. Qué existe ya

- **CONOCIDO, texto leído en parte:** [Raman y otros, 2310.19064](https://arxiv.org/html/2310.19064v2) describen la conversión de Helmbold y otros (2000): vigilar con probabilidad √(M₋/T) da M₊ + 2√(T·M₋) errores, con cota inferior del mismo orden. Los teoremas 3 y 4 son esa idea con costes s, a y D, más el caso sin conocer H.
- **CONOCIDO, texto leído en parte:** [Selective auditing](https://www.stat.berkeley.edu/~ryantibs/papers/selectaudit.pdf) controla sin hipótesis la *fracción* de errores que escapa y aprovecha señales de confianza. Es el competidor más cercano y probablemente mejor cuando esas señales son buenas. No lo hemos comparado con datos.
- **CONOCIDO, visto solo en el buscador:** el plan de muestreo continuo de Dodge (1943) inspecciona una fracción y vuelve al 100 % al hallar un defecto; [Lieberman (1953)](https://projecteuclid.org/journals/annals-of-mathematical-statistics/volume-24/issue-3/A-Note-on-Dodges-Continuous-Inspection-Plan/10.1214/aoms/1177728988.full) quitó la hipótesis de proceso estable. El [muestreo con cero defectos](https://www.osti.gov/biblio/4267993) usa la misma cuenta combinatoria del teorema 2.
- No hemos encontrado la fórmula f = 1 − δ^(1/(m+1)) con esta doble lectura de suficiencia y mínimo. La búsqueda fue corta: **no se afirma que sea nueva**.

## 9. Para el producto

1. Preguntar primero: usos previstos, fallos sin ver tolerables o precio de cada uno, y coste de comparar. Con eso se calcula **antes de instalar nada** si puede compensar.
2. Si f ≥ s/(s+a), decir que no.
3. Si la suficiencia está demostrada matemáticamente, no hace falta esta vigilancia.
4. Si no, aprender al principio para elegir la regla y vigilar después con f. Es la combinación que sugiere la prueba perdida (CONJETURA: no la hemos medido).

## Abierto

- Medir esa combinación, y compararla con *selective auditing*, en datos nuevos.
- El mínimo exacto con C > 1, y la mejor C para una regla que falla poco.
- Cerrar el factor 8·√(1+a/s) entre las cotas.
- Fallos con gravedad distinta.
- Ningún ahorro de energía está demostrado aquí.
