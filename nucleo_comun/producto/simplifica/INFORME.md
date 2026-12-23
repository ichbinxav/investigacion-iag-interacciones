# Simplificar un problema sin cambiar la respuesta: operación general, algoritmo con garantía y límites

## Respuesta (al principio, como se pidió)

1. **La operación general existe y es sencilla.** Elegir qué medir, leer o guardar a partir de un catálogo finito de medidas equivale **exactamente** a un problema de *conjunto de impacto* (*hitting set*): cada par de casos con distinta respuesta es un «conflicto», y un juego de medidas basta si y solo si separa todos los conflictos (Teorema 1). Vale para píxeles, sensores, umbrales de cuantización, bits, resúmenes lineales de un diccionario y rasgos invariantes por simetría. **DEMOSTRADO**. **No es nuevo:** es la *matriz de discernibilidad* de los conjuntos aproximados (Skowron y Rauszer, 1992).
2. **El algoritmo con garantía existe**: se generan conflictos solo cuando hacen falta y se resuelve exacto sobre ellos (Teorema 4). Cuando termina da **los dos certificados**: «con esto BASTA» (una tabla que cualquiera comprueba en una pasada) y «con menos NO se puede» (un subconjunto pequeño de conflictos que ya obliga a ese tamaño). **DEMOSTRADO**. **No es nuevo:** es el método de conjunto de impacto implícito (Moreno-Centeno y Karp, 2013).
3. **Medido con datos de scikit-learn.** En cáncer de mama (30 rasgos binarizados) el mínimo exacto es **11 rasgos**, con certificado de minimalidad hecho de **149 de 33.258 conflictos** (0,45 %), en 0,45 s. En dígitos 0-3 (64 píxeles) **no cerró** en 22 s: queda certificado entre 6 y 11.
4. **Límites, demostrados o medidos:**
   - (a) En general, encontrar el mínimo es tan difícil como el problema de cobertura de conjuntos, y ni siquiera se puede aproximar en tiempo polinómico mucho mejor que un factor ln (Teorema 3). Ningún producto puede prometer el certificado de minimalidad óptimo para cualquier cliente y cualquier tamaño.
   - (b) «Basta en los datos» no significa «basta en el mundo»: en los casos de examen el conjunto mínimo se contradice en el 4-5 % y ve patrones nuevos en el 14-31 %.
   - (c) Con datos correlacionados (lo normal en sensores) el mínimo no es único (Teorema 2).
   - (d) Todo esto ahorra lecturas o rasgos, no energía. Pasar de una cosa a la otra no está demostrado.

**Ahorro defendible:** en cáncer de mama, 11 de 30 rasgos bastan **en los datos de ajuste**: un 63 % menos de rasgos leídos que leerlos todos. **Frente al rival habitual bien ajustado, el algoritmo voraz, el ahorro en tamaño es cero**: el voraz también encuentra 11. Lo que se gana es el **certificado** de que no existe un juego de 10, no un juego más pequeño. En dígitos no hay ahorro demostrado.

---

## 0. Marco y definiciones

- D es un conjunto finito de casos (datos, entradas posibles) y f: D → Y es la respuesta que hay que conservar.
- M es un catálogo finito de medidas m: D → Z_m, cada una con un coste w_m ≥ 0 (lecturas, bits, euros).
- Un juego T ⊆ M **basta en D** si existe g con f(x) = g((m(x))_{m∈T}) para todo x ∈ D.
- Un **conflicto** es un par {x, y} ⊆ D con f(x) ≠ f(y). Su **diferencia** Δ(x,y) = {m ∈ M : m(x) ≠ m(y)}.

**Lema 0 (la reducción más gruesa siempre existe y es única).** Toda partición π de D que no mezcle casos de respuesta distinta sirve. La más gruesa es la de f misma (sus fibras). Es el «estadístico suficiente mínimo» en versión determinista. **DEMOSTRADO** (trivial: π sirve si y solo si refina las fibras de f, y entre esas particiones las fibras son el máximo). **CONOCIDO.** Consecuencia: la pregunta útil nunca es si existe una mínima. Siempre existe, pero calcularla exige conocer f. La pregunta útil es **cuál es la más barata dentro de lo que se puede medir**.

## 1. Teorema 1: bastar es cubrir conflictos

**Enunciado.** T basta en D ⇔ todo conflicto {x,y} cumple T ∩ Δ(x,y) ≠ ∅.

**Demostración.**
- (⇒) Supongamos que T basta, con su g, y que hay un conflicto con T ∩ Δ = ∅. Entonces x e y dan la misma tupla, luego g da el mismo valor a ambos. Pero f(x) ≠ f(y): contradicción.
- (⇐) Para cada tupla t de la imagen se elige un x con esa tupla y se define g(t) = f(x). Está bien definida: si x y x' dan la misma tupla, ninguna medida de T los separa, luego no forman conflicto, luego f(x) = f(x'). ∎

Así, el juego de coste mínimo que basta es el **conjunto de impacto de peso mínimo** del hipergrafo de conflictos.

**Caso pequeño.** D = {00, 01, 11}, f = (0, 1, 1), medidas = las dos coordenadas. Los conflictos son {00,01}, con Δ = {2}, y {00,11}, con Δ = {1,2}. El mínimo es {2}, y en efecto f = x₂ en D.

**Qué abarca.** Coordenadas, umbrales (cada umbral es una medida de 1 bit, lo que da un reparto de bits), proyecciones de un diccionario finito y rasgos invariantes. Un cociente por simetría es la medida «órbita de x». **DEDUCIDO** (son casos particulares de M). **CONOCIDO:** matriz y función de discernibilidad, Skowron y Rauszer (1992).

## 2. Teorema 2: unicidad en dominios producto y su ruptura

**Hipótesis.** D = A₁ × … × A_n completo y M = las coordenadas. R(f) = {i : existen x, x' que difieren solo en i y f(x) ≠ f(x')}.

**Enunciado.** T basta ⇔ T ⊇ R(f). Por tanto el mínimo es único (R(f)) y su certificado de minimalidad son |R(f)| pares.

**Demostración.**
- (⇒) Si i ∈ R(f) ∖ T, el par que difiere solo en i es un conflicto que T no separa.
- (⇐) Sea {x,y} un conflicto. Se va de x a y cambiando una coordenada de Δ(x,y) cada vez (todos los puntos intermedios están en D por ser producto). En algún paso cambia f. La coordenada j que se cambió en ese paso está en R(f) y en Δ(x,y), así que T, que contiene a R(f), separa el conflicto. ∎

**Contraejemplo fuera del producto.** D = {00, 11}, f = x₁. Tanto {1} como {2} bastan y son mínimos. Su intersección, ∅, no basta. Con sensores correlacionados, que es lo normal, **no hay un conjunto relevante canónico**, y la elección entre mínimos alternativos depende del coste. **DEMOSTRADO.**

## 3. Teorema 3: dureza universal (límite)

**Construcción.** Dado cualquier ejemplar de conjunto de impacto (universo {1..n}, subconjuntos no vacíos F₁..F_k), se toma D = {0} ∪ {1_{F_j}} (vectores binarios), f(0) = 0, f(1_{F_j}) = 1 y medidas = coordenadas. Los conflictos son exactamente {0, 1_{F_j}}, con Δ = F_j. Los pares entre dos 1_{F_j} tienen la misma respuesta y no cuentan. Por tanto, el mínimo que basta = el conjunto de impacto mínimo.

**Caso pequeño.** F₁ = {1,2}, F₂ = {2,3} → mínimo {2}. En efecto, x₂ = 1 en los dos vectores y 0 en el origen.

**Consecuencia.** Encontrar el juego mínimo es NP-difícil. Además, no se puede aproximar en tiempo polinómico dentro de (1−ε)·ln k salvo que P = NP: dureza de la cobertura de conjuntos (Dinur y Steurer, 2014). **CONOCIDO** como resultado; la reducción es **DEMOSTRADA** aquí y es la estándar. El voraz alcanza el factor ln: **CONOCIDO** (Johnson 1974; Chvátal 1979).

**Para el producto, esto significa:** el certificado de minimalidad exacto solo es asequible cuando el ejemplar concreto es fácil. No se puede prometer de antemano.

## 4. Teorema 4: algoritmo perezoso con los dos certificados

**Algoritmo.**
1. K ← unos pocos conflictos (los de Δ más corto).
2. T* ← conjunto de impacto óptimo de K (resolvedor exacto).
3. Se agrupa D por la tupla de T*. Si ningún grupo mezcla respuestas, se para. Si alguno las mezcla, sus pares son conflictos sin cubrir: se añaden a K y se vuelve al paso 2.

**Enunciado.** Si para, T* es óptimo para **todos** los conflictos.
- Certificado de suficiencia: la tabla g, comprobable en O(|D|·|T*|).
- Certificado de minimalidad: el conjunto K, que demuestra que ningún juego más barato cubre siquiera K.

**Demostración.** Todo juego que cubre todos los conflictos cubre K, luego opt(K) ≤ opt(todos). T* cubre todos (lo comprueba el paso 3), luego opt(todos) ≤ coste(T*) = opt(K). Las dos desigualdades dan coste(T*) = opt(todos). Termina porque cada vuelta añade al menos un conflicto nuevo y hay un número finito. ∎

**Coste.** El peor caso es exponencial (Teorema 3). En la práctica, K suele ser diminuto. Si se corta antes, queda un **hueco certificado**: cota inferior = máx(opt(K) resuelto hasta el final, ⌈LP(K)⌉) y cota superior = el voraz. **CONOCIDO:** conjunto de impacto implícito, Moreno-Centeno y Karp (2013). Es exactamente este bucle.

Comprobar la suficiencia agrupando, en vez de enumerar los |D|² pares, es un detalle de implementación. **No lo llamo nuevo.**

## 5. Límite del certificado «con menos no se puede» cuando se lee de forma adaptativa

**Enunciado.** Sea C(x) el conjunto de impacto mínimo de los conflictos en que participa x. Todo procedimiento exacto que decide qué leer según lo ya leído lee al menos C(x) medidas en la entrada x.

**Demostración.** Sea L el conjunto que el procedimiento lee en x, y supongamos que no separa a x de un y en conflicto. Entonces en y lee los mismos valores, sigue el mismo camino y da la misma respuesta, cuando f(y) ≠ f(x). Contradicción. ∎ **CONOCIDO** (complejidad de certificado).

**Ejemplo en que leer de forma adaptativa gana estrictamente.** En {0,1}³ completo, f(x) = x₂ si x₁ = 0 y x₃ si x₁ = 1.
- Sin adaptar hay que leer las 3 coordenadas, porque R(f) = {1,2,3} (Teorema 2).
- Adaptando bastan 2.
- C(x) = 2 en todo x, así que 2 es óptimo y además está certificado.

## 6. Medidas

**Criterio fijado antes de medir** (está en la cabecera de «minimo.py»):
1. El bucle termina con óptimo probado en menos de 30 s.
2. Se informa del hueco entre el voraz y el óptimo.
3. Se informa de los fallos en datos de examen separados. Se esperaba que no fueran cero.

**Partición:** 2/3 de ajuste y 1/3 de examen, al azar con semilla 0. Programa: «minimo.py». Resultados: «res_cancer.json», «res_digitos.json» y una primera tanda que no cerró, «resultados_tanda1_sin_cerrar.json».

| Caso | Conflictos | Mínimo | Voraz | Certificado de minimalidad | Examen: contradice / patrón nuevo |
|---|---|---|---|---|---|
| Cáncer de mama, 30 rasgos > mediana, 379 de ajuste | 33.258 | **11, probado** | 11 | 149 conflictos; LP(K) = 9,4 | 8/190 (4,2 %) / 59/190 (31 %) |
| Dígitos 0-3, 64 píxeles ≥ 8, 480 de ajuste | 86.311 | **entre 6 y 11**, no probado | 11 | solo ⌈LP(K)⌉ = 6 (5,757); el ILP agotó su límite de 8 s | 11/240 (4,6 %) / 34/240 (14 %) |

Todo es **MEDIDO**, con una sola semilla y una sola partición.

**Lectura de los resultados.**
- El criterio 1 se cumple en cáncer de mama y **falla en dígitos**.
- El criterio 2 da hueco 0 en cáncer de mama: el voraz ya era óptimo.
- El criterio 3 confirma el límite del apartado 4(b).

**Casos en que se pierde, conservados.**
- Dígitos queda sin cerrar.
- La primera tanda tampoco cerró.
- En las dos bases, el conjunto «suficiente» falla en datos nuevos.

## 7. Intentos de romperlo

1. **Unicidad:** rota fuera del producto (Teorema 2, contraejemplo).
2. **Optimalidad en tiempo razonable:** rota en general (Teorema 3) y en la práctica con 64 rasgos en 22 s (dígitos).
3. **Generalización:** el certificado es sobre D, no sobre casos futuros. Fuera de D solo cabe un certificado con riesgo, bajo la hipótesis de que los casos futuros se parezcan a los de ajuste. Ese es el terreno del núcleo y de la otra tanda.
4. **Paso a energía:** no hay ninguna medida de energía. El propio enunciado del dueño lo advierte: un aparato encendido gasta aunque no lea, y el trabajo físico de motores y bombas no se reduce leyendo menos.
5. **Frente al voraz:** en cáncer de mama empata en tamaño. El valor añadido es el certificado, y cuesta resolver un ILP.

## 8. Para el producto horizontal (DEDUCIDO)

**Qué se puede vender:** un servicio que, dados unos datos etiquetados y un catálogo de medidas con costes, devuelve:
- el juego más barato que basta en esos datos;
- la tabla que lo demuestra;
- o bien el juego mínimo con su certificado de minimalidad, o bien un hueco certificado [cota inferior, cota superior].

**Dónde no llega:**
- medidas continuas sin catálogo finito;
- garantías sobre el futuro sin hipótesis estadística;
- ejemplares grandes y difíciles (no se puede prometer el óptimo);
- energía y trabajo físico.

## Fuentes

**Vistas solo en el buscador** (resúmenes, no he leído los textos completos):
- Moreno-Centeno y Karp (2013), *Operations Research* 61(2): https://ideas.repec.org/a/inm/oropre/v61y2013i2p453-468.html
- Saikko, Wallner y Järvisalo (2016): https://wallner.sai.tugraz.at/files/SaikkoWJ2016.pdf
- Skowron y Rauszer (1992), matriz de discernibilidad, citado en: https://link.springer.com/10.1007/s00500-014-1554-8
- Almuallim y Dietterich (1994), MIN-FEATURES / FOCUS: https://dblp.dagstuhl.de/rec/journals/ai/AlmuallimD94.html
- Kohavi y John (1994): https://ai.stanford.edu/~ronnyk/ml94.pdf

**De memoria, sin enlace comprobado en esta sesión:** Dinur y Steurer (2014), Johnson (1974) y Chvátal (1979).
