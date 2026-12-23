# UNIÓN: el cierre. Saber cuándo ninguna ley más larga puede ganar, y qué cuesta comprarlo

**En una frase.** Las 40 notas no forman una sola teoría. Pero dos de ellas, la 54 (eco del fallo) y la 61 (cuándo parar de abrir leyes), encajan de verdad: repetir los fallos levanta un *suelo* de pérdida que ninguna ley puede bajar, y ese suelo es justo lo que le faltaba a la 61 para poder parar con ruido. De juntarlas sale un precio: si la ley es cierta, cerrar la búsqueda cuesta de media como mucho (fallos)/(1−2ε) repeticiones.

Leí enteras 53, 54, 61 y casi toda la 63; de las demás usé el enunciado corregido y parte de las refutaciones. **Es una señal para parar o seguir, no una forma nueva de inventar piezas.**

## 1. Definiciones comunes

- **Contexto** c: todo lo que la ley ve antes de predecir. **Ley** g: dice g(c), con precio b (nats).
- **Eco**: volver a mirar un contexto ya visto. N_c(y): veces que en c salió y. r_c = Σ_y N_c(y).
- **Pérdida** de una ley: L(g) = Σ_c ℓ_c(g(c)). **Marca**: b + L.
- **Suelo**: Λ = Σ_c mín_y ℓ_c(y). **Sobrante** de g: S = L(g) − Λ ≥ 0.
- Con un ruido común ε < 1/2 y salida binaria, cada fallo cuesta λ = ln((1−ε)/ε) de más. Entonces S = λ·D, con **déficit** D = Σ_c (máx_y N_c(y) − N_c(g(c))). Un contexto con déficit > 0 está **sin explicar**.
- **Cerrada**: D = 0. En cada contexto, la salida de g es la más vista (o empata).

Qué es cada nota en este idioma: 54 mide el déficit; 61 dice qué hacer con el sobrante; 53 elige qué contextos mirar; 44 y 51 buscan qué mandos hay detrás de un contexto sin explicar; 56 y 35 son el suelo visto desde menos columnas; 63 dice lo que el cierre no puede ver.

## 2. DEMOSTRADO

**T1 (el suelo es la parte que no es culpa de la ley).** Para leyes que dan probabilidades cualesquiera g_c(·), y p̂_c las frecuencias en c:

 L(g) = Σ r_c·H(p̂_c) + Σ r_c·KL(p̂_c ‖ g_c).

El primer término es el suelo para *toda* ley que vea el contexto, en cualquier lenguaje. Si g es cierta y r_c se fija de antemano, el segundo vale de media como mucho |Y|−1 nats por contexto distinto, por muchos ecos que haya. Si es falsa, vale al menos Σ r_c·KL(p_c ‖ g_c): crece en línea recta con los ecos.
*Prueba.* La identidad es sumar y restar ln p̂_c, y KL ≥ 0. KL ≤ ln(1+χ²) y E χ² = (|Y|−1)/r; con Jensen, r·ln(1+(|Y|−1)/r) ≤ |Y|−1. Lo último es convexidad de KL. ∎

**T2 (qué hay que abrir, ni más ni menos).** Datos fijos; no se sabe nada de lo que hace una ley sin abrirla. Sea M* la mejor marca del lenguaje. Abrir por longitud hasta que la siguiente sea ≥ (mejor marca) − Λ da la mejor ley de todo el lenguaje. Y todo método con esa garantía abre todas las de precio < M* − Λ.
*Prueba.* Una ley sin abrir de precio b tiene marca ≥ b + Λ. Al revés, si queda sin abrir una con b + Λ < M*, podría ser la tabla que da en cada contexto la salida de menor pérdida: su marca es b + Λ y ganaría. ∎
La 61 tenía esto con «m por dato», y sin saber m solo valía m = 0; por eso con ruido 0,1 acababa abriéndolo todo.

**Corolario (cerrada).** Si D = 0, ninguna ley de precio igual o mayor que g la supera con esos datos. Vale con ε desconocido pero común a todos los contextos, porque la pérdida ajustada solo depende del número de fallos y crece con él hasta n/2.

**T3 (precio del cierre; sale de juntar 54 y 61).** Salida binaria, ruido ε < 1/2 independiente en cada mirada, déficit inicial D₀. Se repiten solo contextos sin explicar.
(a) *Nadie cierra con menos de D₀ miradas.*
(b) *Si g es cierta, se cierra con probabilidad 1 y cuesta de media exactamente D₀/(1−2ε).* Tras n contextos nuevos y distintos, εn/(1−2ε).
(c) *Si en un contexto g tiene la probabilidad a < 1/2, un déficit d se cierra alguna vez con probabilidad (a/(1−a))^d.* Si es una excepción fija (a = 0), nunca.
(d) *Dónde inventar.* Una ley h que cueste Δb más que g y la supere tiene que cambiar la respuesta de g en contextos cuyos déficits sumen más de Δb/λ.
*Prueba.* (a) Una mirada cambia un solo recuento en 1, así que D baja como mucho 1. (b) En un contexto con déficit d > 0, cada eco lo baja 1 con probabilidad 1−ε y lo sube 1 con probabilidad ε. Es un paseo con deriva 1−2ε hasta 0: por Wald, d/(1−2ε). Se suman los contextos. (c) Ruina del jugador. (d) L(g) − L(h) = λ·Σ_{c: h≠g} (N_c(h(c)) − N_c(g(c))) ≤ λ·Σ_{c: h≠g} déficit_c. ∎
Con más de dos salidas y ruido repartido por igual, (a) y (d) no cambian (con λ = ln((1−ε)(|Y|−1)/ε)) y (b) queda como «como mucho».

Por qué ninguna lo daba sola: la 54 exige una ley congelada, acota cuánto acierto falta y no habla de longitudes ni de qué leyes abrir. La 61 dice cuántas abrir, pero no tiene de dónde sacar el suelo. Aquí la ley puede estar ajustada con los mismos datos.

**T4 (vistas).** Si una familia de leyes solo mira v(c), su suelo se calcula juntando los contextos de igual v. Mirar menos nunca baja el suelo. Si precio mínimo + suelo de la familia ≥ marca de g, se descarta la familia entera sin abrirla.
*Prueba.* El mínimo de una suma es al menos la suma de los mínimos. ∎

**Cadena.** Si los contextos forman un examen completo de orden k (53, T1) y g tiene en todos mayoría estricta con r miradas, una pieza ausente de k columnas se escapa solo si alguna mayoría engaña: probabilidad ≤ (casillas del examen)·exp(−2r(1/2−ε)²). Si no se supera, un contexto sin explicar y otro explicado dan, por mitades, un mando que cambia el residuo «mundo distinto de g» en ⌈log₂ N⌉ preguntas sin ruido (con ruido, cada una repetida). Los mandos que g ya explica no estorban. Esto es encadenar 53, 54 y 44, no un teorema hondo.

## 3. Lo que el cierre NO dice

1. No dice que g sea cierta: dice que es la mejor con esos datos. Un fallo en contextos no visitados no se ve (63, T2). Hacen falta preguntas nuevas no elegidas para cerrar.
2. «Contexto» depende de lo que ve la ley. Un suelo calculado solo con los mandos no vale para leyes que recuerdan salidas anteriores.
3. Vale con salidas enteras. Con reales, dos ecos casi nunca coinciden.
4. Con ruido distinto en cada sitio hay que usar T1 (entropías), que es más flojo: deja hasta 1 nat por contexto.
5. Cerca de la moneda (ε → 1/2) el precio se dispara. Ahí manda el intervalo de la 54.

## 4. MEDIDO

**Exactas.** T1 y suelo contra todas las leyes tabla: 1.090 repartos de recuentos, 0 fallos. Segundo término de T1, binario: máximo 0,693 (cota 1), con r ≤ 40. Ecos por fallo con ε = 0,05 / 0,1 / 0,2 / 0,3: 1,114 / 1,248 / 1,664 / 2,489; la teoría dice 1,111 / 1,25 / 1,667 / 2,5.

**Lenguaje pequeño** (8 mandos, fórmulas de hasta 6 fichas, 6.010 leyes distintas, ley cierta de 4 o 5 fichas, ruido 0,1 **conocido**). Mismo total de observaciones para todos. «Largo» = hasta qué número de fichas hay que abrir (mediana). «Discrepa» = preguntar donde discrepan las leyes, una de cada cuatro al azar.

| obs. | política | largo sin suelo | largo con suelo | cerrada* | ley exacta |
|---|---|---|---|---|---|
| 40 (101 mundos) | contextos al azar | 7,4 | 6,8 | 0,55 | 0,65 |
| | eco de fallos | 7,7 | 5,0 | 0,98 | 0,90 |
| | discrepa | 7,7 | 5,9 | 0,76 | **0,95** |
| | discrepa + eco | 7,7 | 5,0 | 1,00 | 0,94 |
| 120 (29 mundos) | contextos al azar | 14,7 | 12,0 | 0,00 | 1,00 |
| | discrepa | 15,5 | 5,9 | 0,69 | 1,00 |
| | discrepa + eco | 15,5 | **4,0** | 1,00 | 1,00 |
| 120, ruido 0,2 (31) | discrepa | 18,5 | 8,3 | 0,29 | 1,00 |
| | discrepa + eco | 17,3 | **5,0** | 1,00 | 1,00 |

*Aquí «cerrada» = la búsqueda exigida cabe en las 6 fichas abiertas, que es más flojo que D = 0.
Cada ficha más multiplica las leyes por entre 2 y 14 (8, 8, 85, 197, 1.176, 4.536): pasar de 15 a 4 es la diferencia entre no poder terminar y terminar.

**Gemelo con excepciones fijas** (10 % de la tabla cambiada, 120 obs., 36 mundos): no cerró ninguna vez con ninguna política; quedaron unas 30 observaciones sin explicar con eco, contra 0,1 a 0,2 en el gemelo con azar.

**Fiabilidad de «cerrada» con 40 obs.** (ruido 0,1, tres tandas, 209 mundos): leyes falsas entre las cerradas: al azar 32 de 112, eco 19 de 206, discrepa **0 de 159**, discrepa + eco 8 de 208. El cierre comprado deprisa se equivoca algo más que el que llega solo.

**Con el núcleo real** (`PhiCore` con solo el lenguaje `programas`, 8 mandos, 150 obs. y **hasta 50 ecos de más**, 3 semillas por mundo; contexto = mandos, D = 0, ruido estimado):

| mundo | dice PHI CORE | contextos sin explicar tras los ecos | ecos |
|---|---|---|---|
| azar 15 % | no lo sé, no lo sé, fiable (acierto 1,00 / 1,00 / 0,99) | 0, 0, 0 | 12, 8, 8 |
| excepciones fijas 15 % | fiable las tres (acierto 0,95 / 0,88 / 0,72) | 4, 6, 5 | 16, 24, 20 |
| moneda | no lo sé las tres | 22, 20, 20 | 50 (tope) |

La señal separa lo que hoy el núcleo confunde, incluso al revés: calla con dos leyes perfectas y se fía de tres con defecto. Son 9 pasadas: un indicio. Una cerró con acierto 0,99, ejemplo de que cierre no es verdad.

## 5. Lo que ha salido MAL

- **El eco no mejora el acierto.** Gana a mirar al azar, pero no a «discrepa», que se parece a lo que PHI ya hace. Solo sirve para saber parar.
- **El eco puede estropear la ley.** Con excepciones fijas, los ecos que repiten el fallo cuentan como pruebas independientes y empujan a leyes falsas: con 120 obs., ley exacta 1,00 al azar, 0,72 con eco y 0,64 con discrepa + eco. **«Discrepa» sin eco sufre lo mismo (0,61)**, así que puede afectar también a la elección de preguntas de hoy. No lo he medido en el núcleo.
- **Dos arreglos fallidos.** Tratar cada contexto como «excepción o ruido» a partes iguales bajó la ley exacta con azar y 40 obs. (discrepa: de 0,98 a 0,44). Contar una sola vez los contextos unánimes ayudó con 80 obs. y excepciones (eco: de 0,59 a 0,85), pero hundió el caso con azar (eco, 40 obs.: de 0,91 a 0,62). De momento: los ecos se usan para decidir si parar y **no** se pasan a `ajusta`. Esa separación no está probada.

## 6. CONJETURAS

- **C1.** Entre las estrategias que no conocen de antemano si g es cierta, repetir el contexto sin explicar de menor déficit es la que antes cierra al menos uno. La tumbaría un caso pequeño por programación dinámica. No lo he buscado.
- **C2.** Con mundos sin excepciones, «discrepa» cierra sola con el tiempo sin gastar ecos. La tumbaría un lenguaje donde el déficit crezca con n.

## 7. A qué se parece

- **El suelo es conocido**: es la cota de «puntos equivalentes» de los árboles de decisión óptimos ([Optimal Sparse Decision Trees](https://arxiv.org/pdf/1904.12847)), y podar con suelos en longitud de descripción es conocido ([Tian, redes bayesianas](https://arxiv.org/pdf/1301.3897)). T2 es el argumento de A*. T1 es, en espíritu, «error puro» frente a «falta de ajuste» con réplicas.
- T3 usa Wald y la ruina del jugador. Lo que no encontré, en solo dos búsquedas, es **comprar ese suelo repitiendo los fallos y ponerle precio**. Puede existir. Juicio: variante de cosas conocidas, útil.

## 8. Orden para enchufar en PHI CORE

1. **Cierre** (este documento). Barato y con señal clara. Al final de `piensa()`:
```python
def deficit(datos, ley):          # datos: [(contexto, salida)], solo salidas enteras
    C = defaultdict(Counter)
    for c, o in datos: C[c][o] += 1
    d = {c: max(r.values()) - r[ley(c)] for c, r in C.items()}
    return sum(d.values()), [c for c in d if d[c] > 0]
# repetir el contexto de `mal` menos repetido (tope 4 ecos por contexto).
# D == 0 -> no buscar leyes más largas; espaciar piensa()
# D  > 0 tras el tope -> seguir inventando, y solo sobre `mal`
```
 En mundos con memoria, el contexto es todo el episodio hasta ese paso y el eco cuesta volver a recorrerlo.
2. **Repartir las preguntas nuevas a medias según lo que dice g, sin repetir** (rival de dos líneas de la 53). Tapa el hueco 1 de la sección 3.
3. **De contexto sin explicar a pieza**: buscar por mitades los mandos del residuo (44 y 51 corregidas) y dar solo esos al inventor. Es el único paso que ataca «crear piezas que nadie le dio», y no está medido.
4. **La duda d de la 61**, juntando leyes equivalentes, para mundos con ruido desigual donde el cierre es flojo.
5. **Catas de la 47** para la memoria, solo si antes se mide que los fallos reales de las piezas comparten puntos.

No se unen con esto, y no lo fuerzo: 25, 26, 27, 28, 29, 30, 34, 39, 40, 45, 48, 49, 59, 62 y 64. Tienen objetos propios.

## 9. Experimento que decide

Parejas de mundos gemelos con el mismo fallo de la ley: uno con azar y otro con una pieza ausente que el lenguaje sí puede escribir. Los cuatro lenguajes, 30 semillas nuevas, **mismo total de observaciones** (ecos incluidos). Tres versiones: núcleo de hoy; núcleo con cierre; núcleo que gasta esas observaciones en preguntas al azar.
- **Sirve** si en los gemelos con azar ahorra al menos la mitad del tiempo de `piensa()` sin perder más de 0,01 de acierto, y en los otros cierra con ley falsa en menos del 5 %.
- **Cae** si la versión de preguntas al azar iguala su acierto y su tiempo, o si con excepciones pierde acierto.
Después, el paso 3 frente a darle al inventor todos los datos: cuenta cuántas piezas ausentes de 3 mandos encuentra cada uno.

## 10. Repetir

Programas en una carpeta temporal, que puede borrarse sola: `/private/tmp/claude-501/s/366774785156/scratchpad/union/`. `u.py exacto` (comprobaciones), `v.py .1 40 azar 100`, `v.py .1 120 azar 100`, `v.py .2 120 azar 100`, `v.py .1 120 tabla 100` (tablas), `w.py` y `w1.py` (arreglos fallidos; `40 azar 400`, `40 azar 600`, `80 tabla 500`), `nuc.py` (núcleo real). El número de mundos depende del tiempo: cada orden para a los 30 s.
