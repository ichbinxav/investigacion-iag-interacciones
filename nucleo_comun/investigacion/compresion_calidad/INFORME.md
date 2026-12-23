# Garantía de que comprimir no empeora más de un límite (23-12-2026)

## Respuesta

**Sí se puede garantizar, idioma por idioma, en los idiomas que se prueben. En un idioma que no se prueba, no: ninguna cantidad de pruebas en otros lo demuestra.** Fuera de lo probado, la garantía solo se consigue usando el modelo original.

**Qué medir**, siempre por documento y comparando con el original:
1. **Daño medio:** subida de la pérdida (logaritmo de la perplejidad), contando como máximo un +10,5 % por documento (0,10 nats). Límite: +2 %.
2. **Documentos malos:** proporción que empeora más de ese +10,5 %. Límite: 5 %.
3. **KL** (cuánto cambian las predicciones): detecta cambios que la perplejidad no ve. Va aparte, con su propio límite.
4. **Tareas reales**, si se promete algo sobre respuestas. Ni la perplejidad ni la KL lo garantizan en respuestas largas.

**Cuántos documentos por idioma**, con riesgo del 5 % de aprobar algo malo:

| Lo que se quiere decir | Sin ningún documento malo | Con 1 malo | Con 2 malos |
|---|---:|---:|---:|
| «Pasan todos los idiomas» (todo o nada) | **59** | 93 | 124 |
| «Pasan estos de 29» (lista que sale de la prueba) | **125** | 169 | 208 |

Son los mínimos de la prueba de documentos malos. Para el daño medio, el mínimo teórico sin ningún daño es 14 y 29 (21 y 37 con el programa de aquí); con daño real hacen falta más.

**Recomendación:** 169 documentos en cada idioma que se venda, sorteados del uso real. Con 29 idiomas y 256 predicciones por texto son 1,25 millones de predicciones con cada modelo. Lo que no pase, o no se haya probado, va al modelo original.

**WL28 hoy:** en sus seis idiomas demuestra el límite del 2 % de daño medio, con el tope descrito. No demuestra el 5 % de documentos malos en ninguno: con unos 40 textos solo se puede decir «menos del 7,2–7,6 %», aunque no hubo ninguno. Es una relectura de datos ya abiertos, no una confirmación.

**La señal más clara de que calibrar no basta:** 52 de los 100 textos de fuera de la calibración tienen más KL con WL28 que el peor de los 240 textos calibrados. En ruso, los 20 de 20. Con Q5_K y Q4_K calibrados, 0 de 100.

---

## 1. Definiciones e hipótesis

- Un idioma (o tipo de texto, como código) g tiene una distribución P_g de documentos. x = pérdida media del comprimido menos la del original en un documento. +2 % de perplejidad equivale a M = ln 1,02 = 0,0198.
- U = 0,10 es el tope; Y = min(x, U). δ = 0,05 es el riesgo de dar por bueno algo malo.
- **H1.** Los documentos de prueba son independientes y salen de P_g. Los parecidos cuentan como uno. Las palabras de un mismo texto **no** son independientes: la muestra son documentos, no palabras.
- **H2.** Modelo comprimido, límites, tope y número de documentos se fijan antes de abrir la prueba.
- **H3.** E|Y| es finito.

Si P_g son artículos recientes de Wikipedia, la garantía es sobre esos artículos, no sobre lo que escriban los clientes.

## 2. Dentro de lo probado

### Teorema 1. Prueba del daño medio [DEMOSTRADO; método CONOCIDO]
Con H1–H3 y M < U, sea para 0 ≤ λ ≤ 1/(U−M)

  E_λ = ∏ᵢ (1 + λ(M − Yᵢ)).

Aprobar solo si la media de E_λ, sobre una lista fija de λ, llega a 1/δ. Si E[Y] ≥ M, se aprueba con probabilidad ≤ δ.

*Demostración.* Y ≤ U, luego 1 + λ(M−Y) ≥ 1 − λ(U−M) ≥ 0. Por independencia, E[E_λ] = ∏(1 + λ(M − E[Y])). Cada factor es ≥ 0 por lo anterior y ≤ 1 porque E[Y] ≥ M. Así E[E_λ] ≤ 1, y también su media sobre λ. Por la desigualdad de Markov, P(media ≥ 1/δ) ≤ δ. ∎

No hace falta tope inferior: las mejoras pueden ser de cualquier tamaño. Es la estimación por apuestas de [Waudby-Smith y Ramdas](https://arxiv.org/abs/2010.09686) (leído el resumen).

*Comprobación exacta* (binomial, sin sorteo), en el límite justo: falso aprobado máximo 0,0018 en 12 casos. Es válida y conservadora.

### Teorema 2. Mínimo de documentos [DEMOSTRADO]
Sea cualquier prueba que apruebe con probabilidad ≤ δ siempre que E[Y] ≥ M, y con probabilidad ≥ β > δ a un modelo idéntico al original. Entonces

  n ≥ ln(β/δ) / −ln(1 − M/U).

Con β = 1, el Teorema 1 con λ = 1/(U−M) alcanza ese mínimo, redondeado hacia arriba.

*Demostración.* Mundo A: x = 0 siempre. Mundo B: x = U con probabilidad M/U y 0 en el resto; su media es M. Con probabilidad (1−M/U)ⁿ, en B no aparece ningún daño y los datos son iguales a los de A. Así, P_B(aprobar) ≥ β(1−M/U)ⁿ, que debe ser ≤ δ. Para lo segundo: con todo a cero, E_λ = (1 + M/(U−M))ⁿ = (1−M/U)⁻ⁿ, que llega a 1/δ exactamente cuando n ≥ ln(1/δ)/−ln(1−M/U). ∎

| Margen | Tope +10,5 % | Tope 0,2 | Tope 1 | Tope 21,1 |
|---|---:|---:|---:|---:|
| 2 % (0,0198) | 14 | 29 | 150 | 3.191 |
| 0,0100 | 29 | 59 | 299 | 6.320 |
| 0,0050 | 59 | 119 | 598 | 12.641 |

El programa reparte la apuesta entre seis λ, así que necesita algo más que el mínimo: 21 documentos sin daño, y 37 si el riesgo se reparte entre 29 idiomas.

**Consecuencia: sin tope no hay garantía.** Si U crece sin límite, n también. El resultado general es clásico (Bahadur y Savage, 1956; citado de memoria, no leído hoy).

**Ejemplo contra el remuestreo habitual (bootstrap)** [DEMOSTRADO]: si el 2 % de los documentos pierde 1 nat y el resto nada, la media es 0,02 > M. Con 40 textos, en el 0,98⁴⁰ = 44,6 % de los exámenes no sale ninguno y el intervalo es [0; 0]: aprueba. Los intervalos de WL27 y WL28 son útiles, pero no son garantías de este tipo.

### Teorema 3. Documentos malos [DEMOSTRADO; CONOCIDO, Clopper–Pearson]
Si k de n documentos superan U y se aprueba solo cuando P(Bin(n, p₀) ≤ k) ≤ δ, un idioma con proporción real ≥ p₀ se aprueba con probabilidad ≤ δ.

*Demostración.* k es Bin(n, p) con p ≥ p₀. La función F(k) = P(Bin(n,p₀) ≤ k) crece con k; sea k* el mayor valor con F(k*) ≤ δ. Se aprueba si k ≤ k*, y P_p(k ≤ k*) ≤ P_{p₀}(k ≤ k*) ≤ δ, porque la binomial crece con p. ∎ Con k = 0: n ≥ ln δ / ln(1−p₀), o sea 59 para el 5 % y 299 para el 1 %.

**Por qué hacen falta las dos medidas.** La media con tope no ve la gravedad de los desastres; la segunda cuenta cuántos hay. Mezclando el comprimido con un reparto uniforme de peso ε = 10⁻⁴, la pérdida queda por debajo de B = ln(152.064/ε) = 21,1 y sube como mucho −ln(1−ε) ≈ 0,0001. Entonces E[x] ≤ M + B·p. Con p = 5 % eso da 1,08 nats: **las dos pruebas juntas no garantizan la media sin tope**. Para eso harían falta al menos 3.191 documentos. Mezclar con un uniforme para acotar la pérdida es una idea conocida.

### Teorema 4. Varias pruebas a la vez [DEMOSTRADO; CONOCIDO]
(a) **Todo o nada.** Si se dice «cumple» solo cuando pasan todas las pruebas, cada una con riesgo δ, el riesgo de decirlo en falso es ≤ δ, sin corrección. (b) **Lista.** Si se publica qué idiomas pasan entre N, hay que usar δ/N en cada uno para que la lista entera sea cierta con probabilidad ≥ 1−δ.

*Demostración.* (a) Si algo no se cumple, hay una prueba j cuya hipótesis mala es cierta; «pasan todas» está contenido en «pasa j», de probabilidad ≤ δ. (b) Suma de como mucho N riesgos de δ/N. ∎

El criterio 1 de WL28, «en la media y en cada idioma», era del tipo (a): no corregir por seis idiomas era correcto.

## 3. Fuera de lo probado

### Teorema 5. Sin probarlo no se puede [DEMOSTRADO]
Para cualquier prueba basada en ejecutar los modelos con textos de unos idiomas, existe otro modelo que da exactamente los mismos resultados en esos textos y puede fallar en otro idioma.

*Demostración.* Sea v una ficha que no aparece en ningún texto probado y sí en el idioma no probado. En un modelo con tablas de entrada y salida separadas (el de 7B), cámbiese la fila de entrada de v por la de otra ficha v′. Ningún cálculo sobre textos sin v usa esa fila, así que toda medida coincide y la prueba decide lo mismo. En los textos con v, el modelo lee v′ en su lugar. El daño que eso cause no ha influido en ningún dato. ∎

El tamaño de la muestra no entra en el argumento. Se puede inspeccionar la tabla directamente, pero eso ya es otra prueba, y en las capas internas no hay un equivalente tan limpio.

**Señal real** [MEDIDO, datos ya abiertos, KL ×1.000]:

| | WL28 | Q5_K calibrado | Q4_K calibrado |
|---|---:|---:|---:|
| Peor documento de los 240 calibrados | 1,44 | 2,01 | 6,71 |
| Documentos de fuera que lo superan | **52 de 100** | 0 | 0 |
| — francés / alemán / japonés / ruso / Python | 3 / 9 / 14 / 20 / 6 | 0 | 0 |

La media de WL28 en ruso (2,17) supera a todos los documentos calibrados. El daño absoluto es pequeño, pero un límite sacado de lo calibrado habría sido falso. Es compatible con que elegir filas según unos idiomas desproteja a los demás.

### Qué sí se puede demostrar

**(a) Mezclas de lo probado** [DEMOSTRADO]. Si en cada idioma g la media con tope es ≤ M y los malos son ≤ p, vale para cualquier mezcla: Σπ_g·a_g ≤ max a_g. El cliente puede cambiar las proporciones, no los idiomas ni el tipo de texto.

**(b) Cambio limitado** [DEMOSTRADO; CONOCIDO]. Si ningún documento es más de Γ veces más frecuente en Q que en P, entonces E_Q[KL] ≤ Γ·E_P[KL], porque KL ≥ 0. No sirve para un idioma ausente: ahí Γ es infinito.

**(c) Idiomas elegidos al azar** [DEMOSTRADO; piezas conocidas]. De N idiomas se sortean K sin repetir y cada prueba tiene riesgo α de aprobar uno malo, con pruebas independientes. Si hay b malos,

  P(pasan todos) ≤ Σⱼ C(b,j)·C(N−b,K−j)/C(N,K)·αʲ.

*Demostración.* Si salen j malos, todos deben pasar por error: probabilidad ≤ αʲ. Se promedia con la hipergeométrica. Con más malos, j crece y la probabilidad baja, así que basta mirar el menor b que se quiere descartar. ∎

| N = 29, riesgo 5 % en total y α = 5 % | Idiomas a probar |
|---|---:|
| Descartar 5 o más malos | 13 |
| Descartar 3 o más | 19 |
| Descartar 2 o más | 24 |
| Descartar 1 o más | **29, todos** |

Nunca dice **cuáles** son los malos. Si la lista de idiomas es corta, conviene probarlos todos. Los 11 grupos actuales no se eligieron al azar; aunque lo hubieran sido, solo descartarían un 25 % o más de idiomas malos en una población grande.

**(d) Puerta con vuelta al original** [DEMOSTRADO]. Los idiomas certificados usan el comprimido y el resto el original. Sea e la probabilidad de que un documento **no certificado** acabe por error en el comprimido. Entonces

  P(documento malo) ≤ Σ_{g certificado} π_g·p_g + e ≤ max p_g + e.

*Demostración.* Con el original el daño es 0. Un documento malo ha usado el comprimido, así que o es de un idioma certificado y malo (primer término, aunque el detector descarte algunos) o es uno no certificado que se coló (e). ∎

**Es la única de las cuatro que da una garantía útil para cualquier idioma.** El precio: hay que tener accesible el original, así que esos idiomas no ahorran y la memoria solo baja si el original está en otro sitio. También hay que medir e, con el Teorema 3.

### Garantía sin estadística para la capa de salida [DEMOSTRADO, pero no útil hoy]
Si solo se cambian las filas w_v de la salida en Δ_v, para **todo** texto con estado h:

  KL ≤ (max_v Δ_v·h − min_v Δ_v·h)² / 8 ≤ (max_v‖Δ_v‖·‖h‖)² / 2.

*Demostración.* Sean p y q las predicciones y d_v = Δ_v·h. Como q_v = p_v·e^{d_v}/E_p[e^d], KL(p‖q) = ln E_p[e^d] − E_p[d]. El lema de Hoeffding lo acota por (rango de d)²/8. Cauchy–Schwarz da rango ≤ 2·max‖Δ_v‖‖h‖. ∎ *Comprobación:* 20.000 casos al azar; cociente máximo 0,999998, nunca más de 1.

Vale para cualquier idioma, pero es demasiado floja [DEDUCIDO]. `precision_certificada/RESULTADO.md` da a 4 bits una cota de error de 14,8 con un código más tosco que Q4_K. Para asegurar KL ≤ 0,001 haría falta 0,045: 331 veces menos, unos 8,4 bits más por peso si la cota se reduce a la mitad con cada bit. Eso elimina la compresión.

## 4. Por qué medir también la KL, y hasta dónde llega

- **La perplejidad puede no ver un cambio** [DEMOSTRADO]. El original da ½ a dos palabras. El comprimido da 0,9 a la primera, que es siempre la del texto. La perplejidad mejora y la KL es 0,51 nats.
- **De KL a respuestas** [DEMOSTRADO; CONOCIDO]. Sea κ la KL media por palabra en textos **generados por el original**. La KL de una respuesta de T palabras es Tκ (regla de la cadena). Por Pinsker, la probabilidad de cualquier suceso, por ejemplo acertar, cambia como mucho √(Tκ/2).
  - Con κ = 0,001: 2,2 puntos en una palabra y **22 en 100 palabras**.
  - Para asegurar 5 puntos en 100 palabras: κ ≤ 0,00005. WL28 mide 0,00064 de media, y en Wikipedia, no en textos generados por el modelo.
  - Vale al elegir palabras al azar según sus probabilidades, no al elegir siempre la más probable.
- **Por eso las tareas se miden directamente.** Acierto del original menos acierto del comprimido, con U = 1 en el Teorema 1. Para un punto de margen: al menos 299 preguntas si no cambia ninguna. Si cambia de acierto a fallo, o al revés, un 5 % sin pérdida neta, unas 3.100 [DEDUCIDO, aproximación normal, 80 % de probabilidad de aprobar].

## 5. Relectura de datos ya abiertos [MEDIDO, descriptivo]

Un documento por grupo de textos parecidos en WL28. En WL27 y en el 0,5B no se quitaron parecidos. Riesgo del 5 % en cada celda, sin corrección conjunta.

| ¿Demuestra menos de +2 % de daño medio con tope? | Sí | No demostrado |
|---|---|---|
| WL28, Q5_K y Q4_K calibrados | Los seis calibrados (38–40 textos) | Los cinco de fuera: solo 11–20 textos |
| WL27 | Inglés, español, hindi | Chino, coreano, árabe (25 textos) |
| Q5_K sin calibrar (examen de WL27) | Inglés, español, coreano, hindi | Chino, árabe |
| 4 bits propio (examen de WL27) | Ninguno | Los seis |
| GPTQ oficial y «ambos», 0,5B | Ninguno | Los tres |

- «No demostrado» fuera de la calibración es falta de textos: la mayor subida media de WL28 es +0,19 % y ningún documento pasa del tope.
- La prueba distingue: con 40 textos ingleses remuestreados, WL27 pasa en 400 de 400 intentos y el de 4 bits en 0 de 400.
- El criterio de WL27 para los demás idiomas era +5 % y sin tope; aquí es +2 %. No se contradicen.
- **Textos más largos ayudan menos que más textos.** De 32 a 256 predicciones por texto, la dispersión de WL28 baja de 0,0096 a 0,0030, pero los mínimos de 14, 59 y 125 documentos no cambian.

## 6. Protocolo listo para usar

1. Escribir la lista de idiomas y tipos de texto, el sorteo de documentos, M, U, p₀, δ y n. Congelar el modelo.
2. Separar calibración, desarrollo y examen, y contar los textos parecidos como uno.
3. En cada idioma, pasar los Teoremas 1 y 3 con δ/N. Si solo se venderá el conjunto completo, basta δ.
4. Para la KL, igual que el Teorema 1 con su propio tope y límite, fijados en desarrollo. Se exige también en la lista (no gasta más riesgo: dentro de cada idioma es todo o nada).
5. Publicar tres salidas: certificado, no certificado, no probado. Las dos últimas van al original.
6. Si se cambia el modelo tras ver el examen, hacen falta textos nuevos. Si se examinan varios candidatos, δ se reparte también entre ellos.
7. En uso, volver a pasar por el original una muestra al azar y repetir la prueba por periodos. La alarma continua es de otra línea.

**Frase que se podría firmar:** «Con una confianza del 95 %, en todos los idiomas de esta lista, para documentos como los sorteados, la subida media de pérdida con tope es menor de 0,0198 y menos del 5 % de los documentos empeora más de un 10,5 % en perplejidad». No se puede decir «no pierde calidad», «multilingüe» ni «sirve igual para chat».

## 7. Antecedentes

- **El más cercano:** [Auditable Release Assurance for Quantized LLM Deployment Configurations](https://www.researchsquare.com/article/rs-10959650). Según el buscador, ya propone una puerta de no inferioridad con margen, riesgo y parada en cualquier momento. No pude leer el texto. **La idea general de la puerta no es nueva.**
- [How Does Quantization Affect Multilingual LLMs?](https://arxiv.org/abs/2407.03211): los alfabetos no latinos sufren más y las métricas automáticas no ven parte del daño (visto en el buscador).
- [Calibrating Beyond English](https://arxiv.org/html/2601.18306): calibrar en varios idiomas mejora la perplejidad (visto en el buscador).
- [Estimating Silenced Tokens in Quantized LLMs](https://arxiv.org/abs/2611.29536): palabras que el modelo comprimido ya no puede elegir nunca, sobre todo no latinas (leído el resumen). Es un buen control de la tabla que no depende de textos.
- La ficha de [Qwen2.5-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) dice «más de 29 idiomas» y nombra 13. El hindi no está entre los nombrados. N = 29 es un ejemplo; la lista la fija quien vende.

No encontré el Teorema 2 escrito para este uso, pero es un argumento corto de dos mundos y no se presenta como nuevo.

## 8. Lo que queda abierto

- Hacer el examen: 169 documentos nuevos por idioma. Ningún dato actual confirma esta puerta.
- Qué margen de KL corresponde a un daño que note una persona. No hay datos.
- Conseguir documentos del uso real y medir el error del detector de idioma.
- Una garantía sin estadística que sea útil para la capa de salida, y cualquiera para las capas internas.
- Afinar la prueba: su riesgo real (≤ 0,2 % en los casos probados) está muy por debajo del 5 %, así que quizá se pueda aprobar con menos textos por encima del mínimo.

## Archivos
`garantia.py` y `salida.txt` (mínimos, comprobaciones exactas y relectura); `extra.py` y `salida_extra.txt` (riesgo repartido, cota de KL y textos de fuera). Menos de un minuto de cálculo. No se usó `banco.py` ni se ejecutó ningún modelo.
