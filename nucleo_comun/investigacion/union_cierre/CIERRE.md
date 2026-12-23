# Cierre de «Unir las dos líneas» (23-12-2026)

Manda sobre los informes de `union_contexto`, `union_leerpesos`, `union_riesgo` y `union_coste` donde los contradiga. Lo marcado **[R]** está *reparado, sin segunda revisión*. Cálculo propio: [programa](comprueba.py) y [salida](salida.txt), 7 segundos de procesador. No se ejecutó ningún modelo ni se abrió la mitad de examen.

## En corto
- **Ninguna demostración central era falsa.** Fallaban varios enunciados demasiado fuertes y varias recomendaciones.
- **No hay matemática nueva acreditada.** «Centinelas», el único candidato, tiene antecedentes directos.
- **Lo que une las dos líneas es una regla de medida:** cada atajo se mide encima de los ya puestos y el conjunto se compara con el sistema original, tanto en riesgo como en coste.
- **Falta la prueba decisiva:** nadie ha medido la cadena completa (modelo comprimido, menos contexto y menos revisión).

## 1. Contexto: ¿por qué 23 % frente a 54 % y cómo cerrarlo?

**Respuesta.** La diferencia es sobre todo de parada. En el examen ya publicado, el núcleo gasta 545 tokens más que la evidencia: 99 por el orden y 446 netos por la parada [DEDUCIDO]. Además, el histórico mira los diez documentos y solo cobra los elegidos: no compiten con la misma información.

Un método que solo usa pregunta, títulos, longitudes y lo ya leído ahorra en desarrollo un **46,5 %**, frente al 30,7 % de la regla sencilla y el 56,0 % del histórico [MEDIDO]. Ese 46,5 % cumple el 2 % solo como media de la mezcla. **Si se exige en cada procedencia, baja al 34,7 %.** Falta confirmarlo con preguntas nuevas.

### Exigir el 2 % en cada procedencia [MEDIDO en desarrollo, exploratorio] [R]
Un umbral por procedencia, elegido en una mitad y medido en la otra; medias de 200 repartos. Referencia: 1.122 tokens.

| Método | Umbral común: tokens | Fallos en HotpotQA | Umbral por procedencia: tokens | Fallos en HotpotQA |
|---|---:|---:|---:|---:|
| Regla sencilla | 781 | 3,3 % | 844 (24,8 % de ahorro) | 0,6 % |
| Estricto | 600 | 2,8 % | **733 (34,7 %)** | 0,7 % |
| Con todo a la vista | 440 | 1,8 % | **487 (56,6 %)** | 0,6 % |

Parte del encarecimiento es falta de datos: con unos 287 casos de HotpotQA para ajustar, la prueba solo admite un fallo. Con más casos debería bajar [CONJETURA].

### Precio de mirar, con los fallos dentro [DEMOSTRADO] [R]
**Hipótesis.** Enviar un token cuesta 1 y mirarlo ρ ≥ 0. Mirarlo todo cuesta H + ρC y falla con frecuencia f_H. Ir por pasos cuesta G(1+ρ), porque se conserva todo lo leído, y falla con frecuencia f_G. Cada fallo cuesta V ≥ 0 tokens, y G < C.

**Enunciado.** Mirarlo todo es más barato si y solo si ρ < [G − H + V(f_G − f_H)] / (C − G).

*Prueba.* H + ρC + V·f_H < G + ρG + V·f_G equivale a ρ(C − G) < G − H + V(f_G − f_H), y C − G > 0. ∎

*Consecuencia.* Si f_H ≤ f_G, el umbral antiguo, ρ < (G−H)/(C−G) ≈ 0,20, **basta** para mirarlo todo, pero no es necesario. Por encima de 0,20 no se sigue que convenga el método estricto.

| Fallos permitidos de 1.573 | Estricto | Todo a la vista | ρ de cambio |
|---:|---:|---:|---:|
| 8 | 716 | 477 | 0,59 |
| 12 | 683 | 467 | 0,49 |
| 16 | 611 | 442 | 0,33 |
| 22 | 583 | 433 | 0,28 |

Frente al histórico, con 8 fallos ambos, sale 0,55. Son umbrales elegidos a posteriori, solo descriptivos.

**Regla de uso:** mirar todos los documentos si ρ < 0,28; con calidad más exigente, hasta cerca de 0,5. Por encima, método estricto. Con documentos en el mismo ordenador, mirarlos todos.

### Otras correcciones
- **Razón estricto / regla sencilla: 0,77, IC95 de 0,68 a 0,86** [MEDIDO] [R]. Sustituye a [0,772; 0,810]. Se obtuvo remuestreando preguntas, reeligiendo los dos umbrales y midiendo en las que quedaron fuera (1.000 veces). No incluye volver a entrenar el modelo.
- **Retirado:** «al 0,5 % verlo todo no mejora al histórico» y «a su tasa solo ahorra un 33 %». Con los mismos 8 fallos, verlo todo gasta 477 frente a 494, y el estricto ahorra un 36 %. La ventaja de 477 sobre 494 tampoco está demostrada.
- **HotpotQA, 18 de 574.** El árbitro dice que no prueba incumplimiento. Con la prueba de un lado, que es la pertinente, p = 0,044: hay indicio de que supera el 2 %, no certeza.
- **«Un 11–12 % de repartos pasa del 2 %».** Cierto, y el informe debía decirlo, pero no contradice la garantía: esta limita el riesgo real, no los fallos vistos en una mitad. Aun sin riesgo excesivo, solo repartir 24 fallos fijos ya da un 7,5 % de mitades por encima. Además, la garantía es aproximada, porque los umbrales mezclan cuatro modelos de validación cruzada.
- **D2** tuvo 19, 26, 34 y 19 fallos de 1.632 según la partición. No se recomienda sin confirmar.
- **Teorema 3:** se sostiene. Con probabilidades estimadas no certifica cuánto se puede mejorar.
- **Entrenamiento del histórico:** la revisión previa solo encuentra en su documentación que usó otras preguntas; no está comprobado en origen.

## 2. Leer menos pesos: ¿se puede con certificado?

**Respuesta.** Sí, proponiendo varias palabras con un sustituto barato y comprobándolas juntas con el modelo completo. Es una técnica conocida y es exacta en aritmética exacta, eligiendo siempre la palabra más probable.

| Qué se recorta | Resultado |
|---|---|
| Bits de todo el modelo | 39,9 % menos lecturas con referencia de 16 bits, 14,8 % con 8 y 0 % con 4 [MEDIDO en 0,5B; rondas **simuladas** sobre aciertos por posición, seis peticiones] |
| Capas | **Un certificado que solo use una norma** no sirvió en ninguno de 768 casos, en un 0,5B sin entrenar para salir antes. No descarta otros certificados ni otros modelos |
| Capa de salida del 7B | 4,90 bits por peso sin riesgo y 2,76 con riesgo [MEDIDO, 40 estados] |

**Cuándo compensa:** solo si el borrador acierta la primera palabra más a menudo que su coste relativo (S₁ > c). Lee menos, pero calcula entre 1,7 y 2,3 veces más. Con los datos medidos, ahorra energía solo si leer pesos es al menos el 63–77 % del gasto [DEDUCIDO]. Sin tiempos ni energía medidos, **no se puede prometer un ahorro real**.

### Comprobar en bloque frente a certificar antes [DEMOSTRADO] [R]
**Hipótesis que faltaban.** Se cuentan solo lecturas de pesos, no cálculo, espera ni memoria. Los dos métodos usan el mismo sustituto con el mismo estado, reutilizan igual lo ya leído y pueden pagar la deuda pendiente en la misma lectura. El bloque puede ser tan largo como el tramo certificado.

**Enunciado.** Para todo certificado previo correcto A hay una regla de propuesta que da el mismo texto con las mismas lecturas, salvo una lectura completa más al final como mucho.

*Prueba.* Se propone mientras A certifique y se comprueba donde A no certifica. Como A es correcto, todas esas propuestas se aceptan, y las lecturas completas caen en los mismos sitios. Si el texto acaba dentro de un tramo certificado, falta comprobarlo: una lectura. ∎ Las partes sin deuda, como la capa de salida, quedan fuera.

### Qué garantiza «riesgo de 1 entre 1.000» [DEMOSTRADO] [R]
**Hipótesis.** Antes del sorteo se fija una distribución de estados. Para cada estado, la probabilidad de fallo **sobre el sorteo del redondeo** es ≤ δ. Sea r(u) la tasa de fallos de la tabla ya sorteada u.

**Enunciado.** P_u( r(u) ≥ δ/η ) ≤ η para todo η entre 0 y 1.

*Prueba.* Al intercambiar medias, E_u[r(u)] ≤ δ. Se aplica Markov. ∎

Con δ = 0,001, solo se sabe que con probabilidad del 95 % la tabla concreta falla menos del 2 %. Para garantizar un 0,1 % con esa confianza hace falta δ = 0,00005. Los cero fallos en 40 estados solo descartan tasas mayores del 7,2 %.

### «Centinelas»
- **Comparación con la regla anterior.** 4,90 frente a 6,30 y 2,76 frente a 3,21 vienen de estados distintos: no miden la mejora emparejada. Sí está demostrado que, si la ganadora está entre las 64, nunca gasta más que la anterior salvo esas 64 filas: unos 0,01 bits por peso [DEDUCIDO].
- **Ahorro total:** cerca del 3,0 % de los bits leídos, del que un 2,2 % ya lo daba la regla anterior. Lo añadido son unos 0,8 puntos.
- **Coste omitido:** guardar la tabla de 16 bits ocupa al menos 0,78 GB más que una de 4,5 [DEDUCIDO]. Con memoria justa, puede ser peor.
- **Novedad retirada.** Además de Seidl y Kriegel (1998), [Kriegel y otros (2007)](https://rd.springer.com/chapter/10.1007/978-3-540-73540-3_5) ya generalizan ese óptimo a cotas por arriba y por abajo, y un [trabajo de 2018](https://unpaywall.org/10.1109%2FBIGDATA.2018.8622493) trata varias cotas en cascada. Los tres, vistos solo en el buscador [CONOCIDO].

## 3. Riesgo: ¿cómo se combina?

**Respuesta.**
1. **Si se puede, comparar la cadena final con el sistema original.** Con los mismos casos y la misma confianza total, su cota nunca supera la suma de las cotas de los pasos [DEMOSTRADO].
2. **Si no se puede, sumar los riesgos medidos dentro de la cadena.** Conociendo solo esos riesgos, no hay cota general mejor [DEMOSTRADO, de manual].
3. **Nunca sumar medidas aisladas.** Pueden valer todas 0 y la cadena fallar siempre [DEMOSTRADO].

**Cuándo se mejora la suma:** cuando los pasos fallan en los mismos casos, que como mucho divide el riesgo por el número de pasos, o cuando un paso deshace el error de otro. La independencia casi no ayuda.

**Precio:** con 3 pasos y cero fallos, la medida directa certifica un 0,100 % con 3.000 casos. Juntar los fallos de pasos independientes da lo mismo, pero con 9.000. Si los tamaños son distintos, se usan en cada paso los primeros n casos, con n el tamaño menor y sin mirar resultados; sin ese ajuste la cota puede fallar casi siempre.

### Imposibilidad, también si se ven los márgenes [DEMOSTRADO] [R]
El ejemplo original solo ocultaba las decisiones. Este cubre cualquier dato de los sistemas incompletos.

**Enunciado.** Sean m ≥ 2 y β una cota calculada con cualquier observación (respuestas, puntuaciones, tiempos) de sistemas con un conjunto **incompleto** de optimizaciones. Si β vale con confianza 1−δ para todos los sistemas posibles, entonces β ≥ 1 con probabilidad al menos 1−δ incluso en un sistema cuyo riesgo final es 0.

*Prueba.* En el sistema A ninguna optimización cambia nada. El B es idéntico a A con cualquier conjunto incompleto, pero con todas activas devuelve siempre otra respuesta. Los datos observables tienen la misma distribución en ambos, luego β también. En B el riesgo final es 1, así que P(β ≥ 1) ≥ 1−δ. Lo mismo vale en A. ∎

Por eso hay que medir la cadena completa o añadir una hipótesis comprobable sobre la interacción.

**Precisión sobre el antecedente.** [2608.05199](https://arxiv.org/html/2608.05199) sí contiene el producto condicional (teorema 1), que el árbitro no localizó; exige riesgo condicionado a que los pasos previos hayan ido bien. En la mitad que consulté no aparece demostrada la desigualdad general del punto 1. No la presento como nueva.

**Aviso:** si el núcleo usa como referencia el modelo ya comprimido, solo certifica el último eslabón.

## 4. Coste: ¿cuándo compensa?

**Respuesta.** Primero se exige la calidad. Después, frente a la mejor alternativa sencilla que la cumple, compensa si

> N · (s − reintentos − V·fallos añadidos − auditoría) > desarrollo + comprobación.

Ejemplos con cifras medidas y precios **supuestos** (2 y 8 USD por millón de tokens, 5.000 USD de desarrollo):

| Decisión | Resultado |
|---|---|
| **Selector E** | **Retirado como ejemplo de compra.** En las mismas 350 preguntas, I es más barato: E cuesta un 14,4 % más (IC95 12,6–16,3). La diferencia de aciertos de E frente a I no está demostrada: −1,4 puntos (−4,0 a +1,1) |
| **Selector I** | 14,8 millones de preguntas para pagar 5.000 USD frente al filtro; 3,2 millones frente a enviar todo [DEDUCIDO] [R]. Elegido después de ver los datos: hay que confirmarlo |
| **BM25, dos documentos** | Más barato que todos (0,82 USD por 1.000), con menos aciertos (120 frente a 147 de I). Vale si esa calidad basta |
| **Caché** | Gana a E desde 4 preguntas seguidas sobre el mismo contexto, sin caducar |
| **Comprimir pesos** | Vale 0 si se paga por token. En máquina propia, solo si completa otra conversación, evita otra máquina o permite arrancar |
| **Auditar votos al 5 %** | El coste sube de 3,38 a 5,78 votos, o a 4,58 parando cuando el veredicto es seguro |

### Comprobación previa, con fallos permitidos y sin prometer de más [DEMOSTRADO] [R]
**Hipótesis.** Casos independientes con el mismo riesgo p de fallo añadido; cada comprobación cuesta a; ahorro bruto s; un fallo cuesta V; 0 < θ < 1 y ε = θs/V < 1. Se fijan antes c y n de modo que la cota superior con c fallos en n casos, a confianza 1−δ, no pase de ε. Se acepta con c fallos o menos.

1. **Garantía.** Si Vp > θs, se acepta con probabilidad ≤ δ. Si Vp ≤ θs y se acepta, el gasto D + a·n se recupera con N ≥ (D + a·n)/((1−θ)s).
2. **Sin olvidar los suspensos.** Con q = P(Bin(n,p) ≤ c), el beneficio medio es q·N·(s − Vp) − D − a·n. Si s > Vp hace falta N > (D + a·n)/(q(s − Vp)). Si s ≤ Vp, ningún volumen compensa.
3. **Límite para cualquier método que solo mire fallos sí/no**, aunque pare sobre la marcha. Si acepta con probabilidad ≤ δ cuando el riesgo es ε, y con probabilidad ≥ 1−β cuando es 0, entonces, con riesgo 0 y dado que acepta, necesita de media al menos ln((1−β)/δ) / (−ln(1−ε)) casos.

*Prueba.* (1) Es la definición de la cota exacta; al aceptar quedan al menos (1−θ)s por caso. (2) Solo se obtiene ahorro si se aprueba, y el gasto se paga siempre. (3) Con riesgo 0 solo se ven aciertos. Sea τ el número de casos usados y A aceptar. La probabilidad, con riesgo ε, de aceptar viendo solo aciertos es E₀[1_A(1−ε)^τ] ≤ δ. Por Jensen, (1−ε)^{E₀[τ|A]} ≤ E₀[(1−ε)^τ | A] ≤ δ/(1−β). Se toman logaritmos. ∎

| Riesgo que se quiere descartar | 0 fallos | 1 | 3 | 10 | Mínimo teórico (β = 5 %) |
|---|---:|---:|---:|---:|---:|
| 2 % | 149 | 236 | 386 | 845 | 146 |
| 1 % | 299 | 473 | 773 | 1.693 | 293 |
| 0,5 % | 598 | 947 | 1.549 | 3.389 | 588 |

**La objeción del árbitro se acepta a medias.** «Garantiza amortizar» era demasiado fuerte. Pero que la mitad de ahorro exija al menos cuatro veces más volumen **no es solo un defecto del método**. Por el punto 3 con ε = s/V, aun con riesgo 0 el volumen no baja de a·ln((1−β)/δ) / (s·L(s)), con L(s) = −ln(1−s/V). Como L es convexa y L(0) = 0, L(s/2) ≤ L(s)/2, y esa cota se multiplica al menos por cuatro. ∎ Mirar algo más que fallos sí/no, o tener información previa, puede evitarlo.

### Combinar ahorros: cuenta exacta [DEMOSTRADO] [R]
**Enunciado.** Si cada componente cuesta c_j ≥ 0 y los pasos i, k lo multiplican por f_ij, f_kj ≥ 0 (también mayores que 1):

> ahorro conjunto = ahorro de i + ahorro de k − Σ_j c_j(1−f_ij)(1−f_kj).

*Prueba.* 1 − xy = (1−x) + (1−y) − (1−x)(1−y); se multiplica por c_j y se suma. ∎

Con factores ≤ 1, juntos nunca ahorran más que la suma. Pueden hacerlo si un paso encarece justo lo que el otro abarata: el ejemplo del árbitro, 0 y 9 por separado y 13,5 juntos, cuadra. Los escalones de memoria son otra excepción. El riesgo tiene la misma clase de término cruzado; por eso hay que medir el conjunto.

### Q5_K frente a WL28 [DEMOSTRADO la media; DEDUCIDAS las cifras] [R]
**Retirado:** «permite un 0,2 % más de conversaciones con 24 GB». En esa máquina caben **209 y 209**. Con 8 GB, 28 y 29.

El 0,2 % solo es una media entre tamaños de memoria. Si cada conversación ocupa κ y el hueco sobrante es uniforme entre 0 y κ, ahorrar Δ añade de media Δ/κ conversaciones. *Prueba.* La media de ⌊x + Δ/κ⌋ − ⌊x⌋ en un periodo es Δ/κ. ∎ Aquí 37,4/79,5 = 0,47: aproximadamente una máquina de cada dos ganaría una conversación. La memoria en marcha no está medida.

### Resto
- «Escribir un token cuesta como leer 22» solo describe esas 326 respuestas en CPU con un modelo de 0,5B (R² 0,55).
- La auditoría óptima minimiza una **cota** del coste y no cuenta falsas alarmas.
- Las conclusiones en USD dependen de precios, desarrollo, revisión y valor de un fallo supuestos.

## 5. Qué hacer ahora
1. **Medir la cadena completa** contra el sistema original, con preguntas nuevas. Conviene cruzar las ocho combinaciones de los tres atajos en desarrollo y certificar solo la elegida.
2. **Documentos en local:** mirarlos todos y exigir el 2 % por procedencia.
3. **Pesos:** medir tiempo y energía antes de invertir más.
4. **Ventas:** no usar E, WL28 ni el 40 % de lecturas como ahorro demostrado.

## 6. Sigue abierto
- Ninguna medida real de la cadena completa ni de si comparten los fallos difíciles.
- Confirmar con preguntas nuevas el método estricto y el selector I; aquí todo es desarrollo.
- Tiempo, energía y memoria reales en el 7B, con uno y con varios usuarios.
- Un certificado de capas con más información que una norma, y un borrador que haga rentable la referencia de 4 bits.
- Garantizar identidad exacta con cálculo de 16 bits.
- Costes reales de desarrollo y revisión, frecuencia de cambios y falsas alarmas.
- Si la respuesta final empeora aunque esté la evidencia: de los 141 aciertos perdidos por E, 139 la tenían delante.

## 7. Lo que no comprobé
No repetí entrenamientos, medidas con modelos ni el ajuste de tiempos. Los umbrales por procedencia y la tabla de ρ son exploratorios, sobre datos ya vistos. No leí completos los antecedentes.
