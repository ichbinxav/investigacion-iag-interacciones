# Cierre de «Dudas pendientes» (23-12-2026)

Todo lo marcado **[R]** está *reparado, sin segunda revisión*. Lo demás viene de los cuatro informes y pasó la revisión.

## Resultado
- No apareció ningún teorema falso. Se retira un recuento, dos frases, una pista y un argumento de más.
- **Dos resultados matemáticos pequeños [R]:** el valor exacto con azar en los bordes cuando n = w+1, que es (w²−1)/(2w+1), y la prueba de que la mitad del peor desperdicio no se alcanza si w < n < 2w.
- **Una duda resuelta con datos ya guardados [R]:** el error de pesos tampoco ordena bien dos métodos *calibrados*.
- Lo que frena el proyecto sigue igual: no hay factura real, ni cadena completa medida, ni aparato medido. Ningún teorema sustituye esas pruebas.

## 1. ¿Qué preguntas quedan y cuáles están contestadas?
**De 52 preguntas, 29 tienen respuesta y 23 siguen abiertas.** De las 29: 22 completas, 1 provisional y 6 en parte [R]. El «24 y 5» se retira.
- **En parte:** 5, 8, 9, 11, 26 y 29. La 8 pasa a este grupo porque deja abiertos los fallos de 8 a 21.
- **Provisional:** la 14 (regla de votos de dos rasgos), medida con un examen ya usado.

**Respuestas de la tabla A que hay que corregir [R].** Las revisiones de ventanas y del núcleo terminaron después de ese informe:

| Nº | Debe decir |
|---|---|
| 6 | El factor max(k,m) es para lectores **deterministas**. Con ruido hay que sumar δ·Σcᵢτᵢ, que puede dominar con costes muy dispares |
| 7 | Lo periódico es el exceso frente al certificado *fraccionario*. d(R−1) solo se acerca a una función periódica |
| 13 | El suelo de auditoría vale **si no hay señales gratis**. En votos las hay |
| 15 | 437 casos solo si la familia propuesta es la buena. Si no, entre 692 y 828; el núcleo pide 907 |

**Las 23 abiertas, por utilidad.** Se mantiene el orden del informe. Cambia esto:
1. **Factura real por respuesta correcta:** 1.000 preguntas nuevas; original con caché, filtro sencillo, BM25 y selector.
2. **Cadena completa frente al original.** Hay un ensayo de 18 preguntas en `../producto_cuatrobrazos`; no decide nada.
3. **Confirmar con votos nuevos** la regla de dos rasgos, el método con menos casos y el aviso de cambios.
4. **Coste de una lectura de grupo** en un aparato.
5. **Lectura externa** de las piezas propias.
- La nº 12 (llegar a KL 0,87 frente a EXL3) pasa a «conviene cerrarla» [R]. Según `../compresion_suelo` (aún sin revisar), un código ideal daría ×0,87 a 3 bits y ×0,84 a 4, con pesos gaussianos. No queda casi margen sobre la meta.
- La nº 17 (regla de la derecha, óptima *en media*) ya no son 78 casos sino 1.719 de 1.719, n ≤ 12. Sigue sin demostración. Otro agente trabaja en ella.

**XLIV, f ≥ 13: brecha ≤ 4,883 % [DEDUCIDO].** Ya no depende de un solo método: 0,42084 tiene dos cálculos que coinciden. Sigue dependiendo de la cota superior 1 + 9/(8d), cuyas 289 desigualdades nadie ha repetido aquí. Abiertos: f de 1 a 12.

**LV:** ampliar sobre la marcha vale con máscaras nuevas y Σ B(mᵢ,tᵢ) ≤ β. El 0,0903 % sigue sin respaldo.

### 1.1 Azar en los bordes: valores exactos [R]
Hipótesis comunes: n bits, ventanas de ancho w ≥ 2, umbral k = 1 (por complemento, también k = w). Hay que decidir todas las ventanas sin error. Exceso = lecturas − certificado mínimo C(x). La cadena se fija antes del sorteo. ρ = mejor peor exceso esperado.

**Teorema 1 [DEMOSTRADO].** Si n = w+1, ρ = (w²−1)/(2w+1).

Sea M = {2,…,w}, las w−1 posiciones comunes a las dos ventanas. Los extremos son 1 y w+1.

*Se alcanza.* Con probabilidad α = (w+1)/(2w+1) se lee M en orden aleatorio hasta el primer uno; si no lo hay, los extremos. Con β = w/(2w+1) se elige un extremo al azar y se lee; si es uno, se lee el otro; si no quedan decididas ambas ventanas, se lee M en orden aleatorio hasta que lo estén.
1. *M tiene u ≥ 1 unos.* C = 1. Los ceros de M antes del primer uno son de media (w−1−u)/(u+1) ≤ (w−2)/2. Con α, el exceso es ese. Con β se suma, según los extremos: 1 si son (1,1), y ya no se lee M; 1 si son (0,0); y si son distintos, 2 o 1 según cuál toque, 3/2 de media. Total ≤ (w−2)/2 + 3w/(2(2w+1)) = (w²−1)/(2w+1).
2. *M son ceros y los extremos, unos.* C = 2. Con α sobran w−1 ceros; con β, nada. Total α(w−1) = (w²−1)/(2w+1).
3. *M son ceros y algún extremo es cero.* C = w+1: no sobra nada.

*No se puede bajar.* Sea p = 1/(2w+1). El adversario elige z = 1 0…0 1 con probabilidad 3p, y con probabilidad p cada cadena de dos unos: uno en j ∈ M y otro en un extremo. Son 2(w−1) cadenas, y 3p + 2(w−1)p = 1. Sea r el número de posiciones de M sin leer cuando todo lo leído son ceros de M. Las cantidades siguientes van ponderadas con esas probabilidades.
1. Si solo quedan z y las r cadenas con uno en el extremo leído (uno), el exceso pendiente mínimo es f(r) = p·r(r+1)/2. Leer el otro extremo cuesta un cero en r cadenas y luego (r−1)/2 ceros de media en cada una: r·p + p·r(r−1)/2. Leer antes en M cuesta 3p + (r−1)p + f(r−1), que es mayor. Inducción con f(0) = 0.
2. Si el extremo leído es cero, quedan r cadenas y hay que encontrar su uno en M: p·r(r−1)/2 como mínimo.
3. Leer un extremo desperdicia una lectura en las 2r cadenas (un uno superfluo o un cero): 2rp + f(r) + p·r(r−1)/2 = p·r(r+2).
4. Leer en M da un cero en z y en 2(r−1) cadenas. Si V(r−1) = p(r−1)(r+1), suma 3p + 2(r−1)p + p(r−1)(r+1) = p·r(r+2). Con V(0) = 0, por inducción V(r) = p·r(r+2).
5. Al empezar r = w−1: V = (w−1)(w+1)/(2w+1). Por el principio de Yao (CONOCIDO), ningún lector con azar baja de ahí. ∎

Consecuencia: leer al azar ahorra una fracción w/(2w+1) del peor exceso determinista, siempre menos de la mitad.

**Teorema 2 [DEMOSTRADO].** Si w < n < 2w, ρ > (w−1)/2 = G/2.

*Prueba.* Sean s = n−w ≥ 1, m = 2w−n ≥ 1 y M = [s+1, w], de tamaño m. Supóngase ρ = (w−1)/2; es un juego finito, así que algún lector lo logra.
1. Para cada a de 0 a s, sea D_a: ceros en el bloque [a+1, a+w] salvo un uno en un sitio uniforme, y unos fuera. Todo árbol determinista lee en D_a al menos (w−1)/2 ceros de media (sección 2 del informe). Como el máximo es (w−1)/2, hay igualdad: en estas cadenas, cada árbol usado lee exactamente C(x) unos.
2. Mientras solo se leen ceros, sea S lo leído e i lo siguiente. Si en alguna cadena de algún D_a compatible hay un uno en i, y el uno j del bloque está en todas las ventanas que contienen a i, el uno i sobra: la ventana [a+1, a+w] obliga a leer j. Contradice 1.
3. *M se lee entero primero.* Si S ⊂ M, falta j ∈ M y se lee i ≤ s, valen el bloque [i+1, i+w] y ese j: contiene a M, y toda ventana con i contiene a j porque i < j ≤ w. Por simetría, igual por la derecha.
4. *Después S crece como intervalo.* Sea S = [p,q] ⊇ M, de longitud ≤ w−1, e i < p−1. Se toma j = p−1 y el bloque [i+1, i+w] si q ≤ i+w, o [q−w+1, q] si no. Otra contradicción. Por la derecha, igual. No se puede parar: ninguna ventana está decidida.
5. Para a de 0 a s−1, sea z_a la cadena con ceros justo en [a+2, a+w]. Está en D_a y contiene M. Tras t pasos, l a la izquierda y r a la derecha, S sigue dentro de los ceros de z_a si r ≤ a ≤ s−1−l: son s−t valores de a. Sumando t de 1 a s−1, z_a lee de media, sobre a, al menos m + (s−1)/2 ceros, sea cual sea el camino.
6. Como w−1 = m+s−1, eso supera (w−1)/2 en m/2 > 0. Alguna z_a tendría exceso mayor que (w−1)/2. Contradicción. ∎

**Valores exactos [DEMOSTRADO con fracciones, `bordes.txt`].** Para cada caso hay un lector y un adversario racionales cuyos valores coinciden. Confirma y amplía los que el informe solo reconocía desde decimales:

| w \ n | w | w+1 | w+2 | w+3 | w+4 |
|---|---|---|---|---|---|
| 2 | 1/2 | 3/5 | 2/3 | 44/43 | 10/9 |
| 3 | 1 | 8/7 | 35/29 | 4/3 | |
| 4 | | 5/3 | 64/37 | | |
| 5 | | 24/11 | | | |

La columna w es (w−1)/2, ya demostrada. Con n ≥ 2w, superar G/2 solo consta en los casos calculados. Queda abierta la fórmula para n ≥ w+2. No he buscado antecedentes de los dos teoremas ni los llamo nuevos.

### 1.2 Error de pesos entre métodos calibrados [R]
La revisión tenía razón: 18 de 18 comparaba siempre uno sin calibrar con otro calibrado. Los registros permiten la comparación que faltaba [MEDIDO, `calibrados.txt`]:
- Entre los ocho métodos calibrados, los dos errores dan **órdenes opuestos en 73 de 210 comparaciones**. Muchas son variantes del mismo método: no son pruebas independientes.
- **Códec compensado frente a GPTQ propio, misma calibración:** en 6 de 9 casos el códec tiene más error de pesos y menos error ponderado. La perplejidad del modelo entero le da la razón al ponderado: 28,05 frente a 38,89 a 3 bits y 25,19 frente a 26,99 a 4. El códec ocupa cerca de un 0,4 % más en las capas internas.
- **No siempre falla:** compensar con escala o sin ella sale ordenado igual en 9 de 9.

Conclusión: no elegir ni descartar un método calibrado solo por su error de pesos. Vale para tres matrices de Qwen 0,5B; no prueba que el error ponderado ordene siempre bien.

## 2. ¿Qué cifras se pueden contar?
**Las cuentas cuadran. Estas frases sustituyen a las del informe [R]:**

| Tema | Frase |
|---|---|
| **WL28** | «En Qwen2.5-7B, nuestra capa de salida ocupa 337 MB frente a 375 de **nuestra reimplementación** de Q5_K calibrado (un 10 % menos; un 0,8 % del modelo servido). En los seis idiomas calibrados su desviación (KL) es la mitad: 0,51 [0,50; 0,53]. Fuera se desvía más: 1,23 [1,18; 1,29], sobre todo por el ruso; sin él, 1,04 [1,00; 1,07].» |
| **Contexto** | «Con un modelo de 0,5B, precios supuestos y sin caché, elegir frases cuesta un 54 % menos que enviar todo (3.205 preguntas). En una muestra de 350, cuesta un 14 % menos que el filtro de documentos, sin demostrar igual calidad. BM25 con dos documentos cuesta un 28 % menos que nuestro selector, pero contiene la solución 6 puntos menos; en coincidencia exacta no hay diferencia demostrada. Con caché, enviar todo sale más barato desde la cuarta pregunta sobre el mismo texto, según el cálculo.» |
| **Votos** | «En simulación, parar con tres votos de ventaja usa 3,40 votos: un 69 % menos que 11 fijos y un 51 % menos que 7 fijos, que ya fallan menos del 1 %. Falla en 39 de 10.000 imágenes con tope de 40 votos, y en 38 sin tope efectivo. La regla es conocida.» |
| **Núcleo en votos** | «No demuestra ventaja. A igual riesgo medio, un sorteo entre dos reglas gasta casi lo mismo: el núcleo queda un 0,3 % por debajo en medias totales y un 1,8 % en la media de razones, y gana en 12 de 26 repartos.» |
| **Precisión certificada** | «En la capa de salida del 7B basta leer 3,21 bits por peso con riesgo de 1 entre 1.000 por decisión. Una regla sencilla sin garantía lee 2,68.» |

- **Novedad en precisión, sin revisar:** `../union_leerpesos` baja el certificado a **2,76 bits** con otro orden de lectura, en 40 estados. Serían cerca de un 3,0 % menos de bits leídos en el modelo frente a 4,5 bits, y aún un 0,1 % más que la regla sencilla. No usarla como titular hasta revisarla y medir las dos reglas en los mismos casos.
- **La recta entre dos reglas** vale para el riesgo **medio**, no si el límite es por caso o por grupo.
- **Lecturas simuladas:** siguen valiendo 3,74 %, 24,94 % y 18,98 % como comparación con un buen rival, no 92,69 %, 89,03 % y 51,25 %.
- **F:** 22,3 % (rival en Q6_K) y 16,9 % (Q4_K). Solo tamaño, sin calidad medida.
- **No se puede contar:** ganar a EXL3 o a llama.cpp, más velocidad, un 7B a 3 bits con menos del 2 % de pérdida, ni ahorro de energía o dinero.

**Un defecto de la revisión:** su frase de contexto ponía «3.205 preguntas» delante de todo, pero las comparaciones con el filtro y con BM25 son de 350. Corregido arriba.

## 3. ¿Qué es nuevo?
**No se puede certificar que haya nada nuevo.** El mejor candidato es la fórmula de ventanas con umbral intermedio, medida como exceso sobre el certificado. Dos búsquedas no la encontraron, y eso no lo prueba.

**Frase defendible:** «Extendemos a cualquier umbral el análisis de Rivest (1977), midiendo el exceso sobre el certificado; no hemos encontrado antes esta fórmula».

- **Citas en `DEMOSTRACION.md`:** añadir [Rivest 1977](https://people.csail.mit.edu/rivest/pubs/Riv77c.pdf) como el más cercano y **mantener** arXiv 2610.10829, que también compara con el certificado mínimo. La petición de quitar esa cita se retira. No he tocado ese archivo: es de solo lectura.
- **Candidatos pequeños:** cancelar lecturas de grupo que se solapan; ahorrar una consulta sin estrella; el error por camino, solo como aplicación a pesos.
- **Conocidos con otro nombre:** certificar sin volver a sortear (pseudodeterminismo) y las 27 lecturas Walsh (códigos autocomplementarios).

**Rivest: qué dice y qué se deduce [R, DEMOSTRADO].** Su teorema da el peor caso de *su* algoritmo: n si n ≡ 0 o w (mod w+1), y n − (n mod (w+1)) en otro caso. Es también el mínimo posible, para n ≥ w:
1. Si n ≡ 0 o w, hay que leerlo todo (función generatriz, sección 1.3 del informe).
2. El mínimo no baja al crecer n: quien resuelve n+1 resuelve n fingiendo un cero al final.
3. Si n mod (w+1) = r con 1 ≤ r < w, entonces n−r ≥ w+1 y n−r ≡ 0. El mínimo es al menos n−r. ∎

La igualdad entre la regla de la derecha y la de Rivest ya está comprobada: 98.178 cadenas, 0 diferencias.

**Walsh, versión corta [R].** Una lista de n filas pide un código [n,9] de distancia ≥ 9 que contenga el vector todo unos.
- *24 y 25 filas [DEDUCIDO].* Con 24 se añade una columna cualquiera. Un [25,9,≥9] daría, con paridad, un [26,9,≥10], y acortado, un [25,8,≥10]. No existe: [Ytrehus y Helleseth, 1990](https://www.codetables.de/BKLC/BKLC.php?q=2&n=25&k=8) (ficha leída con herramienta que resume; no el artículo).
- *Matiz a la revisión:* este camino es más corto pero **no más independiente**. La tabla obtiene «9 para [26,9]» justo de ese resultado, el mismo del que ya dependía la enumeración.
- *26 filas:* sigue haciendo falta la enumeración. Los 401 repartos de pesos no se han repetido.

## 4. ¿Qué decían XXXIII y XLIII?
**No se ha recuperado ningún original.**

**XXXIII, reconstruida casi entera [MEDIDO].** Grupos al azar lanzados de golpe, descarte y relectura de los que quedan.
- La regla coincide en 5.438 de 5.438 bloques, pero se ajustó con ellos. La prueba aparte de la revisión, separando por número de positivos, es compatible con el azar: diferencia máxima, 2,05 desviaciones entre diez grupos.
- Resultado **negativo**: 302.852 lecturas frente a 59.975, 5,05 veces más. Quitar copias ahorra un 6,95 %.
- Aun conociendo los positivos de cada bloque, gastaría de media al menos un 19 % más que la división binaria [DEDUCIDO]. Vale para grupos uniformes de tamaño fijo y para el conjunto de cuatro fuentes; no para cualquier diseño.

**XLIII, conjetura.** Hubo una versión anterior de XLIV: el PDF trae la columna «Antes» y sus cifras cuadran. Que fuera XLIII no lo dice ningún documento. La pista 5 (registros «v1») **se retira** [R]: habla del motor de sumas, no de esta teoría.

**Demostrado desde cero y revisado:** la reducción a un juego finito, que d(R−1) no crece y es constante desde d = max(n, Σ_{l≤B} min(l, n−l+1)), y el pegado de bloques. Con 128 posiciones y ancho 16 basta f ≥ 135 en vez de f ≥ 1.927. Es un refinamiento de XLIV y no ahorra lecturas. Los valores de entrada de 5.986/5.301 son los de XLIV, sin recalcular.

**Para completar el archivo** harían falta `Interacciones_XLIV.bundle`, la carpeta «v1» y la semilla de XXXIII.

## 5. Sigue abierto
1. Las cinco pruebas de la sección 1; son las que deciden si hay producto.
2. Votos nuevos para comparar a igual riesgo; WL28 frente a archivos del propio llama.cpp y en tareas reales.
3. XLIV con 128 posiciones: brecha con f de 1 a 12, sobrecoste con f de 8 a 21, y el valor con f = 2 (entre 12,92 % y 37,50 %).
4. Azar en las ventanas: valor exacto en los bordes con n ≥ w+2 y en el interior.
5. Una prueba corta e independiente de que 26 filas Walsh no bastan.
6. Textos originales de XXXIII y XLIII.

## 6. Límites y archivos
- Los teoremas 1 y 2 son míos y nadie los ha revisado. La fórmula del 1 coincide con el cálculo exacto para w de 2 a 5; el 2, con los seis casos calculados con w < n < 2w.
- No he ejecutado modelos ni recalculado intervalos. Tampoco he repetido la enumeración de Walsh, las 289 desigualdades de XLIV ni las 78 lecturas.
- Los informes `../union_leerpesos`, `../compresion_suelo` y `../producto_cuatrobrazos` no tenían revisión al escribir esto.
- `bordes.py` → `bordes.txt`; `calibrados.py` → `calibrados.txt`. Se lanzan con `../../turno.sh ./corre.sh`.
