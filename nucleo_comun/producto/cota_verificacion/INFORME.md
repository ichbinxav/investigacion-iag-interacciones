# ¿Cuándo se puede demostrar que con menos información no se puede? (23-12-2026)

## Respuesta
**Se puede demostrar, pero no siempre, y nunca solo con ejemplos si las lecturas son muy ricas.** La prueba de «con menos no se puede» es siempre la misma pieza: un **gemelo**, es decir, otro caso posible que coincide en todo lo leído y tiene otra respuesta.

1. **Caso por caso, conociendo el sistema: sí.** Un puñado de gemelos basta si cada respuesta se puede cambiar tocando pocas lecturas. Hay una fórmula para el tamaño máximo de esa prueba (Teorema 1).
2. **Con una caja negra y respuestas robustas: intratable.** Para una mayoría de 64 votos unánimes harían falta 1,8·10¹⁸ gemelos. Si se conoce la regla, la misma prueba cabe en una línea. **Lo que abarata la prueba es la estructura, no el ordenador.**
3. **Solo con datos: límite exacto (Teorema 2).** Ningún método, presente o futuro, demuestra que unas lecturas no bastan mejor que esperar a ver un gemelo en la muestra. Con lecturas continuas no se ve nunca. Con 32 bits repartidos por igual hacen falta unos 114.000 casos; con 64 bits, unos 7.400 millones.
4. **Cuando es intratable** se entrega una horquilla: «bastan U, hacen falta al menos L». Si L = U, es el mínimo. Si no, se dice cuánto queda sin saber.

**Para el producto:** «con esto basta» se puede ofrecer de forma general, normalmente con riesgo. «Con menos no se puede» solo se debe prometer con modelo conocido, reglas simples o pocas respuestas posibles por lectura. En cámaras e IA se puede dar un suelo dentro de un modelo declarado, no un mínimo universal.

**Ahorro: no demostrado.** En la prueba con árboles, el camino normal ya era mínimo en el 98-100 % de los casos: solo sobraba un 0,2 % de lecturas. El valor aquí es saber cuándo dejar de buscar, no ahorrar más.

| Certificado | ¿Exacto? | Qué hay que saber | Coste de demostrarlo |
|---|---|---|---|
| Basta, para este caso | Exacto | El sistema y qué casos son posibles | De barato (reglas, árboles) a intratable (redes) |
| Basta, en general | Con riesgo | Casos futuros parecidos a los de prueba | Una muestra de examen |
| No sobra ninguna lectura de este conjunto | Exacto | Lo mismo que en la fila 1 | Un gemelo por lectura |
| No existe otro conjunto más barato | Exacto | Lo mismo que en la fila 1 | Teorema 1: de unos pocos gemelos a una cantidad astronómica |
| Ninguna estrategia más barata, solo con datos | Con riesgo | Nada más que los datos | Teorema 2: imposible si las lecturas casi nunca se repiten |

## 1. Planteamiento
- Un caso es x = (x₁,…,xₙ), dentro de un conjunto D de casos **posibles**. La respuesta es f(x), con un número finito de valores. Leer xᵢ cuesta cᵢ > 0 y la lectura es exacta.
- S **basta para x** si todo y ∈ D que coincide con x en S cumple f(y) = f(x). C(x) es el coste del S más barato que basta.
- **Gemelo de x:** y ∈ D con f(y) ≠ f(x). Su **bloque** es el conjunto de lecturas en que difieren.

**Hecho básico (CONOCIDO).** S basta si y solo si toca todos los bloques. Por eso una lista de gemelos es una prueba de minimalidad: si ningún conjunto de coste menor que L toca todos sus bloques, C(x) ≥ L.

**No sobra ninguna (DEMOSTRADO, elemental).** Si S basta, no se le puede quitar nada si y solo si para cada i ∈ S hay un gemelo que coincide con x en S∖{i}. Son |S| gemelos. Esto **no** excluye que exista otro conjunto más pequeño.

**Aviso.** C(x) es el mínimo de quien ya conoce x. Un lector que va a ciegas puede necesitar mucho más: si hay una sola marca entre n casillas y se pide encontrarla, la prueba es 1 lectura y buscarla cuesta de media cerca de n/2. Un suelo sobre C(x) vale para cualquier lector que acierte siempre, pero puede quedarse muy corto.

## 2. Teorema 1. Cuánto ocupa la prueba [DEMOSTRADO]
**Hipótesis.** n finito y costes positivos. Los bloques mínimos (los que no contienen a otro) tienen como mucho s lecturas. t es el mayor número de lecturas cuyo coste total es menor que L; con costes 1, t = L−1.

> Si C(x) ≥ L, hay una prueba con **como mucho C(s+t, s) gemelos** (número combinatorio). Con costes 1 la cota es exacta: hay casos que los necesitan todos.

*Prueba.*
1. Tocar todos los bloques equivale a tocar los mínimos. Sea F esa familia: tocarla cuesta al menos L.
2. Se quitan bloques de F mientras el coste de tocarlos siga siendo al menos L. Queda F′, de la que ya no se puede quitar ninguno.
3. Para cada B ∈ F′ existe entonces T_B, de coste menor que L, que toca todos los demás. T_B no toca B, porque si no tocaría todo F′. Además |T_B| ≤ t.
4. Las parejas (B, T_B) cumplen B ∩ T_B = ∅ y B′ ∩ T_B ≠ ∅ si B′ ≠ B. La desigualdad de Bollobás da Σ 1/C(|B|+|T_B|, |B|) ≤ 1.
5. Cada sumando es al menos 1/C(s+t, s). Luego |F′| ≤ C(s+t, s).
6. *Es exacta.* Sean n = s+L−1 lecturas sí/no, x todo unos, y la respuesta cambia al haber s ceros o más. Los bloques mínimos son todos los grupos de s lecturas. Si se omite el grupo B, su complemento tiene L−1 lecturas y toca todos los demás. Hacen falta los C(n, s). ∎

**Consecuencia para una caja negra [DEMOSTRADO].** Supongamos que solo se puede preguntar el valor de f en puntos sueltos, sin saber nada más de ella, y se quiere una prueba segura. Entonces el mejor suelo posible es el que dan los gemelos encontrados. *Prueba:* si en todos los puntos no preguntados se cambia la respuesta por f(x), lo visto no cambia, y C pasa a ser justo el coste de tocar los gemelos vistos. ∎ Del mismo modo, demostrar que S **basta** exige preguntar todos los casos posibles que coinciden en S: hasta 2^(n−|S|) con lecturas sí/no.

**Cambio entre esfuerzo y suelo [DEMOSTRADO].** Costes 1. Si todos los bloques de x tienen al menos r lecturas, con m gemelos no se puede demostrar un suelo mayor que ⌊(n/r)·ln m⌋ + 1.
*Prueba:* siempre hay una lectura que toca al menos una fracción r/n de los bloques pendientes. Tras k lecturas elegidas así quedan como mucho m·(1−r/n)^k ≤ m·e^(−rk/n). Con k = ⌊(n/r) ln m⌋+1 quedan menos de uno, o sea, ninguno. ∎

Paradoja útil: **cuanto más robusta es una respuesta, más cara es la prueba por ejemplos de que no sobran lecturas.** Con 64 votos unánimes y cambio de respuesta a partir de 32 ceros, el mínimo es 33:

| Gemelos | Suelo máximo demostrable |
|---:|---:|
| 1.000 | 14 |
| 1.000.000 | 28 |
| 1,8·10¹⁸ | 33 (el mínimo) |
| Ninguno, conociendo la regla | 33: con 32 leídos aún caben 32 ceros |

## 3. Qué hacer cuando es intratable [DEMOSTRADO; ideas CONOCIDAS]
Costes 1. Se eligen bloques mínimos que no compartan lecturas hasta que no quepa otro. Sean L su número y U su unión.

> L ≤ C(x) ≤ |U| ≤ s·L.

*Prueba.* Cada bloque exige una lectura distinta, luego L ≤ C(x). Si U no tocara algún bloque mínimo, ese cabría; luego U basta. Cada bloque tiene como mucho s lecturas. ∎

- El **suelo** L se comprueba con L evaluaciones de f, sin confiar en quien lo calculó.
- El **techo** exige demostrar que no queda ningún gemelo. En redes es la parte difícil; si no se logra, solo se puede dar con riesgo.
- Se puede parar en cualquier momento y entregar lo que haya. El suelo ya hallado sigue siendo válido.
- Con costes distintos, el suelo es la suma del coste menor de cada bloque.

Orden recomendado: regla conocida → bloques sin solape → añadir solo el gemelo que falte y resolver → horquilla → «no se sabe».

## 4. Teorema 2. Lo que los datos no pueden demostrar [DEMOSTRADO]
**Hipótesis.** n casos independientes de una ley P **desconocida**, con lecturas reales o discretas. f puede ser conocida. T es cualquier forma de leer sin azar, fija o adaptativa, y su **recorrido** es todo lo que ve antes de parar. P_T es la probabilidad de que en la muestra haya dos casos con el mismo recorrido y distinta respuesta: un *gemelo observado*. Un método es **válido** al nivel α si, para toda ley en la que alguna estrategia de coste medio ≤ B falla con probabilidad ≤ ε, dice «con B no se puede» con probabilidad ≤ α.

> Si T tiene coste medio ≤ B bajo P, todo método válido dice «con B no se puede» con probabilidad **≤ α + P_T**, aunque sea verdad. Además P_T ≤ (n(n−1)/2)·δ_T, donde δ_T es la probabilidad de que dos casos nuevos sean gemelos.

*Prueba.*
1. Para cada recorrido s se sortea una respuesta g(s) con la probabilidad que tiene bajo P al ver s. Se define P_g: se saca s como en P y después x entre los casos de P con recorrido s y respuesta g(s).
2. Bajo P_g los recorridos tienen la misma ley, luego T cuesta lo mismo. Y T acierta siempre respondiendo g(s). El método válido dice «no se puede» con probabilidad ≤ α para cada g, y también en promedio sobre g.
3. Se construyen a la vez una muestra de P y otra del promedio de los P_g. Se usan los mismos recorridos y g(s) es la respuesta del primer caso de P con recorrido s. Cada caso posterior con ese recorrido se copia si su respuesta es g(s); si no, se vuelve a sacar con respuesta g(s). Las dos muestras tienen la ley correcta.
4. Solo difieren si hay un gemelo observado. Luego las probabilidades de decir «no se puede» difieren como mucho en P_T. La cota final suma sobre las parejas. ∎

**El contraste óptimo para una T fija, con ε = 0.** Decir «no basta» al ver un gemelo no se equivoca nunca y acierta con probabilidad P_T. Nadie supera eso en más de α. Además, la distancia entre los dos mundos es **exactamente** P_T: una muestra con gemelo es imposible en el segundo, y una sin gemelos no es menos probable en él que en P.

**Consecuencias**
- Si un sensor da un valor continuo, δ_T = 0: ningún volumen de datos demuestra que esa sola lectura no basta. Tampoco con ruido continuo.
- Con b bits repartidos por igual y respuesta a cara o cruz dentro de cada valor, δ_T = 2^(−b)/2. Para detectarlo el 80 % de las veces con α = 5 % hacen falta al menos √(3·2^b) casos:

| Bits leídos | 16 | 24 | 32 | 48 | 64 |
|---|---:|---:|---:|---:|---:|
| Casos necesarios, al menos | 444 | 7.100 | 114.000 | 29 millones | 7.400 millones |

- **No contradice** los suelos de «nucleo_limite»: esos son válidos, pero se hunden si cada caso es reconocible. Este teorema extiende el límite de allí a valores que a veces se repiten y a cualquier estrategia, con números.
- Cuatro salidas honradas: (a) conocer f y poder fabricar gemelos **posibles**; (b) una hipótesis de estructura, como que el orden no importa; (c) lecturas gruesas; (d) limitar la promesa a una clase de estrategias y decirlo.

## 5. Pruebas
Criterio previo: «CRITERIO_PREVIO.md». Código y números: «prueba.py», «resultados.json». 11 segundos de cálculo.

| Prueba [MEDIDO] | Resultado |
|---|---|
| Teorema 1 y horquilla, 207 funciones al azar de 5-6 bits | 0 violaciones. Mediana de 3 gemelos, máximo 8 |
| Casos extremos del Teorema 1 | 10, 20 y 35 gemelos, justo la fórmula |
| Teorema 2 en 40 casos pequeños, cálculo exacto con fracciones | 0 violaciones; distancia media y probabilidad media de gemelo iguales (0,170) |
| Teorema 2 con 12, 16 y 20 bits, 400 repeticiones | Concuerda en los 12 puntos (desvío máximo 1,2 errores típicos) |

**Árboles de decisión, dígitos de scikit-learn, 300 imágenes de examen.** El mínimo es exacto para la respuesta **del árbol**, no para el dígito verdadero, y supone posible cualquier combinación de píxeles.

| | 20 hojas | 110 hojas |
|---|---:|---:|
| Acierto del árbol | 76 % | 83 % |
| Píxeles distintos que lee el camino normal | 4,66 | 7,21 |
| **Mínimo demostrado** | **4,66** | **7,20** |
| Imágenes con el mínimo demostrado | 100 % | 100 % |
| El camino ya era mínimo | 100 % | 98,3 % |
| Gemelos necesarios, mediana y máximo | 5 y 7 | 8 y 11 |
| Comprobar la prueba, mediana | 0,003 ms | 0,006 ms |

La utilidad pasa el criterio, pero **el ahorro no aparece**: 0,2 %. Y si solo hay que transmitir la conclusión, gana el rival evidente: enviar la respuesta (4 bits) en vez de los píxeles. Los tiempos excluyen comprobar que cada gemelo cambia la respuesta y extraer las hojas.

**Solo con datos.** Eligiendo píxeles uno a uno, con **5 de 64** ya no queda ningún gemelo en 898 imágenes. Esa muestra no contradice que basten 5. Pero en el examen esos 5 aciertan el 52 %, frente al 98 % con los 64, y aparecen 2 gemelos. Es una ilustración: los píxeles se eligieron con los datos, y el teorema habla de lecturas fijadas antes.

## 6. Dónde se rompe
- **Gemelos imposibles.** Si se fabrica un gemelo que no puede ocurrir, el suelo es falso. Ejemplo: dos sensores que siempre marcan lo mismo; cambiar solo uno crea un gemelo imposible y «demuestra» que hay que leer los dos. El cliente debe firmar qué casos son posibles.
- **Con riesgo permitido**, un gemelo rarísimo no obliga a nada. El Teorema 1 es para error cero.
- **Ruido.** Con lecturas repetibles y ruidosas, el Teorema 1 no se aplica tal cual.
- **Cambiar el problema.** Otra codificación, un sensor nuevo o una respuesta más tosca pueden bajar el mínimo. Siempre es «mínimo **para estas lecturas y esta respuesta**».
- **Lecturas no son energía.** Nada de este informe permite prometer vatios ni euros.

## 7. ¿Existe ya?
- **Gemelos, bloques y horquilla con factor s: CONOCIDO** en complejidad de consultas (certificados y sensibilidad por bloques; de memoria, atribuido a Nisan; fuente no leída).
- **Teorema 1:** es aplicar la [desigualdad de Bollobás](https://ar5iv.labs.arxiv.org/html/1812.00537) (enunciado consultado mediante un resumen automático). Que una familia crítica tiene tamaño acotado es un corolario conocido, visto en el buscador. No encontré esta lectura como tamaño de un certificado de lecturas; eso **no** prueba que sea nueva.
- **Teorema 2:** el antecedente directo es [Beretta, Harms y Koch, 2025](https://arxiv.org/abs/2505.04604) (leídas la introducción y el esquema de prueba). Para k variables fijas sí/no, ya muestran que buscar parejas gemelas es óptimo salvo constantes, y citan el argumento del cumpleaños. Lo que añado es la desigualdad sin constantes para cada ley, con lecturas cualesquiera y estrategias adaptativas con coste. Puede ser folclore.
- **Dificultad:** hallar la explicación mínima es NP-completo en árboles, fácil en modelos lineales y Σ₂ᵖ-completo en redes: [Barceló y otros, 2020](https://arxiv.org/abs/2010.12265) (resumen leído; las clases exactas, vistas en el buscador). También es [difícil de aproximar en árboles](https://arxiv.org/abs/2304.02781) cuando se admite cierto error (visto en el buscador).

## 8. Abierto
- Una horquilla útil en redes neuronales reales: falta un buscador de gemelos fiable y un conjunto creíble de imágenes o textos posibles.
- Versión del Teorema 1 con riesgo: cuántos gemelos pesados hacen falta.
- En el Teorema 2, la dependencia exacta del riesgo ε: la cota vale para todo ε, pero no crece cuando se permite más error.
- Los tiempos usan el mismo código para buscar y comprobar. Falta conectarlo a un verificador separado, como el de «producto/proporcion».
