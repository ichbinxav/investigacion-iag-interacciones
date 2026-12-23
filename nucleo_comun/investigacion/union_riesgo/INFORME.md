# Cómo se combina el riesgo al encadenar optimizaciones (23-12-2026)

## Respuesta

1. **Los riesgos medidos por separado no se pueden sumar.** Cada optimización puede tener riesgo 0 por sí sola y la cadena fallar siempre (T2). Ninguna fórmula lo arregla sin una hipótesis añadida.
2. **La suma sí vale si cada paso se mide ya dentro de la cadena**, es decir, con los anteriores puestos (T1). Conociendo solo los riesgos de los pasos, no hay regla general mejor.
3. **Lo mejor, si se puede, es medir la cadena final contra la referencia original.** Con los mismos casos, esa cota nunca es peor que sumar las cotas de los pasos (T3), y no paga por el número de pasos. Con tres pasos, 3.000 casos y cero fallos certifica 0,100 %; sumando sale 0,409 %.
4. **La independencia no ayuda casi nada:** tres pasos del 1 % dan 2,97 % en vez de 3 %. Lo que de verdad baja el riesgo es que los pasos fallen **en los mismos casos**; como mucho, se divide por el número de pasos (T5).
5. **Si no se puede repetir la referencia**, por ejemplo porque es revisión humana cara, se suma. Pero se juntan los fallos de los pasos en una sola cota, sin repartir la confianza (T4).

**Aviso para este proyecto.** Si el núcleo usa como referencia el modelo ya comprimido, solo certifica el último eslabón. Su `fallo` debe comparar con el sistema original, o hay que sumar el riesgo de la compresión.

Nada de esto se presenta como nuevo. T1, T5 y T6 son de manual, T4 tiene fuente directa y el planteamiento general de T3 ya está publicado (sección «Antecedentes»).

## Definiciones

Hay m optimizaciones. Para un conjunto S de ellas, R_S(x) es la respuesta en el caso x con las de S activadas. R_∅ es la referencia. En la cadena, R_i tiene activadas las i primeras, y R_0 = R_∅.

- Paso i **en la cadena**: D_i = {R_i ≠ R_{i−1}}, ε_i = P(D_i).
- Paso i **aislado**: A_i = {R_{i} solo ≠ R_∅}, a_i = P(A_i).
- Riesgo final: ρ = P(R_m ≠ R_0). Los casos proceden de una distribución P, la misma al medir y al usar.
- u(k, n, δ): cota superior exacta de Clopper-Pearson, el mayor p con P(Bin(n,p) ≤ k) ≥ δ. Es la función `cota` del núcleo. Vale 1 si k = n. Si k < n, P(Bin(n,u) ≤ k) = δ. Crece con k y decrece con δ.

## T1. La suma vale dentro de la cadena y no se puede mejorar [DEMOSTRADO; conocido]

**Enunciado.** Sin ninguna hipótesis de dependencia:

max(0, máx_i(ε_i − Σ_{j≠i} ε_j)) ≤ ρ ≤ mín(1, Σ ε_i).

Si Σε_i ≤ 1, hay cadenas con esos ε_i y ρ = Σε_i, incluso con respuestas de sí o no.

**Demostración.**
1. Si ningún D_i ocurre, R_m = R_{m−1} = … = R_0. Luego {R_m ≠ R_0} ⊆ ∪D_i, y P(∪D_i) ≤ ΣP(D_i).
2. Si ocurre D_i y ningún otro D_j, R_0 = R_{i−1} ≠ R_i = R_m. Luego D_i \ ∪_{j≠i}D_j ⊆ {R_m ≠ R_0}, con probabilidad al menos ε_i − Σ_{j≠i}ε_j.
3. Alcanzable: se toman D_i disjuntos de probabilidad ε_i, R_0 = 0, y en D_i la respuesta pasa a 1 en el paso i y ya no cambia. Entonces ρ = Σε_i. ∎

**Para una pérdida media** (perplejidad en logaritmos, coste del error) hay igualdad: E L(R_m) − E L(R_0) = Σ E[L(R_i) − L(R_{i−1})], porque la suma es telescópica. Los signos cuentan, así que un paso puede compensar a otro.

**Comprobación:** 132 cadenas pequeñas, todas las posibles con 2 o 3 pasos y 2 o 3 respuestas; 0 violaciones.

## T2. Con medidas aisladas no hay regla [DEMOSTRADO]

**Enunciado.** Para todo m ≥ 2 existe un sistema en el que R_S = R_∅ en todos los casos para **todo** S distinto del total, y sin embargo la cadena completa falla en todos. Por tanto, ninguna cota calculada solo con sistemas incompletos, ni con infinitos casos, puede garantizar un riesgo final menor que 1.

**Demostración.** La referencia elige entre dos opciones con ventaja γ > 0. Cada optimización resta a a esa ventaja, con γ/m < a < γ/(m−1). Con s pasos activos la ventaja es γ − sa. Es positiva si s ≤ m−1 y negativa si s = m: solo cambia la decisión al activarlos todos. Un segundo sistema en el que las optimizaciones no hacen nada produce exactamente los mismos datos en todos los S incompletos, pero su riesgo final es 0. Una cota que vea solo esos datos da el mismo número en ambos, y para valer en el primero ha de ser 1. ∎

Consecuencia: probar todas las parejas tampoco certifica un trío.

**Ejemplo con revisión humana** (cuenta exacta). El modelo original no falla, el comprimido falla en el 10 %, y la revisión total corrige todo.

| Qué se cambia | Riesgo |
|---|---:|
| Solo comprimir | 0 |
| Solo quitar la revisión | 0 |
| **Ambas** | **10 %** |

En general, si el modelo falla con probabilidad e y la revisión deja pasar cada fallo con probabilidad v, el riesgo es e·v. El aumento conjunto es la suma de los aislados **más (e′−e)(v′−v)**, porque e′v′ − ev = (e′−e)v + e(v′−v) + (e′−e)(v′−v). Quitar la red a la vez que se aumenta lo que cae en ella es justo el caso malo.

**La suma aislada también puede pasarse.** Con cifras ya publicadas en la auditoría de WeightLab: cabeza ×6,28, cuerpo ×420,4, ambos ×528. En logaritmos, 1,837 + 6,041 = 7,879, frente a 6,269 medido. [DEDUCIDO de 96 predicciones y modelos rotos: es una ilustración, no una ley]

### T2b. Qué hay que añadir para usar medidas aisladas [DEMOSTRADO]

ρ ≤ Σ a_i + σ, con σ = P(la cadena falla y ningún paso aislado falla).

Más en general, ρ ≤ Σ_{T≠∅} P(T es un conjunto mínimo que falla), donde «mínimo» quiere decir que R_T ≠ R_∅ y ningún subconjunto propio falla.

**Demostración.** Lo primero sale de separar los casos con algún A_i de los que no. Para lo segundo, si falla el conjunto total, se quitan elementos mientras quede algún subconjunto propio que falle. El proceso acaba, y no en ∅, que no falla. Queda un T mínimo; se aplica la unión. ∎

Medir σ exige ejecutar la cadena completa, y entonces es mejor T3. Las medidas aisladas sirven para **descartar** candidatos, no para certificar.

## T3. Medir la cadena entera nunca es peor que sumar cotas [DEMOSTRADO]

**Hipótesis.** n casos independientes de P. La cadena está fijada sin mirar esos casos. En cada caso se ve si ocurre cada D_i; k_i es el número de veces y K el número de casos con algún D_i. δ_1 + … + δ_m = δ < 1, δ_i > 0. La dependencia entre pasos es cualquiera.

**Enunciado.** u(K, n, δ) ≤ mín(1, Σ_i u(k_i, n, δ_i)), siempre, no solo en media.

**Demostración.**
1. Sea p_i = u(k_i, n, δ_i). Si Σp_i ≥ 1 no hay nada que probar. Si no, todos los p_i < 1, así que k_i < n y P(Bin(n,p_i) ≤ k_i) = δ_i.
2. Se imaginan n tiradas con m resultados incompatibles de probabilidades p_i, y uno más con el resto. Sea N_i el número de veces que sale el i. Cada N_i es Bin(n,p_i) y N = ΣN_i es Bin(n, Σp_i).
3. Si N ≤ Σk_i, algún N_i ≤ k_i. Luego P(Bin(n,Σp_i) ≤ Σk_i) ≤ Σδ_i = δ.
4. Para todo p > Σp_i esa probabilidad es estrictamente menor que δ si Σk_i < n. (Si Σk_i ≥ n valdría 1 ≤ δ, imposible.) Por definición de u, u(Σk_i, n, δ) ≤ Σp_i.
5. K ≤ Σk_i y u crece con el número de fallos. ∎

La medida directa mejora además en otras dos cosas: basta ejecutar **dos** sistemas (original y final) en vez de m+1, y puede contar solo los cambios finales, que son un subconjunto de la unión: no cuenta los que se deshacen.

**Comprobación:** 2.080 combinaciones de n, m, k_i y δ; 0 violaciones.

Riesgo certificado con confianza del 95 %:

| Casos | Pasos | Fallos por paso | Sumar cotas | T4, juntar fallos | Directa, fallos distintos | Directa, mismos casos |
|---:|---:|---:|---:|---:|---:|---:|
| 1.000 | 3 | 0 | 1,226 % | 0,299 % | 0,299 % | 0,299 % |
| 1.000 | 3 | 3 | 2,793 % | 1,569 % | 1,565 % | 0,774 % |
| 3.000 | 3 | 0 | 0,409 % | 0,100 % | 0,100 % | 0,100 % |
| 3.000 | 3 | 3 | 0,933 % | 0,523 % | 0,523 % | 0,258 % |
| 3.000 | 5 | 0 | 0,767 % | 0,100 % | 0,100 % | 0,100 % |

En T4 cada paso usa sus propios n casos, o sea m·n en total. En la directa son n.

**Cuándo no gana:** si los pasos traen garantías de otra fuente (una demostración, o muchos más casos), sumar puede ser mejor que una medida directa con pocos casos. Sin fallos, certificar ε exige n ≥ ln(1/δ)/(−ln(1−ε)): unos 3.000 casos para el 0,1 %.

## T4. Si hay que sumar, se juntan los fallos [DEMOSTRADO a partir de Hoeffding 1956; conocido]

**Para qué.** Añadir un paso a una cadena certificada sin volver a pagar la referencia: se compara lo nuevo con lo anterior y se suma.

**Hipótesis.** Cada paso i se mide **en la cadena**, con n casos propios de P. Todos los casos son independientes entre sí. Sistemas fijados de antemano. T = Σk_i, y

B(t) = m · máx( u(t, mn, δ), mín(1, (t+1)/(mn)) ).

**Enunciado.** P(ρ ≤ B(T)) ≥ 1 − δ.

**Demostración.**
1. Sea s = Σε_i ≥ ρ (T1). Basta ver que P(B(T) < s) ≤ δ. Si s = 0 es trivial.
2. B no decrece con t. Si no hay ningún t con B(t) < s, hemos acabado. Si lo hay, sea t* el mayor; el suceso malo es {T ≤ t*}. Como B(mn) = m ≥ s, t* < mn.
3. De B(t*) < s sale t*+1 < ns, y también u(t*, mn, δ) < s/m, es decir, P(Bin(mn, s/m) ≤ t*) < δ.
4. T es suma de mn variables 0/1 independientes con media total ns. Hoeffding (1956): si c ≤ media − 1, P(T ≤ c) ≤ P(Bin(mn, s/m) ≤ c). Se aplica con c = t*. ∎

**Comprobación:** cobertura exacta en 3.952 configuraciones (2 y 3 pasos, δ = 0,05 y 0,2). La peor probabilidad de fallo es 0,997·δ. En esos casos el término (t+1)/(mn) nunca hizo falta; lo dejo porque la prueba lo usa.

**No vale** si los pasos se miden con los mismos casos; ahí se cuenta la unión (T3). Tampoco con medidas aisladas (T2).

## T5. Cuándo el riesgo es menor que la suma [DEMOSTRADO; conocido]

Sea U = ∪D_i y Σ = Σε_i.

| Situación | Riesgo | Ganancia |
|---|---|---|
| Nada sabido | hasta Σ | ninguna |
| P(D_i, sin fallos previos) ≤ ε_i · P(sin fallos previos) | ≤ 1 − Π(1−ε_i) | mínima |
| Fallan en los mismos casos | hasta bajar a máx ε_i | como mucho, dividir por m |
| Solapes por parejas medidos | ≤ Σ − Σ_{árbol} P(D_i∩D_j) (Hunter-Worsley) | la del solape |
| Un paso deshace el error de otro | puede bajar de máx ε_i | solo se ve midiendo el final |

**Demostración.**
- *Segunda fila:* P(sin fallos hasta i) ≥ (1−ε_i)·P(sin fallos hasta i−1); se multiplica.
- *Es mínima:* con independencia, Bonferroni de segundo orden da P(U) ≥ Σ − Σ_{i<j}ε_iε_j ≥ Σ − Σ²/2. La mejora relativa no pasa de Σ/2. Con una suma del 3 %, como mucho un 1,5 % de ese 3 %.
- *Tercera fila:* P(U) ≥ máx ε_i ≥ Σ/m, con igualdad en la primera si los sucesos están anidados.
- *Cuarta fila:* se orienta el árbol desde una raíz. P(U) ≤ P(D_raíz) + Σ P(D_i \ D_padre(i)) = Σ − Σ_{árbol}P(D_i∩D_j). ∎

**Consecuencia de diseño** [DEDUCIDO]: conviene concentrar los atajos de todos los pasos en los casos fáciles y mandar los difíciles enteros a la referencia. Un aviso común de «caso difícil» hace que los pasos compartan fallos; avisos sin relación los reparten. No está medido aquí.

## T6. Garantía por piezas, sin ejecutar la cadena [DEMOSTRADO; conocido]

**Hipótesis.** La decisión es la opción de mayor puntuación y γ(x) es la ventaja de la primera en la referencia. Cada paso cambia cualquier puntuación en e_i(x) como mucho, y esa cota vale **con los pasos anteriores puestos**, salvo con probabilidad δ_i.

**Enunciado.** Si se usa la cadena solo cuando 2Σe_i(x) < γ(x), y la referencia en los demás casos, ρ ≤ Σδ_i.

**Demostración.** Fuera de un suceso de probabilidad ≤ Σδ_i, cada puntuación se mueve ≤ Σe_i, así que la ventaja de la ganadora sobre cualquier otra es ≥ γ − 2Σe_i > 0. ∎

El margen es una cuenta **común**: exigir 2e_i < γ/m a cada paso es más estricto que exigir la suma. Es la forma de evitar T2, donde cada paso gastaba más de 1/m del margen sin que nadie sumase. Pega: hay que conocer γ sin pagar la referencia (o acotarla desde el sistema barato, donde basta 2Σe_i < γ del barato, por el mismo argumento al revés). Además, las cotas absolutas ya medidas en `precision_certificada` son enormes.

## Regla de uso

1. Probar pasos aislados y parejas solo para descartar.
2. Elegir con datos de desarrollo **una lista de cadenas completas**, de la más segura a la más barata.
3. Con casos no usados, comparar cada cadena con el **sistema original**, por orden, y parar en el primer suspenso con u(K, n, δ) > ε. No hay que repartir ε ni δ entre pasos. *Prueba:* para aceptar alguna mala hay que aprobar la primera mala de la lista, que está fijada; eso ocurre con probabilidad ≤ δ. Es el mismo método que ya usa el núcleo en cada familia. Con F familias, δ/F.
4. Al añadir un paso después: repetir 3 o, si la referencia es muy cara, T1 + T4.
5. En producción, auditar contra el original, no contra el eslabón anterior. Si cambia la mezcla de casos, los certificados dejan de valer, los sumados y los directos.

## Antecedentes

- **T3 y T5.** [Post-Hoc Trajectory-Risk Certification…, 2026](https://arxiv.org/abs/2608.05199), leído en parte: suma, producto condicional, árbol de solapes, y la auditoría directa de la unión con Clopper-Pearson. También avisa de que con pocos casos la directa puede salir peor que un presupuesto fijado de antemano. No he visto ahí la desigualdad de T3 para todos los recuentos, pero no lo leí entero y es una prueba corta: no la presento como nueva.
- **T4.** [Bancal y Sekatski, 2022](https://arxiv.org/abs/2212.12558) (leído el resumen): intervalos óptimos para la media de probabilidades distintas a partir del total de aciertos. Es el mismo problema, con mejor resultado; si se programa, usar el suyo. Enunciado de Hoeffding leído en [Tang y Tang](https://arxiv.org/pdf/1908.10024), teorema 2.1.
- **Riesgo repartido por etapas.** [CompCRC, 2026](https://arxiv.org/abs/2611.11114) (resumen): suma contribuciones por etapa para respuestas aceptadas en cascadas.
- **Interacciones entre compresiones.** Solo vistos en el buscador: [prueba de compresiones combinables](https://arxiv.org/pdf/2608.21693) y [un trabajo de IJCAI 2026](https://www.ijcai.org/proceedings/2026/0631.pdf) que clasifica parejas en aditivas, sinérgicas y antagónicas. Concuerda con T2.

## Lo que queda abierto

- **No hay medida real de la cadena completa** (modelo comprimido + menos contexto + menos revisión). No se sabe el signo ni el tamaño de la interacción σ en estos datos.
- T4 con distinto número de casos por paso. Salida válida hoy: usar en todos el número menor, elegido sin mirar los resultados.
- Si un aviso común de casos difíciles aumenta de verdad el solape.
- Pérdidas continuas como la perplejidad: T1 da la igualdad, pero T3 y T4 son solo para fallos de sí o no. Ahí hay que medir la diferencia emparejada de la cadena final.
- Cotas e_i válidas dentro de la cadena y lo bastante pequeñas para que T6 ahorre.

## Pruebas

Programa `comprueba.py`, resultados en `salida.txt`. Cuentas exactas sin sorteos, 3 segundos con turno. No se usó la mitad de examen de `banco.py` ni ningún dato del proyecto, salvo las tres cifras de la auditoría citadas en T2.
