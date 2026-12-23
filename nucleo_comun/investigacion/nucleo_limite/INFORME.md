# ¿Cuánto puede ahorrar como máximo una política adaptativa? (23-12-2026)

## Respuesta
**Se puede acotar antes de construir nada.** Hacen falta casos ya resueltos, la mejor regla sencilla y este cálculo:

1. Para cada caso, el coste acumulado y si parar ahí sería un fallo.
2. Para cada precio λ de un fallo, el mínimo **sobre esos mismos casos** de coste + λ·fallo, dejando que la política se ajuste a ellos todo lo que quiera. Restar λ por el riesgo permitido y quedarse con el λ que dé más.
3. Ese número es el **suelo**. Techo de ahorro = 1 − suelo / coste de la regla.

Ajustarse demasiado, que al aprender es un defecto, aquí juega a favor: el suelo sale optimista. Si ni así se gana lo necesario, no hay nada que construir. Con un pequeño margen el suelo queda certificado al 95 % y **no se paga por el número de políticas** (Teorema 1).

**Cuándo gana una adaptativa** (Teorema 2): cuando la regla deja riesgo permitido sin gastar, o cuando paga precios distintos por evitar un fallo en grupos que se distinguen a tiempo. Si un solo precio explica todas sus decisiones y gasta todo el riesgo, nadie la mejora.

**Límite** (Teorema 3): si cada caso se reconoce como único desde el principio (un texto, por ejemplo), sin más supuestos no hay techo válido mejor que el del oráculo.

| Mitad de desarrollo | Mejor regla sencilla | Techo estimado | Techo con suelo certificado |
|---|---:|---:|---:|
| Votos, mirando los recuentos | 3,41 votos | **40 %** | **51 %** |
| Votos, oráculo | 3,41 votos | 72 % | 77 % |
| Documentos con selector, oráculo | 411,6 tokens | **22 %** | **35 %** |
| Documentos sin selector, oráculo | 756,1 tokens | **60 %** | **69 %** |

El empate del núcleo en votos **no era el límite del problema**. Una regla de dos rasgos ya gasta un 30,5 % menos que él ([competidor](../../revision/competidor/final_V1_exa.json)).

## Planteamiento
Un caso X es una extracción independiente de una ley P. Una política consulta, ve resultados y para; puede usar azar. En X gasta g(X) ≥ 0 y falla con f(X) ∈ {0,1}; con azar, g y f son las medias en X. Π es una clase de políticas cerrada por mezclas (sortear al principio cuál se usa). Riesgo permitido: α, con 0 < α < 1. La referencia está en Π, nunca falla y tiene coste medio finito.

- V(α) = ínfimo de E g entre las políticas de Π con E f ≤ α.
- J_λ = coste + λ·fallo. P̂ es la media en los n casos.
- Regla sencilla r: coste medio C_r y riesgo ρ ≤ α. **Techo real:** S = 1 − V(α)/C_r.
- kl(p,q) = p ln(p/q) + (1−p) ln((1−p)/(1−q)).

## Teorema 1. Suelo certificado [DEMOSTRADO; piezas conocidas]
Se fijan M > 0 y δ sin mirar los n casos. Sea x = ln(2/δ) y:
- φ = el mayor p ≥ α con n·kl(p, α) ≤ x (o 1 si no hay tope);
- Ĉ = sup sobre λ ≥ 0 de [ mín en Π de P̂( mín(g,M) + λf ) − λφ ];
- L = M·q, con q el menor número tal que n·kl(Ĉ/M, q) ≤ x y q ≤ Ĉ/M.

> Con probabilidad al menos 1−δ, **V(α) ≥ L**. Vale para cualquier Π, por grande que sea, y para cualquier política de Π aprendida con otros casos cuyo riesgo real sea ≤ α.

*Prueba.*
1. Sea ε > 0 y π una política de Π, elegida solo según P, con E f ≤ α y E g ≤ V(α)+ε. No depende de los datos.
2. f(X) está en [0,1] y su media es ≤ α. Por la cota de Chernoff–Hoeffding, P(P̂f > φ) ≤ e^(−x) = δ/2.
3. h = mín(g,M)/M está en [0,1] y su media μ cumple Mμ ≤ E g ≤ V(α)+ε. Por la misma cota, con probabilidad ≥ 1−δ/2 se tiene P̂h ≤ μ o n·kl(P̂h, μ) ≤ x.
4. Si ocurren 2 y 3, para **todos** los λ a la vez: mín en Π de P̂(mín(g,M)+λf) ≤ P̂(M·h) + λP̂f ≤ P̂(M·h) + λφ. Con azar también: la media de una mezcla no baja del mínimo de sus componentes. Luego Ĉ ≤ P̂(M·h).
5. El extremo inferior de 3 crece con su argumento. Por eso L ≤ Mμ ≤ V(α)+ε.
6. Así P(L > V(α)+ε) ≤ δ para todo ε > 0. Al bajar ε a 0, los sucesos crecen hasta {L > V(α)}, que tiene probabilidad ≤ δ. ∎

**Notas**
- Solo se vigila una política fija, la óptima. Por eso no aparece el tamaño de Π.
- Usar solo algunos λ también es válido: baja el suelo.
- *Sin margen* (φ = α, sin el paso kl) es una estimación, no una garantía. Para cada λ fijo, su media no pasa de V(α), porque E mín ≤ mín E.
- Si Π ⊂ Π′, el suelo de Π′ no es mayor. El más bajo es el del **oráculo**, que sabe el desenlace de cada caso: P̂ mín(coste + λ·fallo) entre todas las paradas. Es una línea de cálculo.
- **Casos necesarios** [DEDUCIDO]: para que φ no pase mucho de 1,5α hacen falta unos n = 8x/α. Al 95 %: 3.000 casos con riesgo del 1 % y 1.500 con el 2 %. Con 100–300 sale una estimación útil, pero un certificado flojo.

**Fuentes** [CONOCIDO]. Que el óptimo de la muestra es una cota inferior: [Mak, Morton y Wood, 1999](https://calhoun.nps.edu/bitstream/10945/38421/1/MakMortonWood.pdf). Dar información de más para acotar: [Brown, Smith y Sun, 2010](https://pubsonline.informs.org/doi/10.1287/opre.1090.0796). Los dos, vistos solo en el buscador. Chernoff–Hoeffding es de manual. No presento el teorema como nuevo.

## Teorema 2. Cuándo se puede ganar a la regla [DEMOSTRADO; dualidad de manual]
> **(a)** C_r = V(α) si y solo si existe λ ≥ 0 tal que r minimiza E J_λ en Π y λ(α−ρ) = 0.
>
> **(b)** Sean A y B dos grupos de casos disjuntos, reconocibles por lo observado cuando se cambia la decisión. En A, seguir más baja el riesgo en a > 0 y cuesta p_A·a. En B, parar antes sube el riesgo en b > 0 y ahorra p_B·b. Si p_B > p_A, hay una política con el mismo riesgo que ahorra **mín(a,b)·(p_B − p_A)** por caso.

*Prueba de (a).* (⇐) Si E f ≤ α, entonces E g ≥ E J_λ − λα ≥ C_r + λρ − λα = C_r. (⇒) Sea K el conjunto de pares (c,p) con alguna política de Π de coste ≤ c y riesgo ≤ p. Es convexo por las mezclas. Como V(α) = C_r, el punto (C_r, α) no es interior a K: hay (u,v) ≠ 0 con uc + vp ≥ uC_r + vα en todo K. Como K contiene los pares mayores, u, v ≥ 0. Si u = 0, la referencia (p = 0) daría 0 ≥ vα, imposible. Con λ = v/u, toda política cumple E J_λ ≥ C_r + λα. Aplicado a r: λρ ≥ λα, luego λ(α−ρ) = 0 y r alcanza el mínimo. ∎

*Prueba de (b).* Sea e = mín(a,b). Se aplica el cambio de A con probabilidad e/a y el de B con e/b. Los grupos son disjuntos, así que los efectos se suman: riesgo −e+e = 0 y coste e·p_A − e·p_B. ∎

**En votos** [DEDUCIDO de la [traza del competidor](../../revision/competidor/final_V1_cal.json), 5.145 casos; son pocos fallos, sin intervalo]. Pasar de dos a tres votos de ventaja cuesta por cada fallo evitado:
- **87 votos** si alguien ha discrepado (9 fallos);
- **409 votos** si todos coinciden (13 fallos).

La ventaja fija paga los dos precios. Por eso gana «dos si hay unanimidad, tres si no». De su 30 % de ahorro en desarrollo (3,42 → 2,39):
- hasta 2,72 (un 20 %) se llega **sin rasgos nuevos**, sorteando entre ventaja 2 y 3 hasta los mismos 31 fallos: era riesgo sin gastar;
- el resto (un 12 % sobre 2,72) sí viene de distinguir los grupos.

## Teorema 3. Sin supuestos no se mejora el oráculo [DEMOSTRADO]
Sea S_or(P) el techo del oráculo con riesgo α. Supongamos que cada caso trae gratis una observación inicial Z y que Π son todas las políticas. Sea Û un techo calculado con n casos y **válido para toda ley** con costes de media finita: P(Û ≥ S(P)) ≥ 1−δ.

> Si Z no repite valores (ley sin átomos) y C_r > 0, entonces P(Û ≥ S_or(P) − η) ≥ 1−δ para todo η > 0.

*Prueba.*
1. Se sacan N casos de P y se llama P_N a la ley uniforme sobre ellos. Con probabilidad 1 sus Z son distintas.
2. Bajo P_N, Z identifica el caso. Una política puede hacer en cada uno lo que haría el oráculo, así que S(P_N) = S_or(P_N).
3. Sea O(α) el coste del oráculo. Es convexo y finito en [0,1], luego continuo en α. Se toma un oráculo para P con riesgo ≤ α−ζ y coste ≤ O(α−ζ)+ζ. Por la ley de los grandes números, con probabilidad tendente a 1 su riesgo en P_N es ≤ α y su coste ≤ O(α−ζ)+2ζ. También el coste de r en P_N tiende a C_r. Con ζ pequeño, S_or(P_N) ≥ S_or(P) − η.
4. Û es válido para cada P_N: P(Û ≥ S(P_N)) ≥ 1−δ con n casos de P_N.
5. Sacar n casos de P_N da, salvo repetición (probabilidad ≤ n²/2N), lo mismo que sacar n casos de P.
6. Luego P(Û ≥ S_or(P)−η) ≥ 1 − δ − n²/2N − o(1). N no depende de n: se hace tender a infinito. ∎

**Qué significa.** Un techo por debajo del oráculo exige un supuesto: estados que se repiten, un orden al azar o una clase limitada de rasgos. En el último caso solo habla de esa clase. La prueba usa el truco de muestrear sin repetición, de la misma familia que [Barber, 2020](https://arxiv.org/abs/2004.09477) (leído solo el resumen). No he buscado a fondo si este enunciado está publicado.

## Lema 4. En votos basta mirar los recuentos [DEMOSTRADO]
> Si, dado el panel de cada imagen, sus votos llegan en orden al azar, ninguna política que use el orden mejora a las que solo usan cuántos votos lleva cada clase.

*Prueba.* La probabilidad de una secuencia concreta de t votos, dado el panel, es ∏ₖ Nₖ(Nₖ−1)…(Nₖ−cₖ+1) / [n(n−1)…(n−t+1)]. Solo depende de los recuentos c. Por Bayes, dos secuencias con iguales recuentos dejan la misma creencia sobre el panel y sobre lo que falta. Coste y fallo futuros dependen solo de eso. ∎

Entonces cada imagen puede sustituirse por la media de todos sus órdenes. Las imágenes siguen siendo independientes, el Teorema 1 vale igual y el mínimo se calcula hacia atrás por recuentos (`simetrico`, en [techo.py](techo.py)).

## Pruebas
**Cuentas** [MEDIDO]
- 480 casos pequeños: el mínimo por recuentos coincide con otro programa que recorre todas las historias ordenadas con fracciones exactas. Diferencia máxima, 2·10⁻¹⁶ ([programa](comprueba.py)).
- Moneda cargada, cinco tiradas, riesgo 10 %. Óptimo exacto, 1,898; oráculo, 0,400. En 1.200 repeticiones el suelo certificado nunca superó al óptimo.

| Casos | Suelo medio sin margen | Suelo medio certificado |
|---:|---:|---:|
| 50 | 1,655 | 0,315 |
| 200 | 1,797 | 0,838 |
| 1.000 | 1,875 | 1,396 |

**Datos reales** [MEDIDO]. Solo la mitad de desarrollo: con una parte se eligió la regla y M (el doble de su coste), con la otra se calculó el techo. [Medidas](medidas.jsonl).

| Aplicación y clase | Casos | Suelo estimado | Suelo certificado | Techo estimado | Techo con suelo certificado |
|---|---:|---:|---:|---:|---:|
| Votos, oráculo | 2.573 | 0,94 | 0,80 | 72 % | 77 % |
| Votos, recuentos | 100 | 1,76 | 0,46 | 48 % | 86 % |
| Votos, recuentos | 300 | 2,01 | 1,06 | 41 % | 69 % |
| Votos, recuentos | 1.000 | 2,00 | 1,44 | 41 % | 58 % |
| **Votos, recuentos** | 2.573 | **2,03** | **1,67** | **40 %** | **51 %** |
| Selector, oráculo | 100 | 316,6 | 179,5 | 23 % | 56 % |
| **Selector, oráculo** | 787 | **319,0** | **268,9** | **22 %** | **35 %** |
| Selector, mezclas de un tamaño fijo | 787 | 380,9 | 308,4 | 7 % | 25 % |
| Selector, con tipo de pregunta y cita pendiente | 787 | 369,1 | 304,4 | 10 % | 26 % |
| Selector, lo anterior y nº de documentos | 787 | 347,4 | 293,1 | 16 % | 29 % |
| Documentos, oráculo (solo la evidencia) | 100 | 320,4 | 147,0 | 58 % | 81 % |
| **Documentos, oráculo** | 787 | **299,4** | **232,2** | **60 %** | **69 %** |

- La garantía es del **suelo**. Los porcentajes usan el coste medido de la regla y no incluyen su error.
- Dejar que la política conteste otra clase distinta de la más votada no cambia nada en votos (2,032 en ambos casos).

## Qué hacer en cada aplicación [DEDUCIDO]
- **Votos.** El método bayesiano del competidor gasta 2,28 en el examen. Frente al suelo estimado de 2,03 queda como mucho un 11 % (orientativo: mezcla dos mitades). Ya no compensa buscar mucho más ahí.
- **Con selector.** El techo estimado es del 22 % y exige adivinar el desenlace. Un tercio de eso (7 puntos) es riesgo sin gastar, no inteligencia. Dos métodos aprendidos ya perdieron en el examen (+3,8 % y +2,6 %). Prioridad baja.
- **Sin selector.** Hay sitio: hasta el 60 %. El mejor método con conocimiento propio ya gasta 487 frente a 777 de la regla (−37 %). Por el Teorema 3, el techo no aclara cuánto del resto es alcanzable.

**Criterio antes de construir**
1. Restar lo que solo cueste la adaptativa. Si ahorra una fracción s del coste C_r y cuesta D construirla, compensa a partir de D/(s·C_r − coste extra por caso) casos. La auditoría solo se resta si la regla sencilla no la necesitaría.
2. Si el techo certificado no llega a lo necesario, **no construir**.
3. Si solo falla el estimado, probablemente no; pedir más casos si importa.
4. Si llega, probar antes el sorteo entre dos reglas sencillas y una regla de dos rasgos. Un techo alto **no promete** que se alcance.

## Lo que queda abierto
- Un techo mejor que el del oráculo en documentos. Hace falta un supuesto que se pueda comprobar. Las clases de rasgos de la tabla solo limitan a quien use esos rasgos.
- El orden al azar de los votos es un supuesto: en los datos van por identificador de participante. No lo he comprobado. Sin él, el techo por recuentos solo limita a las políticas que miran recuentos, evaluadas con el orden sorteado.
- El certificado es prudente (en la moneda, 0 fallos de 1.200 cuando se permitía un 5 %). Una cota que use la varianza debería afinarlo.
- No se incluye el precio de demostrar el riesgo: una política real no puede gastar todo α, así que lo alcanzable es menos que el techo.
- El techo habla de casos parecidos a los medidos y del coste contado (votos o tokens), no de tiempo ni dinero.
- Falta confirmarlo con datos nuevos. No he evaluado nada en la mitad de examen; las cifras del examen citadas son de informes anteriores.

Repetir: `./py.sh mide.py moneda|votos|selector|documentos` y `./py.sh comprueba.py`.
