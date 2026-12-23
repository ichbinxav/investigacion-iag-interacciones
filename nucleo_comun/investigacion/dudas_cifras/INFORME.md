# Qué cifras se pueden contar, contra quién y con qué frase (23-12-2026)

## Respuesta
- **Ninguna cifra de ahorro debe ir sin su rival.** Casi todas las cuentas están bien. Lo que falla es el rival, la muestra o la unidad.
- **La cifra de compresión más sólida es WL28:** una capa un 10 % menor que Q5_K calibrado, cambiando menos las predicciones. En el modelo servido es solo un 0,8 % menos.
- **En contexto se puede contar un 54 % menos de coste**, pero frente a mandar todo el texto y sin caché. Frente a un filtro sencillo es un 14 %.
- **En votos, un 69 % menos que 11 votos fijos.** La regla ya era conocida.
- **En lecturas, los grandes porcentajes (92,69 %, 89,03 %, 51,25 %) son contra leer una a una.** Contra un buen rival quedan en 3,74 %, 24,94 % y 18,98 %.
- **No se puede contar:** ganar a EXL3 o a llama.cpp, respuestas más rápidas, un 7B a 3 bits con menos del 2 % de pérdida, ahorro de energía o de dinero, ni ventaja propia del núcleo común.

Las cifras MEDIDAS son de registros guardados; aquí no se ha vuelto a ejecutar ningún modelo. Las cuentas marcadas con ✓ las he rehecho hoy con `cuentas.py` (salida en `cuentas.txt`).

## 1. Cifras que se pueden contar

| Tema | Rival justo | Frase exacta | Tipo |
|---|---|---|---|
| **WL28** | Q5_K calibrado con los mismos textos | «En Qwen2.5-7B, nuestra capa de salida ocupa 337 MB frente a 375 de Q5_K calibrado (un 10 % menos) y su desviación (KL) es la mitad en los seis idiomas calibrados: razón 0,51 [0,50; 0,53]. En el modelo servido ahorra un 0,8 %. Fuera de esos idiomas se desvía más (1,23 [1,18; 1,29]).» | MEDIDO; bytes ✓ |
| **WL27** | FP16 para memoria; Q5_K para calidad | «Comprimir solo la capa de salida libera 738 MB de memoria en nuestra prueba en Mac y sube la perplejidad un 0,41 % [0,35; 0,47] en 200 textos en inglés. Q5_K ocupa un 2 % más, empata en inglés y es mejor en español, coreano, árabe e hindi.» | MEDIDO; bytes ✓ |
| **Códec a 4 bits** | GPTQ reforzado, hecho por nosotros | «En Qwen 0,5B, comprimiendo solo las capas internas y con un tamaño casi igual, la perplejidad es un 4,9 % [4,5; 5,2] menor que con nuestro GPTQ reforzado. Con EXL3 no ganamos.» | MEDIDO |
| **Reparto de bits** | Nuestro propio reparto anterior | «Repartir mejor los bits baja la perplejidad un 21,0 % [20,2; 21,7] sin ocupar más, en Qwen 0,5B y con nuestro códec antiguo. Sigue un 57 % peor que AWQ, que ocupa 2,6 veces más.» | MEDIDO |
| **Contexto** | Todo el contexto y, al lado, el filtro sencillo | «En 3.205 preguntas con un modelo de 0,5B, elegir frases cuesta un 54 % menos que enviar todo sin caché, con precios supuestos. La respuesta contiene la solución más veces (1.334 frente a 966); en coincidencia exacta no hay diferencia demostrada (123 y 116). Frente a un filtro sencillo de documentos, el ahorro es del 14 %.» | MEDIDO en tokens ✓; coste CALCULADO |
| **Votos** | Número fijo de votos con calidad parecida | «En una simulación con votos reales, parar con tres votos de ventaja gasta un 69 % menos que pedir 11 votos fijos, con 39 y 44 discrepancias en 10.000 imágenes. Es una regla conocida.» | MEDIDO ✓ |
| **Lecturas, XXX** | Mejor plan fijo; doble lectura si hay que verificar | «En simulación, un 3,74 % menos de consultas que el mejor plan fijo. Con verificación, un 24,94 % menos que leer dos veces.» | Cuenta ✓; recuentos no repetidos del todo |
| **Lecturas, XXXV** | Agrupación clásica (Dorfman) ajustada | «En simulación, un 18,98 % menos de lecturas que la agrupación clásica ajustada, y un 28,4 % por encima del mínimo posible.» | MEDIDO antes; el 28,4 %, cuenta ✓ |
| **Precisión certificada** | La regla sencilla, aunque sea posterior | «En la capa de salida y con un riesgo del 0,1 % por decisión, basta leer 3,21 bits por peso de media. Una regla sencilla sin garantía lee 2,68 y no falló en 3.000 casos. No medimos tiempo ni energía.» | MEDIDO |

Al hablar de WL28 en velocidad, decir solo: «no se ha demostrado que sea más rápida».

## 2. Cifras que no deben ser titular

| Cifra | Problema | Qué decir |
|---|---|---|
| 92,69 % y 89,03 % (XXX), 51,25 % (XXXV) | Rival: leer una a una | 3,74 %, 24,94 % y 18,98 % |
| 35,85 % frente a Hwang (LV) | Una división sencilla con el mismo certificado gasta lo mismo o menos (97,14 frente a 97,44; diferencia no concluyente) ✓ | «Sin ventaja frente a la división sencilla» |
| 54,14 % (LII) | Solo controla el error medio. Si no se pueden perder picos, queda en 16,46 % | Dar las dos. Las mediciones son simuladas |
| 435 frente a 3.020 (PHI-124); 812 a 579 puertas | Rival flojo | 13 % ✓ frente a cinco preguntas fijas; 0 % frente a un buen Gauss |
| 13 % de WL27 | Bytes exactos, pero el GPTQ comparado guarda el vocabulario sin comprimir. Q5_K ahorra casi lo mismo | «12,98 % menos que ese archivo; Q5_K consigue un 12,8 %» |
| 40,24 % de F (Órbitas 12) | Mismo motivo. Faltan sus pesos y se eligió entre cinco tras ver resultados | «Ocupa un 40 % menos que ese archivo y la prueba no distingue su calidad: −0,85 % [−3,5; +2,1]» |
| 3,2 bits con menos del 2 % | La cifra de bits no existe en ningún archivo | Retirarla |
| Razón 0,969 frente a EXL3 a 3 bits | Gastamos un 3,3 % más de bytes ✓. A igual tamaño, el error estimado es un 11,2 % mayor | «No ganamos» |
| 93,4 %, 60 % y 23 % del núcleo | Son frente a la referencia cara, no frente al rival | Ver sección 4 |
| 157 y 203 encargos evitados | No reproducidos | 18 con cinco rondas; 136 con cincuenta y eligiendo encargos |

**F con vocabulario comprimido en el rival (DEDUCIDO ✓).** Si las dos tablas del GPTQ pasaran a Q6_K, el 40,24 % bajaría a 22,3 %; con Q4_K, a 16,9 %. Es solo tamaño: nadie ha medido la calidad de esos rivales.

## 3. Contradicciones y cuál manda

| Cifras que chocan | Explicación | Usar |
|---|---|---|
| WL27: +0,72 % y +0,41 % | 144 predicciones filtradas frente a 102.400 nuevas | **+0,41 %**, solo inglés |
| WL27: 724 y 738 MB | Bytes de archivo frente a memoria medida al servir | Cada una con su nombre |
| WL27: 199 → 192 ms y 184 → 190 ms | Según cómo se calcule la mediana, sale más rápida o más lenta | «Sin diferencia demostrada» |
| WL28: ahorra 10 %, 24,5 %, 0,8 % o 2,2 % | Capa frente a Q5_K; capa frente a Q6_K; modelo frente a cada uno ✓ | **10 % de la capa y 0,8 % del modelo**, juntas |
| WL28: 37 y 34,9 MB | Bytes frente a memoria medida en CPU, con unos 2 MB del programa | 37 MB de tamaño |
| WL28: 39 % más lenta y «sin diferencia clara» | Lo primero solo sale alternando formatos | «No demostrada más rápida» |
| 4 bits: −4,9 %, −10,5 %, −13 % y −15,7 % | Cambian la calibración y el rival | **−4,9 %** |
| 3 bits: 7,3 % mejor y 2,2 % peor que el GPTQ oficial | WikiText (igual que la calibración) frente a Wikipedia | «A 3 bits no igualamos a 4» |
| Contexto: 50,8 %, 58–60 %, 59,1 % y 54,2 % | 150 preguntas; recuento sin instrucciones; entrada real; coste con salida y CPU | **54 % de coste** o **59 % de entrada** |
| BM25: 74,4 %, 72,6 % y 67,8 % | Todo el banco; entrada en 350 preguntas; coste | 67,8 % junto al 54–55 % nuestro |
| Aciertos: 966 o 968; 91, 92 o 93 | Distinta limpieza del texto de respuesta | 966 y 1.334 ✓ |
| Votos: 93,4 %, 88,8 %, 69 % y 52 % | Panel entero; con auditoría; 11 fijos; 7 fijos | **69 %**, por calidad parecida |
| Documentos: el núcleo pierde un 12,3 %, un 13,2 % o casi nada | idf con todo; idf solo de desarrollo; igualando fallos después de mirar | «Gasta un 12 % más, con menos fallos (23 y 35)» |
| Precisión: 31 % menos y 20 % más | Rival fijado antes frente a regla vista después | Dar las dos |

**Precisión, en el modelo entero (DEDUCIDO ✓).** El «2 de cada 100 bits» supone que la alternativa lee 4,5 bits. Frente a la regla de 2,68, el certificado lee un **0,9 % más**. Además, 100 aciertos de 100 solo descartan un fallo mayor del 3,0 %; 3.000 de 3.000, uno mayor del 0,10 % (confianza del 95 %, casos independientes).

**Contexto y caché (CALCULADO en el estudio de coste).** Con escritura a 1,25 y lectura a 0,1 del precio normal, enviar todo sale más barato desde la cuarta pregunta sobre el mismo texto. BM25 con dos documentos es más barato que nuestro selector: este cuesta un 39,6 % más y acierta 6,3 puntos más.

## 4. El núcleo en votos: «solo empata» necesita un matiz

En el examen eligió la misma regla que el rival: razón 1,000. En 26 repartos al azar ya guardados parecía otra cosa: era más barato en 17, igual en 4 y más caro en 5.

| Media de 26 repartos (MEDIDO, descriptivo ✓) | Votos | Fallos |
|---|---:|---:|
| Núcleo | 2,939 | 0,559 % |
| Rival, ventaja de m votos | 3,224 | 0,462 % |
| **Sorteo entre ventaja 2 y ventaja 3, al mismo riesgo** | **2,948** | **0,559 %** |

**La ventaja aparente del 8,8 % se queda en 0,3 % al igualar el riesgo.** El núcleo gana al sorteo en 12 de 26. Lo que hacía era gastar parte del margen de riesgo que el rival, con umbrales enteros, dejaba libre.

Límites: los repartos comparten imágenes e incluyen la mitad de examen, que ya está usada. El sorteo se calcula con las 10.000 imágenes. Sirve para no contar una ventaja, no para confirmar un método.

**Frase:** «En votos el núcleo no demuestra ventaja: en el examen elige la misma regla que el rival y, a igual riesgo, un simple sorteo entre dos reglas gasta casi lo mismo».

En los otros dos casos, 40 repartos cada uno ✓: en documentos es más caro en 38 (mediana +10,0 %); en el selector, más caro en 29 e igual en 11 (mediana +3,7 %).

**Con auditoría del 5 % (DEDUCIDO ✓):** 5,78 votos por imagen. Es un 88,8 % menos que el panel, un 37 % menos que 7 votos fijos auditados igual y un 17 % menos que 7 sin auditar.

## 5. Tres reglas con demostración
Son elementales y conocidas; no se reclama novedad.

**R1. Cambiar de rival [DEMOSTRADO].** Hipótesis: costes c, a, b > 0 en la misma muestra y unidad. Si el ahorro frente a a es s = 1 − c/a, el ahorro frente a b es t = 1 − (1−s)·a/b.
*Prueba.* c = (1−s)a; se divide por b. ∎
Consecuencia: t > 0 si y solo si b > (1−s)a. Un s enorme es compatible con t ≤ 0. Con XXX: s = 92,69 % y t = 3,74 %, sin contradicción ✓.

**R2. De una pieza al total [DEMOSTRADO].** Hipótesis: el total es A + R, con A > 0, R ≥ 0, y solo cambia A, que pasa a (1−s)A. El ahorro total es s·A/(A+R) ≤ s, para s ≥ 0.
*Prueba.* El total baja en sA; se divide por A+R. ∎
Con WL28: 9,97 % de la capa es un 0,77 % del modelo con la entrada en 16 bits ✓.

**R3. Igualar el riesgo antes de comparar [DEMOSTRADO].** Hipótesis: dos reglas con coste medio y riesgo (c₁, r₁) y (c₂, r₂), r₁ < r₂; los casos salen de la misma distribución. Usar la segunda con probabilidad q, sorteada aparte del caso, da coste (1−q)c₁ + q·c₂ y riesgo (1−q)r₁ + q·r₂.
*Prueba.* Esperanza condicionada al sorteo, que es independiente del caso. ∎
Por tanto, para cualquier riesgo entre r₁ y r₂ existe un rival gratuito sobre la recta que une los dos puntos. Un método nuevo solo aporta si queda por debajo de ella. No todas las comparaciones guardadas pasan este filtro.

## 6. Comprobaciones
- ✓ Recuentos, bytes y porcentajes de lecturas, WL27, WL28, F y EXL3.
- ✓ Contexto desde las 3.205 respuestas: 59,12 % menos de entrada, 1.334 y 966, 509 ganados y 141 perdidos, 123 y 116 exactos.
- ✓ Votos desde los 514.200 originales: 3,400 votos por imagen y 39 fallos con ventaja 3. La auditoría da 38: su desempate no es el mismo o cuenta distinto; no lo he investigado.
- Errores míos: la primera y la segunda pasada no leían bien las respuestas de contexto. Corregido el nombre de dos campos; las demás cuentas no cambiaron.
- **No comprobado aquí:** intervalos de WL27, WL28, EXL3 y códec (los repitieron otros revisores), tiempos, ni el origen de los recuentos XXX, XXXV y PHI.

## 7. Queda abierto
1. WL28 frente a archivos escritos por el propio llama.cpp, y en tareas reales.
2. F frente a IQ3 u otro rival con el vocabulario comprimido. Hacen falta sus pesos, que no se han recuperado.
3. Contexto con un modelo grande, preguntas nuevas, caché real y factura real.
4. XXX y XXXV en un aparato: hoy son lecturas simuladas, no tiempo ni energía.
5. La comparación a igual riesgo de la sección 4 con votos nuevos.
6. Por qué la capa WL28 no muestra una velocidad clara frente a Q5_K.

## Fuentes internas
«AUDITORIA_WEIGHTLAB.md» (secciones 2, 4, 28, 47, 59, 61, 63, 66, 70 y 71), «agentes/coste_total/INFORME.md», «agentes/refutar_inter/coste1.log», «agentes/velocidad_salida/INFORME.md», «agentes/contradicciones/INFORME.md», «agentes/reproducibilidad/INFORME.md», «precision_certificada/RESULTADO.md», «interacciones_recuperadas/RESUMEN.md», «INVENTARIO_MATEMATICAS.md», «nucleo_comun/CORRECCIONES.md», «nucleo_comun/revision/auditor.json» y «nucleo_comun/rep_*.jsonl». No he usado la web.
