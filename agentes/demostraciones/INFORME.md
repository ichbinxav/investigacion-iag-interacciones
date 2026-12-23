# Demostraciones de Q_f = C_{f+1}+f y de la estrella (f+1)m+f

23-12-2026. Marcas: **[D]** demostrado aquí, **[M]** medido con minimax exacto en casos pequeños, **[S]** supuesto o abierto. No he buscado antecedentes: nada de esto se presenta como nuevo.

## Resumen

1. Las dos demostraciones del traspaso son correctas con sus hipótesis. No he encontrado ningún contraejemplo dentro de ellas.
2. En rondas, la hipótesis «cualquier combinación es posible» sobra en parte: basta con que haya una estrella completa. Las dos demostraciones comparten la misma cota inferior.
3. Las dos valen con respuestas no binarias. Un paso del traspaso (rama «y fuera de S») falla con 3 símbolos, pero se arregla sin cambiar el resultado.
4. Hay cuatro formas de romperlas si se sacan de su sitio: costes distintos, preguntas por grupos en el «solo si» de la estrella, canales duplicados sin fundir y averías persistentes.
5. Para costes distintos y preguntas de un canal he obtenido la fórmula exacta (teorema 3).

## 1. Modelo exacto

- **Canales** 1..m, con m ≥ 1. El canal i toma un valor fijo x_i de un alfabeto finito con al menos 2 símbolos. El alfabeto puede variar de un canal a otro.
- **Estados posibles**: un conjunto S conocido y no vacío de vectores. El verdadero está en S y no cambia.
- **Preguntas**: una familia A de subconjuntos de canales que los cubre todos. Preguntar a devuelve en una ronda los valores de los canales de a. Se puede repetir.
- **Fallos**: como máximo f rondas en total, elegidas por un adversario que conoce x y ve cada pregunta antes de contestar. Una ronda falsa devuelve cualquier cosa. Los fallos pueden depender unos de otros y caer también en las repeticiones. f es conocido.
- **Quien pregunta** es determinista y adaptativo, y debe acertar siempre. Q es su número de rondas en el peor caso (o su coste, si se indica).
- **C_r**: tamaño mínimo de una lista de preguntas, con repeticiones, que cubre cada canal al menos r veces.
- **Vecino de x en i**: un estado de S que difiere de x solo en el canal i. **Estrella completa**: un x de S con al menos un vecino en cada uno de los m canales.
- Un estado es **compatible** con lo oído si contradice a lo sumo f rondas. Si quedan dos compatibles, no se puede parar.

## 2. Teorema 1 (rondas) [D]

**(a)** Para todo S y f ≥ 0: Q ≤ C_{f+1}+f.
**(b)** Si S contiene una estrella completa: Q = C_{f+1}+f. En particular, si todas las combinaciones son posibles.

**Prueba de (a), por cancelación.** Preguntar una cobertura mínima de orden f+1 y guardar cada respuesta como registro separado. Sea b=f. Mientras dos registros R y R' den valores distintos a un mismo canal, retirar los dos, repetir la pregunta de R, guardar la respuesta y restar 1 a b. Tras cada paso se cumple:

- *Cada canal tiene al menos b+1 observaciones guardadas.* Se retiran dos preguntas y se repone una, así que solo se pierde una copia de la pregunta de R'. Cada canal pierde como mucho una observación, y b baja en uno.
- *Entre lo guardado y lo que falte por recibir hay como mucho b rondas falsas.* Cada par retirado contiene al menos una falsa, y ningún registro se retira dos veces. Tras k pares ya se han gastado al menos k fallos.

Con b=0 no quedan falsas, luego no hay conflictos: hay como mucho f repeticiones. Al parar, cada canal tiene al menos b+1 observaciones iguales y como mucho b son falsas, así que su valor es el verdadero. Total: C_{f+1}+f como mucho. ∎

Si llega una respuesta visiblemente imposible (símbolo inexistente, vacío), se retira sola y se repite; las dos propiedades se conservan. El método no necesita conocer S ni los alfabetos. Las primeras C_{f+1} preguntas pueden lanzarse a la vez.

**Prueba de la cota inferior de (b).** Sea x el centro de la estrella. El adversario contesta la verdad de x hasta nuevo aviso.

*Paso 1.* No se puede parar mientras algún canal i tenga f observaciones o menos: el vecino de x en i contradice solo esas rondas y sigue compatible.

*Paso 2.* Sea t la primera ronda en que todos los canales llegan a f+1 observaciones. Las t preguntas hechas son una cobertura de orden f+1, luego t ≥ C_{f+1}. Algún canal i llega a f+1 justo en t, es decir, tenía exactamente f antes. Sea x' el vecino de x en i.

*Paso 3.* En las rondas t, t+1, …, t+f−1 el adversario contesta según x'. Hasta la ronda t+f−1 incluida, x contradice como mucho esas f rondas, y x' solo las f anteriores a t que contenían i. Los dos siguen compatibles, así que hace falta al menos la ronda t+f. Luego Q ≥ t+f ≥ C_{f+1}+f. Con f=0 el paso 3 no tiene rondas y basta el paso 1. ∎

**Dos refuerzos que salen de la misma prueba [D].**
- *El azar no ayuda contra este adversario.* Su regla solo usa las preguntas ya vistas. Una estrategia aleatoria que nunca falle gasta al menos C_{f+1}+f con cualquier resultado de sus sorteos, no solo de media. Si el adversario tuviera que fijar sus fallos sin ver las preguntas, esto no está demostrado.
- *Basta un adversario débil*, que en cada ronda falsa cambie un único canal.

**Lista fija [D].** Sin adaptarse, y con estrella, hacen falta exactamente C_{2f+1}. Si un canal i sale 2f veces o menos, se reparten sus respuestas entre x y su vecino, con f contradicciones o menos para cada uno. Con 2f+1 decide la mayoría.

## 3. Teorema 2 (estrella, preguntas de un canal) [D]

Aquí A = {{1},…,{m}}, coste 1 y **f ≥ 1**. Sea B=(f+1)m+f. Entonces Q ≤ B, y **Q = B si y solo si S contiene una estrella completa**, con cualquier alfabeto.

**Q ≤ B, y Q = B con estrella.** Es el teorema 1, porque con preguntas de un canal C_{f+1}=(f+1)m.

**Sin estrella, Q ≤ B−1.** Si m=1, no tener estrella significa un solo estado: coste 0. Sea m ≥ 2. Preguntar f veces cada canal.

- **Rama 1: algún canal j recibe respuestas distintas.** Hay al menos una mentira en j. Elegir i≠j. Fuera de j hay como mucho f−1 mentiras, luego en i bastan f respuestas iguales. En los demás canales, seguir hasta f+1 iguales. Los valores aceptados son verdaderos. Respuestas verdaderas: f en i y f+1 en cada uno de los otros m−1. Falsas: como mucho f. Total ≤ (f+1)m−1+f = B−1.
- **Rama 2: todo unánime y el vector leído y está en S.** Un canal unánime equivocado cuesta f mentiras, y dos costarían 2f > f. El estado es y o un vecino de y. Como y no es centro de estrella, hay un canal i sin vecino: y_i es correcto sin preguntar más. En los otros m−1 canales, seguir hasta f+1 iguales. Total ≤ f+(f+1)(m−1)+f = B−1.
- **Rama 3: todo unánime e y fuera de S.** Exactamente un canal está mal y se han gastado las f mentiras. Preguntar una vez más cada canal lo descubre con su valor. Total ≤ fm+m = B−f ≤ B−1. ∎

## 4. Teorema 3 (costes distintos, preguntas de un canal) [D]

Preguntar el canal i cuesta c_i > 0. Ordenar c_1 ≤ … ≤ c_m. Si S contiene una estrella completa y f ≥ 0:

**Q = (f+1)·Σc_i + f·max_l ( c_l − Σ_{j<l} c_j ).**

Con costes 1 da (f+1)m+f. La fórmula también es cota superior para todo S.

**Cota superior.** Resolver los canales del más caro al más barato. Si al empezar el canal l quedan b_l mentiras posibles, preguntar hasta tener b_l+1 respuestas iguales; las k_l discrepantes son mentiras descubiertas y se restan. Coste = Σ_l c_l(b_l+1+k_l), con b_l = f − Σ_{j>l}k_j. Reordenando: (f+1)Σc + Σ_l k_l(c_l − Σ_{j<l}c_j). Como Σk_l ≤ f y el máximo es al menos c_1 > 0, sale la fórmula.

**Cota inferior.** Fijar l y sea H = {l,…,m}. Contestar según el centro x hasta la ronda t en que todos los canales de H llegan a f+1 preguntas (antes no se puede parar, por el paso 1). Sea i∈H el que llega en t, y x' su vecino. Desde t, mentir solo cuando pregunten i, con el valor de x', hasta f veces. Mientras i lleve 2f preguntas o menos, x y x' son compatibles; luego i acaba con 2f+1 o más. Cada canal j<l debe preguntarse al menos una vez: si no, x y su vecino en j serían indistinguibles. Coste ≥ (f+1)Σ_H c + f·c_i + Σ_{j<l}c_j ≥ (f+1)Σc + f(c_l − Σ_{j<l}c_j). Vale para todo l. ∎

**Preguntas por grupos con costes [D, solo cotas].** Con C^c_r el coste mínimo de cubrir r veces, y con estrella: C^c_{f+1}+f·min(c) ≤ Q ≤ C^c_{f+1}+f·max(c). Ninguna es siempre exacta: en 154 de 400 familias al azar el óptimo cae estrictamente entre las dos [M].

## 5. Cota inferior para cualquier S [D]

Sea T_r(x) el mínimo de preguntas que separan x de cada otro estado al menos r veces. Si S tiene 2 estados o más, **Q ≥ max_x T_{f+1}(x)+f**. La prueba es la del teorema 1, cambiando «observaciones del canal i» por «preguntas que separan x de x'». No siempre es exacta: A={{1,2},{1,3}}, S={000,010,100,101}, f=1 cuesta 4 y la cota da 3.

## 6. Huecos del traspaso

| Punto | Veredicto |
|---|---|
| Cancelación (cota superior de rondas) | Correcta |
| Dos mundos (cota inferior de rondas) | Correcta. Pide todas las combinaciones, y basta una estrella |
| «Con elecciones acopladas el argumento puede fallar» | Correcto. Precisión: solo falla si no queda ninguna estrella |
| Estrella, rama «y fuera de S»: bastan m−1 preguntas | Solo es cierto en binario. S={(1,0),(2,0),(0,1),(0,2)} necesita 2, no 1. Con m preguntas el teorema se salva |
| f ≥ 1 en la estrella | Imprescindible. Con f=0 falla en 28 conjuntos de 3 bits; el menor es {000,001,010,101,110} |

## 7. Intentos de romperlas

**Costes distintos: se rompen.** La fórmula ingenua (f+1)Σc+f·max(c) falla en 895 de 1.020 casos. Con costes 1 y 2 y f=1 cuesta 7, no 8. Además, **el «solo si» de la estrella deja de ser cierto**: con costes (1,2,2), f=1 y S={000,001,010,101,110} se paga el máximo, 11, sin estrella [M]. Caso con prueba a mano: S={000,001,011,111,110}×{0,1}, costes (1,1,1,K), K ≥ 4, f=1. El canal caro exige 3 preguntas (contestar 0 y luego 1), y separar cinco estados con bits exige otras 3. Total 3K+3, igual que la fórmula, sin estrella [D].

**Preguntas por grupos en el «solo si»: se rompe.** A={{1,2}}, S={00,11}: cuesta 2f+1 = C_{f+1}+f y no hay estrella. Le pasa a 754 de los 1.626 casos sin estrella examinados [M]. La equivalencia es solo para preguntas de un canal.

**Canales duplicados: hay que fundirlos antes.** Si dos canales valen siempre lo mismo no hay estrella. La fórmula sin fundir exagera en 84 de 228 casos. Al fundirlos, y si en los canales fundidos queda una estrella, es exacta [D]: una pregunta que lee las dos copias da un solo voto, porque un fallo puede cambiar ambas a la vez, y si las copias discrepan el fallo queda a la vista.

**Fallos que se repiten.**
- *Rondas falsas iguales o coordinadas:* no afectan, siempre que cada ronda cuente en f.
- *Pregunta rota que contesta siempre lo mismo:* el modelo se rompe. Repetir no sirve; con un canal y una sola pregunta es imposible decidir. Si f cuenta preguntas rotas distintas y S es completo, cada canal debe estar en 2f+1 preguntas distintas o más [D]. Sea D_r la cobertura mínima sin repetir; entonces Q ≥ D_{f+1}+f [D].
- Para f=1 hay igualdad [D]: si dos preguntas chocan, una es la rota y todas las demás son fiables; una tercera sobre el canal en disputa dice cuál. Para f ≥ 2 está abierto [S]: ningún fallo en 31 familias completas y 430 al azar.
- *Canal roto siempre:* irrecuperable con cualquier número de preguntas.
- *Fallos que solo dejan la respuesta en blanco:* es más barato, C_1+f exacto con estrella [D]. Se repite cada blanco; el adversario puede dejar en blanco las f primeras.

**Respuestas no binarias: aguantan.** Cero discrepancias en 145 casos de rondas y 5.837 conjuntos de la estrella, con alfabetos de 2 a 4 símbolos.

## 8. Mediciones

El criterio y las apuestas están en CRITERIO_PREVIO.txt, escritos antes de cada tanda. El rival es el minimax exacto, que no usa las fórmulas.

| Prueba | Casos | Discrepancias |
|---|---:|---:|
| Rondas, no binario | 145 | 0 |
| Estrella, no binario | 5.837 | 0 |
| Rondas con S que contiene estrella | 707 | 0 |
| Cota general T | 2.333 | 0 violaciones; exacta en 2.219 |
| Duplicados fundidos | 228 | 0 |
| Costes, todas las combinaciones | 1.020 | 0 |
| Costes, S cualquiera (2 y 3 bits) | 3.705 | 0 sobre la fórmula; con estrella siempre exacta; 264 la alcanzan sin estrella |
| Costes con 3 símbolos | 7 | 0 |
| Cancelación contra todos los adversarios | 9 configuraciones | 0 errores; peor caso igual a la cota |

Son casos pequeños (hasta 5 canales). Sirven para cazar errores; la generalidad la da la prueba.

## 9. Lo que no queda cubierto

- Más de f fallos, o f desconocido: puede aceptarse un valor falso sin aviso.
- Estado que cambia mientras se pregunta, coste medio, o aceptar una pequeña probabilidad de error.
- Coste exacto sin estrella, tanto en grupos como en canales sueltos. Solo hay cotas.
- Coste exacto con grupos y precios distintos. Averías persistentes con f ≥ 2.
- Calcular C_r puede ser difícil: la fórmula cuenta rondas, no tiempo de cálculo.
- Las demostraciones no las ha revisado otra persona ni un verificador formal.

## 10. Repetir

`python -I pruebas.py {nobin|grupos|fcero|dup|persistente} salida.json`, `python -I costes.py salida.json`, `python -I pruebas2.py {costes|grupos|p32|p23|cancela} salida.json`. Los sorteos llevan semilla fija; p32 y p23 paran a los 85 s, así que el número de casos depende de la máquina. Resultados en bruto*.json y huellas en SHA256SUMS.
