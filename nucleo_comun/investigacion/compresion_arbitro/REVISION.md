# Revisión severa de los cuatro trabajos de compresión

23-12-2026. Los cuatro trabajos existen (ninguno es null). Leí enteros los cuatro INFORME.md y seguí todas sus demostraciones.

## Resumen

- **Las demostraciones principales aguantan.** No encontré ningún teorema falso con las hipótesis del informe.
- **Tres frases son falsas:** «codificación entrópica y rejilla no suman» (sinperdida), «la correlación entre columnas ofrece como mucho 0,04 bits» (suelo) y «la vuelta al original no ahorra» (calidad).
- **Los huecos importantes** están en pasar de la fórmula a la frase práctica: el «máximo del 3 %» frente a EXL3, los 0,27 bits atribuidos a la calibración, «no es suerte al elegir» y los 169 documentos.
- **No hay ningún método nuevo**, y los autores no lo reclaman.

## 1. Bits

| Afirmación | Veredicto | Motivo |
|---|---|---|
| Óptimo exacto y cota dual de la suma | Se sostiene | Prueba correcta. Los 216 costes son múltiplos de 2.048 bytes, así que la unidad del programa no introduce error, y los tres repartos cumplen el tope. Shoham y Gersho solo está visto en el buscador, también por mí. |
| Teorema 3 y su lectura | Teorema correcto; **hueco en la lectura** | Ver abajo. |
| Mejora real, 72–76 % de la suma | Se sostiene | Repetí el guion: salida idéntica. El resto sale positivo en las dos mitades de ventanas en los tres casos. |
| Teorema 4, η·m(m−1) | Se sostiene | (a) y (b) correctas. Solo cubre métodos deterministas que no miden nada más; el texto lo dice. |
| Teorema 2 con ρ | Se sostiene | Dos líneas, correcto. No es un certificado mientras ρ se suponga. |
| Teorema 5 | Se sostiene | Correcto. |
| Los 12 conjuntos no demuestran interacciones mínimas | Se sostiene | 0,0048 ± 0,027 llega a 0,032 sobre 0,138: un 23 %. |
| Ley de un parámetro descartada | Se sostiene | Las cifras coinciden con la salida. Solo descarta esa ley. |
| El bucle ganó un 2,4 % | Se sostiene | Coincide con "rondas_05B/INFORME.md" (−2,8 a −2,1). 354 medidas frente a 190: no prueba que iterar sea mejor a igual coste. |

**El hueco del teorema 3.** Demuestra que hay no aditividad en esas ventanas. No descarta «suerte al elegir», solo la suerte debida al *texto*. Contraejemplo: cada reparto lleva un pequeño error propio e irrepetible (cada codificación redondea distinto), sin interacción sistemática. Al elegir los grupos con mejor medida se eligen errores favorables, que no reaparecen en el conjunto. En un juguete con 48 grupos, el real queda en el 50 % de la suma. Con esa causa el remedio es otro.

A favor del autor: desde el segundo reparto, las medidas de grupos no tocados se repiten con pendiente 0,98–1,00. Un error propio grande la bajaría. La interacción real es la explicación más probable, pero es DEDUCIDA, no demostrada. Ensayo que lo separaría: medir repartos sorteados sin mirar sus medidas.

**Antecedente que faltaba leer.** El resumen de [CoopQ](https://arxiv.org/abs/2509.15455), ya leído: valores de Shapley, interacciones entre capas y programa cuadrático con tope de memoria. Confirma que no hay novedad.

## 2. Suelo

| Afirmación | Veredicto | Motivo |
|---|---|---|
| Proposición 1 | Se sostiene | Correcta y clásica. |
| Proposición 2 y contraejemplo de 0 bits | Se sostiene | Repasé cola, volumen y suma; el ejemplo da menos de 2⁻¹⁵⁰. Habla de una matriz sorteada, no de la real. |
| Proposición 3, H desconocida | Se sostiene | Prueba correcta para un conjunto finito de H. Es CONOCIDO, como dice; faltaba citar a [Linder, Zamir y Zeger, 2000](https://mast.queensu.ca/~linder/pdf/LiZaZe00.pdf) (solo buscador). |
| Proposición 4 | Se sostiene | Correcta. Compara a igual densidad de red, no a igual entropía. |
| Distancias en gaussiana, EXL3 emulado | Se sostiene, con más margen | El otro informe, con más datos, da 0,077 y 0,116 donde este da 0,074 y 0,101. A 4 bits la escala elegida cambia el resultado. |
| A EXL3 le quedan como máximo 0,10 y 0,13 bits | **Hueco** | Ver abajo. |
| Cuatro matrices: 0,38–0,87, y 0,21–0,53 con la H del examen | Números sí; **hueco en la causa** | Ver abajo. |
| Forma no gaussiana ≤ 0,016 bits | Se sostiene | Coincide con los datos, después de quitar escala por fila y columna. |
| Correlación entre columnas ≤ 0,04 bits | **Falso** | Ver abajo. La conclusión práctica no cambia. |
| Cifras de WaterSIC | Se sostiene | [Leído con herramienta](https://arxiv.org/html/2603.04956v1): 10,57 a 3,00; QTIP 11,17 a 3,02; 9,92 a 4,00 y 10,12 a 4,02; original 9,76. |
| WaterSIC equivale a 0,4–0,6 bits mejor | **Sin comprobar** | La aritmética sale, pero mezcla tasas de tipo distinto: entropía estimada para WaterSIC, cardinal del código para QTIP. Además, a 4 bits el exceso es de solo un 2–4 %. |

**«Como máximo un 3 %».** Tres problemas:
1. Con la otra medida, a 4 bits el tope sería 0,116 + 0,025 = 0,141 bits (3,5 %).
2. Se obtiene con ruido gaussiano y H plana. El informe no calcula la distancia de EXL3 a su suelo ponderado en ninguna matriz real. "compresion_sinperdida" calcula, con errores de archivos reales, una holgura de hasta 0,40–0,43 bits. No se contradicen, porque usan otra distorsión, pero el 3 % no se puede presentar como tope del EXL3 real.
3. La tabla no predice bien lo ya medido. A 3 bits prevé que, a igual tamaño, nuestro error sea 1,23 veces el de EXL3; la KL medida dio 1,11 [1,09; 1,13]. Con los mismos bits por peso en la rejilla prevé 1,07 y salió 0,97.

Frase correcta: «en ruido gaussiano sin ponderar, la rejilla emulada y sus escalas quedan a unos 0,10 bits del límite a 3 bits y a 0,13–0,14 a 4».

**Los 0,27 bits de la MLP.** Usar la H del examen quita a la vez dos cosas: la diferencia de textos y el ruido de esa misma H. La medida no las separa, así que «vienen de calibrar con otro texto» no está probado. El informe avisa de que es optimista; la frase del resumen no debería dar la causa. En `q_proj` hay además otro problema: con pesos gaussianos la distancia baja de 0,64 a 0,48. Unos 0,16 bits se deben a que los pesos no cumplen la hipótesis del suelo, no a margen aprovechable.

**Correlación entre columnas.** La búsqueda de contracción acababa en 0,4 y las 15 matrices eligieron ese borde. Ampliándola hasta 0,95, elegida en un cuarto de las filas y juzgada en otro, la ganancia va de 0,0004 a 0,049 bits, con media de 0,023 (MEDIDO, `comprueba3.txt`). No hay valores negativos: eran efecto del borde. Enviarla sigue costando unos 0,56, así que sigue sin compensar.

## 3. Sin pérdida

| Afirmación | Veredicto | Motivo |
|---|---|---|
| Teorema 1 | Se sostiene | Correcto; límite en media sobre una fuente. |
| Teorema 2, 0,0039 bits | Se sostiene para permutaciones y signos | log₂ 4864! = 52.564. No cubre las escalas continuas (multiplicar una neurona y dividir su salida) ni las mezclas dentro de cada cabeza. El título «las simetrías de la red» es demasiado amplio. |
| Códec a 3,404 y 3,397 bits | Se sostiene | Los bytes cuadran. Repetí dos matrices: vuelta exacta y 0,014 bits sobre la entropía. Los tiempos no los repetí. |
| Vocabulario a 10,546 bits y copia en AWQ | Se sostiene | Bytes correctos. En todo el vocabulario GPTQ, los 3 bits bajos solo son distintos de cero en subnormales. La copia de AWQ la acepto de la salida guardada. |
| Dependencias de 0,001–0,010 bits | Se sostiene | Coincide con la salida. Son recortes de 896×896 de cinco matrices y siete contextos; no se probó nada entre capas. |
| Rejilla EXL3: 3,996 y 2,998 | Se sostiene | Es lo que logra *un* predictor de 32 clases por magnitud. Entre 0,004 y 0,116 bits no se sabe qué es alcanzable: «prácticamente nada» vale para lo probado. |
| Codificación entrópica y rejilla no suman | **Falso** | Ver abajo. |
| Umbral de 92 Mbit/s | Se sostiene | La cuenta sale: 122 MB en 10,6 s. Es un umbral de este código y este equipo. |

**Por qué es falso que no se sumen.** El dato de partida es correcto: el escalar con entropía queda a 0,254 bits y la rejilla emulada a 0,116. Pero de ahí no se sigue que combinarlos no gane.
- Contraejemplo: con una red de mejor forma y codificación entrópica ideal, la distancia a tasa alta es ½·log₂(2πe·G). Da 0,254 con la red escalar, 0,146 con E8 y **0,084 con la red de Leech**, menos que cualquiera de las dos piezas sueltas.
- Ya se conocía: la cuantización con rejilla y entropía de Fischer y Wang (1992) queda, con solo 8 estados, a unos 0,5 dB del límite, es decir, 0,083 bits ([visto en el buscador](https://experts.arizona.edu/en/publications/on-entropy-constrained-trellis-coded-quantization/)).

Lo cierto es más estrecho: comprimir *después* los bits de EXL3 apenas ahorra, porque su libro ya los usa casi por igual. Una rejilla diseñada con entropía desde el principio sí podría recortar parte de los 0,10–0,12 bits a 4 bits. A 3 bits, 8 estados no bastarían. El premio seguiría siendo pequeño y exigiría longitud variable.

## 4. Calidad

| Afirmación | Veredicto | Motivo |
|---|---|---|
| Teorema 1, apuestas con tope | Se sostiene | Prueba correcta; [método conocido](https://arxiv.org/abs/2010.09686). El 0,0018 es de sus 12 casos: en otros encontré 0,0046. Sigue muy por debajo de 0,05. |
| Teorema 2, 14 y 3.191 documentos | Se sostiene, con una hipótesis sin escribir | La prueba solo puede mirar las pérdidas. Si mira los pesos, distingue un modelo idéntico sin leer ningún texto. «Sin tope no hay garantía» se refiere a la media: la de documentos malos no necesita tope. |
| Teorema 5, idioma no probado | **Hueco** | Ver abajo. |
| Puerta con vuelta al original | Se sostiene | Correcta. En la práctica hay que añadir la confianza del 95 % de cada certificado y medir el detector. |
| Sorteo de idiomas: 13, 24 y 29 | Se sostiene | Revisé la fórmula y los números guardados. Exige pruebas independientes entre idiomas. |
| 52 de 100 textos | Se sostiene; conviene matizar | Ver abajo. |
| WL28 cumple el +2 % en seis idiomas | Se sostiene | Relectura, no confirmación; artículos de Wikipedia. |
| KL ≤ rango²/8 y 8,4 bits | Se sostiene | Lema de Hoeffding bien usado. La cota de 14,8 coincide con "precision_certificada/RESULTADO.md". El paso a bits supone la mitad de cota por bit. |
| Recomendación de 169 documentos | **Hueco** | Ver abajo. |
| «Ahí no ahorra» | **Falso** | Ver abajo. |

**Teorema 5.** La prueba necesita dos cosas que la afirmación resumida omite: tablas de entrada y salida separadas (el 0,5B las comparte) y una ficha del idioma nuevo que no salga en ningún texto probado. Tampoco demuestra que el cambio haga daño: dice «puede fallar». Para cerrarlo hay que construir una fila que lo cause y comprobarlo. La idea es correcta: observar solo textos de otros idiomas no determina qué hace el modelo en el nuevo.

**«Solo queda usar el original, y ahí no ahorra».** El original se puede guardar sin pérdida, con garantía exacta en todos los idiomas. "compresion_sinperdida" baja el vocabulario de 16 a 10,5 bits, y [DFloat11](https://arxiv.org/abs/2504.11651), citado allí, un 30 % en modelos BF16. Es un ahorro de descarga y disco, menor que el de comprimir con pérdida, pero no es cero.

**52 de 100.** Las cifras se repiten. El informe exige contar los textos parecidos como uno y aquí no lo hace. Al hacerlo quedan **41 de 88**, y en ruso 11 de 11, no 20. Además, cada modelo se compara con su propio máximo, y el de Q5_K es más alto (2,01 frente a 1,44). Con el mismo listón de 2,01, WL28 lo supera en 13 de 100 y Q5_K en 0. La media de WL28 fuera es parecida a la de Q5_K salvo en ruso (2,40 frente a 1,00) y algo en código (1,23 frente a 1,04). La señal existe; el ruso es el caso claro.

**169 documentos.** Protege contra aprobar algo malo, pero no dice cuántas veces suspende algo bueno. Con un 1 % real de documentos malos, cinco veces mejor que el límite, un idioma pasa solo el 50 % de las veces. Con un 0,25 %, pasa el 93 %, y los 29 a la vez el 13 %. Antes de fijar el número hay que estimar esa proporción con textos de desarrollo.

## Qué haría ahora

1. Corregir las tres frases falsas.
2. Presentar el 3 % como referencia en ruido gaussiano, no como tope frente a EXL3.
3. Medir el EXL3 emulado y nuestro códec contra el suelo ponderado en las mismas cuatro matrices.
4. Variar solo la cantidad de texto de calibración: es la forma directa de saber qué parte de los 0,27 bits es real.
5. Medir unos pocos repartos sorteados para separar interacción y error propio.

## Límites de esta revisión

- No ejecuté ningún modelo. No repetí las distancias en matrices reales, los tiempos ni el recuento de AWQ: comprobé que informe y salidas guardadas coinciden.
- Leídos con herramienta: WaterSIC y QTIP (parte), la ficha EXL3 (KL 0,1082, 0,0277, 0,0074 y 0,0020, de donde salen 3,91, 3,74 y 3,70) y los resúmenes de CoopQ y de apuestas. Solo buscador: Fischer y Wang, Linder y otros, Shoham y Gersho. El antecedente rs-10959650 no dejó leer el texto; el buscador confirma margen de no inferioridad y límite de falsas certificaciones.
- `comprueba2.py` falló una vez por un nombre repetido mío y se relanzó. `comprueba3.py` dio avisos numéricos de la biblioteca; sus valores fueron finitos y con contracción 0,4 repite casi los del informe.

Archivos: `comprueba1.py`, `comprueba2.py`, `comprueba3.py` y sus `.txt`. Todos con `turno.sh`, un proceso y menos de un minuto.
