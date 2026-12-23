# Ventanas con lecturas erróneas y costes distintos (23-12-2026)

## Respuesta
1. **Con costes distintos sobrevive una garantía de cociente, no la fórmula G.** El *algoritmo de precios* paga como mucho max(k,m) veces el certificado mínimo de cada cadena, con cualquier coste y cualquier número de ventanas. Ese factor no se puede bajar. La regla de la derecha lo pierde: su cociente no tiene tope. (DEMOSTRADO)
2. **La garantía de «peor exceso» dice poco.** Con coste 1 y n = cw, leerlo todo tiene un peor exceso de cd, casi el óptimo d⌊(n+1)/(w+1)⌋ más el resto. (DEMOSTRADO)
3. **Con ruido independiente y relecturas, sobrevive «acertar todo con probabilidad ≥ 1−δ».** El coste inevitable es C\*(x)·ln(1/δ)/D cuando δ→0, y se alcanza. C\* es el certificado *fraccionario*, que puede ser mucho menor que C.
4. **Con muchas ventanas hay otro coste inevitable:** un logaritmo del número de ventanas, repartido según los costes (Teorema 5).
5. **Si releer repite el mismo error, no hay garantía para todas las cadenas.** Solo se salvan las ventanas con margen.

Las técnicas son conocidas (precios, cambio de medida, prueba secuencial). No afirmo que los enunciados sean nuevos.

## Notación
n bits, ancho w, umbral 1<k<w, m = w−k+1, d = max(k,m)−1. Leer el bit i cuesta cᵢ>0. Ventana *positiva*: al menos k unos; si no, *negativa* (al menos m ceros). *Ganadores*: unos si es positiva, ceros si es negativa; su *necesidad* es k o m.

- **C(x)**: coste del certificado mínimo.
- **Conjunto crítico** de una ventana con s ganadores y necesidad r: s−r+1 de sus ganadores. Cambiarlos todos cambia la respuesta de la ventana.
- Un conjunto certifica x si y solo si toca todos los conjuntos críticos: en una ventana contiene al menos r ganadores exactamente cuando deja fuera como mucho s−r.
- **C\*(x)** = mín Σcᵢuᵢ con u ≥ 0 y Σ_{i∈A}uᵢ ≥ 1 para cada conjunto crítico A. Es la relajación lineal de C, luego C\* ≤ C.

En una ventana con s ganadores y costes 1, C = r y C\* = s/(s−r+1) (cota inferior: promediar las restricciones). Con s = w, C/C\* = km/w.

# A. Costes distintos, lecturas exactas

## Teorema 1 (algoritmo de precios). DEMOSTRADO
Cada bit empieza con precio residual cᵢ. Mientras haya una ventana sin decidir, con a unos y b ceros conocidos:
- α = k−a, β = m−b, M = max(α,β). Se toman M bits cualesquiera sin leer de esa ventana: el conjunto S.
- Se resta a todos ellos el menor residual de S, y se lee uno que quede a cero.

> Para toda x y todos los costes, coste(x) ≤ max(k,m)·C\*(x) ≤ max(k,m)·C(x).

*Prueba.*
1. Quedan α+β−1 bits sin leer en la ventana, y α+β−1 ≥ M porque α,β ≥ 1. S existe.
2. Sea la ventana positiva en x, con s unos (el otro caso es simétrico). Sin leer hay s−a unos. Fuera de S quedan α+β−1−M = min(α,β)−1 ≤ α−1 bits sin leer. S contiene al menos s−a−(α−1) = s−k+1 unos, es decir, un conjunto crítico entero.
3. Sea u factible para C\*. Por 2, Σ_{i∈S}uᵢ ≥ 1 en cada paso. Si el paso t resta δₜ, lo restado a cada bit no pasa de cᵢ, así que Σcᵢuᵢ ≥ Σₜδₜ Σ_{i∈Sₜ}uᵢ ≥ Σₜδₜ.
4. Cada bit leído tiene residual cero: su coste es todo lo que se le restó. Coste ≤ Σₜδₜ|Sₜ| ≤ max(k,m)·Σₜδₜ. ∎

**El factor es el mejor posible.** Sea n = w y k ≤ m (si no, se cambian ceros y unos). k−1 bits cuestan ε y m cuestan 1. El adversario contesta 1 en los baratos y 0 en los caros, salvo en el último caro, donde contesta 1. La ventana no se decide antes de leer los m caros. El certificado cuesta como mucho 1+(k−1)ε: cociente ≥ m/(1+(k−1)ε) → m. ∎

**La regla de la derecha no tiene tope.** w = n = 3, k = 2, costes (1,1,H), x = 110: paga H+2 y el certificado cuesta 2.

CONOCIDO: el factor óptimo con precios para una función monótona ([Cicalese y Laber, 2008](https://www.springerprofessional.de/en/function-evaluation-via-linear-programming-in-the-priced-informa/2759442), visto solo en el buscador) y para funciones simétricas ([Cicalese y otros, 2010](https://arxiv.org/abs/1006.4136), leído el resumen). Aquí hay muchas ventanas a la vez y se compara con C\*.

## Teorema 2 (una ventana, exceso exacto). DEMOSTRADO
Con n = w y costes ordenados c₍₁₎ ≤ … ≤ c₍w₎, el menor peor exceso es **c₍w−d₎+…+c₍w−1₎**: los d+1 más caros menos el mayor. Lo alcanza leer de barato a caro.

*Cota superior.* Los ganadores leídos son los más baratos, luego su coste es C. Sobran solo perdedores: como mucho d, y ninguno es el último leído. Su coste no pasa del de los puestos w−d…w−1.
*Cota inferior.* Es el Teorema 3 con F = los d+1 más caros. ∎

## Teorema 3 (exceso inevitable con varias ventanas). DEMOSTRADO
Sea F un conjunto de posiciones *libres* tal que ninguna ventana tiene más de d+1. Sean F₁,…,F_J los distintos conjuntos de d+1 libres que aparecen en alguna ventana, y supongamos que son disjuntos.

> Todo algoritmo determinista exacto tiene un peor exceso ≥ Σⱼ (c(Fⱼ) − máx de c en Fⱼ).

*Prueba.* Sea k ≤ m, d = m−1. El adversario contesta 1 en lo no libre; en lo libre, 0, salvo que el bit esté en un Fⱼ con d ceros ya leídos: entonces 1. Ninguna ventana pasa de d ceros. Al parar, toda ventana tiene, pues, k unos leídos: los unos leídos certifican y el exceso es al menos el coste de los ceros leídos (Lema 3 de `ventanas/DEMOSTRACION.md`, que vale igual con costes). La ventana de Fⱼ tiene k−1 fijos, así que necesita un uno de Fⱼ, que solo llega tras leer d ceros allí. Se lee Fⱼ entero y sus ceros cuestan c(Fⱼ) menos un bit. ∎

## Teorema 4 (leerlo todo casi basta para el peor exceso). DEMOSTRADO
Sea n = cw, con ventanas disjuntas W₁…W_c. Sea V el mejor peor exceso y c₍d+1₎,ⱼ el (d+1)-ésimo mayor coste de Wⱼ.

> V ≤ U := Σⱼ (suma de los d mayores costes de Wⱼ), y U ≤ 2V + Σⱼ (máxⱼ − c₍d+1₎,ⱼ).

*Prueba.* Un certificado tiene en cada Wⱼ al menos min(k,m) = w−d bits; leerlo todo sobra, pues, como mucho U. Para lo segundo se aplica el Teorema 3 a las Wⱼ impares, con Fⱼ = sus d+1 más caros, y luego a las pares. Entre dos elegidas hay w posiciones, así que ninguna ventana toca las dos. Una de las dos mitades da V ≥ ½Σⱼ(suma de los puestos 2…d+1), y esa suma es la de los d mayores menos (máxⱼ − c₍d+1₎,ⱼ). ∎

**Coste 1, n = cw.** El peor exceso de leerlo todo es exactamente cd: si los unos ocupan las últimas min(k,m) posiciones de cada periodo w (suponiendo k ≤ m), todas las ventanas son positivas y esos unos certifican. Frente a la densidad óptima d/(w+1), solo se gana un factor (w+1)/w. *Consecuencia:* el ahorro de la regla de la derecha está en las cadenas fáciles, no en su peor exceso.

# B. Lecturas con error independiente
Cada lectura sale cambiada con probabilidad p<½ conocida, independiente también al releer. b = ln((1−p)/p) y D = (1−2p)b. Se exige acertar **todas** las ventanas con probabilidad ≥ 1−δ para **toda** x. Coste = esperanza de Σcᵢ·lecturas.

## Teorema 5 (costes inevitables). DEMOSTRADO
**(a) Cadena a cadena.** Para toda x y δ<½, coste(x) ≥ C\*(x)·kl(δ,1−δ)/D ≥ C\*(x)·ln(1/(2,4δ))/D.

*Prueba.* Sea A crítico y z = x con A cambiado. El suceso «se da la respuesta de x» tiene probabilidad ≥ 1−δ con x y ≤ δ con z. Por la desigualdad de cambio de medida, D·Σ_{i∈A}E[Nᵢ] ≥ kl(δ,1−δ). Luego E[N]·D/kl es factible para C\*. ∎

**(b) Muchas ventanas.** Sean J ventanas disjuntas, un bit iⱼ en cada una (por ejemplo, el más caro), S = Σc_{iⱼ}, qⱼ = c_{iⱼ}/S, H(q) = −Σqⱼ ln qⱼ y δ' = δe/(e−1) < 1. Hay una x con

> coste(x) ≥ (1−δ')·(S/D)·[ ln((1−δ')/δ') + H(q) − 0,87 ].

*Prueba.*
1. En cada ventana se fijan k−1 unos y el resto a cero, salvo iⱼ, que vale 0 o 1 a cara o cruz. De iⱼ depende la respuesta. Lo demás se da por sabido.
2. Tras las lecturas, los iⱼ siguen independientes. Sea εⱼ ≤ ½ la probabilidad posterior del valor menos probable. La de acertar todo es ≤ Π(1−εⱼ) ≤ e^(−Σ), con Σ = Σεⱼ. Luego E[1−e^(−Σ)] ≤ δ, y como 1−e^(−s) ≥ (1−1/e)min(s,1), E[min(Σ,1)] ≤ δ'. En particular P(Σ ≤ 1) ≥ 1−δ'.
3. Cada lectura de iⱼ suma en media D al logaritmo de razón a favor de la verdad. Por Wald, D·E[Nⱼ] = E[g(εⱼ)], con g(ε) = (1−2ε)ln((1−ε)/ε) ≥ 0.
4. g(ε) ≥ ln(1/ε) − 0,87 en (0,½] (la diferencia es 2ε·ln(1/ε) − (1−2ε)ln(1−ε); su máximo, 0,8681, está calculado en una malla de 200.001 puntos. Sin ordenador vale 1,43 en lugar de 0,87, porque los sumandos no pasan de 2/e y ln 2).
5. Por Gibbs, Σqⱼ ln(1/εⱼ) = H(q) + Σqⱼ ln(qⱼ/εⱼ) ≥ H(q) + ln(1/Σ).
6. En Σ ≤ 1 se aplica Jensen a ln(1/Σ), con E[Σ | Σ≤1] ≤ δ'/(1−δ'). Fuera se usa g ≥ 0. Si el corchete es negativo no hay nada que probar. La media sobre las x del paso 1 cumple la cota, luego alguna x también. ∎

Con costes iguales, H = ln J: aparece J·ln(J/δ)/D. El riesgo óptimo que sale del paso 5 es **δⱼ proporcional al coste**.

CONOCIDO para una ventana: cerca de w·ln(min(k,m)/δ)/D lecturas en el peor caso, con un factor de hasta 2 entre cotas ([Wang y otros](https://arxiv.org/abs/2403.07227), leído el resumen).

## Teorema 6 (trasladar cualquier algoritmo exacto). DEMOSTRADO
Cada lectura de i se sustituye por relecturas hasta que |votos a 1 − votos a 0|·b ≥ ln((1−δᵢ)/δᵢ), con Σδᵢ ≤ δ. Sea P(x) lo que lee el algoritmo exacto y τᵢ = (ln((1−δᵢ)/δᵢ)+b)/D.

> Acierta todo con probabilidad ≥ 1−δ y coste(x) ≤ Σ_{i∈P(x)}cᵢτᵢ + δΣᵢcᵢτᵢ.

*Prueba.* La prueba secuencial falla con probabilidad ≤ δᵢ y su media es ≤ τᵢ (Wald; el salto final no pasa de b). Si ningún bit falla, el recorrido es P(x). Visitar un i fuera de P(x) exige un fallo previo en otro bit, independiente de las lecturas de i: probabilidad ≤ δ. ∎

- Con la regla de la derecha y coste 1 sobrevive C+G, multiplicado por τ ≈ ln(n/δ)/D.
- Con el algoritmo de precios y δᵢ = δ/n, el término principal es ≤ max(k,m)·C\*(x)·τ. Frente a 5(a), se pierde como mucho max(k,m) y el logaritmo de n, para toda x y todo δ.

## Teorema 7 (se alcanza C\*). DEMOSTRADO
Para p, n y costes fijos hay un algoritmo con error ≤ δ y, **para toda x**, coste(x)/ln(1/δ) → C\*(x)/D cuando δ→0.

*Algoritmo*, con ζ>0 y a = ln(2/δ):
1. **Tantear.** Prueba secuencial en cada bit con error 1/(n·ln(1/δ)). Da x̂.
2. **Confirmar.** Se resuelve C\*(x̂), con solución u ≤ 1. Se hacen ⌈(1+ζ)uᵢa/D⌉ lecturas nuevas de cada i. ℓᵢ = b·(votos a favor de x̂ᵢ − votos en contra). Si Σ_{i∈A}ℓᵢ ≥ a para todo conjunto crítico A de x̂, se responde según x̂. Basta mirar en cada ventana los ℓ más pequeños.
3. **Si no,** prueba secuencial en cada bit con error δ/(2n), con lecturas nuevas.

*Error.* Si la respuesta de x̂ es falsa en una ventana, la x real cambia al menos un conjunto crítico A de x̂. Para ese A fijo, Σ_Aℓ es el logaritmo de la razón de verosimilitud de lo falso frente a lo cierto; por Markov llega a a con probabilidad ≤ e^(−a) = δ/2. El paso 3 añade δ/2.

*Coste.* El paso 1 cuesta O(ln(n·ln(1/δ))). El paso 2 con x̂ = x cuesta (1+ζ)C\*(x)a/D + Σcᵢ; con x̂ ≠ x cuesta O(ln(1/δ)), con probabilidad ≤ 1/ln(1/δ). Con x̂ = x, la media de Σ_Aℓ es ≥ (1+ζ)a y hay N_A = O(a) lecturas de ±b: por Hoeffding no llega a a con probabilidad ≤ exp(−ζ²a²/(2b²N_A)) → 0 exponencialmente en a. El paso 3 cuesta O(ln(n/δ)) y ocurre con probabilidad O(1/ln(1/δ)): aporta O(1). Se divide por ln(1/δ) y se hace ζ→0 despacio. La cota inferior es 5(a). ∎

**Qué significa.** Con seguridad muy alta el exceso G desaparece del término principal: tantear es barato y lo caro es confirmar. Conviene repartir las confirmaciones entre todos los ganadores, no releer k de ellos. Con w = 9, k = 5 y todo unos, C = 5 y C\* = 9/5: releer un certificado mínimo cuesta 2,8 veces más.

CONOCIDO: el esquema de cota y seguimiento con costes ([Kanarios y otros, 2024](https://arxiv.org/abs/2402.16710), leído el resumen). El certificado fraccionario también (Tal; Gilmer, Saks y Srinivasan; visto solo en el buscador).

# C. Otros errores

## Proposición 8 (el error se repite al releer). DEMOSTRADO
**Azar, probabilidad p por bit.** Con J ventanas disjuntas, todo método falla en alguna x con probabilidad ≥ 1−(1−p)^J, aunque lo lea todo: en la familia de 5(b), cada iⱼ se acierta como mucho con probabilidad 1−p, y son independientes.
*Lo que sobrevive:* sea s el número de unos y γ = |s−k+½|. Se lee todo y se compara el recuento con pw+(1−2p)(k−½). Por Hoeffding y la suma sobre ventanas, acierta con probabilidad ≥ 1−δ todas las que cumplan γ ≥ √(w·ln((n−w+1)/δ)/2)/(1−2p).

**Adversario, hasta e errores por ventana, e < min(k,m).** Con o unos observados, los reales posibles son los de [o−e, o+e]. La respuesta es segura si y solo si o ≥ k+e o o ≤ k−1−e. Se para con k+e unos leídos (sí), m+e ceros (no), o k−e unos y m−e ceros (dudosa). Siempre se certifican las ventanas con al menos k+2e unos o m+2e ceros reales; con menos margen, el adversario puede impedirlo.

## Proposición 9 (hasta E mentiras en total, con relecturas). DEMOSTRADO
Leer cada bit hasta que un valor tenga E+1 votos acierta siempre y cuesta ≤ (E+1)·coste exacto + E·máx cᵢ. Todo algoritmo determinista correcto paga ≥ (E+1)·C\*(x) cuando no hay mentiras.
*Prueba.* E+1 votos no pueden ser todos mentira, y sobran como mucho E lecturas. Si un conjunto crítico A tuviera ≤ E lecturas, la misma transcripción valdría para la cadena con A cambiado. Luego N/(E+1) es factible para C\*. ∎

# Comprobaciones (MEDIDO)
Programas: `juegos.py`, `resumen_juegos.py`, `ruido.py`. Datos: `juegos.jsonl`, `ruido.jsonl`, `resumen_juegos.txt`.

- **1.144 juegos exactos**, w de 3 a 5 y n ≤ 7: 26 con costes iguales y 1.118 con costes al azar de 1 a 6. Con costes iguales sale la fórmula G. La cota del Teorema 3 nunca supera el valor real; lo iguala en 819 de 1.118, y en 303 de 303 con n = w.
- **Teorema 1:** sin fallos en todas las cadenas de esos juegos. Con C\* calculado por programación lineal, 0 fallos en 816 casos; el mayor cociente fue 0,85 del límite.
- **Peor exceso frente al óptimo**, media en los 1.118 juegos: precios 1,10 (máximo 2,25); derecha 1,20 (máximo 6).
- **Teorema 6**, simulación con n = 30, w = 7, k = 3, p = 0,1, δ = 0,05 y 4.000 cadenas por fila:

| Costes | Riesgo por bit | Fallo | Coste medio | Cota |
|---|---|---|---|---|
| iguales | igual | 2,3 % | 106,4 | 146,6 |
| 50 y 1 | igual | 2,9 % | 787,0 | 1.097,5 |
| 50 y 1 | según coste | 0,6 % | 816,7 | 934,3 |

**Resultado negativo:** repartir el riesgo según el coste mejora la cota, pero aquí gastó un 3,8 % más. Los votos son enteros y el umbral se redondea hacia arriba. No es una comparación a igual riesgo: también falló menos.

No se ha simulado el Teorema 7.

# Qué queda abierto
1. **El exceso óptimo exacto con costes y varias ventanas.** El Teorema 3 no siempre llega: falla también con coste 1 en n = 7, w = 4 (da 2 y el valor es 3), porque no recoge el Paso 7 de la prueba original.
2. **CONJETURA:** V no pasa de la suma de los d mayores costes de cada tramo de w+1, con el mejor desplazamiento. Se cumple en 1.118 de 1.118 juegos, pero todos con n ≤ 7. La regla de la derecha no lo consigue siempre (1.095 de 1.118).
3. **CONJETURA:** el peor exceso de precios está a un factor constante del óptimo. Solo hay casos pequeños.
4. La constante exacta con ruido y δ moderado: entre 5 y 6 quedan hasta max(k,m) y la diferencia entre ln n y ln J.
5. Ruido con p desconocida, distinta por bit o correlacionada. Con p distinta y conocida, 5(a) cambia D por Dᵢ; no he escrito el resto.
6. Falta revisión externa. No se ha probado con datos reales.
