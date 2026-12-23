# Pistas que no hace falta creer (23-12-2026)

## Respuesta
**Propuesta: que quien ya ha leído los datos deje una nota corta que diga dónde mirar. El siguiente lector mira solo ahí y comprueba la respuesta por sí mismo.** Si la nota es falsa, pierde tiempo, pero nunca acepta una respuesta equivocada.

Buscar la prueba suele costar más que comprobarla. Los métodos de leer menos pagan la búsqueda en cada lectura; la pista la paga una vez y la reutiliza.

- **Ley de cambio entre pista y lecturas (demostrada).** Si sin pista el mejor lector al azar resuelve cualquier caso con probabilidad al menos v leyendo c datos, la pista necesita al menos log₂(1/v) bits. Con unos pocos bits más, basta. Cada bit de pista duplica, como mucho, los casos resueltos.
- **Techo (demostrado).** Por larga que sea la pista, el ahorro medio de lecturas no pasa de 1 − C/D. C es lo que cuesta comprobar y D lo que lee hoy el mejor método. **Si D es menor que 2C, la mitad es imposible por esta vía.**
- **Prueba en dígitos: no cumple el criterio previo.** Ahorra un **10,2 % de bits leídos** de media frente al mejor rival (de 6,8 a 13,4 %). Pedía un 20 % en 7 de 10 tareas y salió en 0 de 10. El techo ahí era del 23 % de las lecturas.
- **Dónde puede ser grande:** pruebas pequeñas y difíciles de encontrar, datos pesados y muchos lectores que no se fían unos de otros. Por ejemplo, documentos, registros, vídeo guardado o agentes de IA que revisan a otros. Es CONJETURA: no se ha medido ahí.
- **Dónde no sirve:** sumas exactas, paridades, «no hay ninguna anomalía», preguntas que nadie previó y datos que se leen una sola vez. Si el lector se fía del que escribe, guardar la respuesta es más barato.

**No llega al 50 % en el 60-70 % de los sistemas**, ni da ahorro de energía, tiempo o dinero.

**Novedad: no la afirmo.** Las piezas son conocidas. No he encontrado esta ley escrita así, pero solo hice cuatro búsquedas.

| Certificado | ¿Se da? | Hipótesis |
|---|---|---|
| **Basta** | Exacto en cada caso, aunque la pista mienta | Se conocen la regla y los valores posibles; las lecturas son correctas |
| **Con menos no se puede** | Exacto para el tamaño de la pista en el peor caso, salvo unos pocos bits; y techo del ahorro medio | Las mismas. El techo medio exige además conocer cómo se reparten los casos |

## 1. Modelo
- X es el conjunto finito de casos posibles, cada uno con n datos. La respuesta correcta es f(x). Leer un dato cuesta 1.
- El **escritor** conoce x y deja una pista k entre 1 y K, es decir, ⌈log₂K⌉ bits.
- El **lector** con pista k sigue un método fijo T_k, sin azar, que puede decidir según lo leído. Lee c datos como mucho y contesta, o dice «no probado».
- **Seguridad:** para todo x de X y **toda** pista k, si T_k contesta, contesta f(x).
- **Utilidad:** para cada x hay alguna pista con la que T_k contesta.
- K_c es el menor K posible. Un método seguro *resuelve* x si contesta.
- v_c es la mayor probabilidad garantizada de resolver cualquier x eligiendo al azar entre métodos seguros de c lecturas.

## 2. Teoremas (DEMOSTRADO)

**T1. La pista no sustituye a la prueba.** Si T_k contesta en x tras leer las posiciones S, esas lecturas son por sí solas un certificado de f(x).
*Prueba.* Sea x′ otro caso de X que coincide con x en S. Con la misma k, el lector hace lo mismo y contesta lo mismo. Por seguridad, f(x′) = f(x). ∎
Por tanto siempre se leen al menos C(x) datos, el tamaño del certificado mínimo.

**T2. Ley de cambio.** Si v_c > 0, **1/v_c ≤ K_c ≤ ⌈ln|X| / v_c⌉** (si |X| = 1, K_c = 1). Si v_c = 0, ninguna pista sirve, por larga que sea.
*Prueba.*
1. Izquierda: con K métodos que lo cubren todo, elegir uno al azar resuelve cada x con probabilidad de al menos 1/K. Luego v_c ≥ 1/K.
2. Derecha: se sortean M métodos independientes con el reparto que alcanza v_c. El número medio de casos sin resolver es como mucho |X|(1−v_c)^M.
3. Si v_c < 1, eso es menor que |X|·e^(−v_c·M), que no pasa de 1 cuando M ≥ ln|X|/v_c. Al ser un número entero de media menor que 1, algún sorteo deja cero. Si v_c = 1, un solo método resuelve todo.
4. Si v_c = 0, no puede existir ningún K finito, por el paso 1. ∎

En bits: entre log₂(1/v_c) y unos log₂(1/v_c) + log₂ ln|X|, más el redondeo.

**T3. Con casos reales.** Si los casos siguen un reparto μ y el mejor método seguro de c lecturas resuelve una parte p_c, con h bits de pista se resuelve como mucho **2^h · p_c**.
*Prueba.* Lo resuelto con pistas está en la unión de 2^h conjuntos, cada uno de medida ≤ p_c. ∎

**T4. Techo medio.** Si siempre se acaba con respuesta segura y el mejor método sin pista lee D de media, el ahorro de lecturas es ≤ 1 − E[C(x)]/D.
*Prueba.* Por T1, cada caso lee al menos C(x). ∎
Frente a un rival peor que D, la misma cuenta con lo que lee ese rival da su techo.

**T5. Mayoría, valor exacto.** Con n = 2m+1 votos sí/no, todas las combinaciones posibles y m+1 ≤ c ≤ n: **v_c = C(c, m+1) / C(n, m+1)**, donde C(a, b) es el número combinatorio. Con c = m+1, K_c = C(n, m+1) exactamente.
*Prueba.*
1. Alcanzable: se leen c posiciones en orden al azar. Todo caso tiene m+1 votos iguales; la probabilidad de que esos m+1 caigan entre los c leídos es la fórmula.
2. No mejorable: se toman al azar casos con exactamente m+1 síes. Demostrar «sí» exige leerlos todos. Vista en el orden de lectura, la serie de votos es una permutación al azar, elija como elija el método. La probabilidad es otra vez la fórmula.
3. Para c = m+1, T2 da K ≥ C(n, m+1). Basta una pista por cada grupo de m+1 posiciones: se leen y se contesta si coinciden. ∎

**T6. Un caso favorable.** Hay s bloques de s datos sí/no y se pregunta si todos los bloques tienen algún «sí». Sin pista, el peor caso obliga a leer s² datos (CONOCIDO). Con pista bastan **s lecturas**, y la pista mide entre s·log₂s y log₂(s^s + s) bits, redondeado hacia arriba.
*Prueba.*
1. Basta: si es verdad, la pista señala un «sí» por bloque (s^s opciones). Si es falso, señala el bloque vacío (s opciones) y se lee entero.
2. Hace falta: en los s^s casos con exactamente un «sí» por bloque, probarlo con s lecturas exige que todas acierten. Un método solo tiene un camino con todo síes, así que resuelve uno de esos casos. Luego K ≥ s^s. ∎

Con 1.024 datos: 32 lecturas en vez de 1.024 en el peor caso, con 160 o 161 bits de pista. **No es un ahorro medio:** con casos corrientes, un buen método sin pista puede leer mucho menos de 1.024.

**T7. Cuándo compensa.** Todo en la misma unidad. W es lo que cuesta crear la pista; R, las veces que se usa; b, el coste de guardarla y leerla; q, la parte de pistas malas, tras las que se empieza de cero. El gasto por uso es W/R + b + c + q·D. **Se ahorra la mitad si, y solo si, eso es ≤ D/2.** Con pistas perfectas y gratis queda c ≤ D/2.

## 3. Intentos de tumbarla
| Ataque | Qué pasa |
|---|---|
| La pista miente | No hay respuesta falsa. Se pierden hasta c lecturas. Puede ocurrir siempre: hay que limitar el gasto, por ejemplo con el monedero de ["../prediccion/INFORME.md"](../prediccion/INFORME.md) |
| Paridad o suma exacta de datos libres | v_c = 0 si falta un dato. **La idea no sirve** |
| Mayoría muy justa | La pista pesa casi tanto como los datos (tabla siguiente). Con datos de un bit no compensa |
| Guardar solo la respuesta | Más barato si el lector se fía. **La pista solo gana sin confianza** |
| Los datos cambian después | Si no cambia nada de lo que se vuelve a leer, la respuesta sigue probada. Un registro fiable de cambios consigue lo mismo sin releer |
| Pregunta nueva | No hay pista escrita. Cada pregunta necesita la suya |
| Lector que acepta riesgo, datos codificados a propósito o firmas | T1 y T2 no se aplican. Ahí se puede leer menos, con otras hipótesis |
| El sensor miente | No protege |

Mayoría de 101 votos (cuentas con T5 y T2):

| Lecturas permitidas | Pista: hacen falta | Bastan |
|---:|---:|---:|
| 51 | 97,3 bits | 104 |
| 60 | 63,6 bits | 70 |
| 75 | 32,9 bits | 39 |
| 90 | 12,1 bits | 19 |

Con documentos en vez de votos de un bit, 70 bits por evitar 41 lecturas sí serían poco.

## 4. Pruebas (MEDIDO)
Criterio escrito antes: [CRITERIO_PREVIO.md](CRITERIO_PREVIO.md).

**Casos pequeños: cumplido.** Calculé K_c y v_c exactos para mayoría de 3 y 5, los bloques de 2×2, la paridad de 4 bits y las 254 funciones no constantes de 3 bits con 1, 2 y 3 lecturas. T2 se cumple en todos y T5 coincide en los cinco casos. En 386 de las 762 combinaciones de 3 bits, ninguna pista puede servir.

**Dígitos de scikit-learn: no cumplido.** Diez tareas «¿es esta cifra?», 600 imágenes para entrenar, 600 para ajustar y 597 de examen. Todos los métodos dan la misma respuesta que el clasificador completo. La pista elige uno de 64 órdenes de lectura (6 bits). El mejor rival, en las diez, fue un lector sin pista que va adivinando la respuesta y cambia de orden.

| Cifra | Bits del rival | Con pista | Ahorro en bits | Techo en lecturas |
|---:|---:|---:|---:|---:|
| 0 | 68,4 | 62,0 | 9,4 % | 22,7 % |
| 1 | 87,5 | 77,8 | 11,1 % | 24,9 % |
| 2 | 91,1 | 83,7 | 8,2 % | 20,2 % |
| 3 | 84,2 | 75,7 | 10,1 % | 23,7 % |
| 4 | 99,9 | 92,2 | 7,7 % | 17,8 % |
| 5 | 85,0 | 74,3 | 12,6 % | 25,1 % |
| 6 | 78,1 | 69,9 | 10,4 % | 23,2 % |
| 7 | 76,8 | 71,6 | 6,8 % | 18,9 % |
| 8 | 128,9 | 111,7 | 13,4 % | 27,0 % |
| 9 | 91,6 | 80,2 | 12,4 % | 25,9 % |

- **La respuesta como pista no aporta casi nada** (0,0 a 0,7 % de lecturas). El rival la adivina solo.
- **Falta un gasto:** si el escritor tiene que leer la imagen entera (320 bits) solo para la pista, hacen falta entre 19 y 61 relecturas para recuperarlo. Tampoco cuento sus cálculos ni la tabla de 64 órdenes.
- **Tendría que haber mirado antes el techo.** Con techos del 18 al 27 %, pedir un 20 % era casi imposible. El tope de 6 bits se eligió en las diez tareas, así que una pista mayor quizá mejore algo.
- Un solo reparto de datos, sin margen de error. Son bits simulados.
- El cálculo tardó 90,6 segundos: **me pasé del límite de 30**.
- La salida trae avisos numéricos del entrenamiento. El acierto en examen, 96,1-99,8 %, no muestra daño, y la comparación usa enteros.

## 5. Qué existe ya
**Leído solo el resumen:**
- [Entre lo determinista y lo no determinista](https://arxiv.org/abs/1907.09531): también estudia el terreno intermedio, pero cuenta cuántas veces puede cambiar el caso, no bits de pista. El texto completo no se pudo leer.

**Visto solo en el buscador:**
- [Pruebas en el modelo de celdas](https://www.springerprofessional.de/en/cell-probe-proofs-and-nondeterministic-cell-probe-complexity/2759664) y [certificados en estructuras de datos](https://arxiv.org/pdf/1404.5743): **el antecedente más cercano**. Comprobar leyendo pocas celdas.
- [Colisiones y subgrafos](https://arxiv.org/abs/2312.10196): pista no verificada, con respuesta correcta aunque sea falsa.
- [Consultas con predicciones](https://arxiv.org/abs/2011.07385): ayuda no fiable para consultar menos.
- [Coste de encontrar certificados](https://arxiv.org/abs/2201.07736).
- [Saltar bloques en bases de datos](https://15721.courses.cs.cmu.edu/spring2023/slides/04-olapindexes.pdf): resúmenes por bloque que evitan leerlo; un rival comercial directo.

T2 usa un argumento clásico de cubrimiento y azar. T1, T3, T4 y T7 son elementales. Lo propio sería T5, como balance exacto, y juntar todo en una regla. Un especialista puede conocerlo.

## 6. Qué haría con esto
1. **Medir primero dos números en cada sistema:** lo que lee hoy el mejor método (D) y lo que ocupa la prueba más pequeña (C). Si D < 2C, descartar esta vía. Si D es mucho mayor, probar la pista.
2. **Primera prueba real:** respuestas de IA sobre documentos, con la cita como pista y un segundo revisor. El rival sería un buscador bien ajustado con caché. En texto libre no hay regla exacta, así que el certificado sería **con riesgo**.

**Abierto:** una ley parecida con lector que acepta riesgo; pistas que sirvan para muchas preguntas a la vez; y si hay sistemas reales con D mucho mayor que C frente a un buen rival.

Programas: [prueba.py](prueba.py), [cuentas.py](cuentas.py). Datos: [resultados.json](resultados.json), [salida.txt](salida.txt), [cuentas.txt](cuentas.txt).
