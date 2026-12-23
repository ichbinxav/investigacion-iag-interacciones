# Interacciones XXXIII y XLIII: qué debían decir

## Respuesta

**No he recuperado el texto de ninguna de las dos.** Esto es una reconstrucción.

- **XXXIII: el experimento queda reconstruido casi entero.** Es un ensayo de *pruebas de grupo en dos etapas*: se lanzan de golpe grupos al azar, se descartan las posiciones que salen en un grupo negativo y se releen una a una las demás. De paso anota cuánto fallan dos descodificadores publicados, DD y SCOMP. La regla que elige cuántos grupos y de qué tamaño reproduce **5.438 de 5.438 bloques** en las cuatro fuentes que se pueden regenerar.
- **Su resultado es negativo.** Gasta 302.852 lecturas donde XXX gastaba 59.975 sobre los mismos 6.413 bloques: **5,05 veces más**. Solo la primera etapa ya cuesta 2,92 veces más.
- **XLIII: contenido probable, no seguro.** Todo apunta a que era el paso de «dos bits» (XLII) a «cualquier tamaño»: las páginas 1 a 8 de la teoría que hoy lleva el nombre XLIV. No puedo demostrar que se llamara XLIII.
- **Lo que sí queda demostrado aquí desde cero:** el teorema que une XLII con XLIV, y un umbral de estabilización más bajo que el escrito en XLIV: para 128 posiciones y ancho 16 basta f ≥ 135, en vez de f ≥ 1.927.

## 1. Original y reconstruido

| Pieza | Original que existe | Reconstruido aquí | Sin rastro |
|---|---|---|---|
| XXXIII | La tabla `interacciones33.csv`: 6.413 filas y 7 columnas | Significado de las columnas, regla de diseño, segunda etapa, causa de la pérdida | Texto, conclusiones, semilla, programa y si había más ensayos |
| XLIII | Nada. El índice dice «Sin original nominal localizado» | Contenido probable, por las capas del PDF de XLIV; demostraciones propias | Todo lo demás, incluido si existió como documento aparte |

## 2. XXXIII

### 2.1 Qué hacía

Bloques de n = 128 posiciones. En el bloque t (desde 0) de cada fuente, con c positivos vistos en los bloques anteriores:

- k = min( (1+c)/(1+t), 0,12·128 ), los positivos previstos;
- grupos: m = max( 8, ⌈1,5·k·log₂(128/max(k,1))⌉ );
- tamaño de cada grupo: s = min( 128, redondeo(128·ln 2 / k) ).

| Columna | Significado | Etiqueta y apoyo |
|---|---|---|
| `initial` | m | MEDIDO: 5.438/5.438 |
| `exact_volume` | m·s + relecturas | MEDIDO: 5.438/5.438 |
| `DD_errors`, `SCOMP_errors` | posiciones mal clasificadas si se para tras la primera etapa | MEDIDO: iguales en los 2.764 bloques con s = 128, donde no interviene el azar. SCOMP desempata por la primera posición |
| `exact_calls` | m + **todos** los candidatos no descartados | DEDUCIDO: véase abajo |

- Fuentes regeneradas: China, Flower, Jacksboro y Topobathy, con la receta que ya estaba en la matriz (XXIX).
- **Cómo se ajustó.** La regla se afinó mirando esos mismos bloques: la primera versión acertaba 5.423 y corregí un detalle, max(k,1). No hay por tanto un examen con datos apartados. Aun así, son pocas constantes para 5.438 parejas (m, s) exactas.
- **La fórmula escrita puede no ser única:** otra equivalente en estos datos daría lo mismo.
- **Las otras diez fuentes** no se pueden regenerar aquí. Son compatibles con la regla para algún recuento de positivos que no decrece (0 bloques incompatibles). Es una comprobación más débil.
- **Todos los candidatos, no solo los dudosos.** Si se releyeran solo los dudosos, habría bloques con positivos y cero relecturas. No hay ninguno entre los 170 con positivos en que DD acierta, y las relecturas nunca bajan de P. Los totales también encajan: China 29.401 frente a 29.527 esperadas (z = −1,2); Jacksboro 32.879 frente a 32.474 (z = 1,5); Topobathy 6.767 frente a 6.754 (z = 0,1). En Flower coinciden: 40.064.
- **Los grupos cambian de un bloque a otro** aunque m y s se repitan (MEDIDO: con m = 43 y s = 13 y ningún positivo, quedan de 0 a 4 posiciones sin cubrir).

DD y SCOMP son CONOCIDOS: [Aldridge, Baldassini y Johnson, 2014](https://ar5iv.labs.arxiv.org/html/1306.6438) (leído a través de un resumen automático de la página). Releer los candidatos tras una criba es el esquema clásico en dos etapas.

### 2.2 Demostraciones

**Proposición 1 (qué se sabe tras la primera etapa). DEMOSTRADO.** Hipótesis: respuestas OR sin error y cualquier vector posible. Sea K el conjunto de posiciones que no salen en ningún grupo negativo. Los vectores compatibles son exactamente los subconjuntos de K que tocan todos los grupos positivos. Una posición de K es seguro positiva si y solo si algún grupo positivo la contiene a ella y a ninguna otra de K. Ninguna posición de K es seguro negativa.

*Prueba.* Un grupo negativo obliga a que todo él sea cero, y uno positivo a que tenga algún uno; eso da la primera frase. Todo K es compatible, porque cada grupo positivo contiene al positivo verdadero, que está en K; luego ninguna posición de K es seguro cero. Si i es la única de K en un grupo positivo, tiene que ser uno. Si no hay tal grupo, K sin i toca todos los grupos positivos y es compatible, luego i es dudosa. ∎

*Consecuencia.* Releer K da la respuesta exacta, pero releer las seguras sobra.

**Proposición 2 (coste esperado exacto). DEMOSTRADO.** Hipótesis: vector fijo con P positivos; m ≥ 1 grupos independientes, uniformes entre los de tamaño s; se releen todos los candidatos. Con q = C(n−1−P, s−1)/C(n, s) (cero si s−1 > n−1−P):

E[lecturas] = m + P + (n−P)(1−q)^m.

*Prueba.* Un positivo nunca se descarta: aporta P. Un cero se descarta con un grupo si este lo contiene y evita los P positivos. Hay C(n−1−P, s−1) grupos así entre C(n, s). Por independencia sobrevive a los m grupos con probabilidad (1−q)^m. Se suman esperanzas. ∎

**Proposición 3 (límite aunque se releyera solo lo dudoso). DEMOSTRADO.** Con las mismas hipótesis, pero releyendo solo los dudosos:

E[lecturas] ≥ max(m, P) + (n−P)(1−q)^m.

*Prueba.* Un cero candidato nunca es seguro (proposición 1), así que se relee. Cada positivo seguro necesita un grupo donde sea el único candidato; dos positivos no comparten ese grupo. Hay a lo sumo m seguros, y se releen al menos max(0, P−m) positivos. ∎

**Proposición 4 (grupos repetidos). DEMOSTRADO.** Si s = n, los m grupos son la misma pregunta. Sin errores, m−1 no aportan nada: con algún positivo el coste es m + n, peor que leer una a una. Ocurre siempre que k ≤ 128·ln 2/127,5 ≈ 0,696.

### 2.3 Por qué perdía

| Fuente | XXXIII | División binaria fija de 128 (XXIX) | Mejor m y s **sabiendo P** (prop. 2) | Cota de la prop. 3 |
|---|---:|---:|---:|---:|
| China | 147.050 | 34.377 | 38.236 | 32.874 |
| Flower | 57.147 | 7.864 | 12.856 | 11.818 |
| Jacksboro | 46.808 | 12.123 | 24.731 | 20.961 |
| Topobathy | 8.361 | 3.622 | 4.214 | 3.394 |
| **Suma** | **259.366** | **57.986** | **80.037** | **69.046** |

- **No es solo mala puntería (DEDUCIDO de las props. 2 y 3).** Aun sabiendo de antemano cuántos positivos hay en cada bloque, estos grupos al azar gastarían de media al menos un 19 % más que la división binaria en el conjunto de las cuatro. En China y Topobathy la cota sola no lo garantiza.
- **Había un derroche evitable (MEDIDO).** 3.006 bloques repiten la misma pregunta de 128. Quitar las 21.042 copias ahorra un 6,95 %, y seguiría siendo unas 4,7 veces XXX.
- **Los descodificadores se equivocan (MEDIDO).** Parando tras la primera etapa, DD falla en 1.403 bloques y SCOMP en 1.305.
- **Por qué fallaba tanto (DEDUCIDO).** Los positivos vienen a rachas: el promedio pasado prevé pocos justo cuando llegan muchos.
- **Lo que enseña al motor común:** decidir todas las preguntas de golpe solo compensa si preguntar en varias rondas tiene un precio. La tabla no mide rondas ni espera.

## 3. XLIII

### 3.1 Pistas (DEDUCIDO salvo la última)

1. XLII resuelve solo **dos bits**: 1 + 1/(3(f+1)).
2. El PDF de teoría de XLIV tiene dos capas. Las páginas 1 a 8 forman un documento cerrado, que termina en «Auditoría y publicación». Las páginas 9 y 10 se titulan «**Extensión XLIV**», y la 9 dice que mejora una cota de la 6.
3. La página 10 compara «Antes» con «XLIV» para la estrategia de prefijos. Luego esa estrategia existía **antes** de la extensión, y XLII no la contiene.
4. Las cifras de «Antes» encajan con el reinicio descrito en la página 3, mayoría de 2f+1 lecturas en 128 posiciones:

| f | Antes | 128·(2f+1) | Resto: lo gastado antes de reiniciar |
|---|---:|---:|---:|
| 1 | 490,24 | 384 | 106,24 |
| 2 | 742,34 | 640 | 102,34 |
| 14 | 3.783,85 | 3.712 | 71,85 |

5. El LEEME de XLIV habla de unos registros «v1» con «el reinicio antiguo».
6. **CONJETURA:** esa versión anterior era XLIII. También pudo ser un primer borrador de XLIV. Nada escrito lo decide.

**Contenido probable:** la fórmula exacta para todo n, B y f; la estabilización en 1/(f+1); los valores para 2 a 6 posiciones; el límite 12,92 %–37,50 % para 128 posiciones; la mezcla de 18 árboles de prefijos con reinicio por mayoría; y el límite para tamaño grande. **Probablemente de XLIV:** el reinicio que descuenta fallos y la cota de Kraft sin fallos.

### 3.2 Hipótesis y notación

x es un vector fijo cualquiera de n bits. Se pregunta «¿hay algún uno en este intervalo?», con longitud de 1 a B ≤ n y coste 1. Se puede repetir. Como mucho f respuestas falsas en total; d = f+1. La salida debe ser siempre correcta. Se cuenta el **coste limpio**: el de la ejecución sin falsedades.

- P(x): número de unos. Z: cada racha máxima de ceros. C(x) = P(x) + Σ_Z ⌈|Z|/B⌉.
- c_i: cuántas respuestas limpias de una lista cambiarían al invertir solo el bit i. Para un uno, son los positivos que lo aíslan; para un cero, los negativos que lo cubren.
- Un conjunto *espaciado* de Z tiene sus puntos a distancia ≥ B.

### 3.3 Teorema A: reducción a un juego finito. DEMOSTRADO

**(A1) Una lista de respuestas limpias certifica x si y solo si c_i ≥ d para todo i.** Si c_i ≤ f, x con el bit i invertido explica la lista con c_i falsedades. Al revés, sea y ≠ x. Si y añade un uno en un cero i de x, contradice los c_i ≥ d negativos que cubren i. Si no añade ninguno, quita algún uno i, y contradice los c_i ≥ d positivos que aislaban i, porque allí no queda ningún uno.

**(A2) Coste mínimo de completar una lista H.** Con r_i = max(0, d−c_i), hacen falta exactamente

r(x,H) = Σ_{unos} r_i + Σ_Z max{ Σ_{i∈S} r_i : S ⊆ Z espaciado }.

*Cota inferior.* Una pregunta positiva aísla a lo sumo un uno. Una negativa cae dentro de una sola racha y cubre a lo sumo un punto de S. *Se alcanza.* Cada uno se repite solo r_i veces. En una racha numerada desde 1, sea E(j) = max(E(j−1), E(j−B) + r_j), con E = 0 si j ≤ 0: es el máximo del enunciado. Se añaden E(j)−E(j−1) copias del intervalo que empieza en j, con longitud B o hasta el final de la racha. El punto j queda cubierto E(j)−E(j−B) ≥ r_j veces, y el total es el máximo. Sin historia, r(x,∅) = d·C(x).

**(A3) Basta con árboles que separan.** Llamo árbol de separación al que solo hace preguntas que parten en dos los vectores aún posibles sin errores, y acaba en uno solo. Entonces

R(n,B,f) = mín sobre mezclas de árboles T de máx_x E[ |H_T(x)| + r(x,H_T(x)) ] / (d·C(x)).

*Inferior.* Se fija la semilla de una política correcta. En la ejecución limpia de x, sus preguntas certifican x: si no, otro vector con ≤ f falsedades daría la misma conversación y la misma salida. Se saltan las preguntas cuya respuesta limpia ya era forzosa. Queda un árbol que separa, porque dos vectores con la misma conversación limpia tendrían la misma salida. Lo saltado completaba H, luego por A2 eran al menos r(x,H) preguntas. *Superior.* Se recorre T y se completa su hoja. Si todo cuadra con la hoja, cualquier otro vector exige ≥ d > f falsedades, y la hoja es la verdad. Si algo no cuadra, se empieza de nuevo con mayoría de 2f+1 lecturas por bit. En limpio nunca pasa.

Ningún árbol repite pregunta en una ruta, así que hay un número finito y vale el teorema minimax: R es también el máximo, sobre distribuciones q de los vectores, del mejor coste de un árbol. ∎

### 3.4 Teorema B: decrece y se estabiliza. DEMOSTRADO

Sea A(d) = d·(R−1), y κ(n,B) = Σ_{l=1..B} min(l, n−l+1), el mayor número de preguntas distintas que contienen una misma posición.

1. **A(d) no crece.**
2. **A(d) es constante para d ≥ D₁ = max(n, κ(n,B)).** En esa zona R = 1 + A/(f+1).

*Prueba.* El exceso de una ruta es e_d = |H| + r_d(x,H) − d·C(x), y A(d) es el valor del juego de pagos e_d/C.

1. Añadir una copia de un certificado mínimo, C(x) preguntas, sube cada c_i en al menos 1. Luego r_{d+1} ≤ r_d + C y e_{d+1} ≤ e_d en cada ruta.
2. Veo que e_d no depende de d en ninguna ruta de un árbol que separa.
   - **Unos.** Las preguntas no se repiten: c_i ≤ κ ≤ d y r_i = d − c_i.
   - **Ceros.** Sea h el número de negativos de H dentro de Z. Cada uno cubre al menos una posición que ningún negativo anterior cubría; si no, su respuesta era forzosa. Por tanto h ≤ |Z| ≤ n ≤ d, y r_i = d − c_i. Sea S′ espaciado de tamaño máximo ⌈|Z|/B⌉ y S uno menor. Cada negativo cubre a lo sumo un punto de S′, luego Σ_{S′} c_i ≤ h. Entonces Σ_{S′}(d−c_i) − Σ_S(d−c_i) ≥ d − h ≥ 0. El máximo se alcanza en tamaño máximo y vale d·⌈|Z|/B⌉ menos algo que no depende de d.
   - Al sumar, r_d = d·C(x) − (constante). ∎

**Qué mejora.** XLIV usa el umbral M = B(2n−B+1)/2, el número total de preguntas.

| n, B | M de XLIV | D₁ |
|---|---:|---:|
| 3, 3 | 6 | 4 |
| 4, 4 | 10 | 6 |
| 128, 16 | 1.928 | **136** (f ≥ 135) |

El argumento es el mismo de XLIV; lo añadido es contar solo las preguntas que separan. No afirmo que sea nuevo fuera del proyecto. No cambia ningún valor ya publicado en XLIV ni ahorra lecturas: abarata comprobar la zona estable.

**No se puede quitar ninguna de las dos partes con este argumento ruta a ruta. DEMOSTRADO.**
- *κ:* toma x con un solo uno en el centro y pregunta todos los intervalos que lo contienen, de mayor a menor. Cada uno separa: el vector con unos en todo menos ese intervalo explica las respuestas anteriores. Al final c_i = κ, y con d = κ−1 el exceso es mayor que con d = κ.
- *Crecer con n:* con B = 2, n = 2k−1, x = 0, pregunta cada impar suelto y luego las parejas (1,2), (3,4), …, (2k−3, 2k−2). Los impares suman kd − (2k−1) y los pares (k−1)(d−1). Para 2 ≤ d < k ganan los pares, así que el umbral de esa ruta es al menos k = ⌈n/2⌉.

Son límites del argumento, no del valor A: en la tabla de XLIV, con n = 4, A ya es estable desde f = 1.

**Comprobado (MEDIDO):** todas las rutas alcanzables para 13 casos con n ≤ 5: 0 subidas y ningún umbral por encima de D₁. En 7 de los 13 coincide con D₁. La ruta de n = 7 y B = 2 da excesos 3, 2, 1, 0, 0, …: umbral 4, con κ = 3.

### 3.5 Teorema C: pegar bloques pequeños. DEMOSTRADO

Hipótesis: n posiciones formadas por bloques de tamaños k_j y g posiciones fijas a uno, con al menos una entre cada dos bloques vecinos. En cada bloque, q_j es una distribución óptima del juego, con ancho min(B,k_j) y valor R_j, y Z_j = Σ_x q_j(x)/C(x). Entonces

R(n,B,f) ≥ ( Σ R_j/Z_j + g ) / ( Σ 1/Z_j + g ).

*Prueba.* Se elige cada bloque por separado con probabilidad q_j(x)/(C(x)·Z_j). Toda pregunta que sale de un bloque toca un uno fijo o no toca ningún bloque: su respuesta limpia es siempre sí. Fijados los demás bloques, las preguntas interiores al bloque j forman una política local correcta con f falsedades. Su coste esperado es al menos (1/Z_j)·Σ q_j·coste/C ≥ d·R_j/Z_j. Cada uno fijo necesita d positivos que lo aíslen; no son interiores a ningún bloque ni sirven a otro uno fijo: g·d más. El certificado es aditivo, porque los unos cortan las rachas, y su media es Σ1/Z_j + g. El peor cociente no baja del cociente de medias. ∎

**Comprobado:** 18 bloques de 6 y uno de 2, con g = 18 y f = 2, da 5.986/5.301 = 1 + 12,92 %, igual que XLIV. Los valores R_j y Z_j de entrada son de XLIV; no los he recalculado.

## 4. Qué queda abierto

- Texto original de ambas piezas. Lo buscaría en `Interacciones_XLIV.bundle` y en la carpeta «v1» de XLIV; no están en la carpeta de trabajo y no he mirado fuera.
- Semilla de XXXIII: sin ella no se pueden repetir una a una las filas con azar.
- El menor f desde el que A es estable. D₁ basta, pero parece muy holgado.
- El valor exacto para 128 posiciones: sigue entre 12,92 % y 37,50 % con f = 2.

## 5. Archivos y repetición

Cada programa se lanzó con `turno.sh`, un proceso y menos de un minuto.

| Programa | Comprueba | Salida |
|---|---|---|
| `xxxiii_regla.py` | regla de m y s | `xxxiii_regla.json` |
| `xxxiii_simula.py` | DD, SCOMP y cota de la prop. 3 | `xxxiii_simula.json` |
| `xxxiii_segunda_etapa.py` | qué se relee y prop. 2 | `xxxiii_segunda_etapa.json` |
| `xxxiii_matriz_fija.py` | totales, grupos repetidos y las otras diez fuentes | `xxxiii_matriz_fija.txt` |
| `xxxiii_residuo.py` | por qué descarté «solo los dudosos»; caso n = 7 | `xxxiii_residuo.txt` |
| `xliii_umbral.py` | teorema B y cuenta del teorema C | `xliii_umbral.jsonl` |

En `xxxiii_simula.json`, «simulado_releidas» cuenta solo los dudosos: es la hipótesis descartada, y por eso queda un 2-3 % por debajo en China. En `xxxiii_segunda_etapa.json`, la z de Flower (−8,5) no significa nada: divide un error de redondeo entre una varianza casi nula.
