# Comprimir para decidir, no para reconstruir

23-12-2026 · Las cifras son **bits transmitidos o guardados**, salvo donde dice «lecturas». Nada aquí es tiempo, dinero ni energía.

## Respuesta

1. **Sí hay un mínimo demostrable, si se fija de antemano la lista de casos posibles y qué respuestas valen en cada uno.** Es log₂ de un número que calcula un programa lineal. El mismo cálculo da los dos certificados: «con esto basta» y «con menos no se puede» (Teorema 1).
2. **No hay mínimo demostrable para un modelo suelto.** «Este modelo concreto ya no se puede comprimir más» no es una promesa que se pueda vender. Solo tiene sentido frente a una familia de modelos posibles (Proposición 0).
3. **En modelos lineales manda la holgura de la decisión, no el número de pesos.** Con holgura γ y N consultas ya conocidas por el receptor, bastan unos (1/γ²)·log₂(Nγ²) bits, y en el peor caso hacen falta tantos salvo un factor constante (Teorema 2).
4. **Transmitir poco no es leer poco.** Hay modelos cuya decisión ocupa 1 bit y que obligan a leer casi la mitad de los pesos para asegurarla sin riesgo. Aceptando riesgo, las lecturas dejan de depender del tamaño (Teorema 3).
5. **Nuestro método no gana.** En dígitos, el código sencillo del Teorema 2 perdió en los cuatro casos. La mejor alternativa a cuantizar fue una técnica ya publicada, y también perdió en uno.

**Para el producto:** lo vendible es el certificado doble del Teorema 1 para tareas con catálogo finito (alarmas, clases, órdenes). El propio certificado se comprueba con sumas. No sirve para «todas las preguntas futuras»: ahí el mínimo vuelve a ser guardarlo casi todo.

| Situación | ¿Basta? | ¿Con menos no se puede? |
|---|---|---|
| Catálogo finito de casos y respuestas válidas | Exacto | Exacto, también en media y con riesgo |
| Modelo lineal, holgura γ, consultas conocidas | Exacto donde la holgura es ≥ γ | Para la familia; queda un factor de 2,2 a 5,5 en la tabla |
| Consultas futuras del mismo origen | Con riesgo ε, en media | No |
| Un modelo de lenguaje concreto | Solo probando en las consultas dadas | **Imposible sin fijar una familia** |

## 1. Planteamiento y dos límites

X: casos posibles (finito). D: decisiones. A(x) ⊆ D, no vacío: decisiones válidas en x. El emisor ve x; el receptor recibe un mensaje y debe dar una decisión de A(x). Si el receptor también conoce una consulta q, cada «decisión» es la tabla completa de respuestas a las consultas.

**Proposición 0 [DEMOSTRADO, elemental].** (a) Si X tiene un solo elemento, bastan 0 bits. (b) Si cada x exige una decisión propia (A(x) disjuntos dos a dos), hacen falta log₂|X| bits: no hay ahorro.
*Prueba.* (a) El receptor lleva la decisión escrita. (b) Dos casos con el mismo mensaje recibirían la misma decisión, que no puede valer para ambos. ∎
*Consecuencia.* Mover el modelo al programa receptor no es comprimirlo: el tamaño del receptor debe contarse. Con un receptor universal fijo, el mínimo es la complejidad de Kolmogórov, no calculable [CONOCIDO].

## 2. Teorema 1: el mínimo y sus dos certificados

Sea τ* el valor común de estos dos programas lineales duales:
- **Pesos y ≥ 0 sobre decisiones**, con Σ_{d∈A(x)} y_d ≥ 1 para todo x; minimizar Σy.
- **Pesos w ≥ 0 sobre casos**, con Σ_{x: d∈A(x)} w_x ≤ 1 para toda d; maximizar Σw.

**Tesis [DEMOSTRADO; piezas CONOCIDAS].**
(a) Un código fijo sin errores necesita al menos ⌈τ*⌉ mensajes. En general, **cualquier** w admisible certifica al menos Σw.
(b) Con error ≤ δ en cada caso, incluso con azar compartido, necesita al menos (1−δ)·τ* mensajes: el riesgo solo rebaja log₂(1/(1−δ)) bits.
(c) Con longitud variable sin errores, existe una distribución de casos para la que la longitud media es ≥ log₂τ*, y esa tasa se alcanza al codificar muchos casos juntos.
(d) Un lector adaptativo que obtiene uno de s símbolos por lectura necesita, en el peor caso, al menos log_s τ* lecturas.

*Prueba.*
1. (a) Los M mensajes producen a lo sumo M decisiones que cubren X. Entonces Σw ≤ Σ_d Σ_{x: d∈A(x)} w_x ≤ M.
2. (b) Sea P = w/Σw, con w óptimo. Cada decisión vale para una masa ≤ 1/τ*. Fijado el azar, se acierta en una masa ≤ M/τ*. El promedio de aciertos es ≥ 1−δ, luego M ≥ (1−δ)τ*.
3. (c, inferior) Con x~P, la distribución de x dada la decisión d está dentro de {x: d∈A(x)}, de masa ≤ 1/τ*. Su divergencia respecto de P es ≥ log₂τ*. Al promediar, I(x;d) ≥ log₂τ*. La longitud media de un código prefijo no es menor que esa información (con azar compartido independiente, se condiciona a él).
4. (c, alcanzable) Para n casos juntos, el óptimo lineal es (τ*)ⁿ: el producto de soluciones es admisible en ambos programas. El cubrimiento entero cuesta como mucho (τ*)ⁿ(1+n·ln|X|) (Lovász, 1975). Al dividir su logaritmo por n queda log₂τ*.
5. (d) r lecturas dan un árbol con ≤ sʳ hojas. Sus decisiones cubren X; se aplica (a). ∎

**Qué entrega el producto.** La lista de decisiones (basta) y los pesos w (con menos no se puede). Un tercero comprueba w sumando una vez por decisión, sin fiarse del optimizador.

**Casos pequeños [MEDIDO].** 300 tablas al azar de 12 casos y 8 decisiones: el certificado cerró el mínimo de bits exacto en las 300. τ/τ* llegó a 1,29. En tablas grandes la separación puede crecer hasta 1+ln|X| [CONOCIDO], es decir, log₂(1+ln|X|) bits.

**Límite práctico.** Hay que enumerar los casos. Una cámara no puede enumerar sus imágenes; sí sus clases. Entonces el mínimo de *transmisión* es trivial (la clase) y el gasto está en calcularla.

## 3. Teorema 2: bits para conservar las decisiones de un modelo

**Hipótesis.** N consultas q₁…q_N de norma 1, que emisor y receptor ya tienen. Modelo w con ‖w‖ ≤ 1 en cualquier dimensión; decisión = signo(w·q). Solo se exige acertar donde |w·q| ≥ γ, con 0 < γ ≤ 1. No se envía w.

**Tesis [DEMOSTRADO].** Sea B el mínimo de bits para el peor conjunto de consultas y M = ⌊1/γ²⌋.
- **Basta:** B ≤ ⌈log₂ Σ_{i≤M} C(N,i)⌉, para todo conjunto de consultas.
- **No se puede con menos:** B ≥ log₂ C(N,k), con k = ⌊((1/γ−1)/2)²⌋ y N ≥ k, si la dimensión es ≥ N+1. En dimensión d, B ≥ min(d, M, N).

*Prueba de que basta.*
1. Ambos lados simulan un perceptrón: v=0; predicción signo(v·q_i), con signo(0)=+.
2. Si |w·q_i| ≥ γ y la predicción falla, el emisor marca i. Ambos invierten la predicción y suman y_i q_i a v. El receptor conoce y_i porque es lo contrario de lo predicho.
3. Tras m marcas, v·w ≥ mγ. Además ‖v‖² ≤ m, porque en cada marca y_i v·q_i ≤ 0. Por Cauchy-Schwarz mγ ≤ √m, luego m ≤ 1/γ².
4. El mensaje es el conjunto de marcas: uno entre Σ_{i≤M} C(N,i). ∎

*Prueba de que hace falta.*
1. Sea γ₀ = 1/(1+2√k) ≥ γ. Consultas q_i=(u, v e_i), con u²=γ₀ y v²=1−γ₀. Para cada S de k elementos, w_S=(−α, β·1_S), con α²=γ₀ y β²=2γ₀/√k.
2. ‖w_S‖² = γ₀+2√k·γ₀ = 1. Como v²=2√k·γ₀, queda βv=2γ₀, y αu=γ₀.
3. w_S·q_i vale +γ₀ si i∈S y −γ₀ si no. Los C(N,k) modelos difieren dos a dos en alguna decisión exigible: necesitan mensajes distintos. (Para k=0 la cota es 0.)
4. Para min(d,M,N)=j: consultas ortonormales e₁…e_j y w=(±1,…,±1)/√j. La holgura es 1/√j ≥ γ y hay 2ʲ conductas. ∎

| γ | N | Hacen falta (peor caso) | Bastan |
|---:|---:|---:|---:|
| 0,2 | 1.000 | 35 | 165 |
| 0,1 | 1.000 | 138 | 465 |
| 0,1 | 1.000.000 | 338 | 1.468 |
| 0,05 | 1.000.000 | 1.335 | 5.086 |

**Certificado inferior para unas consultas dadas [DEMOSTRADO].** Si un subconjunto S tiene matriz de productos G y |S| ≤ λ_mín(G)/γ², hacen falta al menos |S| bits. *Prueba:* para cada y∈{±1}^S, w=γQᵀG⁻¹y da holgura γ exacta y ‖w‖²=γ²yᵀG⁻¹y ≤ γ²|S|/λ_mín ≤ 1. ∎

**Varias clases [DEMOSTRADO].** Con ‖W‖_F ≤ 1 y holgura entre la primera y la segunda, M=⌊2/γ²⌋ y cada marca añade log₂(K−1) bits. *Prueba:* al sumar q a la fila correcta y restarla de la predicha, ⟨V,W⟩ crece ≥ γ y ‖V‖² crece ≤ 2, luego mγ ≤ √(2m). ∎

**Consultas futuras [DEMOSTRADO].** Si las consultas son independientes y del mismo origen, y se usa el estado del perceptrón en un instante al azar, el fallo medio en una consulta nueva con holgura ≥ γ es ≤ 1/(γ²N). *Prueba:* el estado previo a q_t es independiente de q_t; la suma de fallos es ≤ 1/γ². ∎ Para riesgo ε basta N ≥ 1/(γ²ε), con unos (1/γ²)·log₂(e/ε) bits. Con γ=0,3 y ε=1 %, unos 90 bits, sea cual sea la dimensión. Es una garantía en media, no con confianza del 95 %.

**Lo que no dice.** γ es relativa a la norma. En dimensión alta con consultas al azar γ ronda 1/√d y la cota vuelve a ser proporcional al número de pesos. El ahorro existe solo si la tarea tiene holgura. No cubre redes profundas.

## 4. Teorema 3: transmitir poco no es leer poco

**Hipótesis.** w=s/√d con s∈{±1}^d; q=(1,…,1)/√d; se promete |w·q| ≥ γ, con γd entero de la misma paridad que d. Cada lectura da un s_i. La decisión ocupa 1 bit.

**Tesis [DEMOSTRADO].**
(a) Quien nunca se equivoca lee **más de (1−γ)d/2** pesos, en todos los casos, con cualquier estrategia y aunque use azar.
(b) Con ⌈(2/γ²)·ln(1/δ)⌉ lecturas al azar el error es ≤ δ, sin depender de d.

*Prueba.* (a) Supongamos que la respuesta es + (la otra es simétrica) y que se han leído p valores +1. Si p ≤ (1−γ)d/2, poniendo −1 en todo lo no leído la suma es ≤ 2p−d ≤ −γd. Es un modelo permitido, con las mismas lecturas y respuesta −. Parar sería fallar en uno de los dos. (b) La media de m signos independientes tiene esperanza de módulo ≥ γ; por Hoeffding, el signo falla con probabilidad ≤ exp(−mγ²/2). ∎

Con γ=0,1 y un millón de pesos: más de 450.000 lecturas sin riesgo; 922 con riesgo de 1 entre 100. Es el coste por consulta, sin contar los accesos salteados a memoria, que suelen ser peores que los seguidos.

**Relación entre las tres cosas [DEDUCIDO].** Bits de la decisión ≤ bits leídos (Teorema 1d), y la distancia puede ser enorme. La misma cantidad 1/γ² gobierna los bits del modelo y las lecturas *con* riesgo; no las lecturas *sin* riesgo. Por eso el certificado estadístico es la vía para leer menos, y el exacto lo es para transmitir menos.

## 5. Medidas

Criterio escrito antes: [CRITERIO_PREVIO.md](CRITERIO_PREVIO.md). Programas: [prueba.py](prueba.py) y [extra.py](extra.py), este añadido después. Resultados: [resultados.json](resultados.json) y [extra.json](extra.json).

**Comprobación de los teoremas [MEDIDO].** 0 incumplimientos: 400 modelos de dos clases, 300 de varias, 4.888 etiquetados del certificado inferior y las tres construcciones pequeñas. El mínimo de lecturas del Teorema 3 salió igual por enumeración con d=8.

**Dígitos de scikit-learn [MEDIDO].** Bits para reproducir *todas* las decisiones de un modelo logístico, también las de holgura casi nula. El modelo cuantizado incluye correcciones, entropía ideal y elección de bits sobre el examen, a su favor.

| Caso | Consultas | Decisiones comprimidas | Modelo cuantizado | Perceptrón (Teorema 2) | Logística en línea |
|---|---:|---:|---:|---:|---:|
| 10 clases, 640 pesos | 897 | 3.012 | 1.241 | 987 | **340** |
| 10 clases, con ruido | 8.970 | 29.815 | 3.095 | 4.663 | **1.341** |
| Par o impar, 64 pesos | 897 | 900 | 353 | 401 | **209** |
| Par o impar, con ruido | 8.970 | 8.963 | **461** | 2.650 | 1.131 |

- **Criterio 3: no se cumple para nuestro código.** Pierde siempre frente al mejor rival.
- La codificación con logística en línea ahorra un 73 %, 57 % y 41 % de bits frente al modelo cuantizado en tres casos, y gasta 2,5 veces más en el cuarto. Es **conocida** (Blier y Ollivier, 2018). Su longitud es la ideal del código aritmético: no se ha escrito el fichero.
- El modelo cuantizado además sirve para consultas nuevas; las marcas solo garantizan las enviadas. No son productos equivalentes.
- El receptor debe entrenar mientras decodifica: **más cálculo, no menos**. También necesita la misma aritmética exacta que el emisor.
- Las filas con ruido son copias alteradas de las 897 consultas, no datos nuevos.

**Doble certificado en par/impar, 897 consultas [MEDIDO].**

| Holgura exigida | Consultas exigibles | Hacen falta | Usados | Bastan (cota) |
|---:|---:|---:|---:|---:|
| 0,1 | 645 | 18 | 132 | 448 |
| 0,2 | 331 | 11 | 50 | 161 |
| 0,3 | 111 | 7 | 26 | 83 |

El certificado existe, pero **no cierra**: lo usado es de 3,7 a 7,4 veces lo que se sabe necesario.

**Sintético con holgura constante 0,3 [MEDIDO].** De 16 a 4.096 pesos, las marcas ocupan de 15 a 95 bits y nunca crecen con la dimensión. El modelo cuantizado pasa de 63–72 a 1.363–1.968. **Con 16 pesos y 3.000 consultas gana el modelo cuantizado** (63 frente a 77–95). Es un caso fácil y favorable: toda consulta lleva la misma señal, y no se probó ahí la logística en línea.

## 6. Qué existe ya

- **Teorema 1:** cubrimiento y dualidad son clásicos. El antecedente que recuerdo para bloques es [McEliece y Posner, 1971](https://projecteuclid.org/journals/annals-of-mathematical-statistics/volume-42/issue-5/Hide-and-Seek-Data-Storage-and-Entropy/10.1214/aoms/1177693169.full) (visto solo en el buscador). Lo propio es presentarlo como certificado verificable para un cliente.
- **Comprimir para tareas:** [Dubois y otros, 2021](https://arxiv.org/abs/2106.10800) dan la tasa para todas las tareas con las mismas invariancias (resumen leído). Hay trabajo reciente sobre [límites de tasa para tareas](https://arxiv.org/abs/2602.12866) (visto solo en el buscador).
- **Teorema 2:** la cota del perceptrón es clásica y su lectura como compresión es de [Graepel, Herbrich y Shawe-Taylor, 2005](https://www.microsoft.com/en-us/research/wp-content/uploads/2005/01/graepelherbrichtaylor05.pdf) (buscador). [Alon y Klartag](https://arxiv.org/abs/1610.00239) dan el mismo orden, log(2+ε²n)/ε², para aproximar productos (buscador). Hay cotas vecinas de aprendizaje con [margen](https://arxiv.org/abs/2502.13692) (leído en parte). **No he encontrado** el enunciado con las dos cotas juntas, pero es una combinación corta de ideas conocidas: no lo llamo nuevo.
- **Enviar etiquetas en vez de pesos o datos:** [Blier y Ollivier, 2018](https://arxiv.org/abs/1802.07044) (buscador) y [«A Dataset is Worth 1 MB», 2026](https://arxiv.org/abs/2602.23358) (resumen leído).
- **Teorema 3:** argumento de adversario y Hoeffding, ambos habituales.

## 7. Qué queda abierto

1. Cerrar el factor entre las dos cotas del Teorema 2, sobre todo para consultas concretas.
2. Un código que una la eficacia de la logística en línea con la garantía del perceptrón.
3. Redes profundas: no hay aquí ninguna cota útil.
4. Ahorro total del cliente: falta medir radio, memoria y cálculo en un aparato real. **Ahorro económico o energético: no demostrado.**
