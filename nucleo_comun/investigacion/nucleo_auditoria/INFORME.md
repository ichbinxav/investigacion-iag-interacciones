# Auditar al menor coste para un riesgo y un retraso pedidos

## Respuesta
1. **Corta la auditoría cuando el veredicto ya sea seguro.** En votos baja de 48,0 a 23,9 votos por caso auditado con el mismo resultado, caso por caso. El sobrecoste del 5 % actual pasa del 70 % al 35 %. DEMOSTRADO (T1) y MEDIDO.
2. **No audites a ritmo fijo.** Pocos casos centinela espaciados; si se juntan varios fallos, una ráfaga que audita todo y decide. La ráfaga da la garantía contra falsas alarmas; los centinelas solo dan rapidez. DEMOSTRADO (T4).
3. **Hay un suelo.** Con riesgo habitual θ y riesgo malo ρ que hay que ver en D casos con probabilidad 1−β, ningún diseño baja de unas **ln(1/β) / (D·kl(θ,ρ))** auditorías por caso (fórmula exacta en T3). El diseño de dos ritmos lo alcanza en el límite (T5). Con tamaños reales gasta entre 2,6 y 6,4 veces el suelo en votos con ρ = 3 %: **no está demostrado que sea el óptimo finito**.
4. **Pedir «5 % de falsas alarmas para siempre» y un retraso acotado es imposible** (T2). Hay que fijar un horizonte: aquí, 5 % por cada 100.000 casos.
5. **Los cambios que se ven gratis pueden vigilarse casi sin auditar.** Solo los invisibles en las señales gratuitas obligan a pagar siempre.

Votos, promesa r = 1 %, θ = 0,35 %, ρ = 3 %, detección del 90 %, falsas alarmas ≤ 5 % por 100.000 casos. El sobrecoste usa auditorías hasta veredicto seguro sobre 3,42 votos por caso:

| Retraso D (casos) | Suelo, auditorías/caso | Ritmo fijo con recuento | Dos ritmos | Sobrecoste dos ritmos |
|---|---|---|---|---|
| 1.000 | 0,113 | no encontrado | no encontrado | – |
| 2.000 | 0,056 | 1,000 | 0,363 | 253 % |
| 5.000 | 0,022 | 0,250 | 0,076 | 53 % |
| 10.000 | 0,011 | 0,111 | 0,033 | **23 %** |
| 20.000 | 0,0055 | 0,045 | 0,014 | **10 %** |

Para D = 10.000: un caso al azar de cada 36; si hay 4 fallos en los últimos 253 centinelas, auditar los 849 casos siguientes; avisar con 18 fallos o más.

**Consecuencia para el núcleo.** Con estos requisitos, un 5 % fijo no puede cumplir con D menor de unos 7.200 casos, sea cual sea la estadística (T3b). Cambiar solo las apuestas no basta para D = 5.000. Con D = 10.000, el ahorro de votos incluida la auditoría sería de cerca del 91,8 % (DEDUCIDO con datos de desarrollo), frente a cerca del 88,8 % actual.

En documentos (r = 2 %, θ = 1,41 %, ρ = 6 %) el sobrecoste sería 1,6 % con D = 5.000 y 0,7 % con D = 10.000, solo en tokens. No cuenta a quien anota la evidencia. Aquí θ viene de la mitad de examen, ya usada: es una ilustración, no una confirmación.

## Modelo y notación
Los casos llegan en orden. F_i = 1 si la decisión barata falla. Auditar revela F_i. La decisión de auditar usa solo el pasado y azar propio, no el caso actual (salvo donde se dice). «Bueno»: P(F_i=1 | pasado) ≤ r. El coste se calcula con casos independientes de riesgo θ < r. Tras un cambio en un momento desconocido ν, el riesgo es ρ > r. kl(a,b) = a ln(a/b) + (1−a) ln((1−a)/(1−b)).

Se pide: (A) P(aviso en N casos buenos) ≤ α; (B) para todo ν y todo pasado sin aviso, P(aviso en los D casos siguientes a ν) ≥ 1−β.

## T1. Auditoría parcial sin pérdida — DEMOSTRADO
**Hipótesis.** Votos en orden fijo, total n conocido de antemano, clase elegida j. F = 1 si al final otra clase supera estrictamente a j. Sea d la mayor cuenta ajena menos la de j, y q los votos que faltan.

**Enunciado.** F está determinado si y solo si d ≤ −q (F = 0) o d > q (F = 1). Parar en el primer instante en que ocurre minimiza, caso por caso, los votos de cualquier auditoría que siempre acierte F.

**Demostración.** Si d ≤ −q, ninguna clase ajena puede ganar más de q sobre j, así que d final ≤ 0. Si d > q, aunque j reciba todo, d final > 0. Si −q < d ≤ q, dar todos los votos restantes a la mejor clase ajena produce d+q > 0, y dárselos a j produce d−q ≤ 0: hay dos futuros compatibles con veredictos opuestos. Quien pare ahí falla en uno. ∎

MEDIDO, 5.145 casos de desarrollo: 48,01 → 23,87 votos; el veredicto coincide en todos (comprobado con `assert`). Con un total n desconocido no se aplica.

## T2. Sin horizonte no hay retraso acotado — DEMOSTRADO
**Hipótesis.** Se cumple (B) con D finito y β < 1; 0 < θ < ρ < 1.

**Enunciado.** Con riesgo θ constante, el sistema avisa alguna vez con probabilidad 1. En N casos, P(aviso) ≥ 1 − (1−(1−β)(θ/ρ)^D)^⌊N/D⌋.

**Demostración.** En una ventana de D casos, cada auditoría aporta a la razón de verosimilitudes dP_θ/dP_ρ un factor θ/ρ (fallo) o (1−θ)/(1−ρ) > 1 (acierto). Hay como mucho D, luego la razón es ≥ (θ/ρ)^D. Por (B), P_θ(aviso en la ventana | pasado sin aviso) ≥ (θ/ρ)^D(1−β) =: p > 0. Encadenando ⌊N/D⌋ ventanas disjuntas, P_θ(sin aviso) ≤ (1−p)^⌊N/D⌋ → 0. ∎

El hecho es CONOCIDO en detección de cambios, donde se limita la frecuencia de falsas alarmas. Aquí importa porque el Ejecutor promete 5 % para siempre: esa promesa es válida, pero obliga a renunciar a (B).

## T3. Suelo de coste, con auditorías parciales y señales gratis — DEMOSTRADO
**Hipótesis.** Hay modos de auditoría j (profundidad, estrato, comprobación barata) de coste c_j > 0. El modo j da una señal de ley P_j antes y Q_j después, con KL_j = KL(P_j‖Q_j) < ∞. Cada caso da además una señal gratis de divergencia KL_0. Dado el modo, las señales son independientes del pasado. Se cumple (B).

**Enunciado.** Sea a la probabilidad de aviso en una ventana buena de D casos, dado que se llega a ella sin aviso, con a < 1−β. El coste medio G de esa ventana **en marcha buena** cumple

G ≥ [kl(a, 1−β) − D·KL_0]₊ / máx_j (KL_j / c_j).

Con auditorías completas de coste 1 y sin señal gratis: auditorías ≥ kl(a,1−β)/kl(θ,ρ).

**Demostración.** Sean P y Q las leyes de lo observado en la ventana (hasta el aviso o su final), sin cambio y con cambio al empezar. La elección de modo, dado lo visto, es la misma bajo P y Q y no aporta divergencia. Por la regla de la cadena, KL(P‖Q) ≤ D·KL_0 + Σ_j E_P[N_j] KL_j. Reducir la observación a «hubo aviso» no aumenta la divergencia: KL(P‖Q) ≥ kl(P(aviso), Q(aviso)) ≥ kl(a,1−β), porque Q(aviso) ≥ 1−β > a y kl(a,·) crece por encima de a. Por último, Σ E_P[N_j]KL_j ≤ G·máx_j(KL_j/c_j). ∎

**Varios cambios posibles.** Si hay que detectar todo b de una familia, la desigualdad vale para cada b. Con w_j la parte del gasto en el modo j, sin señales gratis: G ≥ kl(a,1−β) / máx_w mín_b Σ_j w_j KL_j^b/c_j. Un estrato que nunca se audita hace indetectables los cambios limitados a él.

**Todo el horizonte.** Con ventanas disjuntas i = 1…N/D (N múltiplo de D), (A) da Π(1−a_i) ≥ 1−α, luego la media de a_i es ≤ ā = −ln(1−α)·D/N. La función a ↦ kl(a,1−β), puesta a 0 si a ≥ 1−β, es convexa y no creciente. Por Jensen, y porque cada ventana se alcanza con probabilidad ≥ 1−α, el gasto medio por caso es ≥ (1−α)·kl(ā,1−β)/(D·kl(θ,ρ)). Es el suelo de la tabla.

**T3b, ritmo constante.** Si se audita cada caso con probabilidad fija q, entonces **q ≥ kl(1−β,ā)/(D·kl(ρ,r))** cuando ā < 1−β. *Demostración:* (A) también vale con riesgo r constante, así que alguna ventana tiene a_i ≤ ā. Se aplica el argumento anterior intercambiando papeles: qD·kl(ρ,r) ≥ KL(Q‖P_r) ≥ kl(1−β,a_i) ≥ kl(1−β,ā). ∎

**Lectura.** El ritmo fijo paga siempre la prueba contra falsas alarmas, ln(1/ā)/kl(ρ,r). El ritmo variable paga en marcha buena solo la de no perderse el cambio, ln(1/β)/kl(θ,ρ).

Comprobación: 95 políticas óptimas de ventanas de 8, 20 y 40 casos, por programación dinámica exacta. Gasto/suelo mínimo = 1,000; ninguna lo viola (MEDIDO).

## T4. Diseño de dos ritmos, con garantía finita — DEMOSTRADO
**Diseño (m, n₁, k₁, n₂, k₂).** En cada bloque de m casos se audita uno, en posición sorteada de antemano. Si un centinela falla y hay al menos k₁ fallos en los últimos n₁ centinelas (él incluido), se auditan los n₂ casos siguientes. Si suman k₂ fallos o más, aviso. Cada disparo tiene su propia ráfaga; las que se solapan comparten auditorías.

**Enunciado.**
- (i) Si el riesgo condicionado al pasado es siempre ≤ r, P(aviso en N casos) ≤ ⌈N/m⌉ · r · P(Bin(n₁−1,r) ≥ k₁−1) · P(Bin(n₂,r) ≥ k₂).
- (ii) Si tras ν los casos son independientes de riesgo ρ, para todo pasado hay aviso en D = (n₁+1)m − 1 + n₂ casos con probabilidad ≥ P(Bin(n₁,ρ) ≥ k₁) · P(Bin(n₂,ρ) ≥ k₂).
- (iii) Con riesgo θ constante, las auditorías medias por caso son ≤ (1/m)·[1 + n₂ θ P(Bin(n₁−1,θ) ≥ k₁−1)] (en bloques completos).

**Demostración.** (i) Se escribe F_i = 1{U_i ≤ θ_i}, con U_i uniformes independientes y θ_i ≤ r fijado por el pasado, y G_i = 1{U_i ≤ r}. Entonces F_i ≤ G_i y las G_i son independientes Bernoulli(r). «El centinela s dispara y su ráfaga avisa» es creciente en los fallos y usa tres grupos de casos disjuntos: s, los n₁−1 centinelas anteriores y los n₂ casos posteriores. Su probabilidad con F es ≤ la de G, que es el producto. Se suma sobre los centinelas. (ii) El bloque donde cae ν acaba en m−1 casos o menos y los n₁ siguientes son enteramente posteriores. Si esos n₁ centinelas tienen k₁ fallos, en el último de ellos la ventana contiene los k₁, así que ha habido disparo después de ν y no más tarde. Los n₂ casos que siguen al primer disparo posterior a ν son nuevos: su suma es Bin(n₂,ρ) sea cual sea el pasado. Se multiplican las probabilidades. (iii) Cada centinela dispara con esa probabilidad y añade como mucho n₂ auditorías. ∎

**Corolario: cualquier señal puede disparar.** Si el disparo usa una señal barata, incluso mal calibrada, y se permite como mucho uno por cada g casos, P(aviso en N casos buenos) ≤ ⌈N/g⌉·P(Bin(n₂,r) ≥ k₂). La señal solo cambia el gasto y la rapidez. Requisito: el riesgo de los casos siguientes, dadas también esas señales, sigue siendo ≤ r.

**Simulación** (300 marchas de 100.000 casos y 1.000 cambios por fila; MEDIDO):

| D | Auditorías/caso, prevista ≤ / simulada | Falsas alarmas con riesgo justo r | Detección con ρ = 3 % |
|---|---|---|---|
| 2.000 | 0,363 / 0,346 | 8 de 300 | 96,7 % |
| 5.000 | 0,0760 / 0,0754 | 12 de 300 | 95,4 % |
| 10.000 | 0,0327 / 0,0316 | 12 de 300 | 95,9 % |

**Límites del diseño de D = 10.000.** Con riesgo real del 2 % solo garantiza un 32 % de detección, no un 90 %. Si el riesgo habitual fuese el 1 %, la cota de gasto sube de 0,033 a 0,137 auditorías por caso. Ver el doble de lo prometido (2 %) cuesta mucho más: 0,108 por caso con D = 10.000 y 0,041 con D = 20.000.

## T5. El suelo se alcanza en el límite — DEMOSTRADO
**Hipótesis.** 0 < θ < r < ρ fijos; auditoría completa como único modo; α → 0, β → 0 y αD/N → 0; ln(N/α) crece más despacio que cualquier potencia de 1/β; D crece más deprisa que ln(1/β) y que ln(N/α).

**Enunciado.** Hay diseños de dos ritmos que cumplen (A) y (B) con gasto / suelo → 1.

**Demostración.** Fijo s ∈ (θ,ρ) y τ ∈ (r,ρ). Tomo n₁ = ⌈ln(2/β)/kl(s,ρ)⌉, k₁ = ⌈s n₁⌉, n₂ = ⌈máx{ln(N/α)/kl(τ,r), ln(2/β)/kl(τ,ρ)}⌉ y k₂ = ⌈τ n₂⌉. Por Chernoff, P(Bin(n₁,ρ) < k₁) ≤ β/2 y P(Bin(n₂,ρ) < k₂) ≤ β/2, luego (B). También P(Bin(n₂,r) ≥ k₂) ≤ α/N; como r < 1 y hay como mucho N centinelas, (i) da (A). Elijo m = ⌊(D+1−n₂)/(n₁+1)⌋, que cumple el retraso. Por hipótesis n₁/D y n₂/D → 0, así que 1/m = (1+o(1)) n₁/D. Un disparo exige k₁ fallos en n₁ centinelas: en marcha buena su probabilidad es ≤ e^{−n₁ kl(s,θ)} = O(β^c) con c = kl(s,θ)/kl(s,ρ) > 0. Como n₂ crece menos que cualquier potencia de 1/β, n₂·β^c → 0. El gasto es (1+o(1)) ln(1/β)/(D kl(s,ρ)). El suelo es (1+o(1)) ln(1/β)/(D kl(θ,ρ)), porque ā → 0. El cociente tiende a kl(θ,ρ)/kl(s,ρ), y haciendo s ↓ θ lentamente tiende a 1. ∎

## T6. Qué auditar y con qué frecuencia si no hay D fijado — DEMOSTRADO
**(a) Mejor auditoría parcial para detectar.** Por T3, la que maximiza KL_j/c_j: información sobre el cambio por unidad de coste. En votos, parar a una profundidad fija de 1 a 30 votos no mejoró en la mitad A a parar cuando el veredicto es seguro (0,00101 frente a 0,00103 por voto). Hay muy pocos fallos para afinar: 13 en A y 5 en B. **No hay ganancia demostrada más allá de T1.**

**(b) Mejor reparto para estimar el riesgo.** Estratos x de peso w_x, fallo h_x > 0 y coste c_x; se audita con probabilidad π_x y cada fallo pesa 1/π_x. El coste por caso es C = Σ w c π y la varianza por caso es V − R², con V = Σ w h/π. Por Cauchy-Schwarz, C·V ≥ (Σ w √(ch))², con igualdad si y solo si π_x ∝ √(h_x/c_x) (posible mientras π_x ≤ 1). Es el reparto de Neyman, CONOCIDO. Elegido en A y juzgado en B, auditar con probabilidad relativa 1 los casos de más de 3 votos y 0,18 los demás deja C·V en el 52 % de auditar parejo. MEDIDO, pero con 5 fallos en B: es un indicio. No está integrado en T4.

**(c) Frecuencia económica.** Si el gasto en marcha buena es A por auditoría, se necesitan n auditorías para avisar, los cambios llegan con probabilidad λ por caso y cada fallo de más cuesta H, el coste por caso es f(q) = Aq + λH(ρ−θ)n/q (aproximación de cambios raros). Por la desigualdad entre medias, el mínimo está en **q\* = √(λH(ρ−θ)n/A)** si q\* ≤ 1; si no, en q = 1. Es la regla clásica de los gráficos de control económicos.

## Señal gratis en votos — MEDIDO en desarrollo
«Más de 3 votos hasta parar» ocurre en el 12 % de los casos y en el 54 % de los difíciles (mitad A). La divergencia gratis es de unas 0,39 por caso, así que para este cambio el suelo de T3 es 0 en cuanto D pasa de unos 6 casos. Un disparo diseñado en A (98 de los últimos 200, mirando cada 400) dio en B 0 disparos falsos en 30 millones de casos remuestreados y saltó con mediana de 452 casos.

Dos cautelas. En B los casos difíciles fallan un 1,5 %, no un 3 %, y la ráfaga solo confirmó el aviso el 4,4 % de las veces: cambio visto no equivale a promesa rota demostrada. Y remuestrear casos independientes no reproduce derivas normales de producción.

**Diseño recomendado:** señal gratis para cambios visibles, más centinelas pagados con D largo para los invisibles. Las dos vías comparten ráfaga, con el presupuesto α repartido entre ellas.

## Qué es conocido y qué no
- CONOCIDO: detección de cambios con límite de observaciones antes del cambio, en [Banerjee y Veeravalli](https://arxiv.org/abs/1211.3729) (leído solo el resumen); acciones con información parcial, en [Gopalan y otros](https://arxiv.org/abs/2107.10492) (visto solo en el buscador). También las desigualdades de Chernoff, la regla de la cadena y el reparto de Neyman (conocimiento general, sin consultar fuente).
- Los enunciados finitos T3 y T4 combinan esas piezas. No he buscado lo suficiente para llamarlos nuevos.

## Pruebas y archivos
`auditoria.py` (diseñador), `medir.py` → `medidas.json`, `disenos.py` → `disenos.jsonl`, `simula.py` → `simulacion.jsonl`, `sensibilidad.py` → `sensibilidad.jsonl`. Se lanzan con `./corre.sh programa.py`. El de diseños tardó 37 s. Los votos usan solo la mitad de desarrollo. `nucleo.py` no se ha tocado.

θ y ρ salen de la misma mitad de desarrollo en la que se eligió la regla de 3 votos: θ puede ser optimista. Eso afecta al gasto previsto, no a la garantía contra falsas alarmas.

## Queda abierto
1. El óptimo con D finito: entre el suelo y el diseño quedan factores de 2,6 a 6,4 en votos con ρ = 3 %. Faltan ráfagas secuenciales y más de dos ritmos.
2. Integrar los estratos de T6(b) en el diseño con garantía finita.
3. Confirmar con datos nuevos; los fallos de desarrollo son solo 18.
4. Cambios graduales: (ii) supone un salto a riesgo ρ constante.
5. El precio de anotar la evidencia en documentos.
6. Una versión en línea para el núcleo: `simula.py` lo hace sobre listas ya completas.
