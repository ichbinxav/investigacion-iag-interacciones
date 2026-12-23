# Contradicciones en AUDITORIA_WEIGHTLAB.md

> **Corregido tras la revisión (23-12-2026).** Manda este recuadro si contradice al texto.
> - Aplicado a la auditoría el 23-12: 75 casos, con 70 notas y 5 avisos (`aplicar.py`; copia previa en `AUDITORIA_antes_de_corregir.md`). Los números de línea de abajo son de la versión anterior.
> - Caso 2583: la sección 67 no lo desmiente. Faltan las dos cosas, y un bit más pesa más que mejorar el códec.
> - De llama.cpp sí se midió un archivo suyo (IQ3_M, sección 34), pero nunca se enfrentó a nuestro códec.
> - Unos veinte de los «50 comprobados en archivos» son lecturas de resúmenes ya publicados, no recálculos.

23 de diciembre de 2026. Leído entero (3.144 líneas, versión con SHA-256 `ec36dee3…4358c`). No lo he modificado.

**Resultado: 75 casos.** 13 contradicciones (A), 29 conclusiones superadas sin aviso (B), 20 frases que dicen más de lo medido (C) y 13 cuentas o rótulos mal (D). He comprobado 50 en los archivos y 22 con el propio texto; en 3 faltan los datos. Los 14 casos de la primera tabla cambian conclusiones; conviene empezar por ellos.

El patrón más repetido: la corrección existe, pero está cientos de líneas después. Quien lea solo la síntesis (sección 22) o el capítulo de producto (27) se lleva ideas que el propio informe ya abandonó. **Bastaría un aviso al principio de las secciones 4, 8, 17, 22, 27 y 35.**

## Qué se puede afirmar hoy

| Afirmación | Respaldo | Condición que hay que decir |
|---|---|---|
| WL28 (salida del 7B, 337 MB) cambia las predicciones la mitad que Q5_K calibrado (375 MB): razón de KL 0,51 [0,50; 0,53] | Medido, 240 textos en seis idiomas | Fuera de esos idiomas cambia más: 1,23. En perplejidad la ventaja es de una décima. Q6_K calibrado (447 MB) es mejor |
| WL27 pierde un 0,41 % en inglés y libera 738 MB al servir | Medido en 200 textos; memoria en Mac | Empata con Q5_K en inglés y pierde en español, coreano, árabe e hindi. No acelera |
| A 4 bits, nuestro códec compensado pierde un 4,9 % menos que un GPTQ reforzado y propio | Medido, 180 artículos, Qwen 0,5B, solo capas internas | No es «el mejor GPTQ» y no supera a EXL3 |
| A igual tamaño, compensar el error baja la perplejidad un 11 % a 3 bits y un 53 % a 2 | Medido en WikiText, Qwen 0,5B | Es la idea de QTIP y EXL3, no un método nuevo |
| Repartir mejor los bits baja la perplejidad un 21 % sin ocupar más | Medido, 180 artículos, Qwen 0,5B | Con el códec antiguo; sigue un 57 % peor que AWQ, que ocupa 2,6 veces más |
| Interacciones: con un 59 % menos de tokens de entrada, el modelo pequeño dice la respuesta más veces (1.334 frente a 966 de 3.205) | Medido; aguanta exigiendo la palabra entera (1.304 frente a 945) y barajando soluciones (3 por azar) | Banco de desarrollo, modelo de 0,5B; un filtro sencillo acierta lo mismo. En coincidencia exacta no hay diferencia (123 y 116) |
| Parar con 3 votos de ventaja gasta un 69 % menos que 11 votos fijos | Simulado con votos reales | Regla conocida; supone encargos siempre llenos |
| La aritmética y los bytes de los paquetes históricos cuadran | Medido por la auditoría; yo he repetido una parte | No dice nada de la calidad de los métodos |

## Qué no se puede afirmar

| No decir | Por qué |
|---|---|
| «Un 7B a 3 bits con menos del 2 %» | Lo más cercano medido a 3,0 bits es +16 % frente a GPTQ (Órbitas 11) |
| «Nunca se probó un 7B a 3 bits» | Sí se probó, y no cumplió |
| «Ganamos a EXL3» o «a llama.cpp» | EXL3: el examen dio «no ganamos». llama.cpp: solo reimplementaciones, ningún archivo suyo |
| «3 bits igualan a 4» | Pierde por 1,90 % calibrando en inglés y por 0,78 % en tres idiomas |
| «Responde un 15 % más rápido» | Medido: sin diferencia con una conversación y un 8 % más lento con 16 |
| «F de Órbitas 12 mejora a GPTQ» | −0,85 % [−3,5; +2,1]: no se distingue. Sí ocupa un 40 % menos que ese archivo |
| «La salida de Órbitas 11 es mejor que la de WL27» | Medidas sobre modelos y textos distintos; nunca enfrentadas |
| «Comprimir el vocabulario sale casi gratis» | Depende de los bits, la calibración y el reparto |
| «El error de pesos no sirve» | La prueba citada medía otra cosa y no detectó diferencia |
| «El reparto por frecuencia o por fila es nuestro» | VBQ y SoftWater ya lo publicaron, según la sección 62 |
| «Ahorro de 157 o 203 encargos» | Ninguno se ha reproducido |

## Lista completa

A = contradicción, B = superada sin aviso, C = dice más de lo medido, D = cuenta o rótulo. «Datos» = recalculado o leído en archivos; «texto» = basta el propio informe.

## 1. Lo que hay que corregir primero

| Línea | Tipo | Dice | Corrección propuesta | Comprobado en |
|---:|:-:|---|---|---|
| 1302 | A | No hay ni un solo modelo completo medido entre 2,5 y 3,483 bits | Falso. Órbitas 11 midió nueve modelos completos de 7B entre 2,6 y 3,4 bits. A 3,0 bits: PPL 24,26, +16,0 % frente a GPTQ. La propia línea 660 cita tres. Vale solo para Órbitas 12. | datos: grid.csv de Órbitas 11 |
| 924 | A | Nunca se puso a prueba un 7B a 3 bits con un control justo. | Sí se probó: Órbitas 11, 3,0 bits, +16,0 % frente al GPTQ oficial. Tampoco es cierto que WL20 sea el único 7B con control externo. Escribir: «a 3 bits se probó y no cumple; a 3,498 bits, WL20 da +3,97 % [−0,15; +8,46]». | datos: grid.csv; verdict20.txt |
| 1235 | B | La horquilla honesta es del 10 al 19 % en latencia por token | Medido en la sección 61: con una conversación no hay diferencia demostrada (192 ms frente a 199) y con 16 sale un 8 % más lenta. Era un cálculo teórico. Afecta también a 1227 y 1237 («responde un 15 % más rápido»): retirarlas como reclamo. | datos: servir.jsonl y sección 61 |
| 273 | A | midiendo error de reconstrucción de pesos | No son pesos. El código mide el error de la salida de cada capa con entradas reales (`ref=x@W.T`). Cambiar aquí, en 292 («Error de pesos»), 288, 297 y 932. | datos: WeightLab_CPU_4bit/trial.py, líneas 25 y 38; README_ES |
| 297 | C | Es la refutación empírica directa | La diferencia es +0,10 % [−0,77; +1,00] en 8 ventanas, y 5 de 8 mejoran. No refuta nada: «el error baja y no se detecta cambio de perplejidad». En 932, quitar «empeora». | datos: ppl.txt, c2_historico.txt |
| 626 | C | La correlación de rangos es exactamente −1 | Solo en el lote A. En el B es −0,6, y con los dos juntos −0,9. Son cinco puntos y casi todas las diferencias caben en el ruido. Cambiar también 935; «invalida de hecho» es excesivo. | datos: windows12.csv |
| 592 | A | +1,0045 % | Ese coste se midió con el resto del modelo en 16 bits (19,563 a 19,760). El +0,72 % de WL27 se midió sobre GPTQ. No son la misma prueba: añadirlo a la tabla. Sobre cuerpos comprimidos propios, Órbitas 11 da entre +1,00 y +1,28 %. | datos: WeightLab_11_Orbitas.md, sección 6 |
| 920 | B | medido en una muestra optimista en un factor 1,6 a 2 | El examen de 102.400 predicciones en inglés da a WL27 +0,41 % [0,35; 0,47], menos que el +0,72 %. El factor no se confirma. Cambiar también 595. «Órbitas 11 ya tenía una cabeza mejor» no está demostrado: nunca se compararon. | datos: analisis_nuevos.txt |
| 691 | A | Comprimir las tablas de vocabulario sale casi gratis y el coste está en el cuerpo. | Contradice las secciones 51, 57 y 61. En el 0,5B la tabla a 3 bits cuesta +14,6 % (reparto uniforme) y a 4 bits +4,6 %; en el 7B, la salida a 4 bits sencilla cuesta +3,33 % en inglés. Decir: «puede salir barato con bastantes bits, calibración o buen reparto». Igual en 905. | datos: analisis_grid.md; analisis_nuevos.txt |
| 907 | A | El trellis es el mecanismo decisivo | Lo desmienten 568 (el interruptor cambia tres cosas a la vez), 1543 («ninguno domina») y 3140. Sin ese interruptor el rival es un redondeo ingenuo. Igual en 560, 1067 y 1773 («es puro códec»). | datos: analisis_r.txt |
| 1752 | D | más que el salto entero de 2,5 a 2,75 bits, que son 14,7 MB | Al revés: 10,96 es menos que 14,72 (el 74 %). | datos: c3_barrido.txt |
| 2583 | B | Por debajo de 3 bits falta sobre todo presupuesto, no calidad del códec. | La sección 67 lo desmiente: a 2 bits y con los mismos bytes, mejorar el códec baja la perplejidad un 52,9 %. | datos: compensacion_05B/analisis.txt |
| 2764 | B | El vocabulario por frecuencia sigue siendo candidato a diferenciarse: | La línea 2869 ya cita VBQ (bits por fila según frecuencia) y SoftWater (por sensibilidad). Escribir: «ya publicado; no es una ventaja propia». Ajustar 717, que habla de protección por fila. | texto: líneas 2869 y 2995 |
| 3127 | B | Nada frente a EXL3. | Ya hay examen (23 de diciembre, en `exl3_05B/`): NO GANAMOS. A 3 bits la razón de KL es 0,969 [0,953; 0,986] y a 4 bits 1,007 [0,986; 1,029], gastando 2,5–3,3 % más de bytes. Falta como sección nueva; 3087 aún cita el borrador. | datos: exl3_05B/resultados/analisis.txt y verifica.txt |

## 2. Conclusiones anuladas o resueltas después, sin aviso en su sitio

| Línea | Tipo | Dice | Corrección propuesta | Comprobado en |
|---:|:-:|---|---|---|
| 3 | B | nada de lo que afirma el traspaso sobre WL27 se ha podido comprobar | Añadir: «WL27 se recuperó y se comprobó; ver 48 y 61». | texto: 48, 61 |
| 53 | B | 4. El mejor resultado del proyecto | F es indistinguible de GPTQ (juntando lotes, −0,85 % [−3,5; +2,1]) y se eligió entre cinco tras ver los resultados. Remitir a 19.5 y 28.6. En 68, cambiar «con mejor perplejidad en un lote». | datos: windows12.csv |
| 99 | B | No hay ni una sola medición de tokens de salida sobre el banco | Era cierto en los paquetes. La campaña local sí la tiene: 73.338 frente a 75.321 en 3.205 preguntas. Igual en 100 («lo único generativo»). | datos: full.jsonl, E.jsonl |
| 150 | B | No hay llama.cpp instalado | Se instaló (sección 34). Toda la sección 8 es una foto antigua: 149 y 152 («sigue en marcha») también caducaron. | texto: 545, 1687 |
| 271 | B | El códec propio pierde contra llama.cpp en las seis matrices | Es un cuantizador antiguo. Remitir a 1555 y a la sección 57. | texto: 1555 |
| 495 | B | no es la misma calidad | 56 de las 70 pérdidas contienen la respuesta. Remitir a la sección 23; 510 y 944 piden un análisis que ya está hecho. | datos: c4_interacciones.txt |
| 554 | B | la métrica del objetivo ni siquiera se puede calcular | Calculada en la sección 54: +276,69 %. | datos: campana_4bits/test |
| 601 | B | Órbitas 12 nunca bajó de 3,09 bits | Corregido en 1302: el modelo completo más pequeño fue de 3,483 bits. También 603. | texto: 1302 |
| 612 | B | la cifra de F no se puede leer como avance del método | Resuelto en la sección 28: 85 % del salto es el menú. Marcar como hecho el punto 5 de 945. | texto: 1283 |
| 630 | A | La hipótesis de cancelación entre capas es falsa | Lo falso es que el error conserve su dirección. La compensación entre bloques sí existe y es débil: 24 de 27 fronteras (secciones 36 y 52). | datos: blocks.csv de Órbitas 10 |
| 663 | B | es la prueba más directa de que el criterio de asignación | La sección 28.2 mostró que Órbitas 11 no usaba criterio de calidad, sino un orden fijo. No prueba nada sobre criterios. | texto: 1264 |
| 923 | B | Conserva 46 de 116 aciertos. | Con «contiene la respuesta» conserva 825 de 968. Dar las dos cifras. | datos: c4_interacciones.txt (966 con otra normalización) |
| 1208 | B | nunca se ha comparado con Q5_K ni con GPTQ int4 en la misma capa y el mismo evaluador | Hecho en la sección 61: empata con Q5_K en inglés (−0,07 % [−0,17; +0,04]) y pierde en cuatro de los otros cinco idiomas. El rival de 4 bits es propio, no GPTQ. Cerrar también 27.6. | datos: analisis_nuevos.txt |
| 1210 | B | El formato no entra en ningún kernel existente | Corregido en 48 y 61: se sirve comprimido en la GPU de Apple, con un programa propio, y ahorra 738 MB. Sigue sin probarse en vLLM. Igual en 1586 y 1590. | datos: servir.jsonl |
| 1760 | B | Ahora mismo ese número es incalculable. | Igual que la anterior; afecta a 1754–1762. | datos: campana_4bits/test |
| 2056 | B | La búsqueda de precedentes no encontró nada | Remitir a la sección 49: correcto, pero el segundo candidato queda a 0,00000006 nats y gana el 53 % de los remuestreos. Quitar «Ya está en auditoría» (2058). | texto: 2482 |
| 2142 | A | GGUF no se puede evaluar en absoluto | Es cierto para ese banco. La sección 34 lo evaluó convirtiendo los pesos y coincidió al 0,011 %. | texto: 1677 |
| 2143 | B | La parte de 7B no cabe en este Mac. | La campaña completa no cabe. La capa de salida del 7B sí se examinó después (61 y 66). Matizar también 866 y 947. | texto: 61, 66, 3089 |
| 2354 | B | Mientras no aparezca la fuente, la cifra citable es 157. | La sección 59 no reproduce ni 157 ni 203. Citable: 18 encargos con cinco rondas y 136 con cincuenta eligiendo encargos. | datos: votos_cifar10h/registro.log |
| 2472 | B | La diferencia no es concluyente con 6 ventanas | Resuelto en la 61: la de 4 bits es claramente peor en inglés (+3,33 % frente a +0,41 %). | datos: analisis_nuevos.txt |
| 2510 | B | Es la idea más prometedora encontrada para esta tabla. | La sección 63 la mide en tres idiomas: calibrada solo en inglés, +0,8 % de media; en tres idiomas, −12,9 %. Añadir la condición. | datos: combinado_05B/analisis.txt |
| 2864 | B | el error es un 37 % menor que con Q5_K | Ese Q5_K no estaba calibrado. La sección 64 retiró esa comparación por injusta. | texto: 2918–2927 |
| 3026 | B | Un 7,3 % mejor que el GPTQ oficial de 4 bits | Solo en WikiText. En Wikipedia, con la misma calibración, sale un 2,2 % peor (sección 70). | datos: textos_nuevos/analisis.txt |
| 3027 | B | así que ese empate podría volverse derrota | Se volvió: 3 bits pierden por 1,90 % calibrando en inglés y por 0,78 % en tres idiomas. Afecta a 3055. | datos: textos_nuevos/analisis_f.txt |
| 3034 | B | Pendiente: la misma comparación en Wikipedia y noticias | Hecha: sección 70. También está resuelto «Falta la perplejidad» (3053). | datos: textos_nuevos/analisis_f.txt |
| 3126 | B | No está separado: ensayo en marcha | Ya está: 70.2. | datos: analisis_r.txt |

## 3. Frases que dicen más de lo medido

| Línea | Tipo | Dice | Corrección propuesta | Comprobado en |
|---:|:-:|---|---|---|
| 229 | C | el óptimo certificado empeora la prueba externa | 25 aciertos frente a 26 y 28, de 512. Sin intervalo no se puede decir que empeore. Igual en 199, 210 y 933; la 2482 dice que queda «casi igual». | texto: 203–208; WeightLab_7_Informe.md |
| 539 | C | Ningún método de 4 bits cumple el «menos del 2 %» aquí. | Solo se midieron dos. Después, compn4 da +1,49 % [0,99; 1,97] en los textos en inglés, comprimiendo solo capas internas como ellos. La media de tres idiomas es +4,54 %. Tampoco está probado que el umbral «solo tenga sentido» en 7B. | datos: textos_nuevos/analisis.txt |
| 597 | C | 3,988 bits por parámetro, un 31,90 % de ahorro | Es solo tamaño calculado: nadie midió la calidad de esa combinación. | texto: 597 |
| 652 | C | Domina a G en los dos lotes con 13,8 MB menos. | Las diferencias son de 0,2 % y 0,02 % en 8 ventanas por lote. Decir «ocupa menos y no se detecta pérdida». Rebajar 946. | datos: WeightLab_12_Orbitas.md, tabla 23/27 |
| 686 | C | es de tres órdenes de magnitud | Pythia-70M: 3.119 veces. Qwen 0,5B: 8 veces. Igual en 948. | texto: 683–684 |
| 825 | C | +3,97 % sobre el control justo | Añadir el intervalo: [−0,15; +8,46]. Omite además lo favorable: ese modelo mejora a AWQ un 9,0 % [4,1; 13,8]. | datos: verdict20.txt |
| 831 | C | Comprimir no puede mejorar un modelo. Es ruido. | No es una ley: en una muestra puede bajar. Y el 2,27 % es solo la muestra histórica de 144; en la adicional la diferencia es −0,07 %. | datos: audit19.txt, verdict20.txt |
| 937 | C | no predicen la calidad final. | La evidencia no llega a tanto. En 2633 el error de pesos «ordena casi igual que la perplejidad», y 1885 dice que no queda invalidado. Mejor: «ninguno garantiza la calidad final». El título de 926 dice tres; la tabla, cuatro. | texto: 1885, 2633 |
| 1002 | C | Esto convierte a Interacciones en el resultado más sólido del proyecto | Un modelo de 0,5B, banco de desarrollo, y la referencia es mala: el contexto completo lo confunde. Las secciones 46 y 53 no ven ventaja sobre un filtro sencillo. A favor: la mejora aguanta exigiendo la palabra entera y no es azar. | datos: c4_interacciones.txt |
| 1530 | C | se recuperan subiendo los estados del trellis | Solo una parte. 0,125 bits son la escala de cada grupo, que los estados no tocan. A 3 bits, 64 estados mejoraron la perplejidad un 4,3 %. | datos: sección 68 |
| 1736 | C | 1,30 MB repartidos entre los 6 mejores grupos | No consta que los seis grupos se eligieran en ventanas distintas de las que los miden. Si fueron las mismas, la cifra está inflada. Decirlo. | no comprobable: no encontré los datos de la sección 35 |
| 1811 | C | contradice el encuadre acumulativo de toda la literatura | El error acumulado solo baja en 1 frontera: sigue acumulándose. Un modelo y una calibración no contradicen «toda la literatura». | datos: blocks.csv |
| 1821 | C | hacerlo resulta peor que no corregir | Peor en error interno (+14,7 %). En perplejidad, +0,53 % [−0,54; +1,48]: no demostrado. | datos: windows_main.csv |
| 1944 | C | El rescate es la única capa que aguanta. | Frente al umbral fijo de la línea 1940 gana 4 y pierde 0: p = 0,125, no demostrado. Los otros contrastes usan otra referencia; decir cuál. | datos: c1_lxix.txt |
| 2084 | C | se reproduce exactamente | Lo medido es ±8,03 o ±14,53 puntos; el segundo queda fuera de «6 a 9». | texto: 2084 |
| 2102 | C | La cifra que resume todo el problema del proyecto | Esas ventanas son para comparar sin emparejar, y el proyecto sí emparejaba (2086). Emparejado hacen falta de 16 a 589. Quitar «la distancia exacta» (2108). | texto: 2086, 2114–2119 |
| 2129 | C | Dos mediciones independientes coinciden | Es la misma suma de los mismos archivos de tokenizador: 0,1860 bits. No es confirmación independiente. | datos: c3_barrido.txt |
| 3129 | C | a 4 bits, unos dos tercios de la ventaja son de la rotación y los niveles | Vale para perplejidad y frente a gptqf4. Frente al original, en el examen de EXL3, quitar la rejilla sube la KL de 0,042 a 0,075: la rejilla sí pesa a 4 bits. | datos: exl3_05B/resultados/analisis.txt |

## 4. Cuentas y rótulos que no cuadran

| Línea | Tipo | Dice | Corrección propuesta | Comprobado en |
|---:|:-:|---|---|---|
| 508 | D | se penaliza por añadir cuatro palabras | Son seis palabras, y así cuadra el F1 de 0,50. | datos: c4_interacciones.txt |
| 539 | D | un +20,4 % y un +20,3 % | GPTQ es +20,5 % (20,567 / 17,064). | datos: gptq-dev.json |
| 827 | D | Ninguno baja de 3,5 bits | La tabla de encima pone 3,497 y 3,498. Escribir «ninguno baja de 3,49». | datos: audit19.txt, pack de WL20 |
| 1355 | A | Tu +4 o +5 % a 3 bits ya es alto | Esa cifra es de 3,498 bits (WL20). A 3,0 bits, el 7B medido da +16 % y el 0,5B duplica la perplejidad. | datos: verdict20.txt, grid.csv |
| 1545 | D | A 4 bits los efectos sueltos suman 56 % y el total es 46 % | No sale de la tabla de encima: suma 51,9 % y el producto da 61,5 %. Quitar la conclusión de independencia hasta recuperar los datos. | no comprobable: c5_cuentas.txt |
| 1555 | D | WL22 está un 4,6 % por detrás de Q4_K | Con las cifras de 1490 y 1496 (0,07764 y 0,0740) es 4,9 %. | texto: c5_cuentas.txt |
| 1711 | D | son los `ffn_down` de los bloques 2 a 23 | Serían 22, no 21. Probablemente 3 a 23: los tres Q4_K serían los bloques 0 a 2. | no comprobable: no hay GGUF para verificar |
| 1748 | D | Diez megas y medio de tokenizador | Son 10,96: casi once. | datos: c3_barrido.txt |
| 1828 | D | un cuerpo que está un 39 % por encima de la referencia | Frente al GPTQ oficial citado ahí es un 45,4 %. El 39 % es contra otro control. Y el 0,87 % no está demostrado: [−2,07; +0,60]. | datos: windows_main.csv |
| 1940 | A | con +32/−15 a su favor (p = 0,0186) | Mezcla dos puertas. La de 3.157 es la lineal: +25/−14, p = 0,11, no demostrado. El +32/−15 es de la de árbol, con 3.151. | datos: c1_lxix.txt |
| 2098 | D | Emparejar divide la dispersión entre 9 y 62. | Entre 3,3 y 62: falta la fila de 3 bits de su propia tabla. | texto: 2096 |
| 2167 | A | son los dos únicos donde el método pierde | La línea 2203 cuenta cuatro derrotas. Además son dos versiones de un mismo ensayo. | texto: 2163, 2203 |
| 2178 | D | se compran cinco veces el ruido | Cinco veces frente a una lectura simple; frente al par con que se compara, 2,47. | texto: 2175–2176 |
| 2221 | A | es el único que no se ha tocado | La frase siguiente dice que es el régimen de Glasgow, y Glasgow sí se ensayó (2163–2164). | texto: 2163 |
| 2578 | D | 250 MB | La sección 54 usa MiB y el resto MB. En MB: 988, 262, 247 y 154. Igual en la sección 35. | datos: campana_4bits/test |
| 2582 | A | el códec actual no admite más de 4 bits por peso | Las secciones 51 y 57 lo usan a 5 y 6 bits. El límite es del programa de la campaña. | datos: analisis_grid.md |
| 3026 | D | con un 24 % menos de bytes internos | Es un 25,2 %, como dice 3123. | datos: compensacion_05B/analisis.txt |

## Casos que descarté

- «24 de 28» frente a «24 de 27» bloques: cambia si se cuenta el bloque 0. Las dos son correctas.
- 1.255 fragmentos «a medias» y 1.255 fragmentos no vistos: coincidencia real (1.435 − 180 = 1.255).
- `protect` da 16,23 MB a la tabla (1736) o 1,37 MB (1769): depende del presupuesto. Yo obtengo 1,9 MB a 2,5 bits y 15,6–16,7 MB a 2,75 y 3 bits, con otra máscara.
- El mismo archivo con +6,20 % y +2,99 %: muestras distintas, ya avisado en 1045.
- 968 o 966 respuestas contenidas: cambia la normalización, avisado en 2550.
- +1,02 % y +0,91 % para la tabla a 5 bits: textos distintos, ya avisado en 2621.
- WL19, +15,1 % y +11,5 %: controles distintos, los dos declarados.
- Matriz de Interacciones: 338, 199, 156 y 91 cuadran.

## Límites

- No he vuelto a ejecutar ningún modelo. Recalculo desde pérdidas y tablas guardadas.
- No encontré los datos de las secciones 31, 34, 35 y 40. De las secciones 18, 19, 26, 29 y 41 a 47 solo revisé coherencia y cuentas.
- No comprobé en la web los antecedentes que cita el informe.
- Con 8 ventanas por lote, mis intervalos de Órbitas son orientativos.
- El examen de EXL3 es posterior al informe: es un hueco, no un error de quien lo escribió. Leí sus resultados; no los recalculé.

## Archivos

`CRITERIO.md` (escrito tras leer el informe y antes de comprobar en los datos), `casos.csv` (lista con el texto literal), `lista.py` (aborta si una cita no está en su línea), `c1` a `c6` (código en `.py` y salida en `.txt`), `SHA256SUMS`. Semilla 20261223.
