# ¿Merece la pena optimizar este sistema? Una prueba barata previa (23-12-2026)

## Respuesta
**Sí hay prueba barata, pero de tres salidas: DESCARTA, SIGUE o INDECISO. Una de dos salidas que siempre acierte es imposible (teorema 3).**

| Salida | Qué se hace | Qué certifica | Casos (95 % en total) |
|---|---|---|---|
| **DESCARTA** | Se cambia un solo dato al azar y se mira si cambia la respuesta. Dos ejecuciones por caso | **Minimalidad:** ningún método, ni los no inventados, ahorra más que el techo, *si debe seguir acertando cuando cambia un dato* | Desde 6 si todos los cambios importan (techo < 50 %); 185 para ±10 puntos; 738 para ±5 |
| **SIGUE** | Se prueban K reglas sencillas ya fijadas en casos nuevos | **Suficiencia con riesgo:** una regla concreta ahorra al menos s₀ con riesgo ≤ α | Con 16 reglas y cero fallos: 140 (α = 5 %), 712 (1 %), 7.152 (0,1 %) |
| **INDECISO** | Ninguna de las dos | Nada. No significa «no hay ahorro» | — |

- El número de casos **no depende del tamaño del sistema**. Sí depende del riesgo: certificar un 1 % exige al menos 299 casos aunque no falle nada.
- El ahorro es de **lecturas** (o del coste que se asigne a cada una). No de energía, tiempo ni dinero.
- La prueba no ahorra por sí misma: evita trabajo inútil y pone techo a lo que se puede prometer.
- La matemática del techo es en esencia conocida. Lo propio es la versión con costes, errores medios y bloques, el límite del teorema 3 y juntarlo en una decisión. No afirmo que sea nuevo.

## 1. Planteamiento
Un caso x tiene n datos y sale de una distribución D. Leer el dato i cuesta cᵢ > 0; c = Σcᵢ es el coste de leerlo todo. La respuesta correcta es f(x), con f ejecutable. Un método A lee datos uno a uno, puede decidir según lo leído y usar azar, y responde. **Ahorro** = 1 − E[coste de A]/c. Si el método habitual ya lee menos de c, el techo se recalcula respecto a él.

## 2. Teorema 1: techo por cambio único — DEMOSTRADO
**Prueba.** Se toma x de D y un dato I con probabilidad cᵢ/c, independiente de x y del azar de A. Se fabrica x′ cambiando solo el dato I por otro valor posible, elegido como se quiera sabiendo x e I. Z = 1 si f(x′) ≠ f(x). Sea p = P(Z=1).

**Hipótesis.** A falla en x con probabilidad ≤ α y P(Z=1 y A falla en x′) ≤ α′.

> E[coste de A]/c ≥ p − α − α′. Es decir, **ahorro ≤ 1 − p + α + α′**.

*Demostración.*
1. Se fija el azar de A, el mismo para x y x′. Sea S lo que A lee en x. Como I es independiente de S dado x, P(I∈S | x, azar) = Σ_{i∈S} cᵢ/c. Al promediar, P(I∈S) = E[coste]/c.
2. Si I∉S, A ve lo mismo en x y en x′, hace lo mismo y da la misma respuesta. Si además Z = 1, las respuestas correctas son distintas y A falla en x o en x′.
3. Luego P(Z=1, I∉S) ≤ α + α′, y P(I∈S) ≥ P(Z=1) − P(Z=1, I∉S) ≥ p − α − α′. ∎

**Con bloques.** Si se cambia un bloque B elegido según x, pero sin mirar el azar de A, y P(i∈B | x) ≤ t·cᵢ/c para todo i, entonces **E[coste]/c ≥ (p − α − α′)/t**. *Prueba:* si S no toca B, vale el paso 2; y P(B∩S≠∅ | x, azar) ≤ Σ_{i∈S}P(i∈B | x) ≤ t·coste/c. ∎ Los bloques detectan casos que un solo cambio no ve, pero dividen el techo por t.

**Caso pequeño** (MEDIDO, exhaustivo). En las 65.536 funciones de 4 bits, el coste medio óptimo nunca baja de la cota (0 violaciones). Coincide en 32, tantas como funciones de paridad (con su negación) hay en 4 bits. El hueco medio es 0,87 lecturas de 4: la cota es segura, pero a menudo floja.

## 3. Teorema 2: techo exacto por certificado — DEMOSTRADO
Sea C(x) el menor coste de un conjunto de datos de x que obliga la respuesta entre todas las entradas posibles, y L(x) ≤ C(x) cualquier cota calculable. **Todo método que acierte siempre, en toda entrada posible, cumple E[coste] ≥ E[C] ≥ E[L].**

*Demostración.* Si lo leído en x no obliga la respuesta, hay otra entrada posible con lo mismo leído y otra respuesta; A respondería igual en ambas y fallaría en una. Luego lo leído cuesta al menos C(x). ∎

Con m casos, Hoeffding da: techo = 1 − media(L)/c + √(ln(1/δ)/2m). Suele ser mejor que el teorema 1, pero **no vale si se admite algún fallo**, y calcular C puede ser caro.

## 4. Cuántos casos
Se reparte δ = 2,5 % para DESCARTA y 2,5 % para SIGUE. Los casos son independientes, m se fija antes y no se mira a mitad.

**DESCARTA** — DEMOSTRADO. Sea p₋ el límite inferior de Clopper-Pearson de p con confianza 1−δ. Se descarta si 1 − p₋ + α + α′ < s₀. Si el ahorro s₀ fuera posible, p ≤ q = 1−s₀+α+α′, y descartar tendría probabilidad ≤ δ.
- Si Z = 1 siempre, bastan m > ln(1/δ)/ln(1/q) casos. Para s₀ = 50 %: 6; para 30 %: 11; para 20 %: 17.
- Para situar p a ±ε en general bastan ln(1/δ)/(2ε²).

**SIGUE** — DEMOSTRADO. Hay K reglas fijadas con otros datos. Para cada una se comprueban riesgo y ahorro, cada cosa con confianza 1 − δ/(2K). Por la suma de probabilidades, aprobar alguna mala tiene probabilidad ≤ δ. Con cero fallos hacen falta m ≥ ln(2K/δ)/−ln(1−α), y además casos para medir el ahorro.

**Con menos no se puede** — DEMOSTRADO. Si una prueba aprueba con probabilidad ≥ 1−β las reglas perfectas, y con probabilidad ≤ δ las de riesgo mayor que α, entonces (1−β)(1−α)^m ≤ δ. *Prueba:* una regla con riesgo α+η, η→0, no muestra fallos con probabilidad (1−α−η)^m; en ese suceso los datos son como los de una perfecta. ∎ Con β = 0, δ = 5 % y α = 1 %: 299 casos.

## 5. Teorema 3: por qué «no veo estructura» no prueba que no la haya — DEMOSTRADO
Cada caso tiene d datos auxiliares u y N bits y. La respuesta es la paridad de y. Referencia: leer los N.
- **Mundo 0:** u e y son al azar e independientes.
- **Mundo 1:** existe una tabla secreta g, sorteada al azar, y la paridad de y siempre vale g(u).

> (a) En el mundo 0, un método con riesgo α lee de media al menos (1−2α)N. (b) En el mundo 1 bastan d lecturas sin fallos: ahorro 1 − d/N. (c) Toda prueba con m casos, aunque los vea enteros, distingue ambos mundos con ventaja ≤ m²/2^(d+1).

*Demostración.* (a) Si queda un bit de y sin leer, la paridad es una moneda al aire: fallo ≥ ½·P(no leerlo todo). (b) Se lee u y se responde g(u). (c) Mientras los u salgan distintos, los g(u) son bits al azar independientes: ambos mundos dan exactamente los mismos datos. Solo se distinguen si algún u se repite, con probabilidad ≤ m(m−1)/2^(d+1). ∎

Para equivocarse ≤ 5 % en cada mundo hace falta m²/2^(d+1) ≥ 0,9: con d = 64, más de 5.000 millones de casos. (b) dice que el atajo existe, no que sea fácil encontrarlo.

**No contradice el teorema 1.** El atajo del mundo 1 falla en los casos modificados (α′ = 1) y el techo queda vacío. **Esta es la pregunta clave al cliente: «si cambia un solo dato, ¿el sistema debe seguir acertando?»**
- *Sí* (seguridad, verificación, sensor que puede averiarse): DESCARTA es válido.
- *No, porque esos cambios no ocurren* (sensores muy correlacionados): DESCARTA no es válido. Solo queda «no lo encontramos».

## 6. Medidas
Criterios escritos antes en `CRITERIO.md`; guion `prueba.py`; datos `resultados.json`. Unos 5 s de cálculo, un proceso. El Mac dio avisos numéricos en productos de matrices, y no se repitió el cálculo por otra vía.

| Prueba | Resultado | Criterio |
|---|---|---|
| Falsos descartes en el borde (20.000 repeticiones) | 1,7 %, 2,0 % y 2,2 % con m = 50, 150 y 300 | ≤ 2,5 %: cumple |
| Descarta de verdad si p = 0,6 / 0,7 / 0,8 (m = 150) | 66 % / 99,8 % / 100 % | — |
| Falsos «sigue», 16 reglas en el límite | 1,4 % (α = 1 %) y 1,3 % (α = 5 %) | ≤ 2,5 %: cumple |
| Paridad completa | descartada con 6 casos | cumple |
| «Al menos 63 unos de 64», todo unos | techo por cambio único 100 %, pero acertar siempre exige 63 lecturas | falla como se esperaba |
| Estructura oculta (d = 16, N = 64) | dice DESCARTA y sin embargo bastan 16 lecturas | falla como se esperaba |

**Dígitos de scikit-learn** (64 píxeles, modelo lineal, m = 300, s₀ = 50 % de lecturas; «fallo» es no coincidir con el modelo completo):

| Exigencia | Veredicto | Detalle |
|---|---|---|
| Acertar siempre | **INDECISO** | Techo 74,4 % por certificado (99,6 % por cambio único, inútil aquí). La regla exacta probada ahorra 41,8 % (medida puntual en los 597). La verdad está en medio |
| Riesgo ≤ 1 % | **INDECISO** | Con m = 300 y 16 reglas ni cero fallos bastan |
| Riesgo ≤ 5 % | **INDECISO** | Ninguna regla demuestra las dos cosas |
| Riesgo ≤ 10 % | **SIGUE** | Parar por margen: 13 fallos de 300, ahorro 68,7 % (al menos 57,8 %). En los 297 casos aparte: 4,7 % de fallos y 70,1 % |

- Cada fila vale por separado al 95 %, no las cuatro a la vez.
- **La cifra honrada frente a un buen rival es menor.** Leer siempre los mismos 32 píxeles también cumple el 10 % y ahorra un 50 % sin adaptarse. No probé un modelo reentrenado con pocos píxeles, que podría hacerlo mejor.
- Tres de cuatro veredictos no resuelven. La prueba es segura, no milagrosa.

## 7. Cuentas de ahorro
**Coste de la prueba.** DESCARTA: 2m ejecuciones, sin lecturas nuevas si hay registros completos. SIGUE: m casos leídos enteros. En dígitos, sin registros previos, se amortiza tras unos 519 casos (300/0,578; DEDUCIDO, contando solo lecturas).

**De lecturas a factura** — DEMOSTRADO (aritmética). Si las lecturas son una fracción φ del gasto y el método añade una fracción h, el ahorro total es φ·s − h. Para ahorrar el 50 % del total hace falta **s ≥ (0,5 + h)/φ**. Si φ < 50 %, es imposible por esta vía aunque no se leyera nada. Conviene mirarlo **antes** de cualquier prueba: no gasta un solo caso.
- En un motor o una bomba, φ es la parte de medir y calcular. No tengo medidas de φ y no las invento.
- Menos lecturas no implican menos cálculo: parar por margen exige comparar en cada paso.

## 8. Orden de uso
1. Medir φ y h. Si φ·1 − h < objetivo, se descarta.
2. Preguntar si debe acertar cuando cambia un dato y qué cambios son posibles.
3. Seis casos con cambio único. Si todos cambian la respuesta, se descarta (fijando antes m = 6). Si se quiere seguir mirando, hay que repartir δ entre las etapas.
4. Si se exige acierto total y se sabe calcular L(x), techo del teorema 2.
5. Pocas reglas sencillas, fijadas con otros datos, y prueba SIGUE. Incluir siempre la regla fija: es el rival.
6. Si sale INDECISO, decir qué falta: más casos, más riesgo permitido o una regla mejor.

Todo exige que los casos futuros se parezcan a los probados y sean independientes. Con series temporales hay que muestrear tramos separados; aun así es una hipótesis.

## 9. ¿Existía ya?
- **CONOCIDO.** Para funciones de bits, la sensibilidad media es ≤ la profundidad media del árbol: es el núcleo del teorema 1. Lo vi en el buscador, atribuido a [arXiv 1911.07375](https://arxiv.org/abs/1911.07375); no pude leer el PDF. Resultado cercano: [O'Donnell, Saks, Schramm y Servedio](https://arxiv.org/abs/cs/0508071) (solo buscador).
- **CONOCIDO.** Estimar esa influencia por muestreo: [Ron y otros](https://arxiv.org/abs/1101.5345) (solo buscador).
- **CONOCIDO.** Certificados y su versión con azar y bloques: [Aaronson](https://arxiv.org/abs/quant-ph/0210020) (solo buscador).
- **CONOCIDO, idea vecina.** Estimar si se puede aprender antes de entrenar: [Kong y Valiant](https://arxiv.org/abs/1805.01626) para modelos lineales, y [Snoopy](https://arxiv.org/abs/2010.08410), que estima el mejor acierto posible (solo buscador). Miran acierto, no ahorro.
- El argumento de colisiones del teorema 3 es una técnica estándar. En pocas búsquedas no encontré el teorema 1 con esta forma ni la prueba de tres salidas; eso no demuestra que sean nuevos.

## 10. Abierto
- Acercar techo y suelo: en dígitos hay 33 puntos entre ambos.
- Una versión que permita mirar los datos sobre la marcha sin perder la garantía.
- Elegir bloques buenos automáticamente cuando el cambio único no ve nada.
- Cambios realistas con sensores correlacionados: sin saber qué entradas son posibles, no hay techo válido.
- Probarlo en un sistema real con φ medido. CONJETURA: en sensores muy redundantes saldrá a menudo INDECISO en el techo y se decidirá por SIGUE.
