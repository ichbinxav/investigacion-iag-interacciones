# Cierre del área WeightLab (23-12-2026)

**[R]** = «reparado, sin segunda revisión». Lo que no lleva [R] viene de los cuatro informes y la revisión lo dio por bueno. Todo es de Qwen2.5-0.5B salvo WL27 y WL28 (7B). No hay ningún método nuevo.

## Respuesta final a las cuatro preguntas

### 1. ¿Cómo repartir los bits entre capas y tensores?
Si los daños se sumaran, el reparto óptimo se calcula exactamente y se certifica (CONOCIDO). El optimizador no es el freno: su hueco es menor de 0,001 nats. Falla la suma: la mejora real fue el 72–76 % de la prevista (MEDIDO, tres repartos emparentados).

**[R]** Hay una pérdida de aditividad sistemática: tras cambiar unos grupos, los que no se tocaron valen un 16–21 % menos, y el error propio de cada reparto explica como mucho unos 2 puntos de esa caída. Pero no está probado que la interacción sistemática explique *todo* el 24–28 % que falta. Un pequeño error compartido de la medida de partida se multiplica por el número de grupos.

**Qué hacer:** medir el conjunto, volver a medir los grupos desde el reparto nuevo y aceptar con ventanas aparte. **[R]** Además, medir unos repartos sorteados: es lo que separa las dos causas. Sin una cota sobre las interacciones no hay certificado de la pérdida real.

### 2. ¿Cuál es el mínimo y cuánto margen queda?
Para un modelo concreto no hay mínimo demostrable solo con sus pesos: un decodificador que ya lo lleve dentro gasta 0 bits. Hay suelo para pesos gaussianos independientes y error ponderado (DEMOSTRADO, clásico).

**[R] Se retira «a EXL3 le queda como máximo un 3 %».** Solo vale para ruido gaussiano sin ponderar: 0,10 bits a 3 bits y 0,13–0,14 a 4, escalas incluidas. En la única matriz real que dio tiempo a medir (`12.v_proj`, 128 filas, 3 bits), la rejilla de EXL3 emulada queda a **0,39 bits** de su suelo ponderado y la nuestra a 0,38, sin contar escalas. Ese suelo conoce la H del examen, así que no todo ese margen se puede cobrar.

**[R]** Usar una H de otro texto cuesta 0,27 bits en la MLP medida. Si calibración y examen fueran muestras equivalentes, más texto recuperaría **cerca de la mitad, unos 0,14**, no 0,27.

Afinar solo la rejilla sigue dando poco. Lo que falta medir es una calibración mejor y WaterSIC.

### 3. ¿Cuánto se quita sin pérdida?
- Índices GPTQ de 4 bits: 3,40 bits con códec real y vuelta exacta (−15 %).
- Índices AWQ: unos 3,53 (113 de 168 matrices, sin códec).
- Archivo GPTQ entero: 459 → 337 MB (−26,6 %, sumado por partes); 93 de los 122 MB salen del vocabulario.
- AWQ guarda dos veces el vocabulario: sobran 272 MB.
- Rejilla de EXL3 ya cerrada, emulada con datos gaussianos: 0,1 % con el predictor probado; como mucho un 2,9 % a 4 bits. Ningún archivo EXL3 real medido.

**[R] Se retira «rejilla y codificación entrópica no se suman».** Sí se pueden combinar si se diseñan juntas. Lo cierto es que comprimir *después* los bits de EXL3 apenas ahorra.

Leer comprimido compensa para descarga y disco (menos de unos 92 Mbit/s con este código), no en cada lectura.

### 4. ¿Qué garantía de calidad se puede dar?
Una por idioma probado, con documentos independientes sacados del uso real: daño medio con tope menor del 2 % y menos del 5 % de documentos malos. Para un idioma no probado, los textos de otros no sirven. **[R]** Ahora hay demostración de que el daño invisible puede ser enorme.

**[R] 169 documentos no bastan como regla general.** Protegen de aprobar algo malo, pero suspenden a menudo algo bueno. El número depende de la proporción real de documentos malos (tabla en 4.2). Si se cree cercana al 0,25 %, usar **243 por idioma con hasta 3 malos**; si es del 1 %, **515 con hasta 12**.

**[R] Se retira «fuera de lo probado no se ahorra».** El original se puede servir comprimido sin pérdida: garantía exacta en todos los idiomas y cerca de un 30 % menos en BF16 ([DFloat11](https://arxiv.org/abs/2504.11651), resumen leído). Ahorra menos que comprimir con pérdida, pero no cero.

WL28 cumple el daño medio en sus seis idiomas, en datos ya abiertos. No demuestra el límite de documentos malos ni nada fuera de esos idiomas.

---

## Reparaciones en detalle

### 1. Bits: «no es suerte al elegir» [R]

**La objeción acierta en la conclusión y falla en el mecanismo.** La revisión supone que «cada codificación redondea distinto». Aquí no: "rondas_05B/comun.py" codifica cada tesela siempre desde el original, con escalas fijas y sin mirar otros grupos. El redondeo de un grupo es idéntico suelto y en conjunto, y repetir la medida cambia menos de 2·10⁻⁶ nats. Por tanto, el resto sigue probando no aditividad en esas ventanas. Lo que queda por separar es interacción *sistemática* de interacción *errática*, propia de cada reparto.

**Lema (DEMOSTRADO).** Hipótesis: en los grupos no tocados, la suelta desde la base a es d = s + e y desde la base b es d′ = ρs + e′; s, e y e′ sin correlación y centradas; Var e = σ². Entonces la pendiente de d′ sobre d es ρ·(1 − σ²/Var d).
*Prueba.* Cov(d, d′) = ρ·Var s; Var d = Var s + σ². Se divide. ∎

**Medida** (`bits.txt`). Desde la partida, las pendientes con corte son 0,79–0,84. La dispersión alrededor de la recta es 0,0040–0,0044, y de ahí σ ≤ 0,0031 suponiendo el mismo σ en ambas bases. Con sueltas de tamaño típico 0,021–0,024, el error errático rebaja la pendiente como mucho unos 2 puntos. La caída observada es de 16–21. *DEDUCIDO: la mayor parte es sistemática.*

**Lo que sigue abierto.** Si la medida de partida tiene un error propio e₀, entra en todas las sueltas y la suma de m grupos lo cuenta m veces; el conjunto, una. El resto falso es (m−1)·e₀: con 30 grupos, 0,001 nats se convierten en 0,03. En una simulación con las curvas reales y error de 0,001, el resto falso medio es solo 0,005–0,017, pero en el 2,5 % de los casos pasa de 0,06–0,07 (40 sorteos por caso: orientativo). El corte de las rectas estima ese error en −0,0007 a +0,0003, con error típico de 0,0006–0,0007: insuficiente para excluirlo.

**Ensayo que lo cierra:** 10–20 repartos sorteados sin mirar sus medidas y varias partidas casi iguales.

### 2. Suelo

**2.1. El 3 % [R].** A la nuestra y a la de EXL3 se les dio la misma H de calibración y se juzgaron con la del examen (`suelo.txt`, MEDIDO):

| `12.v_proj`, 3 bits, 128 filas | EXL3 emulado | Rejilla nuestra, 64 estados |
|---|---:|---:|
| Distancia al suelo ponderado, sin escalas | 0,386 | 0,377 |
| Error simple relativo | 0,0257 | 0,0330 |

Basta un caso para que el 3 % no sea un tope en la medida ponderada. No permite comparar los dos códecs en general: es una sola matriz, faltan sus escalas y las amortiguaciones difieren (2,5 % y 1 %). Las otras tres no se midieron porque el emulador tardó 130 s en esta.

**2.2. La regla de la mitad [R].**
*Hipótesis.* H verdadera > 0. H₁ (calibración) y H₂ (examen) son H^½(I+Δᵢ)H^½, con Δ₁ y Δ₂ independientes, de media cero, pequeñas y con E tr(Δᵢ²)/n = vᵢ. Código ideal a tasa alta: ajustado a G, su error tiene covarianza proporcional a G⁻¹ con determinante fijo.
*Tesis.* A segundo orden, y salvo un término [tr(Δ₁−Δ₂)/n]², usar H₁ en vez de H₂ cuesta de media (v₁+v₂)/2 en logaritmo del error. Con calibración infinita queda v₂/2. Si v₁ = v₂, más texto recupera la mitad.
*Demostración.*
1. El coste es ln[tr(G⁻¹H₂)/n] + ln det(G)/n − ln det(H₂)/n. Es invariante al cambiar de base, así que se toma H = I. Se escribe t = tr/n.
2. t(G⁻¹H₂) = 1 + t(Δ₂−Δ₁) + t(Δ₁²−Δ₁Δ₂) + orden 3.
3. ln det(I+Δ)/n = t(Δ) − ½t(Δ²) + orden 3.
4. Al sumar se cancelan los términos lineales. Queda ½t((Δ₁−Δ₂)²) − ½[t(Δ₁−Δ₂)]².
5. Por independencia, E t((Δ₁−Δ₂)²) = v₁+v₂. Con Δ₁ = 0 queda v₂. ∎

*Comprobación:* con matrices de Wishart (n = 48), la fracción recuperable es 0,53, 0,51 y 0,50 al pasar de 4 a 50 muestras por dimensión.

*Uso (DEDUCIDO).* Las dos H tienen las mismas posiciones, 24.576. Si solo hay ruido de muestra, de los 0,27 bits se recuperan unos 0,14. Si además los textos son de distinto tipo, *más cantidad* del mismo texto recupera menos de la mitad; un texto más parecido al del uso podría recuperar más, sin llegar a 0,27. La revisión tenía razón en que la medida no separaba las causas.

La fórmula ideal da diferencias entre H ajena y H del examen de 0,12, 0,32, 0,20 y 0,57 bits (`v`, `up`, `q`, `o`). El códec real dio 0,09, 0,27, 0,12 y 0,34. Coincide en `v` y `up`; en `q` y `o` el real es bastante menor.

**2.3. Correlación entre columnas: corregida.** «Como mucho 0,04» era falso. Son de 0,0004 a 0,049 bits, media 0,023 (medido por la revisión). Enviarla cuesta unos 0,56: sigue sin compensar.

**2.4. WaterSIC frente a QTIP [R].** La revisión objetaba que el factor por bit venía de otro modelo. Con la pendiente de la propia tabla publicada y su redondeo salen **0,31–0,41 bits a 3 y 0,48–0,66 a 4** (DEDUCIDO). Sigue en pie la otra objeción: compara entropía estimada con tamaño fijo de código. Es orientativo. [WaterSIC](https://arxiv.org/html/2603.04956v1) no se compara con EXL3 en lo leído.

**2.5. Otros matices aceptados.** En `q_proj`, unos 0,16 bits se deben a que los pesos no cumplen la hipótesis gaussiana: no son margen. La tabla antigua preveía un error nuestro 1,23 veces el de EXL3 a igual tamaño; la KL medida dio 1,11.

### 3. Sin pérdida

**3.1. Rejilla y entropía sí se combinan [R].**
*Hipótesis.* Fuente con densidad suave y entropía diferencial finita h por dimensión; red de dimensión n, volumen de celda V y segundo momento normalizado G; codificación entrópica ideal; V → 0.
*Tesis.* La distancia a la cota de Shannon tiende a ½·log₂(2πe·G).
*Demostración.* Con celdas pequeñas la densidad es casi constante en cada una: la entropía por dimensión es h − (1/n)log₂V + o(1), y el error es D = G·V^{2/n}(1+o(1)). La cota de Shannon es h − ½log₂(2πeD). Al restar, V se cancela y queda ½log₂(2πeG). ∎ (CONOCIDO.)

Da 0,254 bits con la red escalar, 0,146 con E8 y 0,084 con la de Leech, menos que la rejilla emulada (0,116 a 4 bits). También se ha publicado una rejilla de 8 estados con entropía a [unos 0,5 dB del límite](https://experts.arizona.edu/en/publications/on-entropy-constrained-trellis-coded-quantization/), 0,083 bits. **Corrección a la revisión:** atribuye ese dato a Fischer y Wang (1992); el buscador lo sitúa en otro artículo, de 1994. Solo visto en el buscador.

El premio posible frente a EXL3 a 4 bits es de unas centésimas de bit, a cambio de longitud variable.

**3.2. Simetrías [R].** Los 0,0039 bits por peso cubren solo permutar neuronas de la MLP y cambiar signos. Faltaban las continuas. Por capa: 4.864 escalas de neurona, 2 × 64² mezclas entre valores y salida, y 2 × 64 giros y escalas compatibles con la codificación de posición. Son 13.184 parámetros de 14.909.440, el 0,09 %; a 4 bits, unos 0,0035 bits por peso. *DEDUCIDO por recuento; no es una cota para archivos cuantizados, donde esas mezclas no conservan el formato.* La conclusión no cambia.

**3.3. Alcance.** «Dependencias de 0,01 bits o menos» vale para siete contextos y rango bajo en cinco recortes, sin mirar entre capas. El límite R − R(D) es una media sobre una fuente, no sobre un archivo.

### 4. Calidad

**4.1. Teorema 5, con daño demostrado [R].**
*Hipótesis.* Red con normalización RMS antes de cada bloque y antes de la salida, sumas residuales y tablas de entrada y salida separadas. T es un conjunto de fichas que no aparece en ningún texto probado. La prueba solo ejecuta los modelos con esos textos.
*Tesis.* (a) Cambiar las filas de entrada de T no altera ningún resultado de la prueba. (b) Si todas esas filas pasan a ser c·r, con r fijo no nulo y c → ∞, la predicción tras cualquier ficha de T tiende a softmax(ℓ), con ℓ = O·(γ∘√d·r/‖r‖), sin depender del contexto. (c) Si en un documento una fracción φ de las predicciones viene tras fichas de T, y la pérdida límite de su continuación es ≥ L, el daño medio límite del documento es ≥ φL − ℓ₀, donde ℓ₀ es la pérdida del original.
*Demostración.*
1. (a) Un texto sin fichas de T nunca lee esas filas.
2. (b) La entrada de cada bloque está normalizada, luego acotada. La atención hace medias de valores acotados y la MLP es continua sobre un conjunto acotado: cada bloque suma algo acotado, uniformemente en c. En la posición de una ficha de T, el estado final es c·r + O(1), y normalizado tiende a γ∘√d·r/‖r‖.
3. (c) Las demás pérdidas son ≥ 0. La pérdida media del modificado es ≥ φL en el límite; se resta ℓ₀. ∎

**Consecuencia.** Si φL > ℓ₀ + M, el modelo modificado incumple el margen M en ese documento y saca exactamente la misma nota en la prueba.

*Cuánto vale L (MEDIDO, `calidad.txt`).* Con las tablas del 0,5B usadas como separadas, seis direcciones al azar y 4.000 continuaciones: en el 99 % de los casos, pérdida mayor de 58 nats. Con ℓ₀ de unos 3 nats (supuesto), basta φ de un 6 %. Un juguete de dos bloques confirma el límite y que los textos sin la ficha dan resultados idénticos bit a bit.

No dice que un compresor normal haga esto, solo que la prueba no lo excluye. No cubre el 0,5B original, que comparte tablas. Mirar la tabla directamente sí lo detectaría, pero ya es otra prueba.

**4.2. Cuántos documentos [R].** Cálculo binomial exacto. Riesgo del 5 % de certificar un límite de 5 % de malos; probabilidad de aprobar ≥ 90 %. Cada celda: documentos por idioma / malos admitidos.

| Proporción real de malos | Un solo idioma | Lista de 29, cada uno al 90 % | Lista de 29, que pasen todos | Todo o nada con 29 |
|---|---:|---:|---:|---:|
| 0,25 % | 93 / 1 | 169 / 1 | **243 / 3** | 153 / 3 |
| 0,5 % | 93 / 1 | 208 / 2 | 340 / 6 | 181 / 4 |
| 1 % | 153 / 3 | 309 / 5 | **515 / 12** | 286 / 8 |
| 2 % | 311 / 9 | 678 / 18 | más de 30 malos, no calculado | 647 / 23 |

La fila hay que elegirla con textos de desarrollo y fijarla antes del examen. En WL28 hubo 0 malos en 236 textos calibrados sin parecidos: agrupados, la proporción es menor del 1,3 % (95 %, supone independencia). No basta para elegir entre las tres primeras filas. La tabla cubre la prueba de documentos malos; la de daño medio y la KL pueden bajar la probabilidad de aprobar.

**4.3. Señal fuera de la calibración: corregida.** Contando los parecidos como uno, **41 de 88** textos de fuera superan en KL al peor calibrado de WL28; en ruso, 11 de 11. Con el listón más alto de Q5_K, son 13 de los 100 sin agrupar. El caso claro es el ruso.

**4.4. Hipótesis que faltaban.** El mínimo de 14 y 3.191 documentos vale para pruebas que solo miran las pérdidas. «Sin tope no hay garantía» se refiere a la media, no a la proporción de documentos malos. En la puerta con vuelta al original hay que sumar la confianza de cada certificado y medir el error del detector de idioma.

## Retirado
1. «A EXL3 le queda como máximo un 3 %» como tope real.
2. «0,27 bits vienen de calibrar con otro texto» como causa probada y como margen recuperable.
3. «La correlación entre columnas ofrece como mucho 0,04 bits».
4. «Codificación entrópica y rejilla no suman sus ganancias».
5. «Fuera de lo probado no se ahorra».
6. «169 documentos» como recomendación general.
7. «No es suerte al elegir» como explicación completa del 24–28 %.

## Abierto, por orden de utilidad
1. Mismo códec con más texto y con texto más variado: comprobaría la regla de la mitad.
2. EXL3 emulado contra el suelo ponderado en más matrices, sobre todo MLP y a 4 bits.
3. Repartos sorteados, para separar interacción sistemática y errática.
4. WaterSIC frente a EXL3, incluida la velocidad.
5. Examen de calidad con documentos nuevos del uso real y un límite de KL con sentido para una persona.
6. Entropía de archivos EXL3 y GGUF reales, y cualquier medida de compresión sin pérdida en 7B.
7. Una cota comprobable sobre las interacciones y otra sobre la KL real.

## Límites de este cierre
- No se ejecutó ningún modelo de lenguaje.
- `suelo.py` pasó del minuto permitido: 139 s, por una sola conversión de 130 s que no se podía cortar. Quedaron sin medir tres matrices a 3 bits y las cuatro a 4.
- Las cifras no marcadas [R] se aceptan de los informes y de la revisión; no las repetí.
- Archivos: `bits.py`, `suelo.py`, `calidad.py`, `corre.sh`, sus `.txt` y `suelo.jsonl`.
