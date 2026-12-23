# Un aviso de cambios que sí salta cuando el riesgo sube 2 o 3 veces (23-12-2026)

## Respuesta

**Sí se puede, y el diseño está en `detector.py`** (unas 20 líneas, sin dependencias). Pero con un 5 % de auditoría ningún detector ve pronto una subida al doble: falta información, no ingenio.

- **Por qué falla el actual.** Su apuesta más pequeña solo gana dinero, de media, si el riesgo supera **4,22 veces** lo prometido (promesa del 1 %) o **2,80 veces** (promesa del 2 %). Por debajo pierde capital en cada auditoría y puede no avisar nunca. Además arrastra lo perdido en el tramo bueno.
- **El nuevo.** Cinco apuestas ajustadas a subidas de 1,5, 2, 3, 5 y 10 veces, con un capital que recibe una unidad por caso y por eso nunca se agota (Shiryaev-Roberts). Tras avisar vuelve a cero.
- **Garantía demostrada.** Con umbral A, las falsas alarmas esperadas en N casos son como mucho **N/A**, para todo N, aunque haya reinicios y la tasa de auditoría cambie sobre la marcha.
- **Retraso.** Con promesa del 1 %, aviso medio a los 14.756 casos si el riesgo se dobla y a los 6.313 si se triplica (A = 100.000, auditoría del 5 %, peor estado inicial). Es entre 1,29 y 1,42 veces el mínimo posible. El actual no avisa en 100.000 casos en el 91 % y el 71 % de las simulaciones en las mismas condiciones, y en casi ninguna avisa si antes hubo un tramo bueno largo.
- **Auditoría variable** (2,5 % normalmente, 50 % cuando hay sospecha): con riesgo normal gasta la mitad. Tras un tramo bueno largo avisa igual o antes; si el cambio llega nada más empezar puede tardar algo más.

Las piezas son **conocidas**. Lo propio es el diagnóstico del detector actual, el ajuste a este problema y las cuentas. Todo está medido con fallos simulados, **no con votos ni documentos reales**.

## 1. Planteamiento e hipótesis

Los casos llegan en orden. En el caso i se fija una tasa de auditoría a_i que solo depende del pasado; una moneda independiente del caso decide si se audita. Si se audita, se ve X_i = 1 (fallo) o 0. F_i es todo lo visto hasta i.

**(H0)** Sin cambio, E[X_i | F_{i-1}, auditado] ≤ r. No hace falta independencia ni que el riesgo sea constante.

**(H1)** Desde un caso ν, E[X_i | F_{i-1}, auditado] ≥ q > r.

Para cada c con cr < 1, el factor de un caso auditado es L_c(1) = c y L_c(0) = (1−cr)/(1−r); el de un caso sin auditar es 1.

**Detector.** R_0^c = 0; R_i^c = (R_{i−1}^c + 1)·L_c(X_i). Se avisa tras una auditoría si la media ponderada R_i = Σ_c w_c R_i^c ≥ A (aquí w_c = 1/5). Al avisar se pone todo a 0.

## 2. Garantía de falsas alarmas

**Teorema 1 (DEMOSTRADO; la versión sin reinicios es CONOCIDA [1]).** Sea M_N el número de avisos en los primeros N casos. Bajo H0, **E[M_N] ≤ N/A** para todo N. Por tanto P(algún aviso en N casos) ≤ N/A y el primer aviso T cumple E[T] ≥ A.

*Demostración.*
1. L_c(x) = (1−cr)/(1−r) + x(c−1)/(1−r) es lineal y creciente en x, y vale 1 de media cuando la media de X es r. Luego bajo H0 su media condicionada es ≤ 1. Sin auditar vale 1.
2. Sea R̃_i el valor antes de un posible reinicio. Como los pesos suman 1, E[R̃_i | F_{i−1}] ≤ R_{i−1} + 1. La tasa a_i no importa porque está fijada antes de ver el caso.
3. Sea Z_i = A·M_i + R_i − i. Si no hay aviso, A·M_i + R_i = A·M_{i−1} + R̃_i. Si lo hay, R̃_i ≥ A, M sube uno y R_i = 0, luego A·M_i + R_i = A·M_{i−1} + A ≤ A·M_{i−1} + R̃_i.
4. Por 2 y 3, E[Z_i | F_{i−1}] ≤ Z_{i−1}. Con Z_0 = 0 y R_N ≥ 0: A·E[M_N] ≤ E[A·M_N + R_N] ≤ N.
5. P(M_N ≥ 1) ≤ E[M_N]. Para E[T], se para el mismo proceso en T: A·P(T ≤ N) ≤ E[min(T,N)] ≤ E[T]. Si E[T] es finito, P(T ≤ N) → 1 y sale A ≤ E[T]; si es infinito no hay nada que probar. ∎

*Generalización inmediata:* en vez de sumar 1 por caso se puede sumar cualquier δ_i ≥ 0 fijado antes de ver el caso, y entonces E[M_N] ≤ E[Σδ_i]/A. Contar casos (δ = 1) es lo que permite variar la auditoría sin tocar la garantía. Mientras se use la referencia, δ = 0.

*Comprobación (MEDIDO).* Árbol completo de posibilidades en cuatro casos pequeños, dos con auditoría variable: E[M_N]/(N/A) queda en 0,57, 0,34, 0,22 y 0,45 como máximo. Nunca pasa de 1.

**Variante «vida» (DEMOSTRADO; CONOCIDA, observación 2.7 de [1]).** Es la comparable con el detector actual: probabilidad de avisar **alguna vez** ≤ α. En vez de sumar 1 se suma π_i, con Σπ_i = 1, y se avisa al llegar a 1/α. *Prueba:* S_i + Σ_{k>i} π_k es una supermartingala no negativa que empieza en 1; por la desigualdad de Ville pasa de 1/α con probabilidad ≤ α. ∎ Uso π_i = m/((i+m−1)(i+m)), m = 2.000 casos, fijado antes de medir.

## 3. Por qué falla el detector actual

Su factor con apuesta k/r es 1 + k(1−r)/r si hay fallo y 1−k si no, con k = 0,1, 0,2, 0,4 y 0,7. Avisa cuando la media de los cuatro capitales llega a 20.

**Teorema 2 (DEMOSTRADO).** Con fallos independientes de probabilidad q, sea g_k(q) = q·ln(1+k(1−r)/r) + (1−q)·ln(1−k).
(a) g_k(q) < 0 si y solo si q < p*_k = −ln(1−k) / [ln(1+k(1−r)/r) − ln(1−k)].
(b) Si q < p*_k para las cuatro y los capitales en el momento del cambio son e_k < 20, P(avisar alguna vez) ≤ Σ_k (e_k/20)^{θ_k}, donde θ_k > 0 es la solución positiva de E_q[factor^θ] = 1.

*Demostración.* (a) g_k es lineal y creciente en q; p*_k es su cero. (b) φ(θ) = E_q[factor^θ] es convexa, φ(0) = 1, φ'(0) = g_k(q) < 0 y φ → ∞ porque un factor es mayor que 1; hay una única raíz θ_k > 0. Entonces capital^{θ_k} es una martingala no negativa y, por Ville, el capital k llega a 20 con probabilidad ≤ (e_k/20)^{θ_k}. Para que la media llegue a 20, alguno tiene que llegar a 20. Se suman las cuatro. ∎

| Promesa r | Riesgo mínimo que hace crecer alguna apuesta | En veces |
|---|---|---|
| 1 % | 4,22 % | 4,22 |
| 2 % | 5,60 % | 2,80 |

- En votos el riesgo tras el cambio era del 3,44 %: por debajo del 4,22 %. No era mala suerte; el detector iba perdiendo de media.
- Aun empezando con capital intacto, si el riesgo del 1 % pasa al 2 %, la probabilidad de que avise alguna vez es ≤ 0,51. MEDIDO en 100.000 casos: 0,09.
- Cada auditoría con riesgo del 0,41 % le quita de media 0,095 al logaritmo del capital de la apuesta menor. Tras 125 auditorías queda dividido por unas 150.000 (DEDUCIDO). Por eso, incluso cuando la deriva es positiva, el retraso crece con lo que duró el tramo bueno.

## 4. Retraso del detector nuevo

**Teorema 3 (DEMOSTRADO).** Sea g_c(q) = q·ln c + (1−q)·ln((1−cr)/(1−r)). Bajo H1, sea cual sea el pasado y el momento del cambio, el número esperado de auditorías desde el cambio hasta el aviso es como mucho

 min sobre c con g_c(q) > 0 de [ln(A/w_c) + ln c] / g_c(q).

Con tasa fija a, los casos esperados son ese número dividido entre a. Con tasa variable, como mucho dividido entre la tasa baja.

*Demostración.* Tras el cambio, R_i ≥ w_c R_i^c ≥ w_c·Π L_c(X_j), producto sobre los casos desde ν, porque R^c_{ν−1} + 1 ≥ 1. Sea S_n la suma de ln L_c en las n primeras auditorías tras el cambio. El aviso llega como tarde en τ = primera n con S_n ≥ b = ln(A/w_c). Como ln L_c crece con X, S_n − n·g_c(q) es submartingala; sus pasos están acotados, y parando en min(τ,n) queda g_c(q)·E[min(τ,n)] ≤ E[S_{min(τ,n)}] ≤ b + ln c, porque antes de cruzar S < b y un paso sube como mucho ln c. Se hace n → ∞. Cada espera entre auditorías dura 1/a de media, y vale la identidad de Wald. ∎

La apuesta c = 1,5 gana de media desde 1,23 veces la promesa (r = 1 %), así que toda subida mayor se acaba detectando.

## 5. El mínimo posible

Sea D = kl(q, r) la información que da una auditoría y kl(x,y) la divergencia entre dos monedas.

**Teorema 4 (DEMOSTRADO; argumento clásico).** Vale para fallos independientes, r antes y q después, y para cualquier detector, también con auditoría variable.
(a) *Horizonte.* Si avisa sin cambio con probabilidad ≤ α, y con el cambio desde el principio avisa con probabilidad β ≥ α dentro de una ventana, entonces kl(β, α) ≤ D·E_q[auditorías en la ventana].
(b) *Vida.* Si P(avisar alguna vez sin cambio) ≤ α y siempre detecta, E_q[auditorías] ≥ ln(1/α)/D.
(c) *Tasa de falsas alarmas.* Si E[T] ≥ A auditorías sin cambio, para cada m < A existe un momento de cambio tras el cual la probabilidad β de avisar en m auditorías cumple β ≤ m/A o kl(β, m/A) ≤ m·D.
(d) *Garantizar «nunca» tiene precio.* Con P(avisar alguna vez) ≤ α, entre los K primeros bloques de m auditorías hay uno con β·ln(K(1−α)/α) − ln 2 ≤ m·D: el retraso en el peor momento crece sin límite, al menos como el logaritmo de la edad del sistema.

*Demostración.* (a) La divergencia entre las leyes de lo observado con y sin cambio es D·E_q[auditorías] (regla de la cadena; las monedas de auditoría tienen la misma ley en ambos mundos). Procesar los datos no la aumenta: el suceso «avisa» da kl(β, P_r(avisa)) ≤ D·E_q[auditorías], y kl(β,·) decrece hasta β. (b) Es (a) con β = 1, pues kl(1,α) = ln(1/α). (c) Se parte el tiempo en bloques de m. Si en todos la probabilidad de avisar en el bloque, dado que no se avisó antes, fuera x > m/A, sería P(T > km) < (1−x)^k y E[T] < m/x < A. Luego hay un bloque con probabilidad ≤ m/A; se pone el cambio en su inicio y se aplica (a) condicionando a no haber avisado, que tiene la misma ley en ambos mundos. (d) Los bloques son disjuntos: alguno de los K tiene P(T en él) ≤ α/K, y como P(T no antes) ≥ 1−α, su probabilidad condicionada es ≤ α/(K(1−α)). Se usa (a) y kl(β,y) ≥ β·ln(1/y) − ln 2. ∎

**El mejor detector posible conociendo q (CONOCIDO).** Moustakides (1986) probó que CUSUM es óptimo para el retraso medio en el peor caso de Lorden. Lo sé por fuentes que lo citan [2]; no he leído el original. Calculé su retraso con una cadena de Markov (error de rejilla pequeño, no acotado).

### Comparación en auditorías, con el peor estado inicial (R = 0)

Aviso medio. El óptimo sabe cuánto sube el riesgo; el nuevo no. El nuevo usa auditoría fija del 5 %. A = 5.000 auditorías equivale a 100.000 casos.

| Promesa | Subida | A (auditorías) | Óptimo | Nuevo (MEDIDO) | Nuevo/óptimo | Techo del teorema 3 |
|---|---|---|---|---|---|---|
| 1 % | ×2 | 5.000 | 521 | 738 | 1,42 | 3.530 |
| 1 % | ×3 | 5.000 | 227 | 315 | 1,39 | 1.080 |
| 2 % | ×2 | 5.000 | 332 | 430 | 1,29 | 1.742 |
| 2 % | ×3 | 5.000 | 136 | 188 | 1,38 | 532 |
| 1 % | ×2 | 100.000 | 1.222 | 1.550 | 1,27 | |
| 1 % | ×3 | 100.000 | 446 | 559 | 1,25 | |
| 2 % | ×2 | 100.000 | 691 | 834 | 1,21 | |
| 2 % | ×3 | 100.000 | 246 | 305 | 1,24 | |

El techo demostrado es entre 2,8 y 4,8 veces mayor que lo medido: es seguro, pero holgado.

**Consecuencia práctica (DEMOSTRADO con el teorema 4a).** En 5.000 casos con un 5 % de auditoría hay 250 auditorías. Si se acepta un 5 % de falsas alarmas en esos casos y el riesgo pasa del 1 % al 2 %, **ningún método avisa con probabilidad mayor que 0,55**. Del 2 % al 4 %, no más de 0,82. Para subidas al triple esta cota no limita. En votos (×3,44) tampoco: ahí el fallo era del detector.

## 6. Simulación

Fallos independientes. Antes del cambio, riesgo de 0,41 veces la promesa (la proporción medida en votos). 400 repeticiones por fila; retraso en **casos**; se corta a los 100.000 («∞»: más de la mitad no avisó).

### Mediana del retraso

| Promesa, subida (sobre la promesa) | Cambio en el caso | Actual | Vida (misma garantía que el actual) | A = 100.000 | A = 100.000, variable | A = 2 millones | A = 2 millones, variable |
|---|---|---|---|---|---|---|---|
| 1 %, ×2 | 2.500 | ∞ | 17.674 | 10.894 | 11.203 | 27.074 | 16.446 |
| 1 %, ×3 | 2.500 | ∞ | 6.136 | 5.111 | 4.679 | 9.914 | 6.635 |
| 1 %, ×3,44 | 2.500 | ∞ | 4.968 | 3.521 | 3.988 | 7.537 | 5.742 |
| 1 %, ×2 | 50.000 | ∞ | 40.635 | 11.123 | 7.990 | 25.923 | 14.344 |
| 1 %, ×3 | 50.000 | ∞ | 13.450 | 5.005 | 3.340 | 10.016 | 5.881 |
| 1 %, ×3,44 | 50.000 | ∞ | 10.372 | 3.492 | 2.581 | 7.047 | 4.200 |
| 2 %, ×2 | 2.500 | ∞ | 10.377 | 7.334 | 6.814 | 15.252 | 10.696 |
| 2 %, ×3 | 2.500 | 25.171 | 3.368 | 3.055 | 2.802 | 5.442 | 4.199 |
| 2 %, ×2 | 50.000 | ∞ | 22.592 | 6.855 | 5.623 | 15.335 | 9.885 |
| 2 %, ×3 | 50.000 | ∞ | 7.211 | 2.967 | 2.767 | 5.326 | 4.023 |

Con cambio en el caso 50.000, el actual no avisó en ninguna de las simulaciones sin aviso previo. El nuevo con A = 100.000 avisó siempre. Los percentiles 90 están en `simula.jsonl`: rondan el doble de la mediana.

### Falsas alarmas y gasto en 100.000 casos sin cambio (500 repeticiones)

| Método | Garantía | Avisa con riesgo = promesa (1 % / 2 %) | Avisa con riesgo = 0,41 × promesa | Auditoría media con riesgo 0,41 × promesa |
|---|---|---|---|---|
| Actual | ≤ 5 % para siempre | 2,4 % / 1,6 % | 1,2 % / 0,4 % | 5 % |
| Vida | ≤ 5 % para siempre | 1,8 % / 3,4 % | 0 / 0 | 5 % |
| A = 100.000 | ≤ 1 aviso de media | 48 % / 48 % | 1,2 % / 0,8 % | 5 % |
| A = 100.000, variable | ≤ 1 aviso de media | 48 % / 52 % | 1,4 % / 1,0 % | 2,6 % / 2,5 % |
| A = 2 millones | ≤ 5 % | 3,4 % / 3,2 % | 0 / 0 | 5 % |
| A = 2 millones, variable | ≤ 5 % | 2,0 % / 3,8 % | 0 / 0 | 2,5 % |

- **A igual garantía («≤ 5 % para siempre»), la variante vida ya avisa donde el actual no.** Cuanto más viejo el sistema, más tarda: es el precio del teorema 4d.
- **La auditoría variable no gana siempre.** Desde R = 0 tarda un 5 % más (1 %, ×3), un 10 % más (2 %, ×2) y un 17 % más (2 %, ×3) que la fija con A = 100.000, y un 8 % menos en 1 %, ×2. Gasta menos auditorías en los cuatro casos.
- **En votos** la auditoría encarecía un 70 %. Con la variable sería alrededor del 36 % y el ahorro real pasaría de cerca del 88,8 % a cerca del 91,0 % (DEDUCIDO, no medido).
- **En documentos** (riesgo del 26,9 % tras el cambio) el actual tenía una mediana de 427 casos. Para el nuevo, el teorema 3 da una media ≤ 655 casos con A = 100.000 y auditoría del 5 %. No lo simulé: ahí puede no mejorar.

**Control del programa.** `detector.py`, caso a caso, coincide con la simulación rápida dentro del error: 6.995 ± 335 frente a 6.641, y 4.624 ± 210 frente a 4.417 (150 repeticiones).

**Ajuste.** La tasa alta (50 %), la baja (2,5 %) y las cinco apuestas se fijaron sin mirar retrasos. El umbral de sospecha (0,1·A para A = 100.000; 0,01·A para 2 millones) se eligió solo con r = 1 %, otra semilla y por gasto, no por retraso. Para r = 2 % se reutilizó. La primera ejecución se cortó a los 58 segundos y repartí el resto en tandas más cortas.

## 7. Cómo usarlo

1. **Elegir A en casos.** «Como mucho un 5 % de falsas alarmas en 100.000 casos» es A = 2 millones. «Como mucho una de media cada 100.000 casos» es A = 100.000, y avisa antes.
2. **Al avisar,** volver a la referencia y poner el detector a cero. Con cada vuelta, el teorema 1 sigue valiendo.
3. **Para volver a la política barata,** superar de nuevo la prueba de riesgo con casos **nuevos**. Si puede repetirse, repartir la confianza: en el intento j, δ_j = 6δ/(π²j²), que suma δ (DEMOSTRADO: suma de probabilidades).
4. **¿Subir respecto a qué?** El detector vigila la promesa. En votos el riesgo real era 0,41 veces la promesa: si se dobla, sigue cumpliéndola y no debe avisar. Para vigilar la tasa habitual se pone como r una cota superior de esa tasa, nunca la estimación a secas, o la garantía se pierde.

## 8. Límites

- **La promesa inicial tiene un 5 % de riesgo de ser falsa.** Si la política ya incumplía al empezar, un aviso no es falsa alarma, pero el teorema 1 no se aplica.
- **H0 pide riesgo ≤ r en cada momento, no solo de media.** Contraejemplo: riesgo 0 casi siempre y 1 en uno de cada cien bloques cumple el 1 % de media, y el detector avisará dentro de ese bloque. Parece deseable, pero no lo cubre la garantía.
- **Barajar un banco finito sin reposición** no cumple H0 exactamente: si salen pocos fallos al principio, después salen más.
- **La moneda de auditoría debe ser independiente del caso.** Auditar los casos «sospechosos» rompe la prueba si no se corrige.
- **Auditar tiene que decir la verdad.** Si la referencia se equivoca o llega tarde, el retraso y la garantía cambian.

## 9. Qué queda abierto

- Probarlo con fallos reales de votos y documentos **nuevos**: el examen de `banco.py` ya está usado.
- Un techo de retraso demostrado más ajustado que el del teorema 3.
- La política de auditoría óptima. Se conoce un algoritmo asintóticamente óptimo para observar menos antes del cambio, DE-CuSum [3]; no lo comparé.
- Usar los rasgos de cada caso para auditar donde más informa, con la corrección debida.
- `nucleo.py` está congelado: no se ha integrado.

## Fuentes

1. Shin, Ramdas y Rinaldo, *E-detectors*: [arXiv 2203.03532](https://arxiv.org/abs/2203.03532). Leído mediante un resumen automático de la primera parte de la [versión web](https://ar5iv.labs.arxiv.org/html/2203.03532): definición 2.2, teorema 2.4, detectores SR y CUSUM, mezclas de apuestas y observación 2.7. En esa parte no aparecían los reinicios; el resto no lo leí.
2. Moustakides (1986), *Annals of Statistics* 14, 1379–1387. Visto solo en el buscador, citado por [este trabajo](https://arxiv.org/html/2412.20207v1) y otros.
3. Banerjee y Veeravalli, *Data-Efficient Quickest Change Detection in Minimax Settings*: [arXiv 1211.3729](https://arxiv.org/abs/1211.3729). Leído solo el resumen.

## Archivos

`detector.py` (el detector), `exacto.py` y `exacto.json` (cotas, óptimo y árbol completo), `simula.py` y `simula.jsonl` (simulaciones). Se repite con `exacto.py` y con `simula.py cambio|nulo|cero .01|.02`, siempre detrás de `turno.sh`.
