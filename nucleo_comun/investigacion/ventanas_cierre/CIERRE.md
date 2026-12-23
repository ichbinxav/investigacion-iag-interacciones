# Cierre del área «Teoría de Interacciones» (23-12-2026)

Lo marcado **[R]** está *reparado o añadido aquí, sin segunda revisión*. Lo demás viene de los cuatro informes y pasó la revisión. Todo es trabajo de agentes: falta un matemático de fuera. No se afirma novedad.

Notación: n bits, ventanas de ancho w, umbral k, m = w−k+1, d = máx(k,m)−1. *Exceso* = lecturas menos certificado mínimo de esa cadena. En fallos, d = f+1 (se avisa cuando se usa así).

## Respuestas finales

### 1. Bordes: k = 1 y k = w
**El peor exceso es (w−1)·⌊(n+1)/(w+1)⌋**, tanto para la regla de la derecha como para el mejor algoritmo determinista exacto (DEMOSTRADO). Para todo umbral, con n−w = q(w+1)+r:

> d(1+q) + [mín(k,m) ≥ 2]·mín(d, máx(0, r−2)).

Cambia porque un solo dato cierra la ventana: dos lecturas seguidas se reparten un único presupuesto de w−1 sobrantes.

- **Con azar [R, DEMOSTRADO].** En el borde, todo lector con azar tiene en alguna cadena un exceso esperado ≥ ½(w−1)⌊(n+1)/(w+1)⌋. Con n = w ese valor, (w−1)/2, es exacto. Es decir, el azar ahorra como mucho la mitad (sección A).
- **Aviso [R, DEMOSTRADO].** Leerlo todo tiene un peor exceso de exactamente n − ⌊n/w⌋·mín(k,m), para todo n y todo umbral. Con n = cw es cd, muy cerca del óptimo. «Óptima en peor exceso» no acredita ahorro práctico.

### 2. Azar y media
- **Peor caso.** El azar siempre mejora a la larga, pero ahorra como mucho el 50 % del exceso, y menos de 2/√w si k ≥ ⌈√w⌉ (con k ≤ m). Con una ventana el valor exacto es kd/(k+1) (DEMOSTRADO).
- **Media de bits independientes.** Que la regla de la derecha sea óptima queda **DEMOSTRADO [R] para n ≤ w+1 y para w = 2 con cualquier n**, con todo k y todo p. Para el resto es CONJETURA, reducida ahora a una sola desigualdad (sección B). Se cumple en las 349.776 combinaciones de estado y parámetros probadas (n ≤ 8), no solo desde el inicio.
- **En la práctica.** No hay motivo medido para buscar otro orden con bits independientes. Fuera de los casos demostrados no se puede decir que «baste».

### 3. Ruido y costes
- **Costes distintos.** El algoritmo de precios paga ≤ máx(k,m)·C\*(x). Ese factor es el mejor posible **entre algoritmos deterministas**. Con azar no puede bajar de (máx(k,m)+1)/2; con una ventana y k = 1 o k = w, el mejor es exactamente (w+1)/2 **[R]** (sección C).
- **Ruido con δ moderado.** La promesa anterior era falsa. **Reparada [R] con otro algoritmo**, por fases: el coste es ≤ 6·máx(k,m)·C\*(x)·(ln(n/δ)+términos menores)/D para toda x, todo δ < ½ y todos los costes, sin depender de lo dispares que sean (sección D).
- **δ → 0.** El coste inevitable C\*(x)·ln(1/δ)/D se alcanza. Ya está simulado: la ventaja llega tarde (sección E).
- **Error que se repite al releer.** No hay garantía para todas las cadenas; solo para ventanas con margen.

### 4. Descubrir frente a certificar
- El sobrecoste es O(1/(f+1)) en todo problema finito con preguntas repetibles. Al identificar el estado, **A_d** (medido contra el certificado fraccionario) acaba siendo exactamente periódico. El sobrecoste real por f+1 solo está probado que **se acerca** a una función periódica.
- «Una constante dividida por f+1» es falsa en general. El ejemplo original no lo probaba; el de la revisión sí. Lo he comprobado (sección F).
- **128 posiciones y dos fallos:** mínimo 14,02 % (a mano, **6,72 %**, no 6,73 %) y máximo 37,50 %.
- **Promesa del 5 %:** imposible hasta f = 7; posible desde f = 22, **ahora con programa propio y comprobación en fracciones [R]**. A mano, sin ordenador, desde f = 29 **[R]** (sección G). De 8 a 21 sigue abierto.

## Qué se corrige

| Afirmación | Decisión |
|---|---|
| «Con δ moderado, precios pierde como mucho máx(k,m) y logaritmos» | **Retirada** para ese algoritmo. Sustituida por el Teorema D |
| «El factor máx(k,m) no se puede bajar» | Corregida: solo sin azar |
| «La mejora demostrada del azar es exponencialmente pequeña» | Corregida: con k fijo es del orden de 1/w^(k+3); es exponencial si k crece en proporción a w |
| «El azar solo protege de cadenas elegidas sin ver el sorteo» | Retirada. La mejora calculada (9,8–13 %) vale también si el adversario ve lo ya sorteado; no puede ver el sorteo futuro |
| «Con bits independientes basta la regla actual» | Limitada a lo demostrado y lo medido |
| El sobrecoste por f+1 «acaba siendo periódico» | Corregida: exacto para A_d, en el límite para el real |
| 4 estados y 3 preguntas refutan la forma literal | Retirada como prueba. Vale el ejemplo de 4 estados y 4 preguntas |
| «Al menos 6,73 %» y «5,05 %» | 6,72 % y 5,04 %, redondeando hacia abajo |
| Precios: 2,25 veces el peor exceso óptimo como máximo | Era el máximo de aquel banco. Hay un caso con 3,00 |
| C_d/d → C\* | Se añade CONOCIDO |

## La revisión, comprobada
- **Aciertos.** He rehecho a mano el contraejemplo del ruido (4,88 + 0,0588·H) y además lo he simulado. También el de 4 estados y 4 preguntas, el redondeo de 43/639 y el tamaño de M. Son correctos.
- **Se queda corta en el ruido.** Falla el algoritmo, no el objetivo: con otro algoritmo la garantía sí existe.
- **Matiz.** El «hasta un 7 %» de ganancia no excluida en (33,17) es la estimación de una sola cadena, no una cota demostrada.
- **Lo que dejó sin comprobar de XLIV** está rehecho en G. Las tablas en coma flotante del azar (9,8–13 %) siguen sin repetirse.

# Demostraciones añadidas [R]

## A. Azar en los bordes. DEMOSTRADO
Por simetría, k = 1; d = w−1.

*Cota inferior.* Se ponen J = ⌊(n+1)/(w+1)⌋ bloques de w posiciones separados por un uno fijo; el resto, unos. Cada bloque lleva exactamente un uno, en un sitio uniforme e independiente.
1. Toda ventana que no es un bloque contiene un uno fijo; los bloques contienen el suyo. Todas son positivas, así que los unos leídos certifican y el exceso es ≥ los ceros leídos.
2. Para decidir un bloque hay que leer su único uno. Se lea en el orden que se lea, cada uno de sus w−1 ceros sale antes con probabilidad ½.
3. Son (w−1)/2 ceros esperados por bloque. Por Yao, alguna cadena cumple la cota. ∎

*Exacto con n = w.* En orden aleatorio, con u ≥ 1 unos se leen de media (w+1)/(u+1) posiciones y C = 1: exceso ≤ (w−1)/2. Sin unos el exceso es 0. ∎

*Leerlo todo.* Su exceso es n−C(x). Hay ⌊n/w⌋ ventanas disjuntas y cada una exige ≥ mín(k,m) datos. Se alcanza (si k ≤ m; si no, se cambian ceros y unos) poniendo unos justo en las últimas k posiciones de cada periodo w: toda ventana tiene k unos y hay k⌊n/w⌋ en total. ∎

*Cálculo (MEDIDO).* En 14 casos con k = 1 (w ≤ 5, n ≤ 6), el valor exacto por programa lineal nunca baja de la cota y la iguala en los 4 con n = w. Con w = 3, n = 6 sale 1,333 frente a 2 sin azar.

## B. La media: reducción y casos demostrados
Un *estado* dice qué bits se conocen y cuáles no. V es el mínimo de lecturas esperadas que faltan. π₁ = p, π₀ = 1−p.

**Desigualdad de intercambio I.** Sea W la primera ventana sin decidir, r su posición oculta más a la derecha y u < r otra oculta de W. Supongamos que el valor v en una de ellas ya decide W. I dice:

> V(u=v, r oculto) + π₁₋ᵥ·V(u=1−v, r=v) ≥ V(u oculto, r=v) + π₁₋ᵥ·V(u=v, r=1−v).

**Teorema B1. Si I vale en todos los estados, leer r es óptimo en todos los estados.** DEMOSTRADO

*Prueba.* Por inducción en el número de ocultos. Sea u ≠ r la primera lectura de un algoritmo óptimo.
- *Si W sigue sin decidir con los dos valores de u* (incluye que u esté fuera de W): por inducción, después conviene leer r en ambos casos. Leer u y r cuesta y enseña lo mismo que leer r y u.
- *Si no,* en W falta un solo dato de tipo v. Del otro tipo faltan al menos dos, porque hay al menos dos ocultos y su número es la suma de lo que falta menos uno. Tras u = 1−v conviene leer r, por inducción. Se compara con leer r y, si sale 1−v, leer u. Los casos con dos valores 1−v coinciden. La diferencia de costes es π_v veces (izquierda − derecha) de I, que es ≥ 0. ∎

**Teorema B2. I vale si se cumple una de estas dos condiciones.** DEMOSTRADO
- (i) *Ninguna otra ventana sin decidir contiene u.* Decidida W, u no importa. Queda V(r oculto) ≥ π_v V(r=v) + π₁₋ᵥV(r=1−v): saber r gratis nunca perjudica.
- (ii) *Toda ventana sin decidir que contiene u o r contiene los dos.* Solo cuenta cuántos unos y ceros hay entre ambos, y los dos lados son iguales. ∎

**Corolario. La regla es óptima en media, para todo k y todo p, si n ≤ w+1 o si w = 2.** DEMOSTRADO
- *n ≤ w+1.* Hay como mucho dos ventanas. Si u es la posición 1, solo está en la primera: (i). Si no, u y r están en las dos: (ii).
- *w = 2.* u es la primera posición de W; las demás ventanas que la contienen son anteriores y ya están decididas: (i). ∎

**MEDIDO.** En todos los estados con n ≤ 8, todo w, k ≤ m y p = 0,1, 0,35, 0,5 y 0,8 (349.776 combinaciones de estado, w, k y p): 0 casos en que leer r no sea óptimo. La desigualdad de intercambio, probada en más parejas de las que hacen falta: 1.480.640 veces, 0 fallos.

**Límite de esta vía (MEDIDO, en coma flotante).** Si en vez de ventanas se toman familias cualesquiera de conjuntos con umbrales mezclados, la desigualdad falla en 1 de 78.690 casos al azar (−0,0090). La prueba general tendrá que usar que las ventanas son intervalos con el mismo umbral, o alguna otra propiedad que las familias mezcladas no tienen.

## C. Precios y azar. DEMOSTRADO
**C1. Para todo n ≥ w, el factor de un algoritmo con azar no baja de (máx(k,m)+1)/2.** Sea k ≤ m. En la primera ventana, m posiciones cuestan 1 y las k−1 siguientes, ε. Todo lo demás cuesta ε y todo lo que cuesta ε vale 1. Entre las m caras hay un solo uno, en un sitio uniforme. Hay que leerlo, y sale de media en la lectura (m+1)/2. El certificado cuesta ≤ 1+nε: las ventanas siguientes tienen ya k unos baratos. Yao y ε → 0. ∎

**C2. Con n = w y k = 1 (o k = w), el mejor factor con azar es (w+1)/2, frente a w sin él.** Falta la cota superior.
1. Se lee en un orden sorteado hasta ver un uno. Con varios unos, el coste no pasa del que habría si solo existiera el más barato, i, y el certificado cuesta cᵢ. Sin unos el factor es 1. Basta, pues, el caso de un solo uno.
2. Por minimax, se fijan pesos yᵢ de suma 1 y se busca un orden bueno para Σᵢ(yᵢ/cᵢ)·(coste acumulado hasta i). La pareja i, j aporta yᵢcⱼ/cᵢ o yⱼcᵢ/cⱼ, según el orden.
3. Ordenando por cᵢ²/yᵢ creciente, cada pareja aporta la menor de las dos, que es ≤ √(yᵢyⱼ).
4. Total ≤ 1 + Σ_{i<j}√(yᵢyⱼ) = 1 + ½((Σ√yᵢ)²−1) ≤ 1 + (w−1)/2. ∎

Entre C1 y máx(k,m), el valor exacto para los demás casos queda abierto.

## D. Ruido con δ moderado: algoritmo por fases. DEMOSTRADO
Error independiente p < ½ conocido, b = ln((1−p)/p), D = (1−2p)b, M = máx(k,m), costes cᵢ > 0.

*Algoritmo.* 𝔅 son las potencias de dos 2ʲ que cumplen cᵢ/w ≤ 2ʲ ≤ 2ncᵢ para algún i. Se hacen fases j = mín, mín+1, … con lecturas nuevas en cada una:
- s(j) es el mayor exponente de 𝔅 que no pasa de j, y Eⱼ = 2^s(j).
- El riesgo de la fase es δⱼ = ε·2^−(j−s(j)), con ε = δ/(2|𝔅|).
- Se ejecuta el algoritmo de precios leyendo cada bit con prueba secuencial de error δⱼ/n. Si la suma de precios de los bits visitados fuera a pasar de M·Eⱼ, se abandona la fase. Si termina, se responde.

> **Teorema D.** Acierta todas las ventanas con probabilidad ≥ 1−δ y, para toda x y todo δ < ½,
> coste(x) ≤ 6·M·C\*(x)·[ ln(2n²(log₂(nw)+2)/δ) + b + 0,35 ] / D.

*Prueba.*
1. *Error.* Una fase sin lecturas falsas acaba bien o se abandona. Falla con probabilidad ≤ δⱼ. En cada s de 𝔅 los riesgos suman ≤ 2ε, y en total ≤ 2ε|𝔅| = δ.
2. *C\* está cerca de algún precio.* Los conjuntos críticos tienen ≤ w elementos. Si u es óptima para C\*, los i con uᵢ ≥ 1/w tocan todos los conjuntos críticos, luego C ≤ wC\*. Sea i el bit más caro de un certificado mínimo: cᵢ ≤ C ≤ ncᵢ. Queda cᵢ/w ≤ C\* ≤ ncᵢ. La potencia 2^j₀ con 2^(j₀−1) < C\* ≤ 2^j₀ está, pues, en 𝔅.
3. *Desde j₀, abandonar exige un fallo.* Sin lecturas falsas, precios gasta ≤ M·C\* ≤ M·Eⱼ y termina. Las fases son independientes: se llega a j₀+h con probabilidad ≤ εʰ ≤ 4⁻ʰ.
4. *Coste de una fase.* Es ≤ M·Eⱼ·(ln(n/δⱼ)+b)/D, porque la decisión de visitar un bit es anterior a sus lecturas (Wald). Con i = j−s(j), Eⱼ = 2^(j−i) y ln(n/δⱼ) = ln(n/ε)+i·ln 2. Como i·2⁻ⁱ ≤ ½, el coste es ≤ M·2ʲ·Λ/D, con Λ = ln(n/ε)+b+0,35.
5. *Suma.* Hasta j₀: ≤ 2·2^j₀. Después: Σ_{h≥1}4⁻ʰ2^(j₀+h) = 2^j₀. Total 3·2^j₀ < 6C\*.
6. |𝔅| ≤ n(log₂(nw)+2), y ln(n/ε) = ln(2n|𝔅|/δ). ∎

**Por qué funciona.** Antes de pagar algo muy caro, repite lo barato hasta que equivocarse sea tan improbable como caro es el gasto.

**Distancia al suelo.** Frente a C\*·ln(1/(2,4δ))/D quedan 6·máx(k,m), el logaritmo de n y constantes. No es óptimo.

**MEDIDO, y también en contra.** x = 110, costes (1,1,H), p = 0,1, δ = 0,05, 6.000 repeticiones:

| H | Algoritmo anterior | Por fases |
|---:|---:|---:|
| 1 | 4,95 | 11,26 |
| 100 | 10,01 | 14,99 |
| 10.000 | 554,86 | 15,02 |
| 1.000.000 | 60.004,88 | 14,97 |

En cadenas al azar (n = 12, w = 5, k = 3, costes 1 o 10⁴, 400 por fila) **el algoritmo por fases gasta más**, en múltiplos del suelo: 12,3 frente a 4,0 con δ = 0,05, y 3,5 frente a 1,7 con δ = 10⁻⁶. Compra una garantía para la cadena mala, no un ahorro medio.

## E. Confirmación secuencial para δ → 0. DEMOSTRADO
Mejora el paso 2 del Teorema 7 y quita el ajuste de ζ. Tras el tanteo x̂, se leen los bits por rondas en proporción a u (solución de C\*(x̂)) y se para en cuanto todo conjunto crítico A tiene Σ_Aℓ ≥ a = ln(2/δ). Si se llega al doble de lo previsto, 2uᵢa/D más un redondeo, se pasa al paso 3.

*Error.* Si x̂ da una respuesta falsa, algún conjunto crítico A está entero equivocado. Entonces exp(Σ_Aℓ) es una martingala no negativa de valor inicial 1, también con lecturas elegidas sobre la marcha: cada lectura la multiplica en media por p·(1−p)/p+(1−p)·p/(1−p) = 1. Por la desigualdad de Ville llega alguna vez a eᵃ con probabilidad ≤ δ/2. El paso 3 añade δ/2.
*Coste.* Con x̂ = x, y para cada η > 0, por Hoeffding todas las sumas pasan de a antes de (1+η) veces lo previsto, salvo probabilidad exponencialmente pequeña en a. El tope acota el resto. El caso x̂ ≠ x se trata como en el Teorema 7. Límite: C\*(x)/D. ∎

**MEDIDO.** n = w = 9, k = 5, p = 0,1, 150 repeticiones por fila. Coste·D/ln(1/δ); el objetivo es C\*:

| Cadena | C\* | δ = 10⁻³ | 10⁻¹² | 10⁻⁹⁶ | Bit a bit, 10⁻⁹⁶ |
|---|---:|---:|---:|---:|---:|
| nueve unos | 1,80 | 10,15 | 4,73 | 2,38 | 5,07 |
| siete unos | 2,33 | 14,90 | 5,37 | 2,96 | 5,06 |
| cinco unos | 5,00 | 17,83 | 8,99 | 5,80 | 5,08 |

Se acerca a C\*, pero **con δ = 10⁻⁶ o mayor gasta más que releer bit a bit** (7,75 frente a 6,27 con nueve unos). Con cinco unos no gana nunca en la tabla. Es un resultado teórico, no un método para los riesgos habituales. Con 150 repeticiones, los cero fallos observados no prueban nada a δ pequeño: lo garantiza la demostración.

## F. El ejemplo de 4 estados y 4 preguntas
He seguido la prueba de «ventanas_arbitro/REVISION.md»: las condiciones de separación, C_d(0) = d, C_d = ⌈3d/2⌉ en los demás estados y el plan (h,h,1,h+1) son correctos. d(R_d−1) es 0 si d es impar ≥ 3 y ≥ 2/5 si es par. Con d = 1 ese plan no se puede usar (h = 0); el enunciado ya lo excluye.

## G. Prometer el 5 % con 128 posiciones, ancho 16
Aquí d = f+1. El vector se lee por pasos: j ceros y un uno (j de 0 a 15), o 16 ceros (j = 16). El certificado simple del paso cuesta c(j) = 1 si j es 0 o 16, y 2 si no; la suma es C. Se pregunta por los primeros a bits pendientes: «sí» significa j < a.

**G1, a mano: exceso ≤ 3/(2(f+1)) para todo f. DEMOSTRADO**
1. *Árbol.* Primera pregunta, a = 8. Si «sí», a = 1; si «no», a = 16. Lo que queda (1 a 7, u 8 a 15) se parte por la mitad, con tres preguntas como mucho. Profundidad 2 para j = 0 y j = 16; ≤ 5 para el resto.
2. *Lo que ya sirve.* Para separar j de sus vecinos hay que haber preguntado a = j («no», cubre todos los ceros, si j ≥ 1) y a = j+1 («sí» con un solo uno, si j ≤ 15). Cada una ahorra una de las d copias del certificado.
3. *Exceso del paso.* j = 0: 2−1 = 1. j = 16: 2−1 = 1. Los demás: ≤ 5−2 = 3. Dividido por c(j), nunca pasa de 3/2.
4. Se suma y se divide por d·C. Al final de la línea se añaden ceros imaginarios. Si algo se contradice, se repite por mayoría, lo que no ocurre sin fallos. ∎

Da el 5 % desde f = 29, con cualquier longitud.

**G2, con cálculo: exceso ≤ 1,125001/(f+1) para f ≥ 3. DEMOSTRADO con ayuda de cálculo**
Un «sí» sobre a bits aísla el uno siempre que a ≤ j+1+k, donde k es el símbolo siguiente (16 si no hay más unos). Se busca una mezcla de árboles y un potencial h ≥ 0, con h(16) = 0, que cumplan en los 289 pares (j,k):

> E[profundidad − 1 si j ≥ 1 − mín(d, nº de «sí» que aíslan)] ≤ λ·c(j) + h(k) − h(j).

Al sumar los pasos el potencial se cancela y queda ≤ λ·C.
- La mezcla la propone un programa lineal propio, sin los archivos de XLIV. Pesos y potencial se redondean a millonésimas y las 289 desigualdades se comprueban con fracciones: λ = 1.125.001/1.000.000 con d = 4, 5, 6, 9, 15, 20, 21, 22 y 23. Para los demás d ≥ 4 vale porque aumentar d solo puede bajar el lado izquierdo.
- f = 22 da 4,8913 %; f = 21 da 5,1136 %. **El umbral f = 22 queda confirmado.**
- El óptimo numérico de esta familia sin tope de créditos es 9/8 (MEDIDO). Para bajar de f = 22 hace falta **otra clase de estrategia**, no afinar esta.

Con f = 2 mi mezcla da 39,1 %, peor que el 37,50 % de XLIV; ese dato sigue siendo suyo y no lo he repetido.

# Qué queda abierto
1. La desigualdad I para ventanas con w ≥ 3 y n ≥ w+2. Cerraría la conjetura de la media.
2. El valor exacto del peor exceso con azar en cadenas largas (w = 3, k = 2: entre 0,1333 y 0,2176 por posición) y una mejora demostrada que no sea diminuta.
3. El exceso óptimo exacto con costes y varias ventanas. La conjetura de los d más caros por tramo de w+1 sigue sin prueba; la revisión no encontró contraejemplo en 72.697 juegos, más 923.720 dirigidos con repetidos. Tampoco se sabe si precios está a un factor constante del óptimo.
4. El factor con azar y precios entre (máx(k,m)+1)/2 y máx(k,m), fuera de C2.
5. La constante con ruido y δ moderado. Ruido con p desconocida o correlacionada.
6. El 5 % con f de 8 a 21, y el valor exacto con dos fallos (14,02 % a 37,50 %).
7. Desde qué f empieza la periodicidad, si es exacta para funciones cualesquiera, y el coste cuando los fallos ocurren de verdad.
8. Revisión por una persona ajena, prueba con datos reales y novedad.

# Antecedentes
- Precios: [Cicalese y Laber, 2008](https://www.springerprofessional.de/en/function-evaluation-via-linear-programming-in-the-priced-informa/2759442) y [Charikar y otros, 2000](https://www.cs.princeton.edu/courses/archive/spr04/cos598B/bib/CharikarFGKRS.pdf), vistos en el buscador. La versión con [precios desconocidos, 2025](https://arxiv.org/abs/2511.06170) puede estar cerca del Teorema D: solo vista en el buscador, hay que leerla.
- Doblar el presupuesto, el principio de Yao, la desigualdad de Ville y ordenar por cociente son técnicas CONOCIDAS (conocimiento general).
- Ruido con δ → 0: [Garivier y Kaufmann, 2016](https://arxiv.org/abs/1602.04589), cuyo resumen leyó la revisión.
- La media con un solo umbral es un problema clásico; [ejemplo con intercambio](https://arxiv.org/abs/1109.3401), visto en el buscador. Dos búsquedas hoy no dieron el caso de ventanas solapadas; no prueba que sea nuevo.

# Archivos y cálculo
- «estados.c» y «estados.txt»: sección B. «hiper.c», «hiper2.c» y sus salidas: familias generales.
- «borde_azar.py» y «borde_azar.txt»: sección A.
- «fases.py» y «fases.txt»: secciones D y E. NumPy avisó de desbordamientos en un producto de matrices («fases.sal.txt»); no los he investigado. Solo afecta a la tabla de E.
- «prefijos.py», «prefijos.txt» y «prefijos.json»: sección G. La primera versión calculaba demasiado despacio y se cortó en 1,377; se corrigió el programa.
- Todo se lanzó con «turno.sh» y un solo proceso. No he medido por separado la espera y el cálculo de «estados»: 101 segundos entre los dos.
