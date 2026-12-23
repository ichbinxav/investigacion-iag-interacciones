# ¿Sigue valiendo la respuesta de antes? Certificado por sensibilidad

## Respuesta

**Se puede certificar que una respuesta vieja sigue valiendo, pero no he demostrado un ahorro nuevo de tamaño útil.** El certificado es exacto y, con lo guardado, el mejor posible. Al medirlo contra un buen rival, casi toda la ventaja desaparece.

- **La regla.** Si la entrada se ha movido una distancia d desde la última vez, las puntuaciones cambian como mucho L por unidad movida y la ganadora sacaba más de 2·L·d a la segunda, no hay que recalcular.
- **Medido.** Dígitos reales, movimiento lento simulado y sin ruido. Cálculos frente a rehacerlo todo:

| Método | Cálculos que ahorra |
|---|---|
| Regla del margen, y rehacer si falla (idea conocida) | 76–77 % |
| Búsqueda podada, sin regla (rival, técnica conocida) | 92,6–92,9 % |
| Búsqueda podada con la regla y 2 respuestas guardadas (propuesta) | 93,0–93,5 % |

- **Frente al rival, la propuesta ahorra entre un 5 y un 8 % en ese caso y pierde en los demás probados.** Fallan los criterios 2 y 3, fijados antes de medir. Guardar más de una respuesta no aportó nada.
- **La idea ya existe.** [LipCache](https://arxiv.org/abs/2608.13144) (2026) la aplica a imágenes, y los métodos rápidos de agrupamiento usan la misma desigualdad desde hace años.

**Dónde puede servir:** cálculos caros y opacos, de los que se conoce un L fiable y pequeño, con entradas que se mueven despacio. Si además se conoce la velocidad máxima del cambio, también permite **no leer** durante un tiempo garantizado.

**Dónde no:** si no se conoce L, si las respuestas están muy igualadas, si el cálculo se puede podar por dentro, o si hay que leer la entrada entera y leer es lo caro.

## Qué certificado se da

| | ¿Se da? | Tipo e hipótesis |
|---|---|---|
| **Basta** (la respuesta vieja vale) | Sí, teorema 1 | Exacto, sin riesgo, **si L es correcto** y d está bien medido |
| **Con lo guardado no se puede certificar más** | Sí, teorema 1 | Exacto, si de la función solo se sabe L |
| **Con menos cálculos a lo largo del tiempo no se puede** | Solo en parte, teorema 2 | Distancia acotada al óptimo, con más margen que él. Sin esa ventaja, la distancia puede crecer sin límite |

Si L es una estimación y no una cota demostrada, el certificado deja de ser exacto.

## Demostraciones

**Hipótesis comunes.** Las entradas x son vectores de R^D con distancia ‖·‖. Hay m ≥ 2 opciones con puntuaciones s₁,…,s_m, y gana la mayor. Cada s_j cumple |s_j(x) − s_j(y)| ≤ L‖x − y‖. Se guardan k evaluaciones exactas («anclas») a₁,…,a_k. Para una entrada nueva x:

- mín_j = max_a [s_j(a) − L‖x−a‖]
- máx_j = min_a [s_j(a) + L‖x−a‖]

### Teorema 1. Regla exacta para reutilizar (DEMOSTRADO)

*Se puede asegurar que c es la única ganadora en x si y solo si mín_c > máx_j para toda j ≠ c.*

1. **Basta.** Por hipótesis, mín_j ≤ s_j(x) ≤ máx_j. Si mín_c > máx_j, entonces s_c(x) > s_j(x).
2. **Hace falta.** Supongamos mín_c ≤ máx_j para alguna j. Se definen en todo z las funciones s̃_c(z) = max_a[s_c(a) − L‖z−a‖] y s̃_j(z) = min_a[s_j(a) + L‖z−a‖].
3. Ambas cambian como mucho L por unidad, por ser máximo o mínimo de funciones que lo cumplen. En cada ancla dan el valor guardado: el término propio lo da, y la hipótesis impide que otro lo mejore.
4. Con las demás puntuaciones intactas, este mundo es compatible con todo lo guardado, y en x se tiene s̃_c(x) = mín_c ≤ máx_j = s̃_j(x). Luego c no es ganadora única. ∎

Los pasos 2 y 3 son la extensión de McShane, CONOCIDA. Con una sola ancla sale la regla habitual, margen > 2·L·d. Con varias, una ancla puede acotar a la ganadora y otra a la rival.

Comprobado en 5.000 casos pequeños: 0 errores y 0 contraejemplos fallidos. Con 3 anclas al azar, certifica el 15,9 % de los casos, frente al 11,1 % usando cada ancla por separado (MEDIDO).

### Teorema 2. Recalcular solo cuando falla el certificado (DEMOSTRADO)

Cada evaluación en a certifica la bola abierta de radio r(a) = margen(a)/(2L), y el propio punto a. El método **perezoso** evalúa solo cuando el punto actual no queda certificado. Lo comparo con cualquier conjunto O de evaluaciones, aunque conozca el futuro, que cubra todos los puntos de la secuencia con bolas de radio (1−α)·r, siendo 0 < α < 1.

> En dimensión D: perezoso ≤ ((2−α)/α)^D · |O|.
> En una dimensión: perezoso ≤ 2·(1 + ⌊log₂(1/α)⌋) · |O|.

1. Sea o ∈ O y sea g una evaluación perezosa dentro de su bola encogida, de modo que ‖g−o‖ ≤ (1−α)r(o). Si r(o) = 0, esa bola es un solo punto y se evalúa una vez.
2. El margen de la ganadora cambia como mucho 2L por unidad. Por eso g conserva la ganadora de o y r(g) ≥ r(o) − ‖g−o‖ ≥ α·r(o).
3. Una evaluación posterior g′ no estaba certificada, así que ‖g′−g‖ ≥ r(g) ≥ α·r(o).
4. **Dimensión D.** Las bolas abiertas de radio α·r(o)/2 en torno a esas evaluaciones no se cortan, y caben en una de radio (1−α/2)·r(o). Al comparar volúmenes hay como mucho ((2−α)/α)^D.
5. **Una dimensión.** A un lado de o, sea e = r(o) − |g−o|, así que α·r(o) ≤ e ≤ r(o) y r(g) ≥ e. Si g′ es posterior, |e′−e| ≥ r(g) ≥ e. No puede ser e′ < e, porque entonces e − e′ < e. Luego e′ ≥ 2e.
6. Con q evaluaciones en ese lado, 2^(q−1)·α ≤ 1, es decir, q ≤ 1 + ⌊log₂(1/α)⌋. Se suman los dos lados y luego todos los o ∈ O. ∎

Vale también para la regla del teorema 1, que certifica al menos lo mismo. En 3.000 secuencias de una dimensión hubo 0 violaciones; los peores cocientes fueron 1,75, 3, 5 y 6, con cotas 4, 6, 8 y 12 (MEDIDO).

### Teorema 3. Sin esa ventaja, el perezoso puede ser arbitrariamente malo (DEMOSTRADO)

*En el plano, para todo α ≤ 1/4 hay una secuencia en la que el perezoso hace al menos del orden de 1/α evaluaciones y basta con una.*

1. Dos opciones con r(x) = 1 − ‖x‖ dentro del disco unidad. La secuencia es g₀ = (0,4; 0), luego el centro, y luego puntos del semicírculo izquierdo de radio 1−α separados al menos α.
2. El perezoso evalúa g₀, con radio 0,6. El centro está a 0,4, así que queda certificado y **no lo evalúa**.
3. Un punto del semicírculo dista de g₀ al menos √((1−α)² + 0,16) > 0,6, y tiene radio α. Nada anterior lo certifica, así que hay que evaluarlos todos: del orden de π(1−α)/α.
4. La bola encogida del centro, de radio 1−α, cubre toda la secuencia. Con una evaluación bastaba; sin conocer el futuro, con dos. ∎

Con α = 0,1 y 0,01 salen 29 y 312 evaluaciones (MEDIDO). El caso demuestra que **evaluar un poco antes de lo necesario puede ahorrar mucho**. No sé cuándo conviene hacerlo sin conocer el futuro.

### Teorema 4. Cuándo se puede, además, no leer (DEMOSTRADO)

*(a)* Si la entrada se mueve como mucho a velocidad v, tras evaluar en a no hace falta leer ni calcular hasta pasado un tiempo r(a)/v. Si solo se conocen v, L y el valor en a, no se puede garantizar ni un instante más.

- Basta: hasta entonces ‖x−a‖ < r(a), y se aplica el teorema 1.
- Hace falta: en ese instante x puede estar a distancia r(a), y el teorema 1 da un mundo compatible donde la respuesta ya no es segura.

*(b)* Sin límite de velocidad ni aviso de cambios, ningún método exacto puede omitir una coordenada que pueda cambiar la respuesta por sí sola. Lo no leído puede haber tomado ese valor, y el método respondería igual en ambos casos. ∎

La parte (a) es la idea del muestreo autodisparado en control, CONOCIDA: por ejemplo, [Theodosis y Dimarogonas](https://people.kth.se/~dimos/pdfs/LCSS19_Theodosis.pdf).

### Cuándo compensa (DEMOSTRADO, cuenta directa)

Si comprobar cuesta v_c, rehacer cuesta C y falla una fracción p de las veces, el ahorro es **1 − p − v_c/C**. Ahorrar la mitad exige p + v_c/C ≤ ½. C debe ser el coste del **mejor rival**, no el de rehacerlo todo.

## Prueba

Criterio escrito antes: [CRITERIO_PREVIO.md](CRITERIO_PREVIO.md). La tarea es dar la clase del prototipo más parecido entre 1.000 dígitos reales. Aquí L = 1 exacto, porque las puntuaciones son distancias. La entrada pasa de un dígito a otro en S pasos: **el movimiento es simulado**. Se ajustó con 200 imágenes y se examinó con otras 597, en dos secuencias de 1.200 pasos.

MEDIDO. Cálculos en % de rehacerlo todo, con la comprobación incluida. Cada celda da las dos secuencias.

| Pasos S | Ruido | Margen y rehacer | Poda sola (rival) | Poda + 1 ancla (rival) | Propuesta (2 anclas) |
|---|---|---|---|---|---|
| 80 | 0 | 23,9 / 22,9 | 7,37 / 7,13 | 7,04 / 6,51 | **6,97 / 6,53** |
| 80 | 0,3 | 51,5 / 49,6 | **7,98 / 7,64** | 11,2 / 10,4 | 11,2 / 10,5 |
| 20 | 0 | 54,9 / 53,6 | **17,8 / 17,4** | 21,2 / 20,3 | 21,2 / 20,3 |
| 20 | 0,3 | 68,9 / 67,5 | **18,3 / 18,2** | 24,7 / 23,6 | 24,8 / 23,7 |
| 5 | 0 | 96,8 / 97,2 | **43,0 / 44,1** | 65,7 / 66,6 | 65,7 / 66,7 |

| Criterio | Resultado |
|---|---|
| 1. Cero respuestas distintas | **Se cumple** |
| 2. Mitad de coste que la poda sola (S = 80, sin ruido) | **No**: 95 % y 92 % |
| 3. 90 % o menos que poda + 1 ancla | **No**: 99 % y 100,4 % |
| 4. Cero violaciones de los teoremas 1 y 2 | **Se cumple** |

**Por qué pierde.** Con S = 80 y sin ruido, la regla evita el 76–77 % de las búsquedas, pero el coste apenas baja. La explicación más probable (DEDUCIDO, no medido aparte) tiene dos partes: las búsquedas que evita ya eran baratas para la poda, y preparar el margen siguiente obliga a buscar también la segunda clase.

**La regla cruzada tampoco ayudó.** El ajuste eligió siempre una sola ancla: el teorema 1 permite certificar más, pero en un movimiento en línea recta lo antiguo queda lejos.

## Qué ya existía

- **[LipCache](https://arxiv.org/abs/2608.13144)**, 2026 (leído solo un resumen): reutiliza una respuesta si la entrada cae en una bola calculada con el margen y L. Declara hasta 1,65 veces más velocidad. Según ese resumen, el certificado se refiere a una red auxiliar, no a la principal.
- **Agrupamiento k-medias**: Elkan (2003) y [Hamerly (2010)](https://ccs.neu.edu/home/radivojac/classes/2024fallcs6140/hamerly_sdm_2010.pdf) evitan distancias con cotas y desigualdad triangular. Visto solo en el buscador.
- **Vigilancia de datos repartidos con [zonas seguras](https://cris.iucc.ac.il/en/publications/safe-zones-for-monitoring-distributed-streams/)**: cada nodo calla mientras sigue dentro de su zona. Visto solo en el buscador.
- **Certificados con función de L conocido**: [evaluaciones mínimas para optimizar](https://ar5iv.labs.arxiv.org/html/2102.01977), visto en el buscador, y [para aproximar un conjunto de nivel](https://arxiv.org/abs/2010.13405), leído el resumen.

No encontré los teoremas 2 y 3 enunciados para una secuencia de entradas, pero la búsqueda fue corta y las técnicas de prueba son estándar. **No los presento como nuevos.**

## Para el producto

- **No conviene venderlo como acelerador general.** Tiene sentido como una comprobación opcional: se activa solo si p + v_c/C, medido contra el mejor rival, queda claramente por debajo de 1.
- **Sensores:** la vía más directa es el teorema 4(a), porque ahorra lecturas. Falta un caso real con velocidad máxima conocida.
- **Redes neuronales:** hace falta un L demostrado. Las cotas de L de redes grandes suelen ser enormes y dejar las bolas casi vacías (CONOCIDO en general, no medido aquí).
- No se han medido tiempo, energía ni dinero.

## Abierto

- Una regla que evalúe antes de tiempo sin conocer el futuro, con garantía frente al óptimo.
- Una función cara y opaca con L demostrado, y un registro real de entradas.
- Un margen más barato de preparar, que no obligue a buscar la segunda clase entera.

## Incidencias y archivos

- La prueba duró 36,9 s de reloj, **más de los 30 previstos** (unos 13 s de procesador, contando los teoremas). Se cortó sola y falta la condición S = 5 con ruido.
- NumPy dio avisos numéricos al multiplicar matrices. En 300 entradas comparé las distancias con el cálculo directo: coinciden hasta 10⁻¹³.

[prueba.py](prueba.py), [salida.txt](salida.txt) y [resultados.json](resultados.json) (examen); [teoremas.py](teoremas.py) y [teoremas.txt](teoremas.txt) (teoremas 1 y 2); [repasa.py](repasa.py) y [repasa.txt](repasa.txt) (teorema 3 y distancias); [corre.sh](corre.sh) (lanzador).
