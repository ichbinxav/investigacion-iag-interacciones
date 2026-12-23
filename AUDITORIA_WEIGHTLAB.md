# Auditoría de WeightLab e Interacciones AI

Revisión del 22 de diciembre de 2026 sobre los 35 paquetes recuperados (WL2–22, Órbitas 8–12, Interacciones LXVIII–LXIX, IX_Lanzar) y la entrega local de Codex. Los paquetes WL23–27 **no están en el disco**, así que nada de lo que afirma el traspaso sobre WL27 se ha podido comprobar contra sus datos.

> **Corrección (23-12-2026).** WL27 se recuperó y se comprobó después: secciones 48 y 61.

---

## 1. Integridad

- Los 35 ZIP pasan el CRC completo. 2.993 entradas.
- La entrega `Entrega_Claude/Avance_verificado` pasa su propio manifiesto: **2.559 archivos, 4.430.969.226 bytes**, todos los SHA-256 correctos.
- Faltan **22 archivos** de la biblioteca, entre ellos los siete que contienen los pesos de la variante F de Órbitas 12, que es el mejor resultado del proyecto.

---

## 2. La afirmación del 13 % sobre GPTQ

Aritmética verificada al byte, toda coincide:

| Comprobación | Valor recalculado | Lo que dice el traspaso |
|---|---|---|
| Ahorro en bytes | 723.805.616 | 723.805.616 |
| Sobre el archivo GPTQ | 12,982 % | 12,98 % |
| Bits efectivos tras el cambio | 5,0964 | 5,096 |
| Coste en perplejidad | +0,73 % | +0,72 % |
| Recorte sobre el modelo BF16 | 4,864 % | 4,86 % |

**De dónde sale el ahorro.** El checkpoint GPTQ-Int4 guarda las dos tablas de vocabulario sin comprimir, en 16 bits:

| Parte del checkpoint | Bytes | % del archivo | Bits/peso |
|---|---:|---:|---:|
| Dos tablas de vocabulario FP16 | 2.179.989.504 | 39,10 % | 16,000 |
| Cuerpo, 196 proyecciones | 3.395.391.640 | 60,90 % | 4,163 |

El vocabulario son el 14,3 % de los parámetros y el 39,1 % del archivo. WL27 comprime una de las dos tablas, la de salida, a 5,375 bits por peso. **La de entrada sigue en FP16**: quedan ahí 1.089.994.752 bytes, otro 19,55 % del archivo, sin tocar. Comprimiéndola igual, el ahorro total rondaría el 26 %.

---

## 3. El sesgo del banco de 144 predicciones

Reconstruí la selección leyendo el código que la genera (`body16.py`): toma de cada fila el primer fragmento de 25 identificadores cuyas 24 entradas estén todas por debajo de 24576.

| | Entradas | Objetivos |
|---|---:|---:|
| Por encima del identificador 24576 | **0 de 144** | **1 de 144** |
| En los lotes de Órbitas, sin ese filtro | — | 11,8 % y 13,0 % |

El umbral 24576 cubre el 16,2 % más frecuente del vocabulario. Es decir: **la compresión de la tabla de vocabulario se mide en una muestra que casi no contiene las filas poco frecuentes**, que es justo donde está su fallo conocido. WeightLab 8 lo documentó con pérdidas de 105 y 487 nats en caracteres partidos en varios tokens, y toda la línea de protección UTF-8 nació de ahí.

De las 24 filas de `test7.npy` solo 14 tienen algún fragmento elegible, y de las 6 de `cal7.npy` solo 3.

---

## 4. El mejor resultado del proyecto

> **Corrección (23-12-2026).** F no se distingue de GPTQ: juntando los dos lotes, −0,85 % [−3,5; +2,1]. Además se eligió entre cinco variantes después de ver los resultados (secciones 19.5 y 28.6). Lo que sí se sostiene es que ocupa un 40 % menos que ese archivo. Donde abajo dice «con mejor perplejidad en un lote», léase «sin diferencia demostrada».

Recalculé las cinco variantes de Órbitas 12 desde las pérdidas por token guardadas. Las etiquetas coinciden con las del control GPTQ en los dos lotes.

| Vía | PPL lote A | vs GPTQ | PPL lote B | vs GPTQ | Top-1 A | Top-1 B |
|---|---:|---:|---:|---:|---:|---:|
| GPTQ-Int4 | 20,9195 | — | 19,3213 | — | 43,46 % | 44,14 % |
| AWQ | 22,4665 | +7,4 % | — | — | — | — |
| BF16 | 19,5629 | −6,5 % | — | — | — | — |
| **F** | 20,5374 | **−1,83 %** | 19,3475 | **+0,14 %** | 42,58 % | 44,34 % |
| C | 20,5653 | −1,69 % | 19,4053 | +0,44 % | 42,68 % | 44,82 % |
| S | 20,9184 | −0,01 % | 19,5261 | +1,06 % | 42,77 % | 44,24 % |
| P | 20,9618 | +0,20 % | 19,4731 | +0,79 % | 42,48 % | 44,34 % |
| G | 20,7206 | −0,95 % | 19,5613 | +1,24 % | 43,07 % | 43,85 % |

F ocupa 3.331.827.443 bytes, 3,4999950 bits por peso: **40,24 % menos que el checkpoint GPTQ**, con mejor perplejidad en un lote e igual en el otro, medido sobre 2.048 predicciones sin filtrar vocabulario.

Comparado con lo que el traspaso pone en primer plano:

| Resultado | Ahorro sobre GPTQ | Coste en PPL | Muestra |
|---|---:|---|---|
| WL27, cabeza sobre GPTQ | 12,98 % | +0,72 % | 144 predicciones filtradas |
| **Órbitas 12 · F, modelo entero** | **40,24 %** | **−1,83 % / +0,14 %** | 2.048 sin filtrar |

Los pesos de F están entre los 22 archivos no recuperados.

---

## 5. Potencia estadística: el 2 % no es medible con estas muestras

Calculada desde las pérdidas reales de F frente a GPTQ:

| | Semiancho con 8 ventanas | Ventanas para ±1 punto | Predicciones |
|---|---|---:|---:|
| Lote A | ±5,16 puntos | 213 | 27.264 |
| Lote B | ±2,86 puntos | 66 | 8.448 |

Mi propio bootstrap pareado (20.000 réplicas, solo contra GPTQ, sin corrección de simultaneidad) da para F un límite superior del 95 % de **+2,44 %** en A y **+2,34 %** en B. Con la corrección simultánea que aplica el propio informe sube a +4,15 % y +3,47 %. **F cumple el 2 % en el punto estimado pero no estadísticamente**, y eso es lo que el informe ya decía.

En la rama WL27, «5 aciertos perdidos y 5 ganados» da una prueba de McNemar exacta con **p = 1,000**: no distingue nada. Un acierto sobre 144 son 0,69 puntos y el ruido es diez veces mayor.

---

## 6. Interacciones AI: qué mide de verdad

- Banco congelado de **3.205 preguntas** (2.000 de 2WikiMultiHopQA y 1.205 de HotpotQA), **3.713.627 tokens** de contexto completo.
- **Todas las cifras de ahorro son tokens de prompt.** No hay ni una sola medición de tokens de salida sobre el banco, pese a que el objetivo comercial se enuncia sobre el coste total.

   > **Corrección (23-12-2026).** Era cierto en los paquetes. La campaña local sí mide la salida: 73.338 tokens frente a 75.321 en 3.205 preguntas. Tampoco es ya cierto que el piloto de 3 preguntas sea lo único generativo.

- **La métrica publicada no son aciertos**, es cobertura de la evidencia anotada. Lo único generativo de toda la rama es un piloto de **3 preguntas** de sí/no, en el que el contexto completo falla una de las tres.
- Las políticas honestas rondan el 59–60 % de ahorro conservando evidencia en ≥3.165 de 3.205 preguntas. El 74,37 % de `bm25_docs` destruye la evidencia en 2.394 de 3.205.
- **Cobrar la segunda llamada rompe el objetivo**: B baja a 58,15 %, E a 59,17 %, K a 58,80 %, L a 58,80 %. Solo F (61,53 %) e I (62,30 %) lo mantienen, y son las que más preguntas pierden.
- **Ninguna regla honesta logra cero pérdidas al 60 %**: 48 fallos con modelo lineal, 54 con árbol. El único «cero pérdidas en 50 de 50 particiones» es un oráculo.
- El «óptimo» de `oracle.csv` usa las etiquetas del conjunto de prueba y no modela si el modelo acierta. El propio código lo rotula como no desplegable. Dentro de esa familia de 166 planes, **más del 75 % de ahorro es inalcanzable** incluso con oráculo.
- **Defecto no declarado**: la política B usa regla 3 en 2Wiki y regla 20 en HotpotQA, elegido a posteriori. En las 2.000 preguntas de 2Wiki **B es idéntica a A**; toda su ventaja sale de un umbral distinto aplicado solo al 38 % del banco.
- Nada se envió nunca al superordenador: no hay identificadores de trabajo, ni registros de salida, ni recibos.

---

## 7. WeightLab 13, 14 y 15: fracasos bien documentados

Parten de **Qwen2.5-7B-Instruct-GPTQ-Int4**, no de los pesos originales, así que acumulan el error de la primera cuantización. Referencia GPTQ con su mismo lector: PPL 69,832 sobre 96 predicciones.

| Variante | Bits/peso | PPL | Veces la referencia |
|---|---:|---:|---:|
| GPTQ, referencia | 5,857 | 69,832 | 1,0 |
| sparse, el mejor | 2,4400 | 36.871,95 | **×528** |
| iter | 2,4400 | 111.687,50 | ×1.599 |
| uniform | 2,2507 | 11.295.661,86 | ×161.754 |

Descomposición del fallo: con solo la cabeza a 2 bits, ×6,28; con solo el cuerpo comprimido, ×420,4; con ambos, ×528. **El cuerpo es el problema dominante.**

### La cifra de «3,2 bits con menos del 2 %» no existe

- **La cifra de bits no aparece en ningún archivo de los tres paquetes.** Los presupuestos reales van de 2,2507 a 2,4890 bits. Lo más parecido a 3,2 es el coste de 3,125 bits de una *porción* del formato, nunca un presupuesto global.
- El «menos del 2 %» es exclusivamente el **+1,27 %** de la configuración `teacher768`, que **mantiene el cuerpo en GPTQ-Int4 intacto**. Es literalmente una ablación de la capa de salida, y el propio LEEME lo dice dos veces: «su tamaño no debe atribuirse al modelo comprimido» y «no satisface el presupuesto global de 2,5 bits».
- Ese +1,27 % es además ruido: dos de las cuatro ventanas lo superan (+6,86 % y +2,41 %) sobre 96 predicciones, el punto se escoge de un barrido evaluado en la misma prueba, y 1.536 columnas «mejoran» un 1,96 % a la cabeza FP16 completa, lo que es imposible salvo por varianza.
- Y cuesta **233.570.304 bytes en FP16**. Al comprimir ese parche a 3 bits, la perplejidad sube de 70,72 a 109,72, es decir **+57,12 %**.

La corrección que hizo WL21 era correcta, y se queda corta: no es solo que la cifra fuese una ablación de la cabeza, es que la cifra de bits tampoco existía.

### Dos resultados metodológicos que sí valen

- **Los cosenos de representación no predicen la perplejidad.** En WL14, `local48` sube el coseno del bloque 27 de 0,2255 a 0,3069 y aun así su perplejidad es 4,8 veces peor que la base.
- **Los controles triviales igualan o ganan a lo aprendido.** En WL13 un control de 144 columnas al azar da 11.539 frente a 11.450 de la selección «informada» (0,8 % de diferencia), y un vector medio constante gana a las dos con 7.011. En WL15 el control fijo gana a la variante `multi`. Cualquier mejora futura debe medirse contra estos controles.
- **Retrato limpio de sobreajuste**: con 48 muestras de calibración, la energía del residuo pasa del 99,998 % en calibración al 64,1 % en prueba, y `local48` se degrada por un factor 886 entre calibración y prueba nueva.

### Cosas que conviene arreglar en los documentos

- Los tres paquetes llevan el mismo LEEME raíz, titulado «WeightLab 12», con MD5 idéntico.
- Contradicción sin resolver en WL14: `stats.txt` dice «calibration and test shared ids 16» y `verify.txt` dice «Shared eight-token sequences 0». El LEEME solo cita la segunda.
- Queda ambiguo qué pesos generaron las 3 respuestas del piloto de Interacciones. Si salieron de un candidato recomprimido en lugar del GPTQ de referencia, el piloto no vale como evidencia.
- Hay un token corrupto en el README de LXVIII donde debería ir el nombre de un entorno.

---

## 8. Estado del equipo

> **Aviso (23-12-2026).** **Foto antigua.** El disco, los programas instalados y el estado de la campaña han cambiado desde que se escribió.

- Quedan **4,6 GB libres**. Los pipelines de 7B piden entre 18 y 24 GB según sus propios README.
- No hay llama.cpp instalado, así que la comparación con IQ3 no se puede hacer hoy.

   > **Corrección (23-12-2026).** Llama.cpp se instaló después (sección 34).

- Hay 3,58 GB duplicados dentro de la entrega (la biblioteca y una copia de la campaña), pero borrarlos rompería su manifiesto.
- La campaña local sigue en marcha sobre Qwen2.5-0.5B.

---

## 9. WeightLab 6 a 12: la rama de paquetes

Se recalcularon unas 90 tasas de bits y unos 70 porcentajes. **No hay ni un solo error de cálculo.** Todo lo que sigue son problemas de marco, de selección de muestra y de presentación.

### 9.1 El único resultado que cumple el objetivo de 3 bits

**Level3, sobre Pythia-70M**, es el único punto de toda la serie que satisface el criterio completo, intervalo superior incluido:

| | Valor |
|---|---|
| Tamaño | 26.405.968 bytes = **2,999544 bits/peso** |
| Degradación | **+1,02 %**, intervalo [0,48 %; **1,58 %**] |
| Predicciones | **16.128** en dos muestras sin solapamiento |
| Tokens raros (880 etiquetas) | solo **+3,01 %** |
| Acierto | 25,60 % frente a 25,68 % del control |
| LAMBADA | +0,70 % [−1,62; +3,07], 63 aciertos frente a 61 |
| Reducción frente al control protegido | 23,5 % |

Los matices importan: es un modelo de 70 millones de parámetros, el corpus ya se había explorado, y la cifra de bits **no incluye el tokenizador**. Con él serían 3,05 bits. La versión autónoma equivalente da +1,33 % con intervalo hasta **2,26 %**, y en otra muestra +1,2451 % con intervalo hasta **2,04 %**. **El resultado vive justo en el umbral y cambia de lado según la muestra.**

### 9.2 La contabilidad de bits cambia de convención sin avisar

Dos convenciones conviven, a veces en la misma tabla: unas filas cuentan solo los pesos y otras el archivo autónomo con tokenizador y configuración. El delta es exactamente **441.815 bytes** en Pythia-70M.

Consecuencia concreta: el candidato C124, publicado a **2,49945 bits**, pasa a **2,54963 bits** con su tokenizador. Es decir, **incumple el objetivo de 2,5**. Está declarado en el texto, pero la tabla principal mezcla las dos convenciones en cuatro filas sin marcarlo.

### 9.3 Tres problemas de selección de muestra

**El titular de WL7 depende de incluir material histórico.** Con el grupo ya usado en investigación previa, +2,0295 %. Sin él, **+2,2814 %**, por encima incluso del límite relajado de 2,2 % que ese mismo paquete se había concedido.

**WL9 publicó la peor tercera parte.** Para el mismo artefacto de Qwen-1,5B y las mismas pérdidas, WL9 informa +91,60 % usando «cada tercera ventana». Los tres cortes posibles dan:

| Subconjunto | PPL candidato | PPL referencia | Δ |
|---|---:|---:|---:|
| Completo, 24 ventanas (lo que publicó WL7) | 39,400 | 22,646 | **+73,98 %** |
| El tercio que usó WL9 | 45,164 | 23,572 | **+91,60 %** |
| Otro tercio | 31,879 | 20,197 | +57,84 % |
| Otro tercio | 42,481 | 24,396 | +74,13 % |

La elección estaba prefijada, así que no hay trampa, pero WL9 nunca menciona que el conjunto completo diera +73,98 %. Quien compare los dos paquetes concluirá que el modelo empeoró.

**Las perplejidades absolutas no son comparables entre paquetes aunque el artefacto sea idéntico.** La misma referencia de Pythia-1B da 28,674 en WL6, 30,297 en WL7, 40,136 en WL8 y 47,657 en WL9. Un rango de **1,66 veces** por cambiar las ventanas.

### 9.4 El optimizador perfecto empeora el modelo

Es el hallazgo más importante de esta rama. Al mejorar la divergencia de calibración, el diagnóstico externo se degrada de forma monótona:

| Variante de Pythia-70M | WikiText | **LAMBADA** | Aciertos |
|---|---:|---:|---:|
| Control de 4 bits | 0 % | 0 % | 33 |
| Base comprimida | +8,39 % | **+10,02 %** | 28 |
| Con ajuste conjunto | +8,88 % | **+15,18 %** | 26 |
| **Con la asignación certificada como óptima** | +8,35 % | **+19,93 %** | 25 |

La asignación que se demuestra matemáticamente óptima para la divergencia de calibración es **la peor de las tres** en la prueba externa. El informe cita solo la última cifra, sin el contraste.

Esto se confirma por tres vías independientes: reducir la divergencia un 37 % da +0,045 % en texto nuevo (indistinguible de cero); resolver el problema exactamente da −0,031 %; y la vía más elaborada, con términos cruzados de Fisher, **pierde** frente a la heurística simple.

### 9.5 Un contraejemplo dentro del propio material

En el bloque 1 de Qwen-7B, midiendo error de reconstrucción:

| Método | Bits | Error |
|---|---:|---:|
| GPTQ mixto | **2,40625** | **0,1622** |
| E8 mixto de WeightLab | 2,4576 | 0,2480 |

**Menos bits y un 35 % menos de error, a favor de GPTQ.** Y en ese mismo bloque la referencia E8 de 4 bits (error 0,1060) pierde contra GPTQ local de 4 bits (0,0628). Eso socava la premisa, repetida de WL6 a WL9, de que el E8 local es «el control más exigente disponible». El informe no lo comenta.

### 9.6 Lo que sí está demostrado matemáticamente

**El certificado de optimalidad de WL7** es el resultado más fuerte de toda la serie: entre **2¹⁵⁰ asignaciones posibles**, el mínimo global es único y vale 0,10019969549 nats. Se verificó con 350 exclusiones estrictas, aritmética de redondeo dirigido, un verificador que no resuelve el problema sino que solo comprueba la prueba, y una prueba negativa que efectivamente rechaza una tabla alterada.

Su alcance es estrecho y los autores lo dicen: vale para las tablas guardadas, con los estados congelados, un menú de coste constante y un modelo de 70 millones. **No dice nada sobre la perplejidad en texto nuevo.** Y, como muestra el apartado anterior, el óptimo certificado empeora la prueba externa.

> **Corrección (23-12-2026).** Son 25 aciertos frente a 26 y 28, de 512, sin intervalo. No se puede decir que empeore; la sección 49 lo deja en «casi igual». Vale también para las otras menciones de esta sección y para la tabla de 22.3.

**El «margen de mejora» de WL6** es una cota inferior válida sobre un problema real de 10⁵⁰ combinaciones: como mucho quedaban 0,007542 nats por ganar, afinado después a 0,002152. Para situarlo: 0,007542 nats son un 0,757 % de perplejidad, el criterio del proyecto son 0,019803 nats, y la brecha real que habría que cerrar era de 0,0636 nats. **El margen certificado es un orden de magnitud menor que el problema.**

La conclusión operativa que sacaron los autores, dejar de buscar mejores combinaciones dentro de ese catálogo, está plenamente justificada por sus propios datos.

**Una pieza infrautilizada:** el anexo de teoría de WL7 describe correctamente la única vía formal para pasar de calibración a texto nuevo, con una cota de Hoeffding sobre candidatos fijados de antemano. **Ningún paquete la instancia con números.** Todos los intervalos publicados son bootstrap descriptivo sobre ventanas del mismo corpus.

### 9.7 Resultados negativos limpios, que ahorran trabajo futuro

- Las permutaciones de símbolos E8 que conservan suma, norma y frecuencias **no funcionan**: +0,194 % en prueba, intervalo que incluye el cero, 2 de 8 ventanas mejoradas. Y habían mejorado en desarrollo.
- La corrección de rango bajo por capas en Qwen-0,5B **empeora hasta en desarrollo**: 57,90 → 76,79.
- La receta de corrección por correlación solo es estable con un paso 50 veces menor que el inicial: con paso 1,0 la perplejidad de desarrollo es **478.912**.
- Hay **cuatro casos** de variantes que ganan en desarrollo y pierden en prueba, en cuatro paquetes distintos. Ninguno se agrega ni se comenta en conjunto.

### 9.8 La mayor ganancia real de la serie

La corrección `trust` sobre Qwen2.5-1,5B: **−10,818 %** [−12,41; −9,13], con solo 2.951.366 bytes de corrección, un 0,0153 de bit. Confirmada sobre el conjunto completo de 24 ventanas. Aun así, el modelo sigue a +58,47 % de la referencia de 4 bits.

### 9.9 Dónde falla la meta del 7B

| Modelo | Mejor marca a ~2,5 bits |
|---|---:|
| Pythia-70M | +6,56 % |
| Pythia-1B (a 2,69 bits) | +26,02 % |
| Qwen2.5-1,5B | +58,47 % |
| Pythia-410M (a 2,71 bits) | +188,09 % |
| SmolLM2-360M | +218,86 % |
| **Qwen2.5-7B** | **+52.700 %** |

**La meta declarada del proyecto, un 7B completo a 3 bits con menos del 2 %, nunca se puso a prueba en esta rama.** El único 7B con perplejidad parte de un GPTQ ya cuantizado, usa 96 predicciones y falla por un factor 528. El otro contacto con 7B no calcula perplejidad: mide 8 matrices de 2 de los 28 bloques, y en uno de ellos con entradas sustitutivas.

### 9.10 Dos experimentos comparten el número 7

`WeightLab_7` (2,749745 bits, +2,0295 %) y `WeightLab_7_Investigacion` (2,49953 bits, +8,35 %) son ensayos distintos con el mismo número. Los nombres de archivo no lo distinguen.

---

## 10. La línea temprana: WL2 a WL5 y las ramas laterales

Aquí está, en un paquete casi olvidado, el dato que más condiciona todo el proyecto.

### 10.1 El códec propio pierde contra llama.cpp en las seis matrices

> **Corrección (23-12-2026).** Este es un cuantizador antiguo. La comparación con el códec actual está en las secciones 31 y 57.

El paquete `WeightLab_CPU_4bit` compara el cuantizador propio con los formatos de llama.cpp sobre las mismas seis proyecciones de Pythia-70M, midiendo error de reconstrucción de pesos:

> **Corrección (23-12-2026).** Lo medido no es el error de los pesos, sino el de la salida de cada capa con entradas reales. Vale para todo este apartado y para la tabla de 22.3.

| Capa | WeightLab (4,501 bits) | Q4_K (4,5 bits) | Diferencia |
|---|---:|---:|---:|
| 0 | 5,2348 % | **3,7701 %** | +38,8 % |
| 1 | 6,2452 % | **5,3329 %** | +17,1 % |
| 2 | 5,0422 % | **4,0335 %** | +25,0 % |
| 3 | 8,1666 % | **6,5208 %** | +25,2 % |
| 4 | 7,7795 % | **6,1205 %** | +27,1 % |
| 5 | 6,7590 % | **5,3935 %** | +25,3 % |

**Un 26,4 % más de error de media, con más bits, y perdiendo en las seis.** Es la única comparación de todo el histórico contra una implementación externa seria, y sale mal. Eso significa que la «mejor referencia local de 4 bits» sobre la que se apoyan WL2 a WL5 es débil frente a lo que cualquiera puede instalar.

Y hay un detalle esperanzador en el mismo archivo: **ajustar las escalas por regresión ridge sobre un cuantizador externo** baja el error de la capa 0 a **2,97 %**, por debajo de Q4_K. La idea del proyecto aplicada al códec ajeno funciona mejor que el códec propio.

### 10.2 Reducir el error de los pesos no mejora el modelo

En ese mismo paquete, con las seis proyecciones sustituidas en el modelo:

| Variante | Error de pesos | Perplejidad |
|---|---:|---:|
| IQ4_NL | 5,52 % | **32,891** |
| IQ4_NL con escalas ajustadas | 4,31 % | **32,923** |

**El error baja un 22 % y la perplejidad empeora ligeramente.** Es la refutación empírica directa del criterio que estructura WL3, WL4 y WL5, que reparten los bits minimizando precisamente esa distorsión de pesos. El propio anexo de teoría ya avisaba: «no hay demostración de que la pérdida neuronal siga esa curva».

> **Corrección (23-12-2026).** La diferencia de perplejidad es +0,10 % [−0,77; +1,00] en 8 ventanas, y 5 de 8 mejoran. No refuta nada: el error baja y no se detecta un cambio de perplejidad.

Con esto van **tres** sustitutos de calidad desmentidos en el mismo proyecto: el error de pesos, la divergencia de calibración y los cosenos de representación.

### 10.3 La palanca del vocabulario se agota con el tamaño

Una cuenta exacta de WL3 que conviene tener presente: en Pythia-410M, **el núcleo de 4 bits intacto ya consume 2,785 bits por parámetro** frente a un tope de 2,5. Faltan 21 millones de bytes aunque el vocabulario fuese gratis.

Y la razón es estructural. Las dos tablas de vocabulario son:

| Modelo | Parámetros en el vocabulario |
|---|---:|
| Pythia-70M | 73,1 % |
| Pythia-160M | 47,6 % |
| Pythia-410M | 25,4 % |
| **Qwen2.5-7B** | **14,3 %** |

Toda la línea de «comprimir el vocabulario» rinde muchísimo en los modelos pequeños donde se desarrolló y casi nada en el 7B que es el objetivo. Esto explica por qué los buenos resultados viven en Pythia-70M y no suben de escala.

### 10.4 Una línea base probablemente rota

En WL2, las variantes sin protección dan pérdidas de 13,04, 19,47, 37,56, 44,68, 45,53 y 47,24 nats. Pero **la pérdida de un predictor que reparte la probabilidad por igual entre las 50.304 clases es 10,826 nats**. Todas la superan, varias por un factor de cuatro.

Un modelo peor que el azar uniforme no es un modelo mal cuantizado: está emitiendo valores enormes en los tokens equivocados. Hay más indicios: una variante tiene acierto exactamente 0,0 %, y otras dos tienen **exactamente el mismo acierto, 118 de 2048**, pese a formatos distintos y perplejidades que se diferencian en un factor enorme.

Como la única diferencia entre la variante protegida y la no protegida es una línea de código, **la conclusión de que «proteger la dirección dominante es indispensable» descansa en una base que casi seguro tiene un fallo de reconstrucción**. Conviene reejecutarla antes de volver a citarla. El efecto sí está bien medido en WL4 sobre el mismo códec, donde proteger cuesta menos bytes que no proteger y evita una perplejidad de 1.289,8 frente a 110,1.

### 10.5 La referencia cambia tres veces y con ella el veredicto

Medido como exceso sobre FP16 en los mismos tokens:

| Paquete | Referencia de 4 bits usada | Exceso sobre FP16 |
|---|---|---:|
| WL2 | NF4 local | +24,52 % |
| WL3 | GPTQ local / NF4 local | +17,5 % a +26,6 % |
| WL4 y WL5 | E8 con protección | **+6,81 %** |

Contra la referencia floja, el candidato de WL4 queda a +2,43 % y parece casi logrado. Contra la fuerte queda a **+12,15 %**, con el intervalo entero por encima del umbral. Y el paquete de llama.cpp demuestra que ni siquiera la fuerte es el techo. **Ninguna de las cifras «cerca del 2 %» de los primeros paquetes sobrevive al cambio de control.**

### 10.6 Lo que sí sobrevive de esta línea

- **Reordenar el vocabulario por frecuencia antes de repartir los bits.** −9,985 % de perplejidad en Pythia-70M y **−34,776 %** en 160M, con coste de bytes casi nulo y control bien construido. Es un efecto grande con intervalos lejos de cero.
- **El ajuste discreto de las claves de atención**, que el propio autor señala como su mejor resultado: **−14,428 %** de perplejidad frente al redondeo simple a 2 bits, demostrado matemáticamente y verificado por enumeración exhaustiva en 150 casos con discrepancia de 4,4·10⁻¹⁶. Ocupa 2,2857 bits por elemento de clave. Matiz: solo 384 etiquetas y las capas se eligieron sobre datos de diagnóstico.
- **Compresión entrópica sin pérdida de INT4**, con el contexto derivado de las escalas ya almacenadas: de 4,1016 a **3,3757 bits** en GPT-2 y de 4,0969 a **3,4935** en Pythia-70M, con reconstrucción exacta comprobada bloque a bloque y un control de permutación que da ganancia cero en las 72 filas. Es el resultado más limpio del proyecto porque no depende de ninguna elección posterior. Matiz honesto: el grueso viene de codificar entrópicamente, no de condicionar por contexto, que solo aporta medio punto.
- **La cola del vocabulario concentra el daño**: los 186 tokens de frecuencia menor o igual a 5 son el 9,08 % de la muestra y explican el **71,4 %** del aumento de pérdida. Dice exactamente dónde gastar los bits.
- **El producto matriz-vector con tablas**, de 3,3 a 4,3 veces más rápido que el denso en FP32, con error de 10⁻⁸.

### 10.7 Vías cerradas con evidencia

No conviene volver a invertir en ellas sin cambiar el planteamiento: el fondo aditivo común entre capas (predecir una capa con las otras da más error que predecir cero), el corte tensorial de Schmidt (nunca supera a la descomposición ordinaria), la factorización de Kronecker de rango 16 (58 a 90 % de error), la corrección de sesgo por grupos de vocabulario (la divergencia baja un 34 % y la perplejidad no se mueve), las correcciones multiescala (la mejor iguala a un simple sesgo plano por canal, con diferencia de −0,00016 %), la corrección de rango bajo en la proyección final (el signo útil se invierte entre dos modelos de la misma familia y el óptimo queda en el borde de la rejilla), el ajuste de temperatura (0,09 %) y la ruta de ejecución fusionada (46 veces más lenta que la matriz densa residente).

### 10.8 Un apunte sobre la contabilidad

En el ensayo de Qwen2.5-0.5B de WL4, el tamaño declarado **incluye el tokenizador**: 2,48025 bits. Sin él serían **2,36637**. No está mal hecho, pero es otra convención distinta, y ya van varias.

---

## 11. La réplica local en el Mac

### 11.1 El resultado, recalculado desde las pérdidas por ventana

Cuatro variantes del mismo Pythia-70M, 63 ventanas y 8.064 tokens:

| Variante | Papel | Bits/peso | Perplejidad | vs el mejor control |
|---|---|---:|---:|---:|
| safe | control local | 3,920722 | **114,8542** | — |
| g4 | control local, GPTQ archivado | 3,851914 | 128,2738 | +11,68 % |
| v4c | candidato | 2,499337 | 128,8119 | +12,15 % |
| **negative** | candidato | 2,493972 | **121,9790** | **+6,20 %** |

El intervalo de la mejor cifra es [4,86 %; 7,59 %]: **el incumplimiento es sólido, no es ruido.** Los propios archivos lo declaran con un campo explícito que dice que el objetivo no está certificado.

Y hay un detalle que importa: **el control `g4`, con menos bits, es mucho peor que `safe`**. El único «cumple» que aparece en los archivos es v4c contra g4, y no significa nada, porque empatar con un control malo no es un resultado. La propia campaña lo corrige eligiendo safe como mejor control, pero deja anotado que esa elección es retrospectiva.

### 11.2 La paridad entre CPU y GPU: el criterio está mal elegido

Los informes dicen que la paridad numérica **no está acreditada**. Al mirarlo de cerca:

| | safe | negative |
|---|---:|---:|
| Tokens que superan el límite por token | **19 de 8.064** | **21 de 8.064** |
| Predicciones que discrepan | 4 de 8.064 | **0 de 8.064** |
| Diferencia de perplejidad | +0,00098 % | −0,00029 % |

El criterio es un máximo de error por token. **El máximo de una distribución de redondeo crece con el número de muestras**, así que el mismo código que pasa con 32 tokens falla con 8.064 sin que nada haya empeorado. Y se ve: en la ventana corta el máximo es 2,4·10⁻³ y pasa; en 63 ventanas es 1,1·10⁻², y falla, con el mismo código y los mismos pesos.

El efecto agregado sobre lo que de verdad importa es de **±0,001 % de perplejidad**, frente a un objetivo del 2 %: dos mil veces menor que la magnitud en disputa. **El fallo es de certificación, no de resultado.**

Hay además un hallazgo útil para el futuro: midiendo en doble precisión, **la GPU está más cerca de la verdad que la CPU en precisión simple**. El error de la GPU frente a float64 es 3,4 veces menor que el de la CPU. El umbral estaba fijado al mismo orden que el ruido de la propia referencia, así que era inalcanzable por construcción.

También quedan descartadas las miles de advertencias de cálculo que llenan los registros: se reprodujeron con una matriz sintética cuyo resultado es exacto, error 0,0. **Son avisos espurios de la biblioteca de álgebra de Apple**, no cálculos corruptos.

Una deuda menor: la tolerancia se relajó de 1·10⁻⁴ a 2·10⁻⁴ después de un fallo. La justificación es sólida y está documentada, pero la versión estricta no se conservó, mientras que sí se conservaron otras dos.

### 11.3 Un validador que sí vale la pena conservar

`campaign_metrics.py` no es un comprobador de formato, es un auditor de contabilidad serio:

- Recorre el árbol real de archivos, **rechaza enlaces simbólicos** y aborta si encuentra un archivo no declarado o falta uno de los declarados.
- Detecta archivos modificados durante el propio hasheo.
- Evalúa el umbral de bits **en aritmética entera**, sin error de coma flotante, y el de calidad con decimales exactos.
- **Rechaza claves duplicadas en el JSON**, que es la forma clásica de colar dos valores y que el validador lea el segundo.
- Si se le dan las pérdidas por token, **recalcula la perplejidad** y exige que coincida.
- En la rama de contexto, impide el truco de no contar las llamadas del selector.

Sus puntos ciegos están declarados y son exactamente los tres que importan: el recuento de parámetros, los tensores que queden fuera del directorio declarado, y **si el control de 4 bits es justo**. Los 17 tests pasan.

Aviso práctico: `validate_delivery.py` **no valida ciencia y además escribe** en varios sitios, incluida la carpeta de trabajo. No conviene ejecutarlo en una revisión de solo lectura.

### 11.4 La auditoría del propio proyecto ya había refutado WL13

El paquete WL21 contiene la refutación con números recalculados del archivo original: la perplejidad del modelo completo de WL13 era **36.871,95** frente a 69,832 de la referencia. El 1,27 % correspondía a la ablación de la cabeza. Mérito del proyecto: se corrigió a sí mismo.

Esa misma auditoría hace algo metodológicamente serio con WL19: **descontamina el conjunto de prueba** eliminando las ventanas que comparten cualquier secuencia de ocho tokens con la calibración, y mide la estabilidad de la selección. Resultado: con dos particiones distintas de desarrollo **se eligen variantes distintas**, y solo el 27,27 % de las ventanas quedan dentro del 2 %.

### 11.5 Leonardo: cero

Certificado SSH válido, DNS resuelto, y el puerto 22 **inalcanzable en los cuatro nodos de acceso**. Cero conexiones, cero trabajos enviados, cero horas de GPU consumidas. Es un bloqueo de red, no un problema de credenciales.

### 11.6 Dos documentos que confunden

- `local_package_search.md`, de la 1:35, afirma que no se encontró ningún paquete en el equipo. El inventario de las 1:51 lista 32. La búsqueda se hizo antes de que llegaran los archivos, pero **el documento no lleva ninguna marca de caducidad** y su última frase, que no se pudo auditar nada, es hoy rotundamente falsa.
- Un manifiesto registra como originales dos archivos que se modificaron legítimamente para funcionar en ARM, sin señalarlo. Quien lo verifique verá dos fallos sin saber si son sabotaje o un cambio legítimo.

---

## 12. El encargo original frente a lo entregado

La entrega conserva el texto literal del encargo. Comparado con él, la cobertura es esta:

| Pedido | Preparado | Cobertura |
|---|---|---|
| 17 presupuestos de bits (de 8 a 1,5) | 3,5 · 3,25 · 3 · 2,75 · 2,5 | **5 de 17** |
| 12 implementaciones competidoras | AWQ y GPTQ, y solo si hay checkpoints locales | **2 de 12** |
| 13 conjuntos de validación | WikiText-2 | **1 de 13** |
| 3 familias de modelos en prioridad inmediata | 3 configuradas, 0 descargadas | 0 ejecutadas |
| Programa C, optimización conjunta («especialmente importante») | carpeta con un README de 280 bytes | **no empezado** |
| Programa D, investigación fundamental | carpeta con un README de 248 bytes | **no empezado** |
| Evaluación comercial: latencia, energía, coste por respuesta | nada medido | **no empezado** |
| Propiedad industrial | nada contrastado | **no empezado** |
| Identificadores de Slurm, lo primero que pediste | **cero trabajos, cero identificadores** | — |

Cuatro de los diez directorios entregables contienen un único archivo de entre 197 y 280 bytes que dice, en esencia, «pendiente». Son honestos: ninguno inventa nada. Pero son el 40 % de los entregables convertidos en nota.

### 12.1 La cifra que pediste verificar expresamente no significa lo que parece

El encargo decía: «Reproduce específicamente las mejoras comunicadas de WL21 frente a WL19 del 6,23 % a 3 bits y del 5,44 % a 4 bits. Comprueba si se trasladan al modelo completo.»

**Se reprodujo, y da 6,2271 % y 5,4389 %.** Pero esas cifras son **la reducción del error cuadrático de un codificador sobre 8.192 grupos de ruido gaussiano sintético**, con los mismos bytes. No es perplejidad, no hay modelo, no hay nada de 7B.

Y la segunda parte de tu pregunta, si se traslada al modelo completo, **no se ha comprobado y no se puede comprobar con lo que hay en el disco**. Es, con diferencia, lo más importante que corregir: esa cifra se ha venido citando como si fuese una mejora de calidad.

### 12.2 La biblioteca: el 68 % de las entradas, el 13 % del volumen

| | |
|---|---|
| Entradas vistas en la biblioteca | 68 |
| Descargadas | **46** (35 ZIP y 11 documentos) |
| Pendientes | **22**, todas ZIP de pesos |
| Bytes recuperados | 1.346.119.345 |
| Tamaño declarado en la nube | 10,48 GB |

Se recuperó el código fuente, los resultados archivados y los hashes de las 22 versiones. **Lo que falta son los pesos**, unos 9,1 GB. Eso bloquea reproducir el histórico bit a bit, no avanzar hacia el objetivo, porque los pesos que de verdad harían falta (Qwen 7B y 14B, Mistral 7B en BF16, unos 59,3 GB) nunca estuvieron en la biblioteca.

La causa de que la recuperación se parase es mecánica: hacían falta ~10 GB libres, la auditoría de limpieza buscó espacio con un criterio tan prudente que **no encontró un solo byte liberable**, y los 715 MB de instaladores que sí detectó se dejaron estar por precaución.

### 12.3 Una selección posterior al resultado

En la réplica de Pythia-70M, la variante elegida de antemano (`chosen`) da **+3,43 %**. La que se informa, `negative`, da **+2,99 %**. Quedarse con la segunda es elegir después de ver el resultado. Y aun así **tampoco cumple el 2 %**, y el control con el que se compara tiene 3,92 bits, no 4.

### 12.4 Lo que sí se hizo, y se hizo bien

- **Integridad impecable**: 171 de 171 archivos de la entrega, 123 de 123 del paquete de Interacciones, 111 de 111 de los manifiestos internos, 32 de 32 CRC de los ZIP. **Ni una discrepancia.**
- **Se encontraron y corrigieron defectos reales del código heredado**: una llamada a un método que no existe en siete archivos (los scripts directamente no arrancaban), rutas de otro sistema en ocho, imports ausentes en nueve, y un script que sobrescribía en silencio resultados históricos.
- **Se desarmaron dos lanzadores automáticos** que habrían enviado 97 tareas tras pilotos que solo probaban el contexto completo.
- **El controlador de recursos es la mejor pieza de la entrega**: 53 comprobaciones, diseño que bloquea ante cualquier dato desconocido, impide gastar sin saldo conocido, usar una foto de cuota de más de 15 minutos, superar el techo de 8 GPU, reenviar un trabajo, o liberar presupuesto sin evidencia de que todas las tareas terminaron.
- **Los 36 contrastes sobre pesos reales de Qwen** están verificados: 1.572.864 pesos con SHA-256 comprobado antes de leerlos, y el −50,54 % de reducción de error frente al cuantizador escalar a 2 bits coincide con cuatro decimales.
- **No hay ni una sola cifra inventada.** Cada número recalculable coincide. Y no hay ninguna afirmación comercial o de patente sin respaldo: las dos carpetas correspondientes contienen negaciones explícitas.

### 12.5 Tres grietas que conviene mirar antes de gastar nada

1. **El bloqueo de concurrencia del controlador de recursos nunca se ha probado bajo contención real.** Es la única defensa contra que las dos campañas reserven a la vez y se pasen del techo de 8 GPU, y las ocho pruebas corren en un solo proceso.
2. **El descodificador levanta banderas de excepción de coma flotante en todas las decodificaciones**. Aquí es casi seguro benigno, pero en otro compilador y otra biblioteca de álgebra habría que volver a mirarlo antes de gastar tres mil horas de GPU.
3. **Un archivo de propiedad industrial existe dentro de un paquete histórico** y la carpeta dedicada a eso no lo menciona siquiera.

---

## 13. Interacciones: ni fracaso ni victoria, sino rotación de aciertos

**Corrijo aquí una lectura mía anterior que era demasiado generosa.** Emparejando pregunta a pregunta, verificado por mí sobre los registros:

| | Preguntas | Aciertos del contexto completo | Aciertos de la política | **Conservados** | Perdidos | Ganados |
|---|---:|---:|---:|---:|---:|---:|
| **E** | 3.205 | 116 | 123 | **46 (39,7 %)** | **70** | 77 |
| **B** | 1.562 | 57 | 55 | **19 (33,3 %)** | **38** | 36 |

El total sube, pero **E solo conserva 46 de los 116 aciertos originales**. Pierde 70 y gana 77 distintos. B conserva 19 de 57.

Eso cambia por completo la lectura. El contraste de McNemar da p = 0,62, es decir **el saldo neto no es significativo**, y el F1 sí mejora de forma clara (de 0,1348 a 0,1723, un 27,8 % relativo). Pero para un producto que promete la misma calidad a menor coste, **perder el 60 % de las respuestas que antes salían bien y acertar otras distintas no es la misma calidad**. Es otra distribución de aciertos con el mismo recuento.

> **Corrección (23-12-2026).** 56 de las 70 pérdidas contienen la respuesta: es formato, no información perdida. El análisis está hecho en la sección 23.

Así que el criterio de «cero regresiones individuales» no es una pedantería: está midiendo algo real, la rotación. Lo que sí es cierto es que el informe local no lo expresa así, sino como «pierde al menos un acierto», y que en 19 de las 22 políticas esa frase se apoya en una sola pregunta de un piloto de ocho.

### Qué hay que separar para entender el problema

Parte de esas 70 pérdidas son artefactos de la métrica. El caso que dispara el fracaso en los pilotos es siempre el mismo:

| | Respuesta | Acierto exacto | F1 |
|---|---|---:|---:|
| Contexto completo | `Bulldog Drummond's Bride` | 1 | 1,00 |
| Con contexto comprimido | `Bulldog Drummond's Bride was released first, released in 1939.` | **0** | 0,50 |

El contexto comprimido contiene la respuesta y el modelo la dice bien; se penaliza por añadir cuatro palabras. Otro caso: responde `Valdosta, Georgia` donde se esperaba `Valdosta`.

> **Corrección (23-12-2026).** Son seis palabras, no cuatro; así cuadra el F1 de 0,50.

**Lo que hay que medir es qué parte de las 70 pérdidas es formato y qué parte es evidencia que falta.** Los registros guardan las respuestas, así que se puede hacer sin volver a ejecutar nada. Mientras no se separe, no se sabe si el problema es el selector o el evaluador.

Dos avisos adicionales:

- **19 de las 22 políticas solo tienen 8 preguntas medidas.** No están evaluadas.
- **El ahorro de salida es negativo**: las políticas comprimidas generan más tokens de respuesta, −2,70 % en E. El informe solo publica la columna combinada, donde queda tapado.
- **Hay dos definiciones de ahorro conviviendo**: 60,60 % contando el contexto tokenizado y **59,12 %** contando el prompt real. El umbral del 60 % se cruza o no según cuál se use.

## 14. Los controles externos no comparan lo que parece

Reconstruido byte a byte desde los manifiestos:

| | GPTQ-Int4 | AWQ |
|---|---:|---:|
| Bits por parámetro publicados | 7,4389 | **11,8316** |
| Perplejidad en las mismas 6.144 posiciones | 20,567 | 20,528 |

Los 4,39 bits de diferencia entre ambos **no son un método mejor ni peor: son un tensor duplicado**. El repositorio de AWQ guarda la tabla de salida además de la de entrada, siendo idénticas, 272.269.312 bytes de más. Descontándolo, **los dos tienen exactamente la misma tasa real en la parte cuantizada: 4,160 y 4,161 bits.**

Y hay algo más de fondo: **ninguno de los dos cuantiza la tabla de entrada**, que en este modelo es el **27,6 % de los parámetros**, guardada en 16 bits. WeightLab sí la cuantiza. La comparación normalizada por partes:

| | WeightLab a 2,5 bits | GPTQ | AWQ |
|---|---:|---:|---:|
| Tabla de entrada | **2,147 bits** | 16,000 | 16,000 (duplicada) |
| Resto de capas | **2,377 bits** | 4,161 | 4,160 |
| Perplejidad | 77,45 | 20,57 | 20,53 |

La cifra defendible no es «2,5 frente a 7,44», que compara cuantizar o no cuantizar el 27,6 % del modelo. Es **2,377 frente a 4,161 bits en la parte comparable, un factor 1,75**. Ahorro real y medido. El precio: la perplejidad se multiplica por 3,77.

**Y un dato que recontextualiza todo el objetivo:** en este modelo de 0,5B, GPTQ y AWQ oficiales **ya degradan un +20,4 % y un +20,3 %** frente al original. Ningún método de 4 bits cumple el «menos del 2 %» aquí. **Ese umbral solo tiene sentido a escala de 7B o mayor.**

> **Corrección (23-12-2026).** (1) GPTQ es +20,5 %, no +20,4 %. (2) Aquí solo se midieron dos métodos. Después, compn4 dio +1,49 % [0,99; 1,97] en los textos en inglés y +4,54 % de media en tres idiomas, comprimiendo solo capas internas. No está probado que el umbral del 2 % «solo tenga sentido» en un 7B.

---

## 15. El barrido local: qué aporta cada mecanismo

La campaña se detuvo a las 4:34 con 82 de 167 pruebas de desarrollo y **ninguna de las 8 reservadas**.

| Presupuesto | Completas | Mejor máscara | Perplejidad | Veces el original |
|---:|---:|---:|---:|---:|
| 2,50 bits | 32/32 | 15 | 77,45 | 4,54 |
| 2,75 bits | 32/32 | 31 | 46,50 | 2,73 |
| 3,00 bits | 17/32 | 15 | **35,16** | 2,06 |
| 3,25 · 3,50 · 4,00 · 4,25 | **0** | — | — | — |

**Falta justo lo que haría falta: los presupuestos de 4 y 4,25 bits. Sin ellos la métrica del objetivo ni siquiera se puede calcular.**

> **Corrección (23-12-2026).** Ya se calculó: +276,69 % (sección 54).

Efectos marginales de cada mecanismo, emparejando cada máscara con su gemela:

| Mecanismo | A 2,5 bits | A 2,75 bits | Lectura |
|---|---|---|---|
| **trellis** | factor ≈1.000 | ≈1.000 | Es la diferencia entre un modelo y ruido |
| **diag** | 0,33 · mejora 8 de 8 | 0,43 · 8 de 8 | El segundo mecanismo clave, unánime |
| **protect** | 0,59 · 7 de 8 | 0,62 · 8 de 8 | Aporta, y más cuanto menos presupuesto |
| **residual** | 0,70 · 6 de 8 | 0,78 · 8 de 8 | Aporta modestamente, por 0,02 bits |
| **sensitivity** | 0,96 · 5 de 8 | 0,96 · 5 de 8 | **Indistinguible de ruido** |

Corrijo lo que dije antes con datos parciales: `diag` y `protect` **sí aportan**, y mucho, cuando se mide dentro de las máscaras que llevan el trellis activado. Lo que no aporta nada es `sensitivity`, que además cuesta cuatro pasadas de retropropagación por ensayo.

**Un defecto de diseño importante:** la bandera `trellis` no activa un mecanismo, activa tres a la vez (rotación de Hadamard, libro de códigos gaussiano y codificación en trellis), y al apagarla se cae a una cuantización escalar ingenua. Así que el factorial no mide «cuánto aporta el trellis», mide «cuantizador bueno contra cuantizador malo». **48 de las 82 pruebas completadas no aportan información útil.**

---

## 16. La prueba de recarga: lo mejor demostrado, con un matiz

El contenedor comprimido **es autosuficiente y se puede releer**: se reconstruye desde sus propios bytes, sin los pesos originales, con su índice completo y sin registros huérfanos, y reproduce la verosimilitud con **error exactamente 0,0**. Es el resultado mejor demostrado de toda la línea.

El matiz: el primer intento **falló los tres modelos**, con errores de 0,002 a 0,006 contra un umbral de 0,001, y no aparece en el informe. La reparación consistió en reescribir el descodificador para que replicase **el orden exacto de operaciones en coma flotante** del codificador. Eso convierte el 0,0 en tautológico: ya no es una comprobación cruzada independiente, aunque los errores originales eran numéricamente inocuos, entre el 0,07 % y el 0,23 % de la verosimilitud.

Y «32 de 32 respuestas generadas» solo significa que el proceso no se cayó. A 2,5 bits, los aciertos exactos del modelo recargado son **0 de 32**.

---

## 17. Órbitas 8 a 12: los anexos

> **Aviso (23-12-2026).** **Leer con las secciones 28, 51, 57 y 61**, que corrigen varias conclusiones de esta: el reparto de Órbitas 11, el coste del vocabulario y la comparación de cabezas.

48 documentos de teoría, certificados, protocolos y enmiendas. **No hay ningún error aritmético**: las sumas cuadran al byte, las conversiones al sexto decimal y los ocho ejemplos numéricos de los anexos son exactos. Lo que hay son problemas de encuadre.

### 17.1 Ya teníais una cabeza mejor que la de WL27, y es del día anterior

Órbitas 11 midió el coste de comprimir **solo la tabla de salida**, sobre 1.024 predicciones sin filtrar:

| Cabeza comprimida | Bytes | Bits/peso | Ahorro sobre el checkpoint GPTQ | Coste en perplejidad | Muestra |
|---|---:|---:|---:|---:|---|
| **Órbitas 11 · E8** | **239.371.582** | **3,514** | **15,26 %** | **+1,0045 %** | 1.024 sin filtrar |
| WL27 · calibrada para GPTQ | 366.189.136 | 5,375 | 12,98 % | +0,72 % | 144 filtradas |

> **Corrección (23-12-2026).** El +1,0045 % se midió con el resto del modelo en 16 bits, y el +0,72 % de WL27 sobre GPTQ: no son la misma prueba. Sobre cuerpos comprimidos propios, Órbitas 11 da entre +1,00 y +1,28 %. El +0,72 % tampoco era demasiado optimista: el examen grande en inglés dio +0,41 % [0,35; 0,47] (sección 61).

La cabeza de Órbitas 11 es **126,8 MB más pequeña** (un 34,6 % menos), ahorra **más** sobre el checkpoint, y su coste se midió en una muestra diez veces mayor y sin el filtro de vocabulario. Que el coste publicado sea 1,00 % en vez de 0,72 % puede deberse enteramente a que la muestra de WL27 es optimista en un factor 1,6 a 2.

Y Órbitas 11 también tiene medida la tabla de **entrada** a 2,375 bits. Aplicando las dos al checkpoint GPTQ: **3,988 bits por parámetro, un 31,90 % de ahorro**, en lugar del 12,98 %.

> **Corrección (23-12-2026).** Es solo tamaño calculado. Nadie midió la calidad de esa combinación.

**Conclusión práctica: antes de replicar el 13 %, conviene comparar las dos cabezas en el mismo banco.** Es posible que el resultado comercial más defendible ya existiera y se haya pasado por alto.

### 17.2 Órbitas 12 nunca bajó de 3,09 bits

> **Corrección (23-12-2026).** El modelo completo más pequeño puntuado en Órbitas 12 tiene 3,483 bits (sección 28).

El suelo de su menú es 2.938.255.623 bytes = **3,08656 bits por parámetro**. Es decir, **Órbitas 12 no evaluó en ningún momento una configuración por debajo de 3,09 bits**, mientras que Órbitas 8, 9 y 10 trabajaban a 2,5. Los resultados de unos y otros no son comparables, y ningún anexo lo dice.

Lo grave es lo que sale al comparar a igualdad de bytes:

| Mismo modelo, mismo corpus, mismas 8 ventanas, mismos controles | Bytes | PPL | vs GPTQ |
|---|---:|---:|---:|
| Órbitas 11, candidato de 3,5 bits | 3.331.671.316 | 22,9307 | **+9,61 %** |
| Órbitas 12, variante F | 3.331.827.443 | 20,5374 | **−1,83 %** |

**Un 10,4 % de diferencia de perplejidad con 156 KB de diferencia de tamaño.** Cambió el menú de opciones por franja, no solo el criterio de reparto. Así que una parte indeterminada del «progreso» de F es cambio de menú. Sin reconciliar eso, la cifra de F no se puede leer como avance del método.

> **Corrección (23-12-2026).** Resuelto en la sección 28: el 85 % del salto viene del menú de formatos.

### 17.3 El criterio de reparto ordena la perplejidad al revés

Esto es demoledor. Comparando el error local reservado de cada vía con su perplejidad real:

| Vía | Error local | Puesto por error local | Puesto por perplejidad |
|---|---:|---:|---:|
| P | 3.067.505.698 | **1.º, el mejor** | **5.º, el peor** |
| S | 3.068.685.579 | 2.º | 4.º |
| G | 3.101.941.306 | 3.º | 3.º |
| C | 3.158.017.973 | 4.º | 2.º |
| F | 3.336.898.360 | **5.º, el peor** | **1.º, el mejor** |

La correlación de rangos es **exactamente −1**. La vía que mejor optimiza su propio criterio es la que peor funciona. Eso invalida de hecho la justificación de dos de las cinco vías, y con ella buena parte del aparato teórico, porque **todo el reparto se decide con ese error local**.

> **Corrección (23-12-2026).** Solo es −1 en el lote A. En el B es −0,6 y con los dos juntos −0,9, con cinco puntos y casi todas las diferencias dentro del ruido. «Invalida» es excesivo; vale también para la tabla de 22.3.

Es, literalmente, el contraejemplo que los propios anexos de Órbitas 9 y 10 habían demostrado dos días antes.

### 17.4 La hipótesis de cancelación entre capas es falsa

> **Corrección (23-12-2026).** Lo falso es que el error conserve su dirección. La compensación entre bloques sí existe y es débil: 24 de 27 fronteras (secciones 36 y 52).

Medida sobre 2.191 franjas de un 7B real:

| | Valor |
|---|---|
| Coseno mediano entre la dirección antigua y la nueva | **0,0199** |
| Franjas con coseno por encima de 0,95 | **14 de 2.191** |
| Error direccional relativo mediano | **141 %** |
| Certificados de signo obtenidos | **1 de 2.191** |

La hipótesis de que el error conserva su dirección, que sostiene toda la línea de cancelación entre bloques, **es falsa casi en todas partes**. El orden sí se conserva razonablemente (correlación de 0,85), pero la magnitud no.

### 17.5 Una variante mejor que la elegida, sin explotar

En el contraste factorial de Órbitas 12, la variante que solo asciende el bloque 27:

| | Bytes | PPL lote A | PPL lote B |
|---|---:|---:|---:|
| G, el plan nominal | 3.331.830.491 | 20,7206 | 19,5613 |
| **Solo bloque 27** | **3.318.013.210** | **20,6762** | **19,5575** |

**Domina a G en los dos lotes con 13,8 MB menos.** Es el único punto de todo el histórico donde una ablación gana al plan en las dos muestras, y no se promovió a candidato ni se le calcularon márgenes.

> **Corrección (23-12-2026).** Las diferencias son de 0,2 % y 0,02 % en 8 ventanas por lote. Lo medido es que ocupa menos y no se detecta pérdida.

Y además el criterio de beneficio por byte de G **invierte el orden real** de los dos únicos bloques en que se puso a prueba: predecía que el bloque 23 aportaba más que el 27, y el 23 resulta perjudicial en los dos lotes.

### 17.6 La curva de Órbitas 11 no es monótona

Los conjuntos de ascensos están anidados, así que más presupuesto incluye estrictamente al anterior. Y aun así:

- 2,9 bits → 24,2586 · **3,0 bits → 24,2642** (peor, con 95 KB más)
- 3,4 bits → 22,7738 · **3,5 bits → 22,9307** · 3,6 bits → 22,8171

El protocolo lo anticipaba, pero es la prueba más directa de que el criterio de asignación **no está correlacionado con la perplejidad a esta resolución**, y de que el «mínimo» de la rejilla es en buena parte ruido.

> **Corrección (23-12-2026).** No prueba nada sobre criterios: Órbitas 11 usaba un orden fijo, no un criterio de calidad (sección 28.2).

### 17.7 Dos márgenes que no son lo que parecen

De las cinco vías que «cumplen el 2 %»:

| Vía | Margen en el lote A | Al quitar una ventana, ¿sigue cumpliendo? |
|---|---:|---:|
| F | 0,02136 nats | 8 de 8 |
| C | 0,02001 nats | — |
| G | 0,01248 nats | — |
| S | 0,00298 nats | **4 de 8** |
| **P** | **0,00091 nats** | **3 de 8** |

El margen de P es el 4,6 % del umbral. Decir «las cinco pasan» es cierto y materialmente engañoso para S y P.

### 17.8 El colapso multilingüe, que nadie volvió a medir

| Modelo y prueba | Control de 4 bits | A 2,5 bits |
|---|---:|---:|
| Pythia-70M, Universal Dependencies | 40,649 | **126.768** |
| Qwen2.5-0.5B, Universal Dependencies | 28,938 | **232,941 (+704,96 %)** |

A 2,5 bits el daño fuera del inglés no es marginal, es de tres órdenes de magnitud. La protección UTF-8 lo mitiga mucho (−11,50 % en Pythia-1B) pero no lo salva. **Órbitas 10, 11 y 12 no volvieron a medir en otro idioma.** El único punto del histórico donde se evaluó fuera del inglés es justo donde la compresión agresiva falla.

> **Corrección (23-12-2026).** Tres órdenes de magnitud es en Pythia-70M (3.119 veces). En Qwen 0,5B son 8 veces.

### 17.9 Lo que sí sobrevive de Órbitas

- **La contabilidad de los controles oficiales**, verificada con igualdad exacta en 101.957.632 pesos contra un cálculo independiente. Es el resultado más limpio del proyecto y justifica toda la premisa metodológica.
- **Comprimir las tablas de vocabulario sale casi gratis y el coste está en el cuerpo.** Confirmado por dos vías: la cabeza sola cuesta +1,00 %, el cuerpo solo +38,2 %.

   > **Corrección (23-12-2026).** No se sostiene en general. En el 0,5B la tabla cuesta +14,6 % a 3 bits y +4,6 % a 4 con reparto uniforme; en el 7B, una salida sencilla de 4 bits cuesta +3,33 % en inglés. Puede salir barato con bastantes bits, calibración o buen reparto (secciones 51, 57 y 61).

- **El certificado de que ninguna mezcla de las cinco salidas alcanza el 2 %**, determinista, con aritmética entera y validado contra 200 mezclas aleatorias sintéticas. Cierra una vía sin probar miles de ajustes.
- **El radio de redistribución de ventanas**, con verificación cruzada por programación lineal. Da una jerarquía utilizable: solo F y C tienen margen que no se desvanece.
- **La ley del exponente 2, en su rango estrecho**: para saltos de 0,94 bits desde 3 bits, exponente mediano 2,0329 y error del 2,285 % en 2.191 franjas de un 7B real. Fuera de ese rango se rompe (error del 35 %).
- **El aparato de reproducibilidad**: replays físicos con diferencias de 4·10⁻⁸ nats y 256 de 256 predicciones idénticas.

---

## 18. Los antecedentes citados: todos existen

Se verificaron uno a uno **123 identificadores de arXiv y 76 patentes**. **Los 199 existen.** Incluidos los 59 con prefijos de 2026, que podrían haber parecido inventados.

Más aún: las descripciones son **inusualmente fieles**. En las 35 citas que sostienen conclusiones, no hay ni una tergiversación. Y en los pocos casos con sesgo, **el sesgo va en contra del autor**: hay párrafos que dicen que una fórmula propia «ya está incluida exactamente en una publicación» o que «la identidad por sí sola tiene escaso valor como reivindicación».

### 18.1 Lo que falta, y lo que más daño hace

**El antecedente más dañino para la línea del vocabulario no está citado**: la práctica consolidada de llama.cpp y GGUF, donde las tablas de entrada y salida se guardan con más anchura que el cuerpo, con opciones explícitas para ello, documentado públicamente desde 2023. Para cualquier reivindicación del tipo «dar más bits a la tabla de entrada o de salida» eso es anterioridad directa y de dominio público. En todo el expediente hay una sola mención de GGUF.

Falta también el fondo clásico de codificación, que es justo el que usaría un examinador: la asignación de bits con catálogo finito de cuantizadores y barrido lagrangiano (Shoham y Gersho, 1988), la cuantización vectorial con restricción de entropía (Chou, Lookabaugh y Gray, 1989), el trellis sobre fuentes sin memoria (Marcellin y Fischer, 1990), el softmax adaptativo por frecuencia, y SqueezeLLM, que ya asigna bits por información de Fisher y protege unas pocas filas.

**Y el trabajo más avanzado, WL19 a 22, es el único sin anexo de propiedad industrial.** Justo el que usa trellis con Hadamard aleatorizada, que es lo que más se parece a QTIP.

### 18.2 Qué tendría alguna opción de ser nuevo

Según esta revisión, solo tres cosas, y ninguna con efecto técnico demostrado todavía:

1. **La protección de filas del vocabulario según el estado UTF-8 del token, con direccionalidad.** Es lo único cuyo criterio de selección no aparece publicado: la literatura clasifica esos tokens y asigna precisión desigual por frecuencia, pero no enlaza ambas cosas. Reserva seria: posiblemente nuevo, **difícilmente no obvio** para quien lea dos artículos juntos.
2. **La cota sobre el exceso de divergencia de la cabeza respecto al óptimo de un catálogo finito, con el presupuesto medido en bytes realmente emitidos.** Margen estrecho: Shoham y Gersho ya dan el esquema.
3. **El ajuste conjunto de dos ganancias con los códigos congelados y reescritura in situ**, que no cambia ni un byte del archivo y admite reversión por canal. Tiene sabor a efecto técnico.

Todo lo demás, retículas, mezcla de bits, compensación de error, correcciones de rango bajo, asignación por Fisher, ordenación de canales y centrado de la cabeza, **es anterior, y varias cosas tienen patente concedida o solicitud viva de NVIDIA, Google, Qualcomm, ARM o NXP**.

**La recomendación repetida de no solicitar patente todavía se sostiene, y está bien razonada.**

---

## 19. El estado del arte: dónde está de verdad el listón

Esta es la sección que más cambia el marco del proyecto.

### 19.1 Vuestro mejor punto ya está ocupado

| Artefacto | Bits/parámetro del archivo completo |
|---|---:|
| **Órbitas 12 · F** | **3,4999950** |
| **IQ3_XS de Qwen2.5-7B-Instruct** | **3,5152** |
| **QTIP oficial «3 bits» de Llama-2-7B** | **3,5129** |

El checkpoint oficial de QTIP etiquetado como «3 bits» pesa **3,51 bits por parámetro en disco**, y el IQ3_XS de vuestro propio modelo pesa **3,5152**. Es decir: vuestro mejor resultado está en el **mismo punto de tamaño que un formato de consumo** que cualquiera descarga en diez minutos, con una diferencia del 0,43 %.

Eso no invalida el trabajo. Significa que **el rival no es GPTQ, es IQ3_XS**.

### 19.2 El control que usáis no es un control de 4 bits

GPTQ-Int4 está a **5,8568 bits por parámetro**, verificado al byte. No es un control fuerte de 4 bits: es un control de 5,86 bits mal etiquetado. **Batirlo con holgura no demuestra nada frente a IQ3.**

### 19.3 La cifra concreta que hay que batir

Sobre Qwen2.5-Coder-7B-Instruct, que comparte arquitectura y vocabulario:

| Formato | Bits/parámetro | Degradación frente al original |
|---|---:|---:|
| IQ3_XXS | 3,2717 | +5,67 % |
| **IQ3_XS** | **3,5152** | **+2,86 %** |
| IQ3_S | 3,6758 | +2,63 % |
| **IQ3_M** | **3,7544** | **+2,34 %** |
| IQ4_XS | 4,4314 | +0,94 % |

**Objetivo mínimo defendible a 3,50 bits: menos de +2,3 % frente al original**, con WikiText-2 entero. Igualaría a IQ3_M siendo un 7 % más pequeño.

**Objetivo que sería noticia: menos de +1,0 %.** Dejaría a 3,50 bits un resultado mejor que el IQ4_XS de consumo a 4,43 bits: un ahorro real del 21 % con la calidad del 4 bits.

A 3,0 bits el rival es IQ3_XXS con +5,67 %. Bajar del 2 % ahí sería **una mejora de tres veces sobre el mejor formato de consumo**, sin precedente publicado en este modelo.

### 19.4 Para este modelo en concreto hay un hueco real

Nadie ha publicado perplejidad de QTIP, QuIP#, AQLM ni EXL3 **para Qwen2.5-7B-Instruct**. Lo único que existe:

| Método | Bits del cuerpo | PPL a contexto 4096 | Frente al original (6,85) |
|---|---:|---:|---:|
| VPTQ v8-k65536-256 | 3,259 | **7,3104** | **+6,7 %** |
| FlexRound con LFQ, 3 bits | 3 | 7,58 | +10,7 % |

El hueco a 3,5 bits totales es real y es vuestra oportunidad. Pero quien lo ocupa de facto es IQ3_XS.

### 19.5 Dos lotes de 1.024 predicciones no pueden medir un 2 %

| Tokens | Error típico de la perplejidad |
|---:|---:|
| 1.024 | **±8,8 %** |
| 2.048 | ±6,2 % |
| WikiText-2 entero | ±0,57 % |

Que los dos lotes de F den **−1,83 % y +0,14 %**, con signos opuestos, es la firma del ruido dominante. La lectura defendible es «indistinguible de GPTQ dentro del error», que ya es respetable, pero hay que enunciarlo así. llama.cpp evalúa el corpus entero y **aun así publica barras de ±0,6 %**.

### 19.6 Qué se considera una comparación honesta

- **WikiText-2 completo**, ventanas sin solapar, contexto declarado. La ventana deslizante baja la perplejidad: el mismo modelo da 19,64 independiente y 16,53 deslizante.
- **C4 como segundo corpus**, para detectar sobreajuste a la calibración.
- **MMLU, GSM8K y HumanEval**, obligatorios de facto en un Instruct. Son donde la cuantización rompe primero.
- **Divergencia y acuerdo con el original**, que es lo que prefiere la comunidad porque la perplejidad es poco sensible.
- **Velocidad y kernels.** Sin kernel no se compite con IQ3 en la práctica.
- **Declarar bytes y recuento de parámetros**, y dar las dos cifras, cuerpo y total.

---

## 20. WeightLab 19 a 22: el códec nuevo mejora algo ya superado

### 20.1 La contradicción, medida cara a cara

Compilando los tres códecs sobre los mismos 8.192 grupos, con bytes idénticos:

| | Reducción de error a 3 bits | A 4 bits |
|---|---:|---:|
| **tc21, el «códec nuevo» de WL21** | **6,23 %** | **5,44 %** |
| **El códec que WL20 ya tenía desplegado** | **33,75 %** | **42,77 %** |

**El códec de WL21 es un 41 % peor que el que WL20 ya usaba.** Confirmado también sobre pesos reales de Qwen: −32,19 % y −40,67 %.

El README de WL21 es coherente, porque dice que no pudo auditar WL20 por falta de disco. Pero su titular **mide una mejora sobre una línea base ya obsoleta**. Y el corolario acota su valor: WL20 llevó ese códec un 33 % mejor a una ejecución completa de 7B y se quedó en **+3,97 %**. Una mejora del 6 % en error de pesos no cierra esa brecha.

Además, la mayor parte de la ganancia de WL20 viene del libro de códigos gaussiano, no del refinado de escala. Y el refinado de escala es justo lo que WL21 presenta como aportación.

### 20.2 El sesgo de vocabulario también contamina la selección

No solo las 144 históricas están filtradas: **el conjunto de desarrollo y el de calibración también**, con identificador máximo 24.554. La muestra adicional llega a **91.883**.

Es decir: **la temperatura y la variante ganadora se eligen sobre posiciones filtradas y se aplican a una muestra que no lo está.** Selección y evaluación no vienen de la misma distribución.

### 20.3 Lo que de verdad dicen WL19 y WL20

| | Bits/parámetro | Resultado |
|---|---:|---|
| WL19, variante elegida | 3,497 | **+15,11 %** sobre el mejor control de 4 bits |
| WL20, variante elegida | 3,498 | **+3,97 %** sobre el control justo |

> **Corrección (23-12-2026).** El intervalo de WL20 es [−0,15; +8,46]. A su favor, mejora a AWQ un 9,0 % [4,1; 13,8].

Ninguno baja de 3,5 bits: el 37,1 % de los parámetros va a 4,125 bits.

> **Corrección (23-12-2026).** La tabla pone 3,497 y 3,498: ninguno baja de 3,49.

**El dato más importante está en WL20**: su informe inicial decía que el candidato era un 6 % **mejor** que el control, porque ese control estaba mal calibrado. Con el control justo pasa de «−6 %» a **«+3,97 %»**. El documento lo dice, pero **la cifra del informe inicial no debe citarse nunca sin el veredicto final**.

Y la prueba definitiva de que la muestra no resuelve el 2 %: **el control de 4 bits sale un 2,27 % mejor que el modelo original sin cuantizar.** Comprimir no puede mejorar un modelo. Es ruido.

> **Corrección (23-12-2026).** No es una ley: en una muestra concreta la perplejidad puede bajar. El 2,27 % es solo de la muestra histórica de 144; en la adicional la diferencia es −0,07 %.

### 20.4 Potencia estadística, calculada

En las 22 ventanas de WL20 la semianchura del intervalo es **4,39 puntos, 2,17 veces el umbral**. Harían falta unas **103 ventanas, 2.482 posiciones**, para una semianchura de 2 puntos.

### 20.5 WL22: qué es real y qué es plan

**Real:** las 18 configuraciones de integridad del códec, los 36 contrastes sobre 1.572.864 pesos reales de Qwen con SHA verificado, y la réplica de Pythia-70M.

**Solo plan:** todo lo demás, con pruebas objetivas: el lanzador aborta si no encuentra el gestor de colas, no existe carpeta de registros, no hay un solo identificador de trabajo, no hay ningún archivo de resultados.

**En la réplica de Pythia hay otra selección posterior**: la variante nominalmente elegida da **+3,43 %**, la que se informa da +2,99 %. Mismos bytes, misma prueba. Y solo **2 de 8 ventanas** quedan dentro del 2 %.

**Lo bueno del diseño de WL22** es claramente superior a WL19 y WL20: evaluación final de 32.768 posiciones **sin filtro de identificadores**, temperatura aplicada por igual a candidatos y controles, contabilidad que cuenta todo, y corrección de Bonferroni exigiendo la cota superior. **Ese es el protocolo que debió usarse desde el principio.**

---

## 21. El plan concreto para comparar con IQ3

### 21.1 Lo que cuesta cada cosa

| | Espacio |
|---|---:|
| Instalar llama.cpp con binarios precompilados | **11 a 17 MB** |
| Descargar un IQ3 del 7B | 3,12 a 3,33 GB |
| Comparación completa en 7B | **17,6 GB** |
| Comparación completa en 1,5B por fases | **3,68 GB** |

**No hace falta compilar nada**, y el componente de Metal que falta en este Mac tampoco hace falta: el build por defecto empotra los shaders y los compila en ejecución.

Con 4,4 GB libres se puede descargar **un** IQ3 del 7B y medirlo **contra nada**.

### 21.2 La recomendación

**Hacer la comparación completa y honesta en Qwen2.5-1,5B ahora**, que cabe en 3,68 GB por fases, y dejar el 7B para cuando haya unos 32 GB libres o un disco externo.

No en 0,5B: ahí los embeddings son el 27 % del modelo y lo contaminan todo. Se nota en que su cuantización a 2 bits y su IQ3_XS **pesan exactamente lo mismo**. En 0,5B no se mide el régimen de 3 bits.

### 21.3 El punto que hay que resolver antes de gastar un byte

| Formato | GB | Bits/parámetro |
|---|---:|---:|
| GPTQ-Int4 | 5,60 | 5,88 |
| **Q5_K_M** | **5,44** | **5,72** |
| IQ4_XS | 4,22 | 4,43 |
| **IQ3_M** | **3,57** | **3,75** |
| IQ3_XS | 3,35 | 3,52 |

O vuestro artefacto baja a 3,3 GB y el rival es IQ3_M, **o se queda en 5,6 GB y el rival es Q5_K_M**, no un IQ3. Comparar 5,6 GB contra 3,57 GB no es «a igualdad de tamaño».

### 21.4 Cómo hacer la comparación válida

**No comparar dos números de perplejidad de dos motores distintos.** Eso mezcla tokenizador, ventanas, qué posiciones se puntúan y aritmética.

Lo correcto: **dequantizar el IQ3 y evaluarlo con vuestro propio script**, sobre las mismas ventanas y los mismos tokens. La librería de llama.cpp implementa la dequantización de los tipos que IQ3_M mezcla.

Y antes de nada, **calibrar los dos motores con un modelo idéntico sin cuantizar**. Si concuerdan dentro del 0,3 %, el arnés es válido. Sin ese paso no hay forma de saber si lo que se mide es el método o el motor.

Detalle fácil de pasar por alto: llama.cpp puntúa **solo la segunda mitad de cada ventana**. Con ventana de 512 son **255 objetivos**, no 512. Quien puntúe los 511 posibles mide otra cosa.

---

## 22. Síntesis

> **Aviso (23-12-2026).** **Síntesis superada en parte.** Conclusiones vigentes: WL28 mejora a Q5_K calibrado en seis idiomas y empeora fuera de ellos (66); a 4 bits el códec gana a un GPTQ propio reforzado (70); frente a EXL3 no ganamos (71); WL27 no acelera (61); un 7B a 3 bits se probó y no cumple. De los pasos de 22.4 están hechos el 4 (sección 23) y el 5 (sección 28).

### 22.1 Lo que de verdad tenéis

**Ningún número está inventado.** Se recalcularon cientos de cifras desde los datos guardados, en los 22 paquetes, y coinciden hasta el último decimal publicado. La contabilidad de bytes cuadra al byte. Las 123 citas de arXiv y las 76 patentes existen y están descritas con fidelidad, y donde hay sesgo va en contra del autor. Los resultados desfavorables se conservan en vez de enterrarse. **Eso es poco común y es un activo real.**

Lo que sobrevive como resultado:

| Resultado | Alcance |
|---|---|
| **La contabilidad de los controles oficiales** | GPTQ a 5,857 bits y AWQ a 5,852, verificado con igualdad exacta en 101.957.632 pesos. Justifica toda la premisa del proyecto |
| **Comprimir el vocabulario sale casi gratis; el coste está en el cuerpo** | La cabeza sola cuesta +1,00 %, el cuerpo solo +38,2 %. Confirmado por dos vías |
| **El contenedor comprimido se relee** | Tres payloads reconstruidos desde sus propios bytes con error exactamente 0,0 |
| **El trellis es el mecanismo decisivo** | Sin él, perplejidades de 10³ a 10⁶; con él, de 35 a 596 |
| **Reordenar el vocabulario por frecuencia** | −9,99 % y −34,78 % de perplejidad a coste de bytes casi nulo |
| **El ajuste discreto de claves de atención** | −14,43 %, demostrado y verificado por enumeración exhaustiva |
| **Compresión entrópica sin pérdida de INT4** | De 4,10 a 3,38 bits con reconstrucción exacta |
| **Los certificados de optimalidad** | Correctos y verificables; cierran vías sin probar miles de ajustes |
| **La ley del exponente 2 en su rango estrecho** | Exponente 2,0329 con error del 2,3 % en 2.191 franjas de un 7B real |

> **Corrección (23-12-2026).** (1) **Vocabulario:** no sale «casi gratis»; depende de los bits, la calibración y el reparto (secciones 51, 57 y 61). (2) **Trellis:** no está demostrado que sea el mecanismo decisivo. Ese interruptor cambia tres cosas a la vez y las pruebas posteriores no ven que ninguna domine (secciones 31 y 70.2).

### 22.2 Lo que no se sostiene

| Afirmación | Qué pasa de verdad |
|---|---|
| «3,2 bits con menos del 2 %» | **La cifra de bits no existe en ningún archivo.** El «<2 %» es una ablación con el cuerpo intacto |
| «WL21 mejora un 6,23 %» | Es error de un códec sobre ruido gaussiano, **y el códec que mejora ya estaba superado por cinco veces** |
| «13 % de ahorro con +0,72 %» | Aritmética exacta, pero medido en una muestra optimista en un factor 1,6 a 2, **y Órbitas 11 ya tenía una cabeza mejor** |
| «2,5 bits alcanzados» | En tamaño sí. En calidad, entre +6,2 % y +52.700 % según el modelo |
| «Las cinco vías cumplen el 2 %» | Dos de ellas con márgenes de 0,003 y 0,0009 nats, y caen al quitar una ventana |
| «Interacciones ahorra sin perder» | Conserva **46 de 116** aciertos. El saldo neto es neutro, la rotación es enorme |
| El objetivo del proyecto | **Nunca se puso a prueba un 7B a 3 bits con un control justo.** El único 7B con control justo está a 3,5 bits y da +3,97 % |

> **Corrección (23-12-2026).** (1) **WL27:** el examen grande en inglés dio +0,41 % [0,35; 0,47], menos que el +0,72 %: el factor 1,6 a 2 no se confirma. Que la cabeza de Órbitas 11 sea mejor no está demostrado, porque nunca se compararon. (2) **Interacciones:** 46 de 116 es con coincidencia exacta; contando si contiene la respuesta, conserva 825 de 968. (3) **7B a 3 bits:** sí se probó y no cumple: Órbitas 11 dio +16,0 % frente al GPTQ oficial. A 3,498 bits, WL20 da +3,97 % [−0,15; +8,46].

### 22.3 Los tres criterios desmentidos

Esto es lo más valioso que ha producido el proyecto, y es un resultado negativo:

| Criterio usado para repartir bits | Qué pasó al optimizarlo |
|---|---|
| Error de reconstrucción de los pesos | Baja un 22 % y la perplejidad **empeora** |
| Divergencia de calibración | Baja un 37 % y da +0,045 % en texto nuevo; el óptimo global certificado **empeora la prueba externa** |
| Cosenos de representación | Suben y la perplejidad empeora 4,8 veces |
| El error local por vía (Órbitas 12) | Correlación de rangos **exactamente −1** con la perplejidad |

**Los cuatro criterios sobre los que se construyó el reparto de bits no predicen la calidad final.** Medido de forma independiente cuatro veces, en cuatro paquetes distintos.

> **Corrección (23-12-2026).** La evidencia no llega a «no predicen». En la sección 57 el error ordena casi igual que la perplejidad. Lo correcto es que ninguno de los cuatro garantiza la calidad final.

### 22.4 Lo que yo haría, por orden

1. **Comparar las dos cabezas en el mismo banco.** La de Órbitas 11 ahorra un 15,26 % frente al 12,98 % de WL27, con 126 MB menos, y su coste se midió sin filtro de vocabulario. Es barato de hacer y puede cambiar cuál es vuestro producto.
2. **Rehacer la evaluación con el protocolo de WL22**, que ya está escrito: 32.768 posiciones sin filtro, temperatura igual para candidatos y controles, Bonferroni sobre la cota superior. Todas las cifras del histórico están medidas con protocolos que no resuelven un 2 %.
3. **Cambiar el control.** GPTQ a 5,86 bits no es un control de 4 bits. Medir contra el original y contra IQ3_XS, que está a 0,43 % del tamaño de vuestro mejor punto.
4. **Separar formato de evidencia en Interacciones.** De las 70 pérdidas, cuánto es el evaluador y cuánto es información que falta. Los registros ya lo permiten sin volver a ejecutar nada.
5. **Reconciliar Órbitas 11 con Órbitas 12.** Mismos bytes, 10,4 % de diferencia. Sin eso, F no es interpretable como avance.
6. **Promover la variante que gana con 13,8 MB menos** y retirar o acompañar siempre las dos vías cuyos márgenes son de milésimas.
7. **Resolver el disco antes que nada.** Hacen falta unos 32 GB para el 7B. Mientras tanto, la comparación con IQ3 en 1,5B es honesta y deja el arnés listo.
8. **Volver a medir fuera del inglés.** Es el único sitio donde la compresión agresiva falla por tres órdenes de magnitud, y Órbitas 10, 11 y 12 no lo volvieron a mirar.

### 22.5 Lo que no hay que hacer

- **No citar el 6,23 % de WL21** como mejora de calidad: es error de pesos sobre ruido sintético, y sobre una base obsoleta.
- **No citar el informe inicial de WL20** sin su veredicto final: cambian el signo.
- **No volver a citar «3,2 bits con <2 %»**: no existe.
- **No reejecutar la línea base sin protección de WL2** sin revisarla antes: casi seguro tiene un fallo de reconstrucción, porque es peor que el azar uniforme.
- **No solicitar patente todavía.** La recomendación repetida en los anexos es correcta y está bien razonada. Y falta incorporar la anterioridad más dañina, que es la práctica pública de GGUF con las tablas de vocabulario.

---

## 23. Interacciones: la métrica estaba tapando el resultado

Separando las 70 pérdidas de la política E una por una, comparando la respuesta generada con la respuesta de referencia:

| Causa de la pérdida | Casos | % |
|---|---:|---:|
| **Formato: dice la respuesta correcta y añade texto** | **56** | **80,0 %** |
| Fallo real: respuesta sin relación | 11 | 15,7 % |
| Parcial: solapamiento sin contener la respuesta | 3 | 4,3 % |

Tres ejemplos de los 56:

| Esperado | Respondió |
|---|---|
| `Kind Hearts and Coronets` | `The Skindles hotel appears in the film Kind Hearts and Coronets.` |
| `Howard University Hospital` | `Howard University Hospital is known for serving the African American community...` |
| `November 10, 2017` | `The song "...Ready for It?" is from Taylor Swift's album "Reputation" and was released on...` |

**Cuatro de cada cinco «pérdidas» son el evaluador, no el selector.** Y en el otro sentido, de las 77 ganancias, 41 son fallos reales del contexto completo y 29 son casos en que el contexto completo también acertaba pero el formato lo penalizaba.

### 23.1 El resultado con una métrica que no castiga el formato

| Métrica | Contexto completo | Política E | Diferencia |
|---|---:|---:|---:|
| Coincidencia exacta | 116 | 123 | +7 |
| **Contiene la respuesta correcta** | **968** | **1.334** | **+366** |
| F1 medio | 0,1348 | 0,1723 | +0,0375 |
| Tokens de entrada | 3.806.530 | 1.556.151 | **−59,12 %** |
| Tokens de salida | 73.338 | 75.321 | +2,70 % |

Emparejado: conserva **825 de 968** aciertos, el **85,2 %**, pierde 143 y gana 509. McNemar da **p < 0,0001 a favor de E**.

La coincidencia exacta solo captura 116 de los 968 casos en que el modelo produce la respuesta correcta: **el 12 %**. Con ese suelo, las 70 pérdidas y las 77 ganancias son en su mayoría ruido de verbosidad.

**Y el aumento de contención no es un artefacto de responder más largo**: las respuestas de E solo son un 2,70 % más largas y contienen la respuesta correcta un 37,8 % más veces.

### 23.2 Qué significa esto

Con la métrica del proyecto, Interacciones «fracasa». Con una métrica que mide si el modelo dice la respuesta, **ahorra el 59,12 % de los tokens de entrada y acierta un 37,8 % más**, sobre 3.205 preguntas, con significación abrumadora.

La advertencia que sigue en pie: la contención es una métrica permisiva, porque una respuesta larga puede contener la respuesta por casualidad. Pero aquí las respuestas no son más largas, así que esa objeción no se sostiene. Lo que haría falta para cerrarlo del todo es una métrica intermedia, por ejemplo exigir que la respuesta correcta aparezca y que la respuesta generada no contenga una alternativa contradictoria.

**Esto convierte a Interacciones en el resultado más sólido del proyecto**, por delante de cualquier cosa de WeightLab. Y estaba oculto detrás de un criterio de evaluación.

> **Corrección (23-12-2026).** Es un modelo de 0,5B, en un banco de desarrollo y con una referencia mala, porque el contexto completo lo confunde. Un filtro sencillo hace casi lo mismo (secciones 46 y 53). A favor: la mejora aguanta exigiendo la palabra entera y no es azar.

---

## 24. El consolidado: 384 resultados de modelo completo

Se han transcrito y comprobado **todas** las cifras de modelo completo de los 35 paquetes: 384 filas, más 54 mediciones que no son de modelo completo y están marcadas como tales.

**La aritmética cuadra en todas las filas comprobables**: las 192 que declaran bytes y bits, y las 205 que declaran porcentaje y perplejidad de control. El problema nunca fue el cálculo.

### 24.1 El mismo modelo, cuatro perplejidades

El checkpoint GPTQ-Int4 oficial, sin tocar:

| Dónde se mide | Perplejidad | Muestra |
|---|---:|---|
| Cuadernos Órbitas | **20,92** | 1.024 predicciones, sin filtro |
| WeightLab 15 | **42,65** | 144 predicciones filtradas |
| WeightLab 14 | **39,70** | 96 posiciones nuevas |
| WeightLab 12 | **69,83** | 96 predicciones, filtro estricto |

Son cuatro cifras del mismo archivo. Comparar un 29,30 de un paquete con un 408,37 de otro **no significa nada**.

Y hay **cuatro controles distintos llamados «de 4 bits», con perplejidades que van de 40 a 434**.

### 24.2 Lo único que cumple el criterio estricto en toda la serie

| Paquete | Variante | Bits | Degradación | Intervalo | Predicciones |
|---|---|---:|---:|---|---:|
| WL6 | Level3, 1.ª muestra | 2,99954 | +1,00 % | [0,14; 1,92] | 8.064 |
| WL6 | Level3, repetición | 2,99954 | +1,03 % | [0,30; 1,76] | 8.064 |
| WL6 | Level3, ambas | 2,99954 | **+1,02 %** | **[0,48; 1,58]** | **16.128** |

**Tres filas, y las tres son el mismo modelo**: un Pythia de 70 millones de parámetros, a 3 bits, en inglés, con el tokenizador fuera de la cuenta.

Y deja de cumplir en cuanto cambias cualquiera de esas tres cosas: contando el tokenizador el intervalo llega a 2,26 %; en otra muestra, a 2,04 %; y en la prueba multilingüe, **+117,04 %**.

**No hay ninguna fila de 7.000 millones a 3 bits efectivos que se acerque al objetivo.**

### 24.3 Tres contradicciones de contabilidad que conviene arreglar

- **El mismo checkpoint GPTQ con dos tasas** en la misma rama: 5,86418 bits contando los JSON (Órbitas 10) y 5,85679 sin contarlos (Órbitas 11 y 12).
- **Contabilidad asimétrica**: los candidatos incluyen tokenizador y configuración, los controles oficiales no. El informe lo dice, pero la tabla invita a comparar tasas que no se cuentan igual.
- **Un archivo con dos degradaciones**: el mismo binario de 21.955.254 bytes aparece como +6,20 % en un paquete y +2,99 % en otro. No se contradicen, son muestras y controles distintos. Pero juntarlas sin más es exactamente el error a evitar.

---

## 25. La carpeta de cierre

Creada al detener la campaña a las 4:34. **Pasa su propio manifiesto: 2.610 archivos y 4.435.775.979 bytes**, todos los SHA-256 correctos. Es un superconjunto estricto de la entrega anterior: **ninguna ruta se perdió**.

### 25.1 Lo único nuevo son 17 configuraciones a 3 bits

| Máscara | Bits efectivos | Perplejidad | Mecanismos activos |
|---|---:|---:|---|
| **b3-m15** | 2,999809 | **35,164** | trellis, diag, sensibilidad, protección |
| b3-m11 | 2,999842 | 39,438 | trellis, diag, protección |
| b3-m07 | 2,999909 | 45,875 | trellis, diag, sensibilidad |
| b3-m03 | 2,999909 | 48,210 | trellis, diag |
| b3-m01 | 2,999829 | 72,072 | trellis |
| b3-m16 | 2,999774 | **3.930,57** | solo residual |
| b3-m00 | 2,999829 | **30.714,76** | ninguno |
| b3-m02 | 2,999909 | **449.908,15** | solo diag |
| *(sin cuantizar)* | — | *17,064* | — |

El patrón es inequívoco: **con trellis, de 35 a 72. Sin trellis, de 3.900 a 450.000.** Y `diag` sin trellis es catastrófico mientras que con trellis ayuda.

A 3 bits lo mejor son 35,16 frente a 17,06 sin cuantizar y 20,53 de AWQ: sigue siendo peor que los controles externos.

### 25.2 Una cifra que se movió sin explicación

El punto de 2,75 bits pasó de **47,4671 a 46,5027**, y la máscara ganadora cambió de la 15 a la 31.

**Pero los datos eran idénticos en las dos entregas.** Las 32 mediciones a 2,75 bits ya estaban completas en la entrega anterior; su panel se generó leyendo **solo 30 de las 32**. Es decir: **la entrega anterior publicó una cifra que contradecía sus propios archivos verificados.** El cierre la corrige y ningún documento dice que se corrigió.

### 25.3 «B lo pierde todo» era un artefacto de 18 preguntas

| Muestra | Aciertos del contexto completo | De la política B | Ahorro |
|---|---:|---:|---:|
| 18 pares | 2 | **0** | 52,17 % |
| **1.562 pares** | **57** | **55** | **58,60 %** |

Con muestra real, B está en paridad. La lectura catastrófica venía de 18 preguntas.

### 25.4 El cierre omite su propio aporte, y está cableado

El resultado a 3 bits **existe en un único sitio de toda la entrega: la tabla de `panel.html`.** No está en el documento de cierre, ni en el informe, ni en el resumen.

Y no es un descuido: está en el generador. El script hace `glob('b2.5-*/result.json')` con `assert len(candidates)==32` y elige el mínimo. **El «mejor resultado» del traspaso es siempre el mejor a 2,5 bits, por construcción, avance lo que avance el barrido.**

Lo mismo con el veredicto de Interacciones, que está garantizado por una aserción: `assert all(lost(rs)>0 ...)`. El script no publicaría si alguna política no perdiera al menos un acierto.

### 25.5 Un detalle de los JSON que conviene saber

Cada resultado tiene dos perplejidades: `raw_ppl` con temperatura 1, y `ppl` con la temperatura elegida **sobre las mismas 24 ventanas con las que luego se puntúa**. Los documentos usan siempre `raw_ppl`, que es lo correcto. Pero quien lea `ppl` directamente del JSON se lleva una cifra optimizada sobre su propio conjunto: 35,10 en vez de 35,16.

Y `dev_sha256` es igual a `test_sha256` en los 82 resultados. **No es contaminación**: en etapa de desarrollo el «test» es el propio desarrollo, a propósito. La reserva real, 128 ventanas, sigue intacta. Pero confundirlos haría creer que la reserva ya se abrió.

### 25.6 Los mismos pesos están tres veces en el disco

| | Ocupa | Contenido propio |
|---|---:|---:|
| Avance_verificado | 4,1 GB | — |
| Cierre_por_parada | 4,1 GB | 4,2 MB |
| Idéntico en ambas | **4,43 GB** | — |

Verificado por hash: **2.547 de 2.559 archivos son byte a byte idénticos.** Los 12 restantes son versiones anteriores de documentos y estados, cuyas versiones nuevas están en el cierre; ninguno contiene datos que no estén superados.

Y los pesos de Qwen están tres veces: el original de la campaña, más una copia en cada entrega.

---

## 26. Los tres trabajos del plan nuevo

Existen los tres y son lo que crees. Pero hay que leer la letra pequeña.

### 26.1 SAGE: su «2,25 bits» son 3,82 de archivo

El apéndice lo dice sin ambigüedad: los 2,25 bits son **solo la carga útil** de signo, índice de dirección y código de radio. Los parámetros de rejilla en FP16 añaden 0,25, lo que da 2,50 de subtotal «excluyendo permutación y metadatos». Y cuantizan todas las capas lineales **salvo la cabeza de salida**, dejando embeddings y normalizaciones sin tocar.

Con sus propios datos de tamaño empaquetado:

| | Bits declarados | **Bits de archivo** | Tamaño |
|---|---:|---:|---:|
| **SAGE** | 2,25 | **3,82** | 1,79 GiB |
| **QTIP** | 2,00 | **3,37** | 1,58 GiB |

**El archivo de SAGE es un 13 % mayor que el de QTIP.** Y en el modelo insignia de su propio resumen, SAGE saca 82,48 y QTIP 82,31: **0,17 puntos de ventaja gastando un 12,5 % más de bits**. El «95,3 % del original» que destaca el resumen es precisamente el caso más flojo frente a QTIP.

Además, **no hay ni una cifra de perplejidad en todo el trabajo**. No hay ningún punto de contacto numérico con la literatura de perplejidad ni con los formatos de consumo.

Y su código exige **Linux, GPU NVIDIA y CUDA 12.8**. La optimización por bloques usa **Adam con 20 épocas**: es optimización con gradientes, no es «sin GPU».

### 26.2 Pero la idea sí se puede aplicar a tu capa de salida

La respuesta a tu pregunta concreta es **sí**: la formulación es por matriz y autocontenida. El libro de códigos es específico de cada matriz, la elección de reparto se hace por matriz, y los dos pasos caros tienen **forma cerrada publicada**.

Con una sustitución obligatoria y tres avisos:

**La sustitución:** la optimización con Adam no tiene sentido para la capa de salida, porque no hay bloque posterior cuya salida imitar. Hay que reemplazarla por **mínimos cuadrados alternados**: fijar asignaciones y resolver el radio óptimo en cerrado, luego fijar radios y actualizar cada palabra del código como mínimos cuadrados ponderados con norma unidad. Las dos mitades están en el artículo. **Eso es lo que elimina la dependencia de GPU.**

Los avisos:
1. **El trabajo nunca cuantiza la capa de salida**, así que no hay ni una cifra que respalde la extrapolación. Es tu idea, no la suya.
2. **8 de los 18 bits son signos: el 44 % del presupuesto.** Para una matriz cuyas filas son vectores de clase casi independientes, eso es caro.
3. Si el modelo tiene los pesos atados, cuantizar la salida cuantiza también la entrada.

Y el orden importa: en su propia ablación, el reparto adaptativo solo sube la media **+3,58 puntos** y la agrupación por energía solo **+1,37**. Juntos, +7,56. **El reparto es la mitad que más aporta.** Pero la agrupación **no funciona sin su ponderación**: la permutación sola no hace nada, y probarla suelta llevaría a descartar la idea por el motivo equivocado.

### 26.3 CASA: el teorema es más débil de lo que parece

Lo que demuestra es que la distorsión del sustituto escalar respecto a la cuadrática completa es exactamente la raíz del producto de los condicionamientos. Es un resultado nítido, con igualdad. **Pero es el peor caso sobre matrices de error arbitrarias, no sobre los errores de cuantización reales.** La parte del reparto de bits es una **construcción de juguete con dos módulos**, que muestra que un mal orden *puede* producir arrepentimiento grande, no que ocurra. La conexión con la práctica es **correlacional**.

Y la «solución inicial en forma cerrada» solo vale para la relajación continua: **en la práctica resuelven el problema entero con un solver**, no en cerrado.

**Su protocolo está gravemente subespecificado**: las seis tareas de evaluación **no se nombran en ningún sitio del documento**, no declaran la longitud de contexto (se deduce que 4.096, porque su referencia da 4,86 y no 5,47), y no dicen cuántas muestras de calibración usan. **No hay código**, solo pseudocódigo.

Lo bueno: su búsqueda local de intercambios **acepta según la pérdida real medida tras recuantizar**, no según el sustituto. Esa parte está bien hecha y es post-entrenamiento puro, sin gradientes.

### 26.4 XOR-Trellis es diseño de silicio, no software

Su beneficio no es un kernel más rápido: es **recuento de puertas lógicas y área de chip**. Un desempaquetador de 512 pesos por ciclo ocupa 1.917 µm². **No hay ni una medida de latencia, de rendimiento ni de velocidad en software en todo el trabajo.** Es co-diseño de una empresa de hardware.

Pero tiene **dos ideas portables y baratas**:
- **Ponderar por la diagonal del factor LDL del Hessiano**, es decir por la curvatura **residual tras la realimentación de error**, no por la curvatura cruda.
- **Ordenar los bloques por energía** antes de factorizar, para que los sensibles entren pronto y los posteriores compensen.

Sus cifras lo respaldan: quitar la rotación de Hadamard empeora de 8,10 a 8,69, el ponderado lo recupera a 8,06 y con la ordenación llega a 8,00, frente a 8,48 de QTIP **con** rotación.

Un apunte: esa «ordenación por energía» es, en esencia, **el `act-order` de GPTQ a granularidad de bloque**. El trabajo no reconoce la conexión. Si tu pipeline ya lo tiene, no es nuevo; si no lo tiene, es la mejora más barata de toda la lista.

### 26.5 Ninguno de los tres compara contra IQ3

Búsqueda en los tres textos completos, apéndices incluidos: **cero ocurrencias** de llama.cpp, IQ3, IQ2, GGUF y k-quant. Tu sospecha se confirma.

Dos de los tres comparan contra QTIP. Y **SAGE es el único que publica tamaños de archivo**, enterrados en una figura de eficiencia que nadie comenta, y de ahí sale que QTIP produce un archivo un 13 % más pequeño.

### 26.6 Un aviso que afecta a tu plan entero

SAGE no reporta perplejidad y los otros dos reportan casi solo perplejidad. Y el propio SAGE enseña por qué importa: con la misma cuantización pierde **1,85 puntos en seguimiento de instrucciones y 22,56 en generación de código**.

**La capa de salida es justo donde una degradación invisible en la perplejidad agregada puede destrozar la generación.** Si vas a trabajar ahí, mide al menos una tarea generativa además de la perplejidad.

---

## 27. El 13 % como producto: lo que de verdad ahorra

> **Aviso (23-12-2026).** **El argumento de velocidad de 27.5 quedó desmentido al medirlo** (sección 61). También están resueltos 27.3 y 27.6.

Esta es la sección más importante en términos comerciales, y la conclusión es incómoda.

### 27.1 Ese ahorro de bytes ya lo da un flag que existe

Verificado por mí, con los tamaños exactos de cada formato aplicado a la misma capa de 544.997.376 pesos:

| Formato de la capa de salida | Bytes | Bits/peso | Ahorro sobre FP16 |
|---|---:|---:|---:|
| FP16, el del checkpoint oficial | 1.089.994.752 | 16,000 | — |
| Q6_K, **el que llama.cpp pone por defecto** | 447.068.160 | 6,563 | 642.926.592 |
| Q5_K, con `--output-tensor-type q5_K` | 374.685.696 | 5,500 | 715.309.056 |
| **WL27, la vuestra** | **366.189.136** | **5,375** | **723.805.616** |
| **GPTQ int4 g128, el mismo del cuerpo** | **283.521.259** | **4,162** | **806.473.493** |

**Q5_K está a un 2,3 % de vuestra cifra, y es un flag que existe desde hace años con kernels integrados.** Y aplicar a la cabeza el mismo GPTQ int4 que ya usáis en el cuerpo ahorra **82.667.877 bytes más, un 11,4 %**, con kernels Marlin ya en vLLM y la clave `lm_head` ya implementada en el código.

### 27.2 La industria sí la cuantiza, y le da más bits a propósito

No la deja en FP16 por falta de herramienta: la deja **por calidad**. Y cuando la cuantiza le da **más bits que al resto**: Q6_K a 6,5625 frente a los 4,16 del cuerpo. En el código de llama.cpp hay incluso un factor explícito que hace que la salida pese el triple en el reparto.

**Eso significa que el eje competitivo no es cuántos bytes quitas, sino cuánta perplejidad cuesta por bit.** Y ese dato no lo tenéis: vuestro +0,72 % a 5,375 bits **nunca se ha comparado con Q5_K ni con GPTQ int4 en la misma capa y el mismo evaluador**.

> **Corrección (23-12-2026).** Ya se comparó (sección 61): WL27 empata con nuestro Q5_K en inglés (−0,07 % [−0,17; +0,04]) y pierde en cuatro de los otros cinco idiomas. El rival de 4 bits es propio, no GPTQ. Queda cerrado también 27.6.

### 27.3 El formato no entra en ningún kernel existente

> **Corrección (23-12-2026).** Se sirve comprimido en la GPU de Apple con un programa propio y ahorra 738 MB (secciones 48 y 61). Sigue sin probarse en vLLM.

Marlin, el backend de vLLM, admite **solo 4 y 8 bits simétricos**. Un formato de 5,375 bits no entra ni en uno ni en otro. **Sin kernel, 724 MB de disco son 0 MB de memoria de GPU**, y con descompresión al vuelo ya sabéis lo que pasa: vuestra propia medición dio 46 veces más lento.

### 27.4 El ahorro de memoria no mueve una decisión de compra

| Escenario | El ahorro es el… |
|---|---:|
| Lote 1, contexto 32k | 9,7 % del total |
| Lote 4 | 5,5 % |
| Lote 16 | **2,0 %** |
| Lote 32 | **1,1 %** |

Los 723.805.616 bytes equivalen a **12.622 tokens de caché**, es decir, al 38,5 % de **una sola** secuencia de 32k. En lo que un cliente llama producción, el 12,98 % del archivo se convierte en el **1 o 2 % de la memoria de servicio**.

Y no convierte dos tarjetas en una: no hay ninguna GPU habitual donde 5,19 GiB no quepa y 4,52 sí. El único umbral real es **una tarjeta de 8 GB a contexto 32k**, donde el checkpoint oficial no arranca y con la cabeza comprimida sí, por los pelos.

### 27.5 El ángulo que sí funciona: latencia a lote pequeño

Aquí está el producto, si está en algún sitio.

La descodificación a lote bajo está limitada por el ancho de banda de memoria, y **la cabeza es el 24,3 % de los pesos que se leen en cada token**. El cuerpo son 3.395.391.640 bytes y la cabeza en FP16 otros 1.089.994.752; la tabla de **entrada no se lee entera**, es una búsqueda de una fila.

Quitarle dos tercios a la cabeza reduce el tráfico por token un **16,1 %**, lo que da un techo teórico del mismo orden en tokens por segundo a lote 1. Y hay confirmación externa: un trabajo publicado mide **1,13× extremo a extremo** en un modelo de 8B con una cabeza casi idéntica a la vuestra, y **2,95× en la cabeza aislada** al pasarla de 16 a 4 bits.

**La horquilla honesta es del 10 al 19 % en latencia por token a lote menor o igual que 4, y prácticamente nada por encima de lote 16.**

> **Corrección (23-12-2026).** Medido en la sección 61: con una conversación no hay diferencia demostrada (192 ms frente a 199) y con 16 va un 8 % más lento. La horquilla era un cálculo teórico. **No usar «responde un 15 % más rápido».**

El mensaje deja de ser «tu checkpoint pesa un 13 % menos» y pasa a ser **«tu asistente responde un 15 % más rápido en una GPU barata»**. El cliente es quien sirve un 7B en una tarjeta modesta con poca concurrencia y le importa la latencia.

### 27.6 El experimento que decide, y cuesta cero GPU

Comparar vuestra capa contra las tres alternativas que ya existen, **a bits comparables, mismo corpus, mismo evaluador**:

1. la vuestra, 5,375 bits
2. `--output-tensor-type q5_K`, 5,5 bits
3. `--output-tensor-type q6_K`, 6,5625 bits, el estándar de la industria
4. GPTQ int4 g128 en la cabeza, 4,162 bits

**Si vuestro +0,72 % no bate claramente a Q5_K y no queda cerca del int4 con muchos menos bits, no hay producto: hay un flag que ya existe.** Si lo bate, tenéis la única frase vendible: «la misma calidad con N bits menos que el estado del arte de la capa de salida».

Es el experimento que puede matar o salvar esta línea **en un día y sin gastar un céntimo**. Hacerlo ahora es más barato que descubrirlo delante de un cliente.

---

## 28. Órbitas 11 contra Órbitas 12: era un cambio de baraja

La pregunta de la sección 17.2 queda contestada con cifras.

### 28.1 Los 156.127 bytes no eran ningún misterio

El tope es **el mismo entero** en los dos cuadernos: 3.331.832.224 bytes. La diferencia es holgura sin gastar: Órbitas 11 dejó 160.908 bytes libres y F solo 4.781. La resta da los 156.127 exactos. Son 47 partes por millón del archivo, y además van en sentido contrario, porque F es el archivo **mayor**.

### 28.2 El reparto de Órbitas 11 no era un criterio de calidad

Esto es el hallazgo central. Órbitas 11 recorre las franjas en un **orden estructural fijo** y asciende todo lo que quepa. **No entra ninguna medición**: ni sensibilidad, ni respuesta, ni beneficio por byte.

El resultado a 3,5 bits no es una asignación, es un acantilado:

| Bloques | Ascensos de 79 |
|---|---|
| 0 a 16 | prácticamente completos |
| 17 | 67 |
| 18 | 13 |
| **19, 20, 21, 22, 23, 26** | **cero** |
| 24 | 15 · 25: 2 |
| 27 | 70 |

**Seis bloques enteros sin un solo ascenso.** El 33,78 % de los parámetros del cuerpo se queda en la opción barata, que en la red de avance son 2,08 bits.

### 28.3 El reparto del salto

| Componente | Δ perplejidad | Fracción |
|---|---:|---:|
| **Cambio de menú**, con el criterio 11 fijo | −2,03 | **84,8 %** |
| **Cambio de criterio**, con el menú 12 fijo | −0,36 | **15,2 %** |
| Sin explicar | ≈ 0 | ≈ 0 % |

Y hay un **suelo libre de modelo**: el **peor** de los cinco criterios de Órbitas 12 sigue ganando a Órbitas 11 por un 8,59 %. Es decir, **al menos el 81,4 % del salto no depende de qué criterio se elija.**

### 28.4 Qué cambió en el menú

El suelo subió de 2,462 a 3,087 bits y el salto entre opciones se partió de 1,88 a 0,94. La consecuencia:

| | Parámetros por debajo de 2,5 bits | Percentil 5 |
|---|---:|---:|
| Órbitas 11 a 3,5 bits | **26,63 %** | 1,94 bits |
| Órbitas 12, variante F | **1,31 %** | 2,76 bits |

El menú de Órbitas 12 hace ese modo de fallo **inalcanzable**. Y el dato que mejor lo resume: **F deja más franjas en la opción barata que Órbitas 11** (48,47 % de los parámetros frente al 35,49 %) **y aun así gana por un 10,4 %**, porque su opción barata es otra cosa.

### 28.5 Correcciones a lo que escribí antes

- **Órbitas 12 nunca puntuó un modelo completo por debajo de 3,4831 bits**, no de 3,09. El suelo del menú sí es 3,0866, pero el modelo más pequeño que llegó a medir es la ablación a 3,48311. **No hay ni un solo modelo completo medido entre 2,5 y 3,483 bits.**

   > **Corrección (23-12-2026).** Solo es cierto para Órbitas 12. Órbitas 11 midió nueve modelos completos de 7B entre 2,6 y 3,4 bits; a 3,0 la perplejidad es 24,26, un 16,0 % peor que GPTQ.

- Franjas sueltas sí se codificaron hasta 1,77 bits, pero no se ensambló ningún modelo con ellas.

### 28.6 Lo que sí es un avance, bien enmarcado

**Órbitas 12 a 3,5 bits iguala a Órbitas 11 a 4,0 bits**: 20,5374 frente a 20,5694 sobre las mismas ventanas. Son **0,5 bits y 476 MB** de ahorro. Pero es el ahorro de un **menú** mejor, no de un optimizador mejor.

Y conviene no sobrevender F: su ventaja sobre C **es ruido** (t = −0,29), y se eligió como la mejor de cinco después de ver los resultados. La afirmación defendible es «un criterio medido gana a un orden estructural fijado a mano por un 1,5 a 2 %», no «los gradientes al cuadrado son el criterio correcto».

**Queda un cabo suelto honesto**: la regularización del codificador también cambió (de 0,54/0,18 a 0,40/0,13), y ese efecto **no se puede separar del menú** con los paquetes disponibles. Parte de ese 85 % podría ser «mejor codificador» y no «mejor menú».

---

## 29. La transición de 2 a 3 bits: bien fundada, pero por otras razones

### 29.1 El artículo existe y dice lo que crees

ParetoQ es real, de Meta, con 16 autores, publicado en NeurIPS 2025, código con **licencia BSD** (permisiva). Y su resumen dice literalmente lo de la transición entre 2 y 3 bits.

Lo que está **medido**: el cambio de los pesos tras el ajuste es del 10 al 20 % a 3 y 4 bits, frente a más del 40 % a 2 bits o menos; y la saturación llega a los 10.000 millones de tokens a 3 y 4 bits frente a 30.000 millones por debajo. Lo que es **hipótesis** es el mecanismo que le ponen encima.

**Y un detalle que importa mucho para ti: no hay nada entre 2 y 3 bits en el estudio. Nadie mide 2,5 bits.**

### 29.2 Hay corroboración independiente, y también contradicción

**A favor**, de otro grupo: EfficientQAT, publicado en ACL 2025, da la corroboración más limpia. A 3 bits recupera hasta −1,2 puntos; a 2 bits, con el mismo esfuerzo, se queda en −9,2.

**En contra, y es serio**: un trabajo de 2026 mueve el acantilado **por debajo de 4 bits** en tareas generativas. En un modelo pequeño muy entrenado, la media de generación pasa de **65,9 a 4 bits, a 3,5 a 3 bits, a 0,0 a 2 bits**. A 3 bits la generación ya se desploma.

Y hay un dato que va directo a tu hoja de ruta: **a igualdad de bytes, un modelo de 4.000 millones a 4 bits (2,50 GB, puntuación 49,5) bate a uno de 8.000 millones a 2 bits (2,08 GB, 40,4)** en matemáticas de concurso. **Si el objetivo incluye razonamiento, bajar de 3 bits puede ser la dirección equivocada, no solo prematura.**

### 29.3 La buena noticia: tus 2 o 3 puntos sí son recuperables

Y con la versión barata. El punto de referencia exacto: EfficientQAT sobre un modelo de 8.000 millones a 3 bits con grupo 128 pasa de **−3,8 a −1,2** con unos **25 millones de tokens**, cruzando tu umbral del 2 %. Coste: **4,8 horas de una sola A100**, no un nodo. Y la memoria cabe: 8,5 GB de pico.

Pero hay que separar tres niveles de «adaptación», porque difieren en tres órdenes de magnitud:

| Nivel | Datos | Coste |
|---|---|---|
| Rotaciones y post-entrenamiento | 1 a 2 millones de tokens | minutos |
| **Por bloques, solo escalas** | **25 millones** | **4,8 h de una A100** |
| Entrenamiento largo | 1.000 a 30.000 millones | días de nodo entero |

**Cuando alguien dice «una fase corta de entrenamiento», pregunta cuál de los tres.** ThinkBit llama «corta» a 280 horas de H100.

### 29.4 En tu Mac

La memoria cabe, el cómputo no del todo: esas 4,8 horas de A100 se convierten en **dos a seis días** de cálculo continuo. Y todo el código disponible es de CUDA, así que **cualquier ruta aquí pasa por reimplementar en MLX**, que es trabajo real y no está en ninguna de esas horas.

Aviso de licencia importante: **SpinQuant es no comercial**. ParetoQ es BSD.

### 29.5 Lo que yo haría antes de entrenar nada

**Tu +4 o +5 % a 3 bits ya es alto** para lo que publica la literatura con grupo 128: el redondeo simple pierde entre 2,0 y 2,8 puntos. Antes de montar ninguna fase de entrenamiento, conviene descartar las causas baratas: el tamaño de grupo, si estás cuantizando o no la tabla de entrada y la cabeza, y la calibración.

> **Corrección (23-12-2026).** Esa cifra es de 3,498 bits (WL20). A 3,0 bits, el 7B medido da +16 % y el 0,5B duplica la perplejidad.

**Puede que la brecha no sea de precisión, sino de cómo está montado el pipeline.**

Y la segunda: añade una métrica generativa. Toda la evidencia tranquilizadora sobre 3 bits está medida en perplejidad y opción múltiple, y los dos trabajos de 2026 coinciden en que esas métricas **ocultan caídas de más de diez puntos en razonamiento**.

---

## 30. El vocabulario UTF-8: la hipótesis es buena, y hay que corregir su enunciado

Calculado entero sin ejecutar el modelo, solo con el tokenizador y estadística. Quince segundos de cómputo.

### 30.1 El recuento, hecho bien

Hay una trampa en la que es fácil caer. El archivo del vocabulario no guarda bytes crudos, guarda una **imagen** de cada byte: el byte 0xE4 aparece como `ä`. Clasificar sobre esa cadena es el error típico, porque `ä` es un carácter válido mientras que el byte 0xE4 que representa es una cabecera incompleta. Hay que invertir el mapa antes de clasificar.

Hecho así, sobre las 151.936 filas:

| Clase | Filas | % |
|---|---:|---:|
| Secuencia válida y cerrada | 150.195 | 98,854 % |
| **Deja un carácter a medias** | **1.255** | 0,826 % |
| **Empieza por byte de continuación** | **177** | 0,117 % |
| **Trozo central** | **3** | 0,002 % |
| **Fragmentos en total** | **1.435** | **0,944 %** |

**Cero discrepancias** contra el descodificador incremental de la biblioteca estándar sobre las 151.643 filas.

### 30.2 El hallazgo que zanja el diseño: rareza y estado UTF-8 no son lo mismo

Esto es lo importante, y va en la dirección que hace falta.

**El enriquecimiento de «ser fragmento» entre las filas nunca vistas es solo 1,189.** Es decir: ser fragmento apenas hace a una fila más rara de lo normal. De las 111.741 filas que no aparecen ni una vez, solo el 1,123 % son fragmentos.

Y por tanto, **proteger por frecuencia no los captura**:

| Protección por frecuencia | Fragmentos capturados de 1.435 |
|---|---:|
| 1.000 filas más frecuentes | **0 (0,00 %)** |
| 5.000 | 3 (0,21 %) |
| 10.000 | 15 (1,05 %) |
| 40.000 | 180 (12,5 %) |

Un asignador por frecuencia manda las 1.255 filas problemáticas al fondo **junto con otras 110.486 filas indistinguibles**. Es una aguja del 1,1 % dentro del pajar de lo raro, y la frecuencia no tiene forma de encontrarla.

### 30.3 La señal que sí funciona, y también es gratis

En vez de la frecuencia, **cuántos caracteres Unicode dependen de cada fila**. Se calcula enumerando los 144.762 puntos de código asignados, sin corpus, en tres segundos.

- **El 87,47 % de los caracteres Unicode asignados usa al menos una fila fragmento.**
- **De las 94 filas con dependencia 100 o mayor, las 94 son fragmento.** Ninguna fila sana le hace sombra.
- Está brutalmente concentrado: **38 filas cubren el 50 %, 128 filas el 88 %, 484 filas el 94,2 %.**

Ese último número importa: **las 484 filas que la campaña protegió caen justo en esa banda. No era casualidad.**

La fila que encabeza la lista es el id 172, el byte 0xF0, con 26.958 caracteres dependientes: es la puerta de entrada a todo el plano suplementario.

### 30.4 Por qué el proyecto solo vio el desastre al medir en otros idiomas

Aquí está el mecanismo, por fin cuantificado.

**Las 1.435 filas fragmento se llevan el 0,049 % de la masa de predicción del test en inglés.** Y el **96,8 % de ellas no aparece ni una sola vez** en ese test.

Para esas filas, la evaluación en inglés no es poco sensible: **es ciega por construcción.**

El contraste, medido sobre la enumeración completa de Unicode:

| Escritura | % de caracteres que usan una fila fragmento |
|---|---:|
| ASCII imprimible | **0,00 %** |
| Latín con acentos | **0,00 %** |
| Griego | 18,5 % |
| Cirílico | 22,7 % |
| Árabe | 41,4 % |
| Hindi | 53,1 % |
| **CJK unificado** | **59,5 %** |
| **Coreano** | **77,5 %** |
| **CJK extensión A** | **98,4 %** |
| **CJK extensión B** | **99,9 %** |

Y a nivel de tokens de frases corrientes: **0 % en inglés, español, ruso y árabe; 71,4 % en tamil; 95,2 % en chino poco común.** El banco de evaluación y el daño viven en universos disjuntos.

### 30.5 Dos avisos de método que salieron al construir la regla

**El primero, grave si se pasa por alto.** Sin suavizar las frecuencias, **un corpus en inglés manda el 71,9 % del vocabulario a cero bits**. La primera versión del asignador hacía exactamente eso. La frase que lo resume: *una fila no vista no tiene importancia cero, tiene importancia desconocida.*

**El segundo, una ventaja práctica.** La asimetría entre lado de entrada y lado de salida **sale sola, y es casi idéntica sin corpus**:

| Clase | Con corpus, entrada/salida | Solo con el prior, entrada/salida |
|---|---:|---:|
| Filas sanas | 2,94 / 2,97 | 2,95 / 2,97 |
| **Deja carácter a medias** | **6,48 / 2,69** | **5,60 / 2,81** |
| **Empieza por continuación** | **3,15 / 6,70** | **3,10 / 6,23** |

### 30.6 La corrección al enunciado de la hipótesis

Esto hay que arreglarlo **antes** de preregistrar nada. Contando, sobre los 126.618 caracteres que ocupan dos o más filas, qué papel juega cada fila:

- **Las filas que dejan un carácter a medias son prácticamente puro lado de entrada: 1.333 a 1 en masa.** Esa mitad de la hipótesis está justificada por la estructura del tokenizador, no por intuición.
- **Pero las que empiezan por byte de continuación son solo 2,16 a 1 hacia la salida, no puras.** 85 de las 177 **también** tienen papel de entrada, porque en los caracteres de tres y cuatro bytes un byte de continuación intermedio es a la vez objetivo del paso anterior y entrada del siguiente: tiene que propagar «aún falta un byte».

**El enunciado honesto es asimétrico**: las primeras, solo entrada; las segundas, salida principalmente y entrada en segundo término. No «cada clase a su lado».

### 30.7 El obstáculo, y la salida barata

El checkpoint de 0,5B tiene **los pesos atados**: un solo tensor, sin capa de salida separada. **La hipótesis direccional no se puede probar tal cual**, porque entrada y salida son físicamente la misma fila.

La salida elegante: **desatar solo las filas que lo necesitan.** A 3 bits, apenas el 3,7 % de las filas quiere anchura distinta por lado, y desatar solo esas cuesta 9,65 MiB. Eso es, por sí mismo, un resultado de ingeniería defendible.

Y el coste de la protección es casi nada:

| Protección | Sobrecoste sobre 2 bits uniformes |
|---|---:|
| Las 1.435 filas fragmento en bf16, atadas | +7,56 % |
| Las 1.435 desatadas | +15,1 % |
| **Solo 128 filas (el 0,08 %), que cubren el 88,4 %** | **0,22 MiB** |

### 30.8 El experimento, con el control que de verdad importa

Los brazos están emitidos y verificados a igualdad de presupuesto. La comparación limpia es **el lado correcto contra el lado cruzado**: exactamente los mismos 484 ids, el mismo número de pares, solo cambia de qué lado va cada uno. Si la direccionalidad es real, gana claramente; si lo único que cuenta es cuántas filas proteges, empatan.

Hace falta **al menos un idioma de control con 0 % de masa en fragmentos**, porque la predicción es que ahí todos los brazos empaten: ese contraste es lo que demuestra el sesgo del banco.

**Y el control que hay que pasar no es ninguno de los fáciles.** Que el criterio UTF-8 gane a la frecuencia o al azar está casi garantizado: el azar captura 5,4 fragmentos de 1.435 en esperanza, y la frecuencia cero. **El control serio es la norma del vector**, que es un criterio sin corpus ya publicado. Si proteger por norma iguala a proteger por estado UTF-8, el criterio es redundante y no hay nada nuevo.

---

## 31. El códec, auditado en aislamiento: aquí sí hay algo

Esta es la sección que corrige el tono de todo lo anterior. El códec se ha medido contra alternativas construidas a **bytes exactamente iguales**, sobre pesos reales del modelo, y gana.

### 31.1 Error de reconstrucción a igualdad de bytes

| Método | 2,125 bits | 3,125 bits | 4,125 bits |
|---|---:|---:|---:|
| **El códec (trellis + Hadamard)** | **0,29578** | **0,15242** | **0,07764** |
| Su propio modo escalar | 0,36813 (+24,5 %) | 0,22140 (+45,3 %) | 0,11494 (+48,1 %) |
| Escalar con escala por mínimos cuadrados | 0,36813 (+24,5 %) | 0,22140 (+45,3 %) | 0,11494 (+48,1 %) |
| Tipo k-quants a bytes idénticos | 0,40588 (+37,2 %) | 0,20730 (+36,0 %) | 0,10393 (+33,9 %) |
| Absmax trivial a 2 bits | 0,62473 (**+111,2 %**) | — | — |

Y el competidor **no es un hombre de paja**: el auditor reimplementó la búsqueda real `make_qkx2_quants` de llama.cpp, vectorizada. Usar mínimo y máximo simples habría dado 0,0806 en vez de 0,0740 a 4 bits.

### 31.2 El dato que de verdad posiciona el códec

Contra las referencias teóricas sobre la fuente gaussiana, que es justo lo que fabrica la rotación de Hadamard:

| Tasa | Cota tasa-distorsión | Escalar óptimo sin memoria (Lloyd-Max) | **El códec** |
|---|---:|---:|---:|
| 2 | 0,25000 | 0,34276 | **0,29584** |
| 3 | 0,12500 | 0,18587 | **0,15248** |
| 4 | 0,06250 | 0,09747 | **0,07773** |

**Bate a Lloyd-Max por un 13,7, 18,0 y 20,3 %**, pagando solo 0,125 bits extra. Eso es exactamente lo que compra el trellis, y es un resultado real: **nadie mejora al cuantizador escalar óptimo sin memoria**. Y lo hace siendo de **tasa fija**, sin códigos de longitud variable y con acceso aleatorio por grupo, lo cual es una ventaja de ingeniería, no una concesión.

Se queda a 0,37–0,44 bits de la cota teórica. Ahí está el margen que falta.

### 31.3 Traducido a bits frente a llama.cpp

Ajustando la curva de QK_K y resolviendo a qué tasa iguala al códec:

| | El códec | Equivale a QK_K a | **Ahorro** |
|---|---|---|---:|
| 2 bits | 2,125 | 2,59–2,62 | **+0,46 a +0,50 bits** |
| 3 bits | 3,125 | 3,52–3,56 | **+0,40 a +0,43 bits** |
| 4 bits | 4,125 | 4,47–4,51 | **+0,35 a +0,39 bits** |

**El códec vale entre 0,35 y 0,50 bits por peso frente a los k-quants, y la ventaja crece al bajar la tasa.** El régimen de 2 bits es donde brilla: mejor error que QK_K a 2,5 bits gastando 0,375 bits menos.

Y frente a los controles oficiales: **a 3,125 bits reconstruye los pesos tan bien o mejor que AWQ y GPTQ a 4,156 bits**. Un bit entero menos.

### 31.4 Qué es arquitectónicamente, y dónde está el margen

**Es un QTIP reducido.** Procesamiento de incoherencia por Hadamard aleatorizado más cuantización codificada en trellis con libro gaussiano es literalmente la receta de QTIP, que hereda la incoherencia de QuIP#. La diferencia es el tamaño: **4 estados aquí frente a 256 o 65.536 en QTIP**.

Ahí está el camino: los 0,4 bits que faltan hasta la cota **se recuperan subiendo los estados del trellis**, no refinando más la escala. Un trellis sí puede cerrar la brecha de llenado del espacio que un escalar con codificación entrópica no puede.

> **Corrección (23-12-2026).** Solo una parte. De la distancia, 0,125 bits son la escala de cada grupo, que los estados no tocan. A 3 bits, 64 estados mejoraron la perplejidad un 4,3 % (sección 68).

### 31.5 La descomposición: por qué el barrido factorial no separaba

Factorial completo de 72 celdas, accionando cada mecanismo por separado. Lo que se pierde al quitar cada uno del códec completo:

| Se quita | 2 bits | 3 bits | 4 bits |
|---|---:|---:|---:|
| Rotación de Hadamard | +3,4 % | +5,4 % | +9,5 % |
| Libro gaussiano → rejilla uniforme | +3,3 % | +9,7 % | +20,2 % |
| **Trellis → redondeo independiente** | **+12,6 %** | **+16,5 %** | **+19,5 %** |
| Refinado de escala | +2,0 % | +1,8 % | +2,7 % |

**Ninguno es prescindible y ninguno domina.**

**Corrección:** una versión anterior llamaba a esto «super-aditivo» y concluía que era un único mecanismo acoplado. Los números no lo respaldan. A 4 bits los efectos sueltos suman 56 % y el total es 46 %, o sea, menos que la suma. Y compuestos multiplicativamente dan 45,7 % frente al 45,9 % medido: **son compatibles con mecanismos casi independientes**. Tampoco explican, por tanto, por qué el factorial del proyecto usaba un solo interruptor.

> **Corrección (23-12-2026).** Las cifras no salen de la tabla de encima: suma 51,9 % y el producto da 61,5 %. No se puede concluir independencia sin recuperar los datos.

### 31.6 Tres defectos concretos, todos baratos de arreglar

1. **Desbordamiento de la escala en fp16 → lectura fuera de límites.** Con RMS de grupo por encima de 6,5·10⁴ la escala satura a infinito, la guarda `if(!(scale>0))` no lo captura porque infinito sí es mayor que cero, y el retroceso del Viterbi lee memoria sin inicializar. **Reproducido con los desinfectantes de dirección y comportamiento indefinido.** Alcance real en este proyecto: **nulo**, porque los pesos reales tienen RMS de 0,015 a 0,022 y una pasada completa sobre una matriz real sale limpia. Pero es comportamiento indefinido genuino y se arregla con una línea.
2. **El multiplicador 1,35 del libro es carga portante y no está justificado.** Cambiarlo a 1,0 degrada un 7 % y a 2,0 un 17 %, **y el efecto persiste con 40 iteraciones de refinado**. Como el multiplicador solo escala el libro y la escala es libre, el conjunto de reconstrucciones alcanzables es idéntico: la diferencia es que el punto fijo de la escala es una búsqueda local que cae en cuencas distintas según dónde arranque. **Es una constante empíricamente afortunada, no derivada.**
3. **Los avisos de coma flotante de los registros son espurios.** No vienen del códec: es la biblioteca de álgebra de Apple, que deja las banderas de excepción puestas. Un `np.ones((4,128)) @ H` los dispara los tres con resultado exacto. Conviene silenciarlos para que no contaminen los registros.

### 31.7 Dos cifras incómodas que resultan no serlo

- **El déficit del 26,4 % frente a Q4_K no se reproduce.** Ese dato venía de **otro cuantizador** (4,501 bits, paquete antiguo), no de WL22. Medido cara a cara: WL22 está un 4,6 % por detrás de Q4_K a 4,5 bits **gastando 0,375 bits menos**, y por delante a 3 y a 2 bits.

   > **Corrección (23-12-2026).** Con las cifras de esta misma sección (0,07764 y 0,0740) es un 4,9 %.

- **El coste del trellis es asumible.** Entre 5,6 y 9,5 veces el modo escalar al codificar, pero en absoluto son 82 segundos para el modelo de 0,5B en un solo hilo, y las directivas de paralelización ya están puestas: solo falta compilar con ellas, lo que da un factor 8 inmediato.

### 31.8 La salvedad que no hay que olvidar

**Todo esto mide reconstrucción de pesos, no perplejidad.** Y hay prueba viviente de que no es lo mismo: AWQ y GPTQ tienen un error de pesos entre 1,4 y 2 veces peor que el códec a tasa comparable, y aun así dan buena calidad de modelo, porque **no minimizan el error de pesos: minimizan el error de salida de capa con calibración**. GPTQ incluso empuja error a los pesos aún no cuantizados a propósito.

**El códec gana en la métrica que optimiza. Sigue sin estar demostrado que gane en la que importa.**

---

## 32. El kernel sí existe y sí es rápido

Corrijo lo que dije en la sección 27.3. Hay una medición de velocidad real en el paquete `MatVec`, sobre seis proyecciones de expansión de Pythia-70M.

| Método | Mediana por vector |
|---|---:|
| NumPy FP32 | 166,42 µs |
| Tabla escalada | 47,75 µs |
| **Escala tras acumular (el suyo)** | **43,80 µs** |
| **C denso FP32** | **161,02 µs** |

**El kernel cuantizado es 3,68 veces más rápido que el denso en C**, con un rango de 3,30× a 4,30× según la capa. No es una estimación: son medianas de 15 rondas de 64 vectores.

Eso es consistente con la física: a lote 1 manda el ancho de banda, y leer 4 bits en vez de 32 reduce el tráfico unas 8 veces, de donde sale una aceleración de ese orden.

**Lo que esta medición no dice**, y el propio README lo declara sin adornos:
- Es **Pythia-70M**, no el 7B, y **solo la proyección de expansión**.
- Es **Linux x86 con AVX512**, no el Mac.
- **Excluye** preparar los pesos, desempaquetar el archivo y convertir al formato de ejecución.
- «No se mide inferencia completa.»
- Y es el formato de **4 bits**, no la cabeza de 5,375 bits. **La capa de salida sigue sin kernel.**

El archivo `repeat.txt`, que el README menciona, **está vacío**: la repetición no llegó a hacerse.

Aun así, la conclusión cambia: **el proyecto ha demostrado que sabe escribir un kernel rápido para su formato.** Que el de la cabeza no exista es trabajo pendiente, no un imposible.

---

## 33. Interacciones LXVII: dos experimentos distintos

El histórico de LXVII estaba dentro del paquete LXVIII. Contiene **dos experimentos que no hay que mezclar**: la reducción de contexto sobre 3.205 preguntas documentales, y una clasificación léxica con reintentos evaluada en repartos repetidos.

### 33.1 El protocolo está preregistrado y el hash cuadra

| | |
|---|---|
| Declarado en `protocol.sha256` | `e989557d5ffc894625a6622d619b8a8503fda20296b61fb674738619accf5847` |
| Calculado por mí sobre `protocol.md` | **idéntico** |

El hash prueba que el archivo coincide con el que se entregó. **No prueba cuándo se escribió**: hash y protocolo viajan en el mismo paquete, sin sello de tiempo externo. El protocolo declara: partición de entrenamiento, calibración 2000–3000, riesgo 0,001, «cobrar reintentos y caché», **«sin ajuste sobre el test»**, y lo más importante — *«máximo retrospectivo para cada política de umbral único y cota superior teórica por separado»*. **Separa el oráculo del método, explícitamente, antes de empezar.** Eso es exactamente lo que faltaba en el resto del proyecto.

También declara sus límites de entrada: «banco histórico, sin afirmación de generalización independiente» y «sin afirmaciones de generación para esta prueba».

### 33.2 Corrección: los valores p publicados aquí no valían

Una versión anterior de esta sección daba p = 9,2 · 10⁻⁵¹ y 6,2 · 10⁻⁷⁶ como respaldo de la reducción de contexto. **Era un error por dos motivos:**

1. **Son de otro experimento.** `splits.csv` y `confirm.csv` corresponden a la clasificación léxica, no a las 3.205 preguntas.
2. **Cuentan los mismos casos muchas veces.** Suman 30 y 50 repartos solapados de 700 casos (21.000 y 35.000 filas) extraídos de un mismo conjunto. McNemar exige pares independientes, así que esos valores p no son válidos.

Lo que sí muestran los registros de la clasificación léxica, política `mean` calibrada:

| | 30 repartos | 50 repartos |
|---|---:|---:|
| Aciertos medios de 700, referencia | 654,23 | 656,18 |
| Aciertos medios de 700, política | 662,17 | 662,96 |
| Aciertos de referencia perdidos, media | 0,87 | 0,58 |
| Ahorro medio de tokens | 62,79 % | 58,47 % |
| Ahorro medio con caché | 56,07 % | 51,79 % |
| **Repartos que cumplen el objetivo (>60 % y cero pérdidas)** | **10 de 30** | **13 de 50** |

**El objetivo del protocolo se cumple en una minoría de los repartos.** El segundo bloque reutiliza el mismo conjunto, así que tampoco es una confirmación independiente.

### 33.3 Sospeché selección sobre el mismo conjunto, y me equivoqué

Al ver 729 configuraciones conjuntas, 352 óptimos y 67 puntos de Pareto, di por hecho que el número informado era el mejor de 729 medido donde se eligió. **No lo es.** Hay un `crossfit.py` que hace ajuste cruzado en cinco pliegues **de verdad**: para cada pliegue excluye el test, elige la mejor configuración sobre el 80 % restante, y escribe el resultado **solo del pliegue excluido**. Con su `assert len(r)==3205` comprobando que cada pregunta aparece exactamente una vez.

El resultado:

| | Ahorro | Evidencia |
|---|---:|---:|
| Dentro de muestra (punto de Pareto) | 60,22 % | 3.154 |
| **Fuera de muestra (ajuste cruzado)** | **60,07 %** | **3.154** |

**El optimismo por elegir entre 729 configuraciones es de 0,15 puntos porcentuales.** El número aguanta. Esto está bien hecho y hay que decirlo.

### 33.4 Lo que la guía omite

El dato que falta no es falso, es incompleto. La guía dice «conservó evidencia en 3.154» sin decir contra qué.

| Configuración | Ahorro | Evidencia | Pérdidas |
|---|---:|---:|---:|
| Contexto completo | 0 % | **3.205** | — |
| Solo filtro documental previo | 53,35 % | 3.193 | 0 (referencia de la columna) |
| La informada | 60,22 % | 3.154 | **39** |
| La de mayor ahorro de la frontera | 74,44 % | 2.731 | 462 |

**El 60,22 % pierde la evidencia de 51 preguntas frente al contexto completo, y de 39 frente al filtro previo**, y eso no aparece en la guía. Además, **solo 6 de las 729 configuraciones tienen cero pérdidas**, y la mejor de ellas se queda en **53,37 %**. Es decir: *«60 % de ahorro sin perder nada» no existe en estos datos; sin perder nada el techo es el 53 %.*

### 33.5 Lo que sigue sin estar probado, y la propia guía lo dice

El piloto de generación son **tres preguntas binarias**: la política acertó 3 de 3 frente a 2 de 3 del contexto completo, con 359 tokens frente a 856. La guía lo marca sin maquillaje: *«Un piloto de tres preguntas no prueba el resultado en 3.205 respuestas generadas.»*

Y tiene razón. Con 3 ensayos, 3 de 3 frente a 2 de 3 no es distinguible de nada. **Todo el resultado sólido de LXVII es sobre recuperación de evidencia, no sobre respuestas generadas.** Ese es el salto que falta, y es el mismo que falta en el códec: ganar en la métrica que se optimiza no es ganar en la que importa.

### 33.6 Una enmienda honesta en mitad del experimento

`amendment.txt` registra que, tras un fallo de memoria durante el fragmento 11 y **antes de puntuar**, se cambió a una proyección gaussiana fija de 256 dimensiones, aplicada igual a todos los textos. Está fechado, justificado y declarado como control de incrustaciones estáticas únicamente. **Así es como se documenta un cambio de protocolo.**

---

## 34. El puente entre motores: conseguido, con una sorpresa desagradable

Esto desbloquea la comparación que llevaba meses pendiente.

### 34.1 Los dos motores coinciden al 0,011 %

| | Perplejidad |
|---|---:|
| `llama-perplexity` sobre IQ3_M | **16,3075 ± 0,12123** |
| PyTorch sobre los mismos pesos descuantizados | **16,3057** |
| Diferencia | **−0,011 %** |

Está dentro de la barra de error por un factor de 67, y el sesgo es sistemático y minúsculo, lo que apunta a acumulación en coma flotante entre Metal y MPS, no a un desajuste de protocolo.

Y los cimientos se verificaron uno a uno:
- **Los tokenizadores son idénticos token a token**, 299.078 contra 299.078, **cero divergencias**.
- **290 de 290 tensores mapeados**, sin permutaciones. Se comprobó explícitamente que aplicar la permutación de RoPE estilo LLaMA **empeora** el error de 0,084 a 1,44, es decir, que no hay que aplicarla.
- 121 tensores salen **bit a bit idénticos** (normas y sesgos).
- Protocolo exacto: 584 ventanas contiguas sin solape, 255 objetivos por ventana, **148.920 objetivos**, caché vaciada entre ventanas, sin token inicial.

Se instaló desde binarios precompilados oficiales, sin compilar nada, con Metal incluido. 365 MB descargados en total.

### 34.2 La cifra que hay que batir

| | Perplejidad | Coste |
|---|---:|---:|
| Modelo sin cuantizar, fp32 | **15,1830** | — |
| IQ3_M | 16,3075 | **+7,41 %** |

Ese **+7,41 %** es, por fin, un número medido con el mismo protocolo y el mismo motor. Es contra eso que hay que medirse.

### 34.3 La sorpresa: el IQ3_M del 0,5B no es IQ3

Censo real de los 290 tensores:

| Tipo | Tensores | Bits/peso |
|---|---:|---:|
| **Q8_0** (la tabla de embebido) | 1 | **8,500** |
| IQ4_NL | 96 | 4,500 |
| **IQ3_S** | **21** | 3,438 |
| Q5_0 | 48 | 5,500 |
| Q4_K | 3 | 4,500 |
| F32 | 121 | 32,0 |

**Los bits por peso globales son 5,454, no 3,66.** Porque la tabla de embebido es el 28 % de los parámetros y va a 8,5 bits. **Solo 21 de los 290 tensores llevan IQ3 de verdad**, y son los `ffn_down` de los bloques 2 a 23.

> **Corrección (23-12-2026).** Los bloques 2 a 23 serían 22, no 21. Probablemente son del 3 al 23. Sin comprobar: no hay GGUF para verlo.

Consecuencias para el objetivo de «batir a IQ3 a igualdad de tamaño»:
- **El presupuesto que hay que igualar son 336.804.096 bytes de tensores**, no «3,66 bits × 494 M».
- **En el 0,5B no se puede medir IQ3 de verdad.** Para eso hace falta un modelo mayor, donde la receta no suba de tipo casi todo.

Esto no invalida el objetivo, pero sí cambia el experimento: la comparación honesta en el 0,5B es contra **5,454 bits efectivos**, y quien crea que está compitiendo contra 3,66 se está midiendo contra un fantasma.

---

## 35. Dónde comprar el siguiente byte: la atención, no la tabla

> **Aviso (23-12-2026).** **Los datos de esta sección no se han encontrado** y su pregunta central ya se midió en la sección 54.

Experimento directo: partir del modelo ya comprimido, **devolver un bit a un grupo cada vez** y medir la perplejidad recuperada por megabyte, con comparación pareada por ventana. Eso baja el error típico del contraste de 0,065 a entre 0,002 y 0,011, es decir, multiplica la resolución entre 6 y 30 veces.

### 35.1 El resultado

| Familia | MB al subir un bit | **Δ perplejidad por MB** |
|---|---:|---:|
| **Atención, los 15 grupos con señal** | +3,13 | **−0,0508** |
| Atención (los 24 bloques) | +4,76 | −0,0343 |
| Red de avance (24 bloques) | +35,39 | −0,0098 |
| **Tabla de embebido** | +16,23 | **−0,0061** |

**La atención rinde 3,5 veces más por megabyte que la red de avance y 5,6 veces más que la tabla, y pesa 7,4 veces menos.**

El titular, que es demoledor para el reparto actual: **1,30 MB repartidos entre los 6 mejores grupos de atención compran la misma reducción de perplejidad que los 16,23 MB que `protect` vierte en la tabla de embebido.** Doce veces y media menos bytes.

> **Corrección (23-12-2026).** No consta que los seis grupos se eligieran en ventanas distintas de las que los miden. Si fueron las mismas, la cifra está inflada. No se han encontrado los datos.

### 35.2 Y está donde nadie lo buscaba

El máximo no está en los extremos, sino en los bloques **5 a 8 y 14 a 15** de atención. El grupo campeón es el bloque 5: **0,22 MB compran un −2,7 % de perplejidad**, con t = −6,5. Eso es veinte veces el rendimiento de la tabla.

**Ningún criterio de los auditados predice esto**, y la heurística `protect` del proyecto apuesta justo por los bloques 0 a 3.

### 35.3 El reparto codicioso deja la tabla en el suelo

Con la protección apagada, la tabla recibe **2,129 bits exactos a 2,5, a 2,75 y a 3,0 bits**: el reparto nunca la sube, porque ordena por energía media por byte y la tabla puntúa bajo. **El 27,6 % del modelo se queda en el mínimo** mientras una proyección que es el 0,56 % del modelo llega a 3,86 bits.

### 35.4 Diez megas y medio de tokenizador dentro del presupuesto

> **Corrección (23-12-2026).** Son 10,96 MB, casi once.

Hay **10,96 MB** de archivos de tokenizador y vocabulario contabilizados dentro de la carga útil. Son **0,186 bits por peso en todos los presupuestos**, el 7,4 % del presupuesto a 2,5 bits, **comprando cero calidad**.

Para dimensionarlo: subir todas las teselas un bit cuesta 58,9 MB, así que esos 10,96 MB equivalen al **18,6 % de un bit global**, más que el salto entero de 2,5 a 2,75 bits, que son 14,7 MB. Es una decisión de contabilidad deliberada y está comentada en el código, pero **es la palanca más barata del proyecto**.

> **Corrección (23-12-2026).** Es al revés: 10,96 MB es menos que 14,72 MB (el 74 %).

### 35.5 La campaña no tiene resultado principal

Y esto es lo más urgente de todo el informe.

**No hay ni una sola prueba a 4 bits.** Y 4 bits es el **denominador del único número preinscrito de la campaña**: la variable se llama literalmente `relative_ppl_change_2_5_against_4_percent` en `barrido.py`.

**Ahora mismo ese número es incalculable.** La campaña prometió un resultado que no puede computar.

> **Corrección (23-12-2026).** Ya se calculó: +276,69 % (sección 54).

Cuestan **tres corridas y cuatro minutos**.

### 35.6 Lo que el barrido no puede identificar, y por qué

Los megabytes por familia son **linealmente dependientes** dentro de cada presupuesto: R² auxiliar de 1,000 y factores de inflación de varianza entre 10⁵ y 10⁶. **Los coeficientes individuales de una regresión no existen**; solo son identificables las diferencias, es decir «un megabyte movido de aquí a allá».

Y hay tres enredos concretos que ningún ensayo de los 166 deshace:
1. **`protect` multiplica por cuatro la tabla y los bloques 0–3 con el mismo interruptor.** A 2,5 bits la tabla gana 1,37 MB y los bloques tempranos 5,9 MB, con mejora igual de grande, lo que sugiere que el mérito es de los bloques, no de la tabla. Pero no se puede afirmar.
2. **`diag` mezcla tres cosas**: el escalado del códec, la energía del reparto y 0,3 MB de registros.
3. **Cada cambio de presupuesto vuelve a correr el reparto**, así que «más bits» y «otra mezcla» se mueven siempre juntos.

Confirmado también: **`sensitivity` es ruido** (mediana −0,045, con 7 de 20 pares empeorando), coherente con lo que el proyecto ya sospechaba. Y **`trellis` no mueve ni un byte** en los 40 pares, así que su efecto —mediana de 2.794 veces la perplejidad— es puro códec.

---

## 36. La teoría de la cancelación: correcta, y el hallazgo está en otro sitio

Veredicto en una línea: **no hay ni un error matemático en el documento.** Todo lo que afirma demostrar, lo demuestra. El problema no es la corrección, es la novedad — y lo genuinamente nuevo **no está en el documento, está en los datos del paquete**, y el documento no lo reclama.

### 36.1 La solución exacta es exacta de verdad

Yo había planteado la objeción de que Eckart-Young vale con métrica euclídea pero no con una métrica inducida por las activaciones. **La objeción es correcta en general y no se aplica aquí**, por una razón precisa: la métrica actúa **solo por el lado de la entrada**, y como la matriz del cambio de métrica es **invertible, conserva el rango**. El problema se convierte *exactamente* en Eckart-Young. Los casos NP-duros son los de ponderación **elemento a elemento**, que no es este.

Verificado de forma independiente: la fórmula alcanza el **óptimo global**, comparada contra L-BFGS desde 40 inicializaciones aleatorias en cuatro configuraciones, con una brecha de **7·10⁻¹⁴**.

**Pero es conocido.** Es el Teorema 1 de **QERA** (arXiv 2410.06040) con un ridge añadido; la versión con ridge es la regresión de rango reducido con penalización de Mukherjee y Zhu (2011), y sin penalizar es Izenman (1975). Hasta el aviso de que truncar el ridge sin transformar elige el eje equivocado es el argumento publicado de QERA contra LQER y ZeroQuant-V2.

Diferencias reales, menores pero existentes: el ridge como amortiguación de muestra finita, la normalización **por posición** en vez de por canal, y que se corrige **el estado residual de un bloque entero** en lugar de la matriz de pesos de una capa. La colocación es distinta; las matemáticas del ajuste son las mismas.

### 36.2 Corrijo mi propio encargo

Le pedí al auditor que comprobara si el documento afirma que optimizar bloque a bloque es sistemáticamente subóptimo. **No lo afirma en ninguna línea.** Eso lo puse yo en el encargo, y me lo ha devuelto con razón.

Lo que sí demuestra es más estrecho: que ajustar **el incremento** en vez del **error acumulado** puede empeorar el acumulado. Y esa distinción **ya está publicada**: es la contribución de QEP (arXiv 2504.09629, NeurIPS 2025) y de Qronos.

### 36.3 Qué es teorema y qué es tautología

| Resultado | Veredicto |
|---|---|
| La «identidad de cancelación» | **Correcta pero vacua.** Es la identidad de polarización. **Define cómo medir** la cancelación; no demuestra que exista |
| «Ajustar solo el incremento puede destruir una cancelación» | **Teorema de verdad.** Condición exacta, un *si y solo si*, verificada en **4.000 instancias aleatorias**, con construcción explícita recomputada |
| La cota de propagación | **Correcta pero vacua en aplicación.** La constante de Lipschitz de un bloque **no se estima en ningún punto del paquete**, así que la cota no es evaluable |

Lo notable del teorema de §3.1: **no necesita ninguna hipótesis de independencia**. Solo pide mismas entradas en ambas ramas y que el ajuste sea el óptimo. Todo lo demás es un producto escalar directamente medible. Eso es más fuerte de lo que yo esperaba.

### 36.4 El hallazgo real, que está en `residuals.npy`

Y aquí está lo que de verdad importa. Sobre los diagnósticos medidos en el Qwen real, con las identidades reverificadas a 7,5·10⁻⁸:

- **Los errores de bloques sucesivos están sistemáticamente anticorrelacionados: en 24 de 28 bloques.** Eso **contradice el encuadre acumulativo de toda la literatura**, que habla de crecimiento «aproximadamente exponencial».

   > **Corrección (23-12-2026).** El error acumulado solo baja en una frontera: sigue acumulándose. Un modelo y una calibración no contradicen a «toda la literatura».

- **Pero la cancelación es débil**: mediana de −0,05, y el error acumulado solo **baja** al cruzar un bloque en **1 de 28**. La acumulación domina; la cancelación solo la frena.
- **Y el mecanismo del teorema se observa en la red real**: la rama que ajusta el incremento termina con un error acumulado **14,7 % PEOR que no corregir nada** en datos retenidos, mientras la rama acumulada termina un 2,5 % mejor.

**Eso es una instancia medida, no un juguete unidimensional.**

### 36.5 Qué publicar, si hay algo que publicar

No la solución exacta, que es QERA con ridge. No lo de la pérdida de lenguaje, que es sabido. **Esto:**

> *Los errores de cuantización de bloques sucesivos están sistemáticamente anticorrelacionados en un transformer real; existe una condición exacta y medible bajo la cual corregir el incremento destruye esa cancelación; y en un modelo de 7.000 millones hacerlo resulta peor que no corregir.*

> **Corrección (23-12-2026).** Es peor en error interno (+14,7 %). En perplejidad no está demostrado: +0,53 % [−0,54; +1,48].

Es un **resultado negativo medido contra un supuesto implícito del campo**, y está bien instrumentado. Pero hay que presentarlo como la medición que es, no como teorema: un modelo, 28 bloques, una calibración.

### 36.6 Dos cosas que el documento no dice

1. **La transferencia se desploma.** Reducción del error acumulado: **+53,4 % en calibración frente a +2,5 % en prueba**. La cota avisa en abstracto de que sin límites independientes no hay garantía, pero ese colapso no se informa en ningún sitio.
2. **El método no es competitivo**, aunque la teoría esté bien. Perplejidad: GPTQ oficial 20,92 · cuerpo sin corregir 30,42 · **corrección acumulada 30,16** · corrección incremental 30,58. **La corrección recupera un 0,87 % sobre un cuerpo que está un 39 % por encima de la referencia.**

   > **Corrección (23-12-2026).** Frente al GPTQ oficial citado ahí es un 45,4 %; el 39 % es contra otro control. El 0,87 % tampoco está demostrado: [−2,07; +0,60].

### 36.7 Lo que sí es ejemplar

El código implementa la fórmula **término por término**, con todas las convenciones de signo coincidiendo, y el propio proyecto **asevera las dos identidades sobre los datos reales dentro de su propia tubería**. La batería de pruebas pasa los cinco bloques y reproduce las cifras del documento **al dígito**.

Eso es trabajo serio, y conviene decirlo con la misma claridad con la que se dice lo demás.

---

## 37. Órbitas y robustez: cero errores, cero matemáticas inéditas

Unas cincuenta comprobaciones numéricas, más el contraste de cada constante citada contra el código real. **No hay ni un solo error matemático en ninguno de los dos documentos.** Todas las identidades se verifican exactamente.

### 37.1 Mi sospecha sobre GELU era infundada

Yo había planteado que GELU no es positivamente homogénea, así que no admite el reescalado por neurona que sí admite ReLU, y que el documento podría estar asumiendo una invariancia inexistente.

**El documento lo tiene bien.** Dice literalmente que GELU no es impar ni homogénea de grado uno, y que una rotación ortogonal arbitraria no conmuta con ella. **La simetría que afirma para la red de avance es solo de permutación**, y la demostración cierra. Comprobado numéricamente: el reescalado positivo es invariante con ReLU y **no** con GELU, tal y como el documento advierte.

Único matiz, que no es defecto: no **demuestra** que la permutación sea el grupo completo, solo observa que las otras candidatas fallan. No lo afirma, así que no hay error, pero tampoco hay teorema de caracterización.

### 37.2 La simetría de atención está bien puesta, con una imprecisión

La condición de bloque diagonal **por cabeza** es correcta y bien justificada. Comprobado que una rotación global que mezcla dimensiones de cabezas distintas **rompe** la invariancia, que es justo lo que el documento dice. La nota sobre atención con consultas agrupadas es correcta, y el argumento de por qué RoPE no estorba también.

Y un detalle que merece mención: el documento advierte de que, en el formato de pesos que usa, tomar «el último tercio de todas las filas» para extraer la proyección de valores **sería incorrecto**, porque el orden es por cabeza. Eso es cierto y no es trivial. Es el tipo de cosa que arruina un experimento en silencio.

**La imprecisión real**: impone que la rotación sea ortogonal, pero **el grupo de invariancia exacto es más grande** — basta con que sea invertible. Comprobado numéricamente con una invertible no ortogonal: la salida se conserva. Es una restricción **conservadora**, no un error, y de hecho es lo sensato para cuantizar porque preserva normas. Pero el documento nunca menciona que trabaja en un subgrupo.

### 37.3 El Teorema 1 es correcto, trivial y conocido

La demostración cierra, y en tres líneas. Comprobado con 4.000 muestras aleatorias del conjunto de incertidumbre: nunca se supera el peor caso.

**Por qué es trivial**: el conjunto de incertidumbre es una bola espectral **sobre el momento de segundo orden**, y ese conjunto **tiene elemento máximo** en el orden de Loewner. Así que no hay optimización ninguna: solo se evalúa en el máximo del conjunto.

**Y no es el antecedente que yo esperaba.** No es El Ghaoui y Lebret: ahí la incertidumbre está en la matriz de datos y el resultado es una regularización **no cuadrática**. Aquí está en el momento, y por eso sale carga diagonal exacta. El antecedente correcto es **la carga diagonal como solución minimax en conformación de haz robusta** (Lorenz y Boyd; Vorobyov, Gershman y Luo, 2003), donde la equivalencia es resultado conocido.

**El aviso que importa más que la autoría**: el Teorema 1 **no justifica las constantes del código**. El radio se elige precisamente para reproducir la fórmula que ya estaba escrita. Comprobado línea a línea: la lectura que el documento hace de su código es correcta, pero **es ingeniería inversa — la fórmula vino primero y la interpretación robusta después**. El documento lo admite en dos sitios. *Conviene no confundir reinterpretar con derivar.*

Lo mejor de esa sección no es el teorema: es la discusión de **cuándo deja de valer**. Con traza fija la fórmula ya no es exacta, y con bola de Frobenius el incremento cambia de forma. Eso sí está bien visto.

### 37.4 El error de capa contra la perplejidad: bien demostrado, y más acotado de lo que yo dije

Le pedí al auditor que distinguiera si demuestra que **pueden** moverse en sentidos opuestos o que **lo hacen**. Respuesta: demuestra que pueden, y el documento afirma exactamente eso, ni una palabra más.

Y lo demuestra con **construcción explícita**, verificada entera:

| Caso | Error de capa | Exceso de perplejidad |
|---|---:|---:|
| **A** | **0,0100** | **0,120115** |
| B | 0,0400 | 0,004992 |

**A tiene el error de capa cuatro veces menor y la perplejidad veinticuatro veces peor.**

Las piezas que lo sostienen son exactas: la identidad de descomposición verificada a 10⁻¹⁰ para todo el vocabulario, y la cota superior probada en **20.000 casos aleatorios con cero violaciones**.

**Pero hay que acotar lo que yo dije antes.** Lo escribí como si invalidara medir por error de capa. **No lo invalida: delimita cuándo falla.** Los dos resultados de la sección son complementarios — la cota superior dice que **si el resto de la red está bien condicionado, el error de capa sí controla la perplejidad**. El contraejemplo necesita una lectura deliberadamente anisótropa para romper el orden.

La conclusión correcta es: **el fallo requiere anisotropía del Jacobiano posterior**, no que el error de capa sea mal criterio en general.

Y es un **juguete de dimensión 2**, no una medición. Establece que «menor error de capa implica mejor perplejidad» **no es un teorema**, que ya es algo. Pero no dice nada sobre si el orden se invierte entre los candidatos que el proyecto compara de hecho. Esa sigue siendo la pregunta empírica abierta, y es la que decide si el hallazgo sirve para algo.

**Donde sí tiene filo**: hay un trabajo publicado que **afirma una relación lineal entre el error cuadrático por capa y la perplejidad**. Frente a eso, este contraejemplo es **limpio y explícito**, y acota la universalidad de ese teorema ajeno. Es lo más publicable de los dos documentos, y es una aportación modesta: delimitar un resultado de otros, no producir uno nuevo.

### 37.5 Lo que sí tienen estos documentos

**Describen su propio código con exactitud.** Se contrastaron una a una las constantes, el reparto de bandas, los límites de recorte, el presupuesto de cabeceras, el coeficiente de regularización, los tres valores del factor de mezcla incluido el control de signo invertido, la fórmula de importancia, el comentario literal sobre la factorización triangular, y hasta el hecho de que ninguna variante ajusta el sesgo. **Todo coincide.**

Y los avisos están sistemáticamente bien puestos: que las decisiones encadenadas multiplican el espacio de hipótesis, que ni la pérdida ni el error cuadrático tienen cota universal, que las ventanas contiguas no son documentos independientes, y que centrar con la misma muestra invalida la construcción.

**Eso es trabajo serio y riguroso.** Lo que no hay es matemática inédita — **y los propios documentos no la reclaman**, cosa que conviene decir en su favor.

---

## 38. La capa de selectores de LXIX: tres capas, y solo una funciona

Los manifiestos cuadran: **46 de 46 archivos**. Y se reprodujeron **bit a bit los diez resúmenes** desde los datos crudos, con **diferencia máxima cero** en todas las columnas. Todas las cifras del README cuadran hasta el último decimal. **Ninguna aserción fuerza un veredicto**: las 16 que hay son controles de integridad legítimos.

### 38.1 El oráculo es post-hoc, y el proyecto lo dice

Confirmado por código: es un mínimo **por pregunta** sobre las políticas, **condicionado a que la política acierte**. Usa 45 planes distintos repartidos entre las 3.205 preguntas.

La magnitud, cuantificada:

| | Ahorro | Cubiertas | Faltantes |
|---|---:|---:|---:|
| **Oráculo por pregunta** | 73,02 % | 3.205 | **0** |
| **Mejor política fija a ese presupuesto** | 73,90 % | 2.814 | **391** |
| Mejor política fija sin perder nada | **0 %** | 3.205 | 0 |

Al presupuesto que el README resalta, lo mejor que consigue **cualquier** política fija es perder **391 preguntas**, no cero. Y **ninguna** de las 165 políticas tiene pérdida cero.

**Pero el proyecto lo declara honestamente** en casi todos los sitios: el propio código dice «no es un selector desplegado», el README dice «no es un algoritmo operativo ni demuestra una cota universal», y el protocolo dice que el oráculo usa las etiquetas de prueba solo como diagnóstico.

**La excepción, y es un error real.** El README describe un script diciendo que calcula el límite para elegir **una sola política** sin pérdida de aciertos. **Es falso**: el código hace un mínimo **por pregunta sobre métodos**, no la elección de una política única. Demostrado con datos de juguete: informa un 90 % de ahorro cuando la respuesta correcta para una política única es **0 %**. La cota declarada es estrictamente más laxa de lo que el README dice.

### 38.2 La política que el informe promociona no es la que aguanta

Este es el hallazgo estadístico central. Con prueba de permutación de estadístico máximo, 20.000 permutaciones, mucho menos conservadora que Bonferroni:

| Política | Neto | p crudo | **p corregido por la búsqueda** |
|---|---:|---:|---:|
| **E**, la que el informe promociona | +14 | 0,0336 | **0,0723 — no significativa** |
| **H**, relegada a «híbrido conservador» | +22 | 0,00047 | **0,0208 — significativa** |

**E es un artefacto de selección** sobre las 26 celdas con ahorro superior al 60 %. Con Bonferroni queda en 1,000.

¿Y por qué se relegó H, que sí aguanta? **Porque ahorra un 59,27 %, por debajo del listón comercial del 60 %.** Se eligió la política por el umbral de marketing, no por la evidencia.

### 38.3 Dos de las tres capas no sirven

**La puerta no funciona.** Un clasificador con unas cien características, siete planes candidatos, cien valores del parámetro y validación cruzada limpia en tres conjuntos disjuntos consigue 3.157 cubiertas al 60,47 %. **Un umbral fijo consigue 3.168 al 60,60 %**: el umbral fijo **domina estrictamente** a la puerta en ahorro *y* en cobertura, con +32/−15 a su favor (p = 0,0186). Es un resultado negativo nítido que el paquete no subraya.

> **Corrección (23-12-2026).** Mezcla dos puertas. La de 3.157 es la lineal: +25/−14, p = 0,11, no demostrado. El +32/−15 es de la de árbol, con 3.151.

**El conjunto tampoco.** Trece pares discordantes, p = 0,581. Nulo. Y los pliegues eligen políticas **completamente distintas entre sí**, que es la señal de que las diferencias de la rejilla son ruido.

**El rescate es la única capa que aguanta.** +30/−12, neto **+18**, p = 0,0079, y **sobrevive a Bonferroni** sobre los cinco objetivos. Contra la mejor política fija validada cruzadamente: **+11/−1, p = 0,0063**. Cuesta 0,13 puntos de ahorro. Y su eficiencia es mejor que la alternativa: **4.377 tokens por pregunta rescatada frente a 6.175** si en vez de rescatar bajas el umbral.

> **Corrección (23-12-2026).** Frente al umbral fijo gana 4 y pierde 0 (p = 0,125): no demostrado. El otro contraste usa una referencia distinta.

### 38.4 El optimismo por selección es pequeño, el daño está en el valor p

| Capa | Retrospectivo | Honesto, validado cruzadamente | Optimismo |
|---|---:|---:|---:|
| Rejilla del selector | 3.168 | 3.167 | **1 pregunta** |
| Conjunto (27.225 pares) | 3.174 | 3.165 | 9 preguntas |
| Rescate (120 configuraciones) | 3.174 | 3.172 | 2 preguntas |

Es pequeño porque las familias son **cadenas anidadas y muy correlacionadas** — verificado que una contiene a la otra en las 3.205 preguntas. **El daño real no está en el punto estimado sino en el valor p.** Y el ajuste cruzado del rescate **sí lo hace bien**: reproducido desde cero, con optimismo residual de 3 preguntas.

### 38.5 Hay un techo estructural

**3.193 de 3.205.** El filtro documental congelado deja **12 preguntas fuera del alcance de cualquier política de frases**. Sin filtro documental el selector llega a 3.200, así que el filtro cuesta **7 preguntas más**.

### 38.6 Lo urgente: el script del veredicto repetirá el error

`final_frontier.py` es el script previsto para dictaminar cuando lleguen las respuestas de la campaña. **Usa exclusivamente coincidencia exacta.** Se buscó en todo el paquete cualquier métrica de tipo «contiene la respuesta» —`contains`, `substring`, `f1`, `normalize_answer`— y hay **cero coincidencias**.

**Dado que ya sabemos que 56 de las 70 pérdidas son de formato, ese script reproducirá el veredicto negativo por construcción**, exactamente por el mismo motivo que el informe anterior.

**Si la campaña de 86.535 respuestas va a decidir algo, hay que añadirle la métrica permisiva antes de lanzarla.** Es la acción más rentable de toda la auditoría: evita repetir el mismo error con mil veces más cómputo.

### 38.7 Lo que esta capa no puede cambiar

LXIX **no contiene ni un dato de generación**. Las columnas son coste, tokens, acierto, completo, plan y fallo. Y «acierto» es **cobertura de la evidencia anotada, no acierto del modelo**. No hay respuestas ni probabilidades. El README lo dice: no se ejecutó GPU en LXIX.

Así que las cifras que ya conocíamos —46 de 116, 70 pérdidas, 77 ganancias, 56 de formato— **no son comparables con nada de este paquete**, y el paquete no pretende lo contrario.

Y la salvedad que lo cubre todo, que el propio README admite: **las 3.205 preguntas son el banco de desarrollo histórico**. Ninguna validación cruzada interna arregla eso. Ni siquiera la capa de rescate es una evaluación externa.

---

## 39. Cotas y certificados: la «proposición principal» es la que no sirve

Tercer informe matemático. **Ni un solo error.** Todas las demostraciones cierran. Pero hay un problema de presentación que es grave, y dos hallazgos buenos.

### 39.1 La proposición principal de WL6 es vacua donde se aplica

Medida sobre los menús reales del propio paquete, a 2,5 bits por peso:

| | Valor | Contra un objetivo de 0,098 |
|---|---:|---|
| Anchura de la banda garantizada | **0,723 nats** | **7,4 veces el objetivo** |
| **Cota inferior de la proposición** | **−0,369** | **peor que la cota trivial de cero** |
| Cota burda | 0,877 | 9 veces el objetivo |

**La cota inferior es negativa.** Es decir, estrictamente peor que decir «la divergencia es mayor o igual que cero», que es gratis.

Y lo que lo convierte en un problema de presentación y no solo de matemáticas: **esos números ya están guardados en los propios archivos de resultados del paquete**, el código los calcula, pero la tabla que el documento publica **los omite** y muestra solo las otras cotas. Es el caso exacto de una cota correcta pero vacua presentada como teorema.

**La cota que sí funciona es otra**: la cadena de incrementos, reforzada por los planos inferiores. Reproducida de forma independiente, da un margen de 0,0074 a 0,0112 nats sobre un objetivo de 0,098 a 0,113, es decir, **el candidato está certificadamente dentro del 7,6 al 10 % del mejor elemento del menú**. Eso es un resultado útil de verdad.

Y no es inédita: es la cota modular ajustada de una función submodular sobre una cadena, de Iyer y Bilmes — **que el documento cita correctamente**.

### 39.2 La otra cota vacua, ahora cuantificada

La proposición de clases de equivalencia de WL5 ahorra, con los parámetros reales:

| Régimen | Ahorro |
|---|---:|
| 112 claves, 16 niveles | 0,067 bits de 28.672 (**0,0002 %**) |
| **112 claves, 4 niveles — el que usa el código** | **exactamente 0 bits** |

El código recorta a cuatro niveles. **El ahorro es literalmente cero en doble precisión.** El documento dice que «tiende a cero» sin cuantificarlo, en un documento titulado «Cuánta información importa para la atención».

Y hay una tercera: la cota de propagación de WL5 es correcta pero **«no se estimaron estas constantes para Pythia»**, así que tampoco dice nada.

### 39.3 Lo mejor de los tres documentos

**El algoritmo de actualización discreta exacta de WL5.** Correcto, con la demostración cerrada paso a paso. Exacto en los 150 casos de su propia batería (brecha de 4,44·10⁻¹⁶) **y en 4.000 casos nuevos y más duros diseñados por el auditor** (3,55·10⁻¹⁵), con niveles hasta 8, logits escalados y masas que subdesbordan.

Le falta un paso rutinario de redacción —la monotonía de los umbrales dentro de cada posición, que es lo que justifica mirar solo los prefijos— pero es una línea, no un hueco matemático.

Es técnica conocida, y **el documento lo reconoce explícitamente**: «la identidad variacional es conocida; la prioridad del algoritmo de umbrales sigue abierta».

**Y el ejemplo de separación estricta de WL7**, que es el aporte conceptual más claro: demuestra que el refuerzo discreto puede superar **al mejor dual continuo**, no solo al dual evaluado. Verificado al dígito. Esa distinción es justo la que hay que demostrar para justificar toda la sección, y el documento la hace bien.

### 39.4 Otra cota que es un eufemismo

El último eslabón de WL7 §4 da **1,01 nats medidos frente a un objetivo de 0,029: treinta y cinco veces**. El documento lo llama «puede ser muy holgada». No es holgada: no dice nada.

Pero el mayorante del que procede **sí es ajustadísimo**: 0,0295 frente a 0,0294. El mecanismo útil es la tangencia, no su relajación.

### 39.5 Dos cosas buenas que conviene saber

**El certificado aguanta el escalado.** En una prueba propia con 2.000 filas y 50 bloques, las brechas certificadas son del **1,5 %, 4,8 % y 9,2 %** del objetivo, y los dos refuerzos mejoran estrictamente el dual base en todos los casos. **No son un artefacto del juguete de cinco filas.**

**Pero nada de la sección 3 de WL7 está aplicado a escala real.** Se buscó en los 35 scripts del paquete: no hay implementación del barrido, ni de la cota ancla, ni de los precios de consenso. Solo una prueba con **cinco filas**. El trabajo real toma otro camino. Es teoría validada en juguetes, y conviene saberlo antes de presentarla como resultado aplicado.

Y la cota de generalización **nunca se instancia**: ningún script calcula el radio que necesita. Para certificar 0,05 nats harían falta **unos 9.600 documentos independientes**. Es un resultado correcto cuya utilidad depende entera de un número que nadie ha medido.

### 39.6 Las referencias son reales

Las dos citas de arXiv **existen y dicen lo que el documento dice**. No hay citas inventadas, que es más de lo que se puede decir de bastante literatura.

Y un detalle bonito que el documento no menciona: el punto de tangencia de su banda es **exactamente la media logarítmica** de los dos extremos, y por eso cae siempre dentro del intervalo.

### 39.7 Lo que hay que cambiar antes de enseñarlo

1. **La «proposición principal» de WL6 no puede seguir llamándose así.** Presentarla como el andamiaje que motiva la cadena de incrementos, y poner la cadena más los planos como resultado principal. **Publicar los números de la banda en vez de omitirlos refuerza la credibilidad del resto**, no la debilita.
2. Declarar la hipótesis de positividad en el enunciado de la proposición de WL7, no solo en el párrafo del algoritmo y el comentario del código.
3. Añadir la línea de monotonía de umbrales en WL5.
4. **Nombrar el lema de Hoeffding y la equioscilación de Chebyshev** donde se usan. Citar el precedente es más fuerte que redescubrirlo: deja claro que lo nuevo es la aplicación.
5. Cuantificar el cero de WL5 en vez de decir «tiende a cero».
6. Decir que la sección 3 de WL7 solo está validada en juguetes.

### 39.8 Y el cabo que hay que seguir

Hay un documento aparte, `Certificado7.md`, que no entraba en este encargo y donde vive **la reivindicación fuerte**: optimalidad global **única** verificada sobre 8⁵⁰ asignaciones del cabezal de Pythia-70M, con un núcleo en C++ que usa **redondeo dirigido** y una serie truncada con cola acotada.

**La búsqueda de precedentes no encontró nada que combine certificado de optimalidad, selección discreta de cuantización y divergencia del cabezal de vocabulario.** Si ese núcleo es correcto, es un resultado computacional serio.

> **Corrección (23-12-2026).** Es correcto pero tiene poco efecto: el segundo candidato queda a 0,00000006 nats y gana el 53 % de los remuestreos (sección 49).

Es, con diferencia, **la pieza con más posibilidades de ser inédita de todo el conjunto**. Ya está en auditoría.

### 39.9 Un apunte justo

El auditor cierra con algo que merece figurar: **el nivel de autocrítica declarada en los tres documentos —contraejemplos de transferencia, «no se ha establecido prioridad bibliográfica», «verificar una sola configuración no proporciona ese control uniforme»— está por encima de lo que se ve en la mayoría de preprints del área.**

---

## 40. El banco congelado: ya existe y mide

Esto no es una crítica más, es el recambio. Hay un banco de pruebas escrito, ejecutado y validado, con seis órdenes, registro de huellas, reanudación exacta y 13 salvaguardas que pasan.

### 40.1 Reproducibilidad exacta

Dos ejecuciones independientes del control sobre las mismas 128 ventanas dan perplejidad **22,812270431687814** en las dos, **idénticas en todos los dígitos de doble precisión**. La comparación emparejada de una contra otra da **0,0000 % con intervalo de anchura nula** por los cuatro métodos.

Eso es lo mínimo que un banco debe garantizar, y ahora está garantizado.

### 40.2 La resolución del protocolo histórico, medida con su propia dispersión

| Tamaño de muestra | Semianchura del intervalo |
|---|---:|
| **144 predicciones** | **±117 %** |
| 2.048 predicciones | ±31,5 % |
| 128 ventanas | ±7,1 % |

Y para el acierto top-1 con 144 predicciones: ±8,03 puntos binomial, **±14,53 puntos agrupando por ventana**. El ±6 a 9 puntos que yo había estimado **se reproduce exactamente**.

> **Corrección (23-12-2026).** Lo medido es ±8,03 o ±14,53 puntos; el segundo queda fuera de «6 a 9».

**Alcance:** estas cifras son de la perplejidad absoluta, sin emparejar. **No se aplican a comparaciones emparejadas** sobre los mismos tokens, como GPTQ frente a WL27, que tienen bastante más resolución y necesitan su propio intervalo.

### 40.3 Por qué emparejar lo cambia todo

| Candidato | Desviación emparejada | Sin emparejar | **Reducción** |
|---|---:|---:|---:|
| 8 bits | 0,008984 | 0,558030 | **×62,1** |
| 6 bits | 0,019194 | 0,556986 | ×29,0 |
| 5 bits | 0,028930 | 0,560123 | ×19,4 |
| 4 bits | 0,059688 | 0,553143 | ×9,3 |
| 3 bits | 0,188665 | 0,627304 | ×3,3 |

**Emparejar divide la dispersión entre 9 y 62.** La dispersión sin emparejar es ~0,56 pase lo que pase: es la variabilidad entre textos, que el emparejamiento cancela entera.

> **Corrección (23-12-2026).** Es entre 3,3 y 62: faltaba la fila de 3 bits de la propia tabla.

Y un detalle que hay que tener en cuenta al planificar: **la dispersión emparejada crece con la magnitud de la perturbación de los pesos, no con la de la perplejidad.** A 8 y 6 bits la degradación es la misma y la dispersión se duplica. **Hay que medirla por par, no suponerla.**

### 40.4 La cifra que resume todo el problema del proyecto

> **Corrección (23-12-2026).** Esas ventanas son para comparar sin emparejar, y el proyecto sí emparejaba. Emparejando hacen falta de 16 a 589. No es «la distancia exacta».

**Sin emparejar harían falta entre 13.249 y 17.039 ventanas, es decir, de 3,4 a 4,4 millones de predicciones.**

El protocolo histórico medía entre **144 y 2.048**.

Esa es la distancia exacta, por fin cuantificada.

### 40.5 Cuántas ventanas hacen falta de verdad

Con 128 ventanas de 256 tokens, el modelo de 0,5B **resuelve un 2 % siempre que la degradación real no pase de ~1 %** (semianchura de 0,57 a 0,86 %).

| Degradación real | Ventanas necesarias |
|---|---:|
| 0 % | 16 a 48 |
| 0,5 % | 29 a 86 |
| 1 % | 65 a 194 |
| **1,5 %** | **260 a 589** |

Corrigiendo por autocorrelación —el tamaño efectivo es 79,9 de 128— hay que multiplicar por **1,6**.

Y hay un **límite material**: el corpus de prueba rinde 1.147 ventanas máximas. Los escenarios de hasta 590 caben; los de miles, no. Para esos hace falta un segundo corpus, que es exactamente lo que ya habíamos concluido por otra vía.

### 40.6 Confirmación independiente de los 0,186 bits

La contabilidad del control da **16,186572 bits por parámetro contando todo** y 16,000523 contando solo tensores. La diferencia son **0,186 bits por parámetro de tokenizador**, el **6,2 % de un presupuesto de 3 bits**, en archivos que no son pesos.

Es exactamente la misma cifra que encontró el mapa de sensibilidad por otro camino. **Dos mediciones independientes coinciden**: esos 0,186 bits están ahí y no compran nada.

> **Corrección (23-12-2026).** No es una confirmación independiente: es la misma suma de los mismos archivos de tokenizador (0,1860 bits).

### 40.7 Un fallo encontrado por su propia prueba, y bien resuelto

La prueba de reanudación descubrió que el evaluador **interrumpía la lectura en la primera línea malformada**, descartando en silencio los 68 registros válidos posteriores y repitiéndolos en cada relanzamiento. Se corrigió, y **la campaña entera se volvió a ejecutar** para que ninguna medición arrastrara huella de código obsoleta.

Así es como se hace. El registro de particiones sobrevivió a las dos campañas y confirma que las 26 evaluaciones se midieron **sobre los mismos tokens**.

### 40.8 Lo que falta para el 7B

Tres bloqueantes reales:

1. **Memoria**: materializa los logits completos en float32. Con ventanas de 2.048 son 1,2 GB sobre 14 GB de pesos. Falta trocear el cabezal.
2. **Carga**: solo safetensors. Faltan las rutas de los formatos cuantizados y, sobre todo, **GGUF no se puede evaluar en absoluto** — un IQ3 en GGUF queda fuera sin un adaptador, y antes de comparar nada habría que verificar que da la misma pérdida que la vía normal sobre el modelo sin cuantizar.

   > **Corrección (23-12-2026).** Vale para ese banco. En la sección 34 se evaluó convirtiendo los pesos y coincidió al 0,011 %.

3. **Disco**: unos 14 GB por candidato, **100 GB para una campaña**. Aquí hay 4,4. **La parte de 7B no cabe en este Mac.**

   > **Corrección (23-12-2026).** La campaña completa no cabe, pero la capa de salida del 7B sí se examinó después (secciones 61 y 66).

Y una advertencia de método que el proyecto ha estado pasando por alto: **los bits medidos sobre un directorio y la perplejidad medida sobre pesos reconstruidos en memoria son dos mediciones de cosas distintas y no deben juntarse en una sola afirmación.** Sigue faltando la prueba de recarga equivalente.

---

## 41. Imagen y fotónica: el ahorro desaparece donde se cuentan los fotones

Las **18 cifras porcentuales declaradas cuadran**, con desviación máxima de 0,03 puntos. No hay un solo error de cálculo en los cuatro documentos. El problema no está en la aritmética: está en **qué se cuenta y contra qué se compara**.

### 41.1 Una corrección a mi propia sospecha

Yo avisé de que contar una sola exposición por coeficiente de Hadamard es un error fácil de cometer. **Los documentos no lo cometen** donde hay patrones físicos: cuentan 8.192 = 2 × 4.096, y 2.400 = 120 × 2 × 10. Las exposiciones están bien contadas.

El fallo está en otro sitio: **en los ensayos donde el método gana, la unidad de ahorro no son exposiciones, son escalares en un archivo.**

### 41.2 El patrón que lo resume todo

| Ensayo | Unidad del ahorro | ¿Cuenta pares? | Resultado |
|---|---|---|---|
| Glasgow 1215 (dos versiones) | lecturas físicas | **Sí** | **PIERDE** |
| Glasgow 1133 | repeticiones físicas | n/a | gana en 1 de 4 canales |
| EuroSAT, AdaHSI, Indian Pines, ABU | **escalares de un archivo** | **No** | gana |

**Los dos únicos ensayos donde las exposiciones están bien contadas son los dos únicos donde el método pierde.**

> **Corrección (23-12-2026).** Más abajo se cuentan cuatro derrotas. Además, estos dos son versiones de un mismo ensayo.

### 41.3 El 50 % de ahorro es en realidad un 23,4 % de sobrecoste

Usando **el propio modelo de varianza del documento**:

| | Error cuadrático por píxel | Exposiciones |
|---|---:|---:|
| Par completo | 0,031250·v | 8.192 |
| Lectura «barata» | 0,077148·v | 4.096 |

La razón es elemental y está en el propio texto: la lectura barata **arrastra el error del total**, y su varianza es **cinco veces** la de una lectura simple. Se ahorra una exposición y se compran cinco veces el ruido.

> **Corrección (23-12-2026).** Cinco veces frente a una lectura simple. Frente al par con el que se compara son 2,47.

Consecuencia: **para igualar el ruido hacen falta 10.112 exposiciones frente a 8.192.** El ahorro del 50 % se convierte en un **sobrecoste del 23,4 %**. Y a igual presupuesto, el esquema barato es **11,1 % peor en error**.

El remate está en el propio documento: con su umbral de calidad, **a 20 dB solo 74 de 162 bandas admiten la lectura barata y 82 quedan sin resolver**. El ahorro real es como mucho del 22,8 %, y solo aceptando no medir la mitad del espectro.

### 41.4 Y otro 50 % que puede ser 0,24 %

En el ensayo alternado, el propio documento advierte: *«alternar particiones puede exigir dos series de máscaras»*. Si es así, el ahorro de 75.636 a 37.728 valores corresponde a **2 × 37.728 = 75.456 exposiciones: un 0,24 %**. No está resuelto, y no se puede resolver desde el texto: depende del montaje.

### 41.5 El control de una versión invalida la anterior

Esto es grave y no está en ningún documento.

| | Presupuesto | Error |
|---|---:|---:|
| Control de XLVI | 14.848 valores | 55,59 |
| **Control de XLVII, mismo presupuesto** | **14.848 valores** | **8,63** |

**6,44 veces mejor con los mismos valores.** Es decir: **todas las victorias declaradas en XLVI se obtuvieron contra un control que estaba 6,4 veces por debajo de lo alcanzable.** Las comparaciones de XLVI quedan vacías retroactivamente — y la primera línea de XLVII, que dice superar a XLVI, es una victoria contra un control que el propio XLVII acaba de invalidar.

### 41.6 El aporte propio aislado es del 0,2 al 0,7 %

En la detección de anomalías, **el método sin su truco de contraste es peor que la referencia básica** (0,3579 frente a 0,3683). El salto lo produce el contraste local, que también se aplica a los controles y los sube igual. Y en reconstrucción, la ablación cuantifica la máscara aprendida en **0,67 %** sobre el orden natural. El propio documento: *«casi todo el beneficio de la máscara aprendida se reproduce con orden natural»*.

Contra controles fuertes el balance es: **pierde cuatro, empata uno**. Pierde contra la red completa (0 de 2.713 teselas), contra la malla densa (0 teselas), contra el presupuesto completo en Glasgow, y contra **Cake Cutting**, que es una ordenación publicada. Empata en anomalías, con intervalo [−0,0575, +0,0823] que contiene el cero.

### 41.7 La garantía de 15 cambios, en contexto

Con 120 proyecciones y 256 variables se garantiza detectar hasta **15** cambios. Pero el límite teórico para 120 filas permite **hasta 120**, y **una matriz aleatoria lo alcanza casi seguramente**.

**15 es el 12,5 % de lo que da una matriz aleatoria del mismo tamaño.** Puede ser el precio de la restricción física, pero **los documentos no reportan ese parámetro de su matriz ni comparan contra un control aleatorio**. Es un control que falta y cuesta veinte líneas de código.

Y el margen de la garantía es vacuo en la práctica: el peor par equilibrado mueve la lectura **el 0,102 % de la amplitud**. Tres órdenes de magnitud por debajo de la señal.

### 41.8 El hallazgo estratégico: están en el régimen equivocado

Esto es lo más importante de toda la división, y no aparece en ningún documento.

**La ventaja del multiplexado existe solo cuando domina el ruido del detector, y se cancela exactamente cuando domina el ruido de fotones.** Con ruido de Poisson la literatura es unánime: no hay efecto neto. Con líneas de absorción, el multiplexado llega a ser una **desventaja**.

**XLVI y XLVII invirtieron su esfuerzo entero en luz diurna visible, que es el régimen donde el multiplexado no puede ahorrar nada por física.**

El régimen donde sí podría funcionar —infrarrojo de onda corta y media, Raman, espectroscopía por transformada de Fourier, fluorescencia, baja luz— **es el único que no se ha tocado**. Y es, precisamente, el régimen de los datos de Glasgow.

> **Corrección (23-12-2026).** Sí se ha tocado: Glasgow, que se ensayó, es de ese régimen.

### 41.9 Un posible artefacto que explicaría la mitad del resultado

El conjunto de datos multiespectral **remuestrea todas las bandas a una rejilla común de 10 metros desde resoluciones nativas de 10, 20 y 60**. De las diez bandas objetivo, **seis son nativamente de 20 metros y tres de 60**.

Medir la media de un bloque de una banda cuyo píxel nativo ya cubre más que el bloque **no descarta casi información, porque el remuestreo ya la suavizó**. Eso podría explicar por sí solo buena parte del «basta la mitad».

**Ningún documento estratifica los resultados por resolución nativa.** Rehacer las tablas desglosadas cuesta horas y es, junto con el experimento decisivo, lo que más probabilidad tiene de derribar la línea.

### 41.10 El veredicto justo

Los cuatro documentos son **inusualmente autocríticos**. Declaran sus negativos —cero de 2.713, cero de 640, un selector descartado para inspección crítica, el intervalo que contiene el cero, la derrota frente a una ordenación publicada—, nombran sus propias confusiones y **no prometen ahorro monetario**.

La frase con la que cierra el auditor merece figurar entera:

> **El riesgo no está en los documentos: está en cualquier resumen que extraiga «mitad de valores, misma calidad» y pierda la cláusula de al lado.**

Y hay que decirlo: el resumen de proyecto que he visto hace exactamente eso.

### 41.11 Lo que no se pudo comprobar

**Ninguna demostración.** Los dos archivos que contienen las pruebas no están en el material recuperado. Donde las tablas dicen «demostración», léase **«declarado como demostrado, prueba no disponible»**. La única excepción es un teorema de imposibilidad que sí está expuesto completo, y es correcto.

Tampoco hay ni un archivo de datos de respaldo, ni se pudo auditar la fuga reconocida de **742 teselas** de entrenamiento que estaban en la lista de prueba.

**En las cuatro versiones no se capturó ni un solo fotón nuevo.**

---

## 42. Sensores, telemetría y adquisición adaptativa (XXII, XXV–XXVII, XXXI, XXXII)

Solo hay texto, sin código ni datos: se ha comprobado la aritmética y la coherencia, **no se ha reejecutado nada**. Las cifras marcadas con ✓ las he contrastado además yo contra el documento original.

### 42.1 Qué respaldo tiene cada cosa

| Tipo | Qué hay |
|---|---|
| Demostración | Intervalos y extremos exactos (XXV), certificado óptimo de ventanas (XXVI), consultas ⌈n(e+1)/B⌉ (XXXI), identidad residual (XXXII). Varias remiten a archivos de teoría que no vinieron |
| Simulación | Todas las consultas colectivas de XXXI y XXXII, el ruido añadido y los fallos |
| Retrospectivo sobre datos ajenos | Maíz, UCR, dígitos, tratamiento de aguas |
| **Medido en un instrumento** | **Nada**, en ninguno de los seis. Los documentos lo declaran |

### 42.2 El ahorro depende del precio de cada lectura ✓

Tabla de tarifas del propio XXXI, frente a XXX:

| Coste relativo de una suma ponderada | Ventaja |
|---:|---:|
| 1× (igual que una pregunta sí/no) | **70,58 %** |
| 2× | 43,48 % |
| 5× | **9,35 %** |

Además, el método hace participar a cada posición **1,72 veces de media** (1.413.016 participaciones para 820.864 posiciones). Si el coste del aparato crece con esas participaciones, sale más caro que leer una a una.

### 42.3 El único balance con tiempo de instrumento es negativo ✓

En Interacciones L, la regla automática ahorra 20.000 s y calibrar cuesta 128.000 s: **saldo de −30 horas**. Es un cálculo sobre registros existentes y supone que la calibración se hace expresamente para esos 74 lotes; repartida entre muchos más, el saldo podría cambiar.

### 42.4 Las 56, 78 y 100 lecturas ✓

El auditor de esta rama informó de que no existían. **Es incorrecto:** están en LX–LXI, fuera de los textos que revisó. `LXI/WeightLab.md` recoge 600 ejecuciones simuladas: 40 con 56 lecturas, 320 con 78 y 240 con 100, media 85,33, sin errores ni abstenciones observados. Son 120 señales artificiales en cinco modalidades, no 600 instrumentos.

### 42.5 Sensores de gases ✓

QR obtiene 0,1682 de error frente a 0,1790 y 0,1895 de los selectores del proyecto. Es una prueba de reconstrucción sobre características derivadas, distinta de decidir alertas con certificado.

### 42.6 Límites encontrados

- La garantía de EXP3 en XXVII es vacua en sus parámetros y no cubre el selector que se entrega; el documento lo reconoce.
- XXV, XXVI y XXVII eligen la variante ganadora después de ver resultados; también lo reconocen.
- El ruido se modela sumándolo a registros limpios completos. No representa una adquisición corta real.
- En XXV, 347 de 357 alteraciones construidas dejaron insuficiente el parámetro de seguridad sin que saltara la alarma.
- Novedad: casi todo es aplicación de técnicas conocidas. El candidato con perfil propio es el uso de cortes mínimos para acotar el margen durante la adquisición (XXV §3.2). Falta su demostración completa.

### 42.7 Primer experimento

Sobre los datos públicos de Glasgow, que tienen repeticiones reales: **a igual número de exposiciones**, comparar pocos patrones muy repetidos contra la base completa menos repetida, más un control que no mide nada. Métrica: detección de defectos inyectados. 74 pares dan un 80 % de potencia para un efecto estandarizado de 0,29. **Si los pocos patrones no ganan, el ahorro era contable.** Coincide con el experimento propuesto para imagen: basta con uno para decidir las dos divisiones.

### 42.8 Mercado

Encaja donde cada lectura es un ensayo que se factura: laboratorios de aguas, medio ambiente o control alimentario. Es una hipótesis comercial, sin validar con clientes. En sensores que leen todos los canales a la vez, leer menos no ahorra nada.

---

## 43. Conciliación de sistemas remotos (XLV, XLVI, LX)

Los datos de LX se han reanalizado desde los archivos crudos; de XLV y XLVI solo hay texto.

### 43.1 Rateless IBLT: reproducido, no batido

15 de 15 reconstrucciones correctas sobre 15 capturas públicas del proyecto CertainSync, ejecutando el código de sus autores: 14.890 símbolos para 10.880 diferencias, **1,369 por diferencia**. No hay todavía códec propio, ni medida de bytes, latencia o CPU, ni comparación con Minisketch. Respaldo: prueba retrospectiva.

### 43.2 SQL centralizado: negativo claro ✓

180 decisiones, base en memoria con índice:

| Método | Tiempo | Llamadas | Tokens de evidencia |
|---|---:|---:|---:|
| `LIMIT/OFFSET` | 41,9 ms | 180 | 2.590 |
| `COUNT` | 83,0 ms | 180 | 2.590 |
| **Parada anticipada (propio)** | **358,4 ms** | 1.135 | 6.780 |
| Consultar todas las particiones | 1.005,1 ms | 2.880 | 13.530 |

Pierde también en llamadas y en datos enviados, así que aquí **no** hay ventaja de red que rescatar. Sin índice cambia: 397,6 ms frente a 438,2 de `LIMIT/OFFSET`, con orden inestable entre campañas.

### 43.3 Lo propio: decidir con fragmentos que pueden mentir ✓

Con hasta 2 respuestas corrompidas, 2.520 escenarios simulados por política y cero decisiones erróneas:

| Política | Coste | Frente a consultarlo todo |
|---|---:|---:|
| Consultar todo y verificar | 179.232 | — |
| Orden fijo | 111.177 | −38,0 % |
| **Más barato primero** | **83.694** | **−53,3 %** |
| Adaptativa | 83.694 | −53,3 %, con más CPU |

La versión adaptativa **no aporta nada** sobre ordenar por precio. Las cotas sí están verificadas por enumeración. Supone tamaños y rangos fiables, y un número máximo de fallos conocido.

### 43.4 Primer experimento

16 fragmentos con latencia de red simulada (0,5, 5 y 50 ms) y hasta 2 corruptos: el método propio, que pregunta **de uno en uno**, contra lanzar las 16 preguntas **a la vez**. La línea cae como solución de latencia si preguntar a la vez es más rápido, que es lo esperable con red lenta. Quedaría entonces la reducción de consultas, útil solo si cada consulta cuesta dinero.

### 43.5 Mercado

Hipótesis, sin validar: conciliación **entre organizaciones que no pueden centralizar sus datos ni se fían del recuento ajeno** (interbancaria, interconexión de telecomunicaciones, coaseguro). En cadenas de bloques ya hay software libre maduro.

---

## 44. Adquisición de información humana (LII, LIII)

### 44.1 CIFAR-10H: la entrega dice 157, no 203 ✓

LII documenta 2.414 participantes comprados de 2.571: **157 evitados, 6,11 %, 235,50 USD**. La cifra de 203 encargos (7,9 %) del resumen no aparecía en la entrega; tampoco la de 29–34 % de votos. **Después se recuperó su origen: el informe de LV** (sección 58). Lo más parecido es 27,86 % en Snow (6,09 de 21,86 USD). **No encontrada no equivale a falsa:** faltan 30 versiones, entre ellas LI, dedicada a economía. Mientras no aparezca la fuente, la cifra citable es 157.

> **Corrección (23-12-2026).** La sección 59 no reproduce ni 157 ni 203. Lo citable son 18 encargos con cinco rondas y 136 con cincuenta eligiendo encargos.

### 44.2 ¿Es un ahorro realizable?

El **mecanismo** sí puede funcionar en vivo: para cuando el ganador ya no puede cambiar, usando solo votos comprados. La **prueba** es retrospectiva, sobre juicios ya recogidos: no se canceló ningún encargo. Los 235,50 USD son, en palabras del propio informe, el sobrecoste máximo admisible: si coordinar las rondas cuesta más que ese 6,11 %, no hay ahorro.

Si interesa la distribución completa de opiniones, esta regla no la conserva.

### 44.3 Primer experimento

Primero, gratis: repetir la simulación con el orden real de llegada y cobrando cada ronda. Si sobrevive, un piloto en vivo con dos brazos (compra fija contra compra en 5 rondas con cancelación), midiendo dólares pagados con comisiones. **Cae** si el gasto neto no baja o si cambian más del 1 % de los ganadores.

### 44.4 El maestro LIII

Su aritmética recalculable es correcta y no exagera las versiones que resume. Pero muchas cifras propias remiten a archivos que no vinieron en la entrega, así que no se pueden confirmar.

---

## 45. Fundamentos (II–IX)

Se reejecutaron los verificadores de siete de las ocho versiones (III a IX) y las salidas coinciden; varias, byte a byte. De II solo se leyeron las salidas archivadas. No se repitieron las búsquedas largas ni lo que exige descargar datos.

**El algoritmo madre, en una frase:** elegir las mediciones más baratas para que todos los casos compatibles con lo medido den la misma respuesta dentro de un margen, con una prueba que otro pueda comprobar. Ese marco ya existe (complejidad basada en información). Lo posiblemente propio son resultados exactos concretos: las piezas obligatorias de III, los tramos impares de VII y la ventana óptima de IX. Falta una revisión bibliográfica externa.

**Lo que hay que saber antes de venderlo:**

- **IX pierde contra guardar el máximo de cada bloque ✓:** a 8 kW y 15 minutos, 4.971 lecturas el certificado mínimo, 9.666 en orden temporal y **1.784** con el máximo, que es lo que ya hacen formatos como Parquet.
- **VII garantiza mejor, pero no predice mejor:** al mismo presupuesto, elegir los datos más recientes tuvo menos error real a 1 y a 60 minutos, y predecir «sin cambio» ganó a todos. Cálculo del auditor sobre los datos incluidos.
- **Cotas correctas pero inútiles en su uso:** la de pérdida de II ✓ (a 8 borrados permite perder 0,156 cuando el valor total es 0,057) y la B/2 de VIII.

**Primer experimento:** la selección certificada contra la trivial, con el mismo número de datos, en otra vivienda pública. Cae si la trivial no es peor.

---

## 46. Contexto, tokens y caché (LX–LXVI)

LX a LXIV se recalcularon desde los resultados por pregunta y **no apareció ninguna discrepancia**. LXV y LXVI solo tienen texto.

| Comparación | Ganadas / perdidas | Lectura |
|---|---:|---|
| LX contra BM25, 1.000 preguntas | 251 / 15 | gana con claridad |
| LX contra clasificador sencillo, HotpotQA, mismo presupuesto | 1 / 42 | **pierde** |
| LXI contra clasificador sencillo, HotpotQA | 3 / 4 | empate |
| LXII contra clasificador sencillo, generación | 0 / 0 | empate |
| LXII contra contexto completo, 150 preguntas ✓ | 18 / 5 | gana, p = 0,011; frágil si se corrige por varias comparaciones |

**Ahorrar tokens funciona; la arquitectura propia no ha demostrado ventaja sobre un clasificador sencillo con el mismo presupuesto.**

**La caché decide si hay ahorro de dinero ✓.** Con los precios hipotéticos del proyecto:

| Situación | Comprimir siempre | Regla que decide cuándo |
|---|---:|---:|
| Sin caché | +49,5 % | +49,5 % |
| El original aprovecha un 50 % y al comprimir se pierde | +9,7 % | +19,8 % |
| El original aprovecha un 80 % y al comprimir se pierde | **−71,1 %** | +1,9 % |
| Los dos conservan un 80 % | +46,4 % | +46,4 % |

El punto de equilibrio de comprimir siempre, perdiendo la caché, está en el **56,2 %**.

**LXVI:** 11 de 30 repartos cumplen a la vez más del 50 % de ahorro y cero pérdidas. Los repartos comparten palabras, así que no son 21.000 casos independientes, sino unos 2.000.

**Primer experimento:** 1.000 preguntas nuevas midiendo la **factura real** por respuesta correcta, con el original usando bien la caché y el clasificador sencillo como tercer brazo. Cae si no ahorra al menos un 20 % o si pierde más del 1 % de aciertos.

---

## 47. Inspección y detección (XXVIII–XXX, XLIX, L, LII–LIV, LVI, LVII)

Con código solo venían LVI y LVII, más LIV dentro de LVI. El resto es texto.

### 47.1 La regla central: medir directamente lo que decide ✓

LII, 45.032 imágenes con mediciones **simuladas**. Controlar solo el error medio ahorra un 54,14 %, pero deja escapar picos. Comprobar también el pico leyendo píxeles uno a uno baja el ahorro al 16,46 %: se pierde el 69,6 % de lo ganado.

LIII muestra que **ese coste depende del aparato** ✓:

| Cómo se comprueba el pico | Ahorro que queda |
|---|---:|
| Leyendo píxeles uno a uno | 16,46 % |
| El sensor da el máximo de cada bloque de 64 | **53,08 %** |
| El sensor da el máximo global | 54,04 % |
| Se pide el máximo de 64, pero hay que leer los 64 | −14,10 % |

La causa: un error medio pequeño no excluye un defecto grande en un solo punto. Para confirmar que hay un pico basta encontrar uno; para confirmar que **no** lo hay, hay que descartar todos.

### 47.2 Afirmaciones comprobadas

| Afirmación | Resultado |
|---|---|
| XLIX: mínimo de k + 2f lecturas | La demostración cierra. Pero el diseño de 23 lecturas exige cambios mayores que 560 veces la unidad de error, 1.120 pasos del digitalizador: poco práctico |
| XLVIII: detecta 15 cambios y falla con 16 | El fallo con 16 es posible y se ha construido un ejemplo. **La garantía de 15 no se puede comprobar:** falta la matriz en la entrega |
| LIV: mínimo de 27 | Vale para una familia concreta y para **un** cambio con 4 lecturas defectuosas. El ejemplo de 27 se ha verificado; la búsqueda completa no se repitió |
| LIV: 60,09 % menos lecturas que ir una a una | Reproducido. Solo compensa si una suma colectiva cuesta menos de unas 7 lecturas individuales |
| LVI: parada secuencial | Matemática reproducida. Mejora en casos sintéticos y **0,00 % en dígitos reales** |
| LVII: 111 lecturas | Cota reproducida dígito a dígito (0,00076787739) |
| LVIII: 100 lecturas ✓ | Falta el ZIP, pero LX la cita como criterio de LVIII. Documentado de forma indirecta |
| LV: 97,44 consultas y cota del 0,0903 % ✓ | Aparece en la guía y en el historial recuperado de LV (sección 58), sin código ni datos. Sin respaldo comprobable |

El auditor afirmó además que ninguna selección de 120 filas puede detectar 16 cambios. No queda demostrado: su cálculo es un promedio sobre selecciones al azar.

### 47.3 Cuidado con las cotas de riesgo

Las cotas del 0,1 % acotan «aceptar **y** equivocarse», no «equivocarse cuando ya se ha aceptado», que es lo que entendería un cliente. LIII lo advierte y da el dato honesto: con 552 aceptaciones y cero errores, el límite al 95 % es de alrededor del **0,54 %**.

### 47.4 Primer experimento

Medir en **un aparato real** cuánto cuesta una suma colectiva frente a una lectura directa, y si ofrece el máximo por bloque sin leer todos los puntos. Con comprobación de picos píxel a píxel, la suma tiene que costar **menos de 1,36 lecturas**; sin ella, menos de 2,18. Cae si supera el límite y no hay máximo nativo.

### 47.5 Mercado

Hipótesis, sin validar: inspección en línea donde el defecto es un punto aislado y el sensor ya da un indicador por zona, como placas, obleas, termografía de baterías o cuadros eléctricos.

---

## 48. WeightLab 27: comprobado con el archivo congelado

- **Integridad:** los 73 archivos del paquete y el binario cuadran con sus SHA-256. `verify.py` pasa y reproduce las perplejidades guardadas.
- **Formato:** enteros de 4 u 8 bits con una escala FP16 por cada 128 pesos; 20 de cada 64 filas a 8 bits.
- **Memoria:** servida directamente desde los bytes comprimidos en la GPU de Apple, la capa pasa de 1.107 a 370 MB (286 con todo a 4 bits). Es la primera medición de memoria, no de disco. Corrige lo dicho en 27.3: el formato **sí** se puede ejecutar sin descomprimir.
- **Rival que faltaba:** en los datos del propio proyecto, la salida entera a 4 bits ocupa 281 MB y obtiene 77,14 de perplejidad, frente a 366 MB y 77,45 de WL27. La diferencia **no es concluyente** con 6 ventanas, pero obliga a compararlas en la prueba nueva.

   > **Corrección (23-12-2026).** Resuelto en la sección 61: la de 4 bits es claramente peor en inglés (+3,33 % frente a +0,41 %).

- **Reproducido de forma independiente:** con el binario congelado y el GPTQ oficial, 76,8927 y 77,4465 de perplejidad y 36 aciertos en ambos, con diferencias de cienmilésimas por token.

Detalle y criterios en `PREREGISTRO_WL27.md`.

---

## 49. El certificado de optimalidad (WL7): correcto, con poco efecto práctico

- **La prueba es correcta.** El auditor revisó cada operación con redondeo dirigido, comparó el logaritmo con alta precisión en más de 5.000 puntos sin violaciones y reimplementó la cota. La he reejecutado yo ✓: verifica las 350 exclusiones y deja una sola configuración entre 2¹⁵⁰. No las enumera: las descarta con cotas.
- **Lo que certifica importa poco.** El segundo mejor candidato queda a 0,00000006 nats. Al remuestrear los 12 textos de calibración, gana al «óptimo» el 53 % de las veces (cálculo del auditor). Y optimiza un objetivo intermedio: la perplejidad final queda casi igual que la de la versión base.
- **Lo aprovechable es el método:** un verificador pequeño e independiente que comprueba una elección de cuantización. No se encontró otro igual, aunque sus piezas son conocidas. Para publicarlo haría falta un caso donde el óptimo sí cambie algo.

## 50. WeightLab 2, 3, 4, 9, 13–15, 17–19 y 21

La mayoría de los verificadores que no necesitan pesos reproducen sus cifras, varios byte a byte.

- **WL18 se comparó con un control defectuoso ✓.** Su versión de 4 bits da 468,9 de perplejidad en 528 predicciones; la de WL19, en las mismas, 71,8. El «+368 %» publicado equivale a un **+2.958 %** frente al control sano. WL19 cambió de control sin avisar.
- **El mejor resultado comparado con rivales externos en esas versiones es WL19 ✓:** a 3,497 bits, +11,5 % de perplejidad frente a AWQ (intervalo de 3,6 a 19,5). WL18 trabajaba a 2,5 bits y WL19 a 3,5: no son comparables entre sí.
- **Ideas abandonadas sin explicarlo en WL13–19:** el códec con compresión entrópica, que volvió después en Órbitas y WL26–27, y un asignador de precisión por matriz preparado en WL9 que nunca se ejecutó. El mapa de sensibilidad (sección 35) apunta justo en esa dirección.
- **Medidas emparejadas:** los intervalos en estos bancos miden entre 14 y 22 puntos. Sirven para detectar fallos grandes, no para acreditar un 2 %.
- WL21 aborta si su códec nuevo no mejora al anterior: esas pruebas no pueden mostrar un resultado negativo.

---

## 51. Comprimir solo el vocabulario en Qwen 0,5B

574 ventanas de prueba, 293.888 predicciones en inglés (WikiText-2). La tabla es a la vez entrada y salida. Archivos en `resultados_vocabulario_05B/`.

| Tabla | Tamaño | Cambio de perplejidad |
|---|---:|---:|
| 6 bits uniformes | 104,2 MB | +0,44 % |
| 5 bits uniformes | 87,2 MB | +1,02 % |
| 4 bits uniformes | 70,2 MB | +4,56 % |
| 3 bits uniformes | 53,2 MB | +14,63 % |
| **3 bits de media, más para las filas frecuentes** | **53,2 MB** | **+1,08 %** |
| 3 bits de media, más para las filas raras | 53,2 MB | +80,31 % |

- **Repartir los bits por frecuencia de uso** iguala a 5 bits uniformes con un 39 % menos de bytes. Es la idea más prometedora encontrada para esta tabla.

   > **Corrección (23-12-2026).** Depende de la calibración (sección 63): solo en inglés, +0,8 % de media en tres idiomas; con los tres idiomas, −12,9 %.

- **Solo está probada en casa:** calibración y prueba son del mismo corpus en inglés. Por la sección 30, es justo el reparto que más puede dañar otros idiomas. Hay que probarlo en varios idiomas antes de llevarlo al 7B.
- Los tamaños son los que da el codificador; no se midió memoria ni velocidad.

---

## 52. ¿Sirve tener en cuenta las interacciones para repartir bits?

### 52.1 Los ensayos recibidos sobre Pythia-70M

Documentados, no reproducidos: solo se han recibido los textos, no los ZIP.

| Ensayo | Resultado comunicado |
|---|---|
| Intercambio entre matrices enteras, mismo tamaño | Los dos métodos eligen lo mismo; un acierto neto menos en cada muestra reservada |
| 16 grupos dentro de una matriz E8, 10.920 repartos | Elecciones distintas; perplejidad 68,24 el conjunto y 68,19 el individual |
| Desempate por pérdida final | 68,24 frente a 68,20 del E8 original |

Las diferencias finales son del 0,1 al 0,3 % en 1.024 predicciones y no traen intervalo emparejado. Lo que muestran es que **no se detecta mejora**, no que las opciones sean iguales.

### 52.2 Por qué el margen puede ser pequeño

El término cruzado ya está medido en un 7B, en los datos de WeightLab 10 (`residuals.npy`), entre el error acumulado y el que añade cada bloque ✓:

| | Calibración | Prueba |
|---|---:|---:|
| Fronteras entre bloques con compensación | 24 de 27 | 24 de 27 |
| Término cruzado sobre la suma de las dos energías, mediana | −6,7 % | **−5,4 %** |
| Caso más favorable | −16,2 % | −10,1 % |

Los errores **sí se compensan casi siempre, pero poco**. Es la compensación que aparece sola, no el máximo que podría lograr un reparto que la buscara. Y mide error interno, no calidad final.

### 52.3 Prueba (resultado en la sección 56)

Qwen 0,5B a 2,9998 bits de archivo completo, con efectos medidos en la pérdida final del modelo entero: elegir los cambios sumando efectos individuales contra elegirlos midiendo el conjunto, con los mismos bytes y 128 ventanas reservadas. Protocolo en `intercambios_05B/PROTOCOLO.md`.

---

## 53. Las 19 políticas de contexto que faltaban

Qwen 0,5B, las mismas 350 preguntas para todas, criterio de parada escrito antes de medir. Datos en `politicas_contexto/`. Recalculado por mí ✓ con la métrica «la respuesta contiene la solución»; el auditor obtiene entre 1 y 4 aciertos más por diferencias de normalización, con la misma conclusión.

| Política | Menos tokens de entrada | Aciertos | Gana / pierde frente al contexto completo |
|---|---:|---:|---:|
| Contexto completo | — | 91 | — |
| I | 66,0 % | **144** | 68 / 15 |
| C | 62,1 % | 141 | 58 / **8** |
| A | 57,4 % | 140 | 58 / 9 |
| Solo filtro de documentos (`prior`) | 51,4 % | 141 | 60 / 10 |
| `bm25_docs` | 72,6 % | 119 | 54 / 26 |
| `A_tfidf`, `B_tfidf` | 57,7 y 59,4 % | 96 y 99 | sin diferencia demostrada |

- **Leer menos ayuda a este modelo pequeño:** las políticas que eligen frases pasan de 91 a unos 140 aciertos. El resultado se mantiene quitando las preguntas de sí o no.
- **La mayor parte de la mejora la da el filtro de documentos.** Las políticas más elaboradas añaden ahorro, pero no más aciertos demostrados: entre ellas las diferencias son de pocas preguntas.
- **No ahorran tokens de salida;** casi todas gastan un poco más.
- Con coincidencia exacta hay solo 13 aciertos de partida en 350: esa métrica no sirve para compararlas aquí.

**Límites:** un modelo de 0,5B, que se pierde con contextos largos; no se puede extender a modelos grandes. Es el banco histórico de desarrollo, 21 comparaciones, y las respuestas se cortan a 32 tokens (133 de 350 con el contexto completo).

---

## 54. El número principal de la campaña, calculado ✓

`relative_ppl_change_2_5_against_4_percent` = **+276,69 %** (intervalo del 95 %: +267,7 a +285,9). Bajar de 4 a 2,5 bits multiplica la perplejidad por 3,8 en el Qwen 0,5B. Se obtuvo con el programa original, las máscaras elegidas en desarrollo y la partición `test`, que era la que fijaba el preregistro. Datos en `campana_4bits/`.

| Bits de archivo completo | Tamaño | Perplejidad en `test` | Frente al original |
|---|---:|---:|---:|
| Original, 16 | 942 MB | 22,72 | — |
| 4,25 | 250 MB | 25,44 | +12,0 % |
| 4,00 | 236 MB | 26,70 | +17,5 % |
| 2,50 | 147 MB | 100,59 | +342,7 % |

> **Corrección (23-12-2026).** Esta tabla usa MiB y el resto del informe MB. En MB son 988, 262, 247 y 154. Pasa lo mismo en la sección 35.

- **Ni siquiera a 4 bits se cumple el 2 %.** Con todas las piezas al máximo del formato (4,35 bits) queda un +10,5 % en desarrollo: el códec actual no admite más de 4 bits por peso.

   > **Corrección (23-12-2026).** El límite de 4 bits es del programa de la campaña. Las secciones 51 y 57 usan el códec a 5 y 6 bits.

- **Por debajo de 3 bits falta sobre todo presupuesto,** no calidad del códec.

   > **Corrección (23-12-2026).** Faltan las dos cosas. A 2 bits y con los mismos bytes, mejorar el códec baja la perplejidad un 52,9 % (sección 67), aunque un bit más pesa todavía más.

- La partición `test` ya se ha usado para estas cuatro configuraciones. Cualquier elección nueva necesita textos distintos.
- Faltan 3,25 y 3,5 bits. Los pesos se evaluaron descomprimidos: no mide memoria ni velocidad.

## 55. Matriz de Interacciones I–LXVII

`MATRIZ_INTERACCIONES.md` y `.csv`: 338 resultados, 199 reproducidos, 1 refutado, 156 desfavorables y 91 favorables. De las 67 versiones, 19 tienen paquete, 20 solo texto, 9 rastro indirecto y 19 ningún material. Actualizada con el historial recuperado de LV (sección 58).

> **Actualización (23-12-2026).** La matriz tiene ahora 537 resultados: a estos 338, que no cambian, se suman 199 de Cognition Zero (sección 72).

**Actualiza la sección 47:** la garantía de 15 cambios de XLVIII se ha confirmado en una matriz reconstruida con las condiciones descritas; la original sigue sin aparecer. Y las cotas de 78 y 100 lecturas se han recalculado a partir de las fórmulas conservadas en LX y LXI.

---

## 56. Resultado: el reparto sencillo mejora un 10 % sin ocupar más ✓

Prueba de la sección 52.3, con el protocolo y el código congelados antes de medir (hashes comprobados). Qwen 0,5B a 2,9998 bits de archivo completo. Datos en `intercambios_05B/`.

| Examen en 128 ventanas reservadas | Perplejidad | Frente a la partida | IC 95 % |
|---|---:|---:|---|
| Partida (reparto actual) | 43,32 | — | — |
| **Método sencillo:** sumar efectos individuales | **38,89** | **−10,2 %** | −11,2 a −9,2 |
| Método conjunto: medir 12 conjuntos y elegir | 38,81 | −10,4 % | −11,4 a −9,4 |

- **El reparto sirve.** Mejora en 122 de 128 ventanas. Agrupando ventanas vecinas de ocho en ocho, el intervalo apenas cambia: −11,4 a −9,1.
- **La parte conjunta no aporta aquí:** −0,2 % frente al sencillo, con intervalo de −0,5 a +0,1.
- **Las interacciones entre grupos son mínimas.** En los 12 conjuntos, el efecto real se separa de la suma de efectos entre −0,005 y +0,006, frente a un cambio total de −0,135.
- **Qué hace:** sube un bit a la atención de 15 bloques y a la red interna del bloque 0; baja un bit a las redes internas de los bloques 1, 11, 12, 14, 15 y 17. Ocupa 14.336 bytes menos.

**Límites**

- La partida es la heurística de este proyecto, no el mejor reparto conocido. Falta compararlo con IQ3 al mismo tamaño.
- Un modelo de 0,5B y un solo corpus en inglés. Las ventanas de examen no se usaron para elegir, pero son del mismo corpus.
- Sigue lejos de la meta: a 3 bits, el modelo de partida duplicaba la perplejidad del original en desarrollo.
- Es un solo paso de un bit por grupo entero. No responde a la hipótesis de grupos finos dentro de una matriz.

---

## 57. El códec contra los formatos estándar

Qwen 0,5B, comprimiendo solo la tabla de vocabulario (entrada y salida a la vez). 131.072 predicciones en inglés, reglas escritas antes de medir, intervalos corregidos por 23 comparaciones. Datos en `codec_contra_estandar/`. Otra medición independiente con más predicciones da valores parecidos para el códec: +1,02 %, +4,56 %, +14,63 % y +81,06 % a 5, 4, 3 y 2 bits ✓.

| Zona | Códec | Perplejidad | Estándar | Perplejidad | Quién gana |
|---|---|---:|---|---:|---|
| Alta | 5,125 bits, 87,2 MB | +0,91 % | Q5_K, 93,6 MB | +0,48 % | **Q5_K**, por 0,4 % y con un 7 % más de espacio |
| Media | 4,125 bits, 70,2 MB | +4,4 % | Q4_K, 76,6 MB | +2,2 % | **Q4_K**, con un 9 % más de espacio |
| Baja | 3,125 bits, 53,2 MB | +15,7 % | Q3_K, 58,5 MB | +16,8 % | Empate, con un **9 % menos** de espacio |
| Muy baja | 2,125 bits, 36,2 MB | +83,0 % | Q2_K, 44,7 MB | +83,2 % | Empate, con un **19 % menos** de espacio |

- **A los mismos bytes, el códec gana en los cuatro puntos** a una versión del formato estándar ajustada a su tamaño, que es un control debilitado (57.1).
- **Equivale a ahorrar** 0,12 bits por peso en la zona alta, 0,39 a 3 bits y 0,50 a 2 bits frente a los formatos reales.
- **El problema:** donde el códec aporta, comprimir esta tabla de forma uniforme ya daña demasiado; donde la calidad es buena, aporta poco. El reparto por frecuencia (sección 51) y por grupos (sección 56) son las dos vías medidas para reducir ese daño.
- **El error de pesos ordena casi igual que la perplejidad** entre estos formatos sin calibración. No responde a la duda sobre GPTQ y AWQ, que sí calibran.

**Límites:** en el 7B la salida está separada. GPTQ y AWQ auténticos no se midieron. Q6_K, Q3_K y Q2_K son reimplementaciones no comprobadas contra el programa original; el Q2_K real podría ser mejor. Son pesos descomprimidos: no mide velocidad ni memoria.

### 57.1 Pares a bytes idénticos

**Todos se ejecutaron**: 131.072 predicciones cada uno, con los pesos descomprimidos en memoria. Los bytes salen del formato, no de un archivo escrito.

| Bytes de los dos | Códec: PPL y cambio | Control: PPL y cambio | Ventaja del códec, IC corregido |
|---:|---:|---:|---:|
| 87.211.264 | 22,397 (+0,91 %) | 22,606 (+1,85 %) | +0,93 % [+0,55; +1,31] |
| 70.194.432 | 23,179 (+4,44 %) | 23,559 (+6,15 %) | +1,64 % [+0,94; +2,34] |
| 53.177.600 | 25,669 (+15,66 %) | 29,229 (+31,70 %) | +13,87 % [+11,97; +15,80] |
| 36.160.768 | 40,606 (+82,96 %) | 75,390 (+239,68 %) | +85,66 % [+72,61; +99,71] |

**Configuración.** Códec: grupos de 128 pesos, 16b+2 bytes por grupo. Control: algoritmo de los k-quants (`make_qkx2`) con subgrupos de **128** y superbloques de 512, 64b+8 bytes.

**El control emparejado es débil.** Q4_K y Q5_K originales usan subgrupos de 32. Agrandarlos a 128 para igualar los bytes les quita precisión, así que la ventaja de esta tabla es un máximo, no lo que se ganaría frente al formato original. La comparación más justa es con los tamaños originales, y ahí la ventaja se **estima** interpolando entre puntos medidos:

| Códec | Ahorro estimado frente a los formatos con su configuración original |
|---|---:|
| 5 bits | 0,12 bits por peso |
| 4 bits | 0,20 bits por peso |
| 3 bits | 0,39 bits por peso |
| 2 bits | 0,50 bits por peso |

Q3_K y Q2_K son reimplementaciones. **«Superamos a llama.cpp» queda pendiente** de una comparación contra un GGUF escrito por el programa original.

---

## 58. Interacciones LV: historial recuperado

`Interacciones_LV_Historial_Recuperado.md` reconstruye el informe pegado en la conversación. No trae código ni resultados por mapa. Las diez filas están en la matriz.

**Corrige una búsqueda anterior.** El 151,91 de Hwang, los 203 encargos y el 29–34 % de votos sí tienen origen: LV. Siguen sin reproducirse.

| Comprobación | Resultado |
|---|---|
| Cotas de 20, 28, 80 y 102 lecturas | **Las cuatro coinciden**, recalculadas con enteros exactos |
| −35,85 % frente a Hwang | Cuadra (35,86 % con las medias redondeadas); −16,58 % con 15 cambios |
| 203 encargos y 304,50 USD | Cuadra: 1,50 USD por encargo, igual que en LII |
| 29–34 % de votos | Cuadra: 29,35 % en RTE y 34,24 % en TEMP |
| Riesgo del 0,0903 % | **Sin comprobar:** falta el reparto del riesgo entre tandas |

**Lo que cambia la lectura**

- **La ventaja sobre Hwang no viene del buscador.** Una división sencilla con el mismo certificado da 97,14 frente a 97,44. Lo que merece protegerse es la capa que certifica y recupera.
- **Cero errores no confirma el 0,0903 %.** Las 3.840 evaluaciones comparten 640 mapas. Cero fallos en 640 casos solo permite afirmar menos del 0,47 %. La garantía depende de la demostración.
- **Las cotas son de peor caso** y no dicen cuánto margen queda desde una media.

**Para reproducir el ahorro de votos** hacen falta los votos individuales de CIFAR-10H, que son públicos y no están en la entrega.

---

## 59. Ahorro de votos humanos, repetido con los datos originales ✓

Votos individuales de CIFAR-10H (2.571 participantes, 514.200 votos). Protocolo y código fijados antes de simular. Todo en `votos_cifar10h/`.

### 59.1 La regla de certeza se abandona

Se paga por encargo de 200 imágenes, y un encargo solo se evita si **sus 200 imágenes** ya están decididas.

| Regla, conservando las 10.000 decisiones | Encargos evitados |
|---|---:|
| 5 rondas iguales, orden por identificador | 18 (0,7 %) |
| 5 rondas iguales, 100 órdenes al azar | 21 de media, entre 8 y 38 |
| 50 rondas iguales, eligiendo encargos | 136 (5,3 %); 158 en el mejor de 11 órdenes |
| 5 rondas desiguales, eligiendo encargos (análisis posterior) | 142 en el mejor diseño probado; 137 de media al azar |
| LII, informado | 157 |
| LV, informado | 203 |

- **LII es verosímil, pero no está reproducido:** hace falta afinar el tamaño de las rondas y elegir los encargos, y su texto no lo explica.
- **203 no se ha alcanzado** con ninguna de las reglas probadas. No demuestra que sea imposible.
- **Cumple los dos motivos de abandono** escritos antes: ahorra menos del 3 % con 5 rondas, y comprar menos desde el principio rinde mucho más.

### 59.2 Comprar menos desde el principio

| Participantes | Ahorro | Conserva el ganador | Acierto frente a la etiqueta oficial |
|---:|---:|---:|---:|
| 2.571 | — | 100 % | 99,22 % |
| 1.285 | 50 % | 99,74 % | 99,19 % |
| 771 | **70 %** | **99,68 %** | 99,08 % |
| 257 | 90 % | 98,83 % | 98,43 % |

### 59.3 Lo que sí funciona: parar imagen a imagen

Si cada encargo pudiera llenarse con imágenes sin decidir. Parámetros elegidos en media base y evaluados en la otra media, orden por identificador:

| Regla | Votos | Frente al total | Conserva | Acierto oficial |
|---|---:|---:|---:|---:|
| Certeza por imagen | 278.424 | −45,9 % | 100 % | 99,22 % |
| 11 votos fijos por imagen | 110.000 | −78,6 % | 99,56 % | 99,07 % |
| **Parar con 3 votos de ventaja** | **34.012** | **−93,4 %** | **99,62 %** | 99,05 % |

- **Gasta un 69 % menos de votos que el número fijo** conservando los mismos ganadores. Con 20 órdenes al azar, un 72 % menos.
- **Aguanta con cuatro tandas** (análisis posterior): revisar a los 4, 7, 12 y 20 votos y parar con ventaja de 4 usa 4,8 votos por imagen. Conserva el 99,72 %, prácticamente como 20 votos fijos (99,73 %).

**Límites**

- La parada por ventaja es una regla conocida: es un servicio útil, no una invención.
- Supone encargos siempre llenos, votos intercambiables y sin sobrecoste por ronda. Es una simulación sobre votos ya recogidos.
- CIFAR-10H es fácil: el 95 % de los votos coincide. Con más desacuerdo ahorrará menos.
- No sirve si interesa la distribución de opiniones, que era el objetivo del estudio original.
- La documentación no dice que el identificador siga el orden de llegada.


### 59.4 Cuatro tandas: casos difíciles y encargos reales (análisis posterior)

Tandas a los 4, 7, 12 y 20 votos, parar con ventaja de 4. Orden por identificador; con diez órdenes al azar el sentido es el mismo.

| | Cuatro tandas | 11 votos fijos | 20 votos fijos |
|---|---:|---:|---:|
| Encargos de 200 imágenes | **247 (370 USD)** | 550 (825 USD) | 1.000 (1.500 USD) |
| Discrepa del panel completo | 28 | 44 | 27 |
| Errores frente a la etiqueta oficial | 88 | 93 | 87 |
| … en las 336 imágenes muy dudosas | 73 | 74 | 72 |

- **Los encargos se pueden llenar:** 247 frente a los 239 ideales. La última tanda solo tiene unas 160 imágenes y paga el encargo entero.
- **88 frente a 93 errores no es una diferencia demostrada** (McNemar, p = 0,44). Lo que cambia es el precio.
- **Casi todos los errores están en el 3,4 % más dudoso**, y ahí ni el panel completo pasa del 81,25 %. Quedan unas 70–80 imágenes sin decidir: conviene mandarlas a un experto, no pedir más votos.
- La etiqueta oficial de CIFAR-10 también puede contener errores.

**Piloto.** Lote nuevo y más ambiguo, regla congelada, dos flujos reales y una muestra adjudicada por expertos que no vean de qué flujo procede cada etiqueta. Medir dinero pagado, tiempo de cierre y errores, por separado en los casos difíciles. Rival: el número fijo que alcance la misma calidad, no solo 11.

---

## 60. Rivales comprobados y prioridades (22 de diciembre de 2026)

**llama.cpp ya hace el reparto por sensibilidad.** Su cuantizador admite `--target-size` y `--target-bpw`, y puede puntuar cada tensor midiendo el daño de degradarlo por separado (`--target-scoring measured`, divergencia KL). La función se fusionó el 23 de noviembre de 2026 ([README](https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md), [cambio 15550](https://github.com/ggml-org/llama.cpp/pull/15550)). Es, en esencia, el método sencillo de la sección 56.

- **El reparto por capas no es una ventaja propia.** Es una reproducción útil de una idea que ya está en un programa gratuito.
- **El vocabulario por frecuencia sigue siendo candidato a diferenciarse:** esa función elige un tipo por tensor entero, y la nuestra asigna precisión fila a fila. Falta buscar antecedentes de este reparto.

   > **Corrección (23-12-2026).** Ya está publicado: VBQ reparte por frecuencia y SoftWater por sensibilidad (sección 62). No es una ventaja propia.

- **El rival en el 7B es IQ3 y también ese modo automático**, a los mismos bytes.

**Label Studio** ya asigna anotadores adicionales cuando baja el acuerdo ([documentación](https://support.humansignal.com/hc/en-us/articles/39834834684301-How-to-Configure-Task-Assignment-Settings-for-Optimal-Workflow)). El rival del piloto de etiquetado es ese flujo, además del número fijo.

**LXIII, lectura completa.** El prompt corto pierde 20 aciertos del largo, pero **gana 516**: 1.408 frente a 912 de 1.600. El largo es una referencia mala: contesta «negativo» 1.455 veces. Con los dos umbrales calibrados son 1.456 frente a 1.179. No demuestra que acortar conserve la calidad de un buen prompt largo.

---

## 61. Veredicto de WeightLab 27 en 400 textos nuevos ✓

Protocolo, código, textos y análisis fijados con sus hashes antes de medir; comprobados al terminar. Qwen2.5-7B-Instruct con el cuerpo GPTQ oficial de 4 bits; solo cambia la capa de salida. 204.800 predicciones. Datos en `wl27_prueba/`.

### Calidad: cambio de perplejidad frente a la salida original

| Idioma (textos) | **WL27, 366 MB** | 4 bits, 281 MB | Q5_K, 375 MB |
|---|---:|---:|---:|
| Inglés (200) | **+0,41 %** [0,35; 0,47] | +3,33 % [3,15; 3,52] | +0,47 % [0,39; 0,55] |
| Español (100) | +0,76 % [0,65; 0,86] | +1,87 % [1,68; 2,06] | **+0,42 %** [0,33; 0,51] |
| Chino (25) | +0,85 % [0,52; 1,19] | +2,64 % [1,94; 3,30] | +0,49 % [0,25; 0,71] |
| Coreano (25) | +1,21 % [0,84; 1,62] | +1,61 % [1,24; 2,00] | **+0,02 %** [−0,19; 0,22] |
| Árabe (25) | +1,52 % [1,15; 1,88] | +2,49 % [2,00; 3,00] | **+0,74 %** [0,56; 0,93] |
| Hindi (25) | +0,27 % [0,08; 0,46] | +0,44 % [0,19; 0,69] | **−0,05 %** [−0,15; 0,04] |

### Contra los criterios escritos

| Criterio | WL27 |
|---|---|
| Inglés por debajo de +2 % | **Cumple** (límite superior +0,47 %). La de 4 bits no: +3,52 % |
| Los demás idiomas por debajo de +5 % | **Cumple** en los cinco |
| Memoria al servir, al menos 600 MB menos | **Cumple:** 738 MB menos |
| Producto propio: gana a 4 bits **y** a Q5_K en inglés | **No cumple.** Gana a 4 bits (−2,83 %); con Q5_K empata (−0,07 % [−0,17; +0,04]) |

En inglés, WL27 pierde 512 aciertos y gana 409 de 102.400. Peor documento: +2,2 %, frente a +7,6 % con 4 bits.

**Fuera del inglés, Q5_K es mejor que WL27** en español, coreano, árabe e hindi, con intervalos que excluyen el cero; en chino no se distingue. Ocupa 8,5 MB más. La ventaja de WL27 sobre 4 bits también se encoge fuera del inglés (2,8 % en inglés, 0,2–0,4 % en hindi y coreano). Hipótesis: sus filas de 8 bits se eligieron pensando sobre todo en inglés.

**Límites:** artículos de Wikipedia; un modelo; perplejidad y siguiente palabra, no tareas. La versión de 4 bits está hecha aquí con el algoritmo del proyecto. Q5_K también se calculó aquí. Los 25 textos por idioma son pocos.

### Memoria del modelo completo en el Mac

El cuerpo tiene el tamaño y formato GPTQ con valores inventados; la salida son los bytes reales. Contexto reservado de 1.024 palabras.

| Salida | Una conversación | 16 conversaciones |
|---|---:|---:|
| Original FP16 | 5.704 MB | 6.709 MB |
| **WL27** | **4.966 MB (−738)** | **5.971 MB (−738)** |
| 4 bits | 4.882 MB (−822) | 5.887 MB (−822) |

Es memoria unificada de Apple, no VRAM de NVIDIA.

### Velocidad del modelo completo en el Mac

Milisegundos por paso: mediana de tres rondas y, entre paréntesis, la mediana más baja y más alta de una ronda.

| Salida | Una conversación | 16 conversaciones |
|---|---:|---:|
| Original FP16 | 199 (183–232) | 935 (928–939) |
| WL27 | 192 (173–237) | 1006 (966–1115) |
| 4 bits | 176 (169–222) | 944 (873–1008) |

Es un programa de prueba propio, sin las optimizaciones de un motor comercial: sirve para comparar entre las tres, no como velocidad de producto.

**Con una conversación no hay diferencia demostrada:** cada salida varía más entre rondas que entre salidas. Con 16, WL27 sale un 8 % más lenta que la original en la mediana, también cerca del ruido. **WL27 ahorra memoria, no tiempo.**

### Por qué WL27 pierde fuera del inglés ✓

WL27 elige sus filas de 8 bits con la sensibilidad p(1−p)·Δlogit², medida en **96 predicciones de cuatro fragmentos en inglés**, y con 20 filas obligatorias de cada 64. Está en su propio código (`export_hybrid.py`).

| | Inglés | Chino | Español | Árabe | Coreano | Hindi |
|---|---:|---:|---:|---:|---:|---:|
| La palabra correcta está protegida a 8 bits | 78,8 % | 57,4 % | 48,9 % | 27,8 % | 24,7 % | 10,3 % |

En los seis idiomas, el daño se concentra en las palabras no protegidas. La siguiente prueba está en `PREREGISTRO_WL28_SALIDA.md`: misma fórmula, calibrada en seis idiomas y con reparto libre, a los mismos bytes.

---

## 62. Tres ideas matemáticas comprobadas ✓

Código y resultados en `tres_ideas/`. Siete revisores independientes; dos dedicados solo a refutar.

### WeightLab: qué filas proteger

La fórmula exacta y la cota por recta son correctas. Hay una versión mejor: con las puntuaciones en vez de las probabilidades, el problema es convexo y exacto en cada reparto posible. En 80 problemas sintéticos llega al óptimo en 77, frente a 30 de la elección individual, y su cota es más ajustada en los 80. No es más ajustada siempre: con muy pocas filas puede ganar la recta.

**Con datos reales del 7B** (240 predicciones en inglés, diez ventanas; se elige con ocho y se mide en dos). Error = distancia KL a la salida original:

| Salida | MB | Error |
|---|---:|---:|
| 4 bits | 281 | 0,124 |
| 4 bits + 1.000 filas a 8 bits | 283 | 0,0177 |
| 4 bits + 5.000 filas | 290 | 0,0106 |
| **4 bits + 15.000 filas** | **308** | **0,0047** |
| WL27, archivo real | 366 | 0,0020 * |
| 4 bits + 47.520 filas, reparto libre | 366 | 0,0011 |
| Igual, con 20 de cada 64 | 366 | 0,0049 |
| Q5_K | 375 | 0,0075 |

\* Cuatro de las diez ventanas son las que WL27 usó para elegir. En las otras seis: 0,0028.

- A 308 MB, el error es un 37 % menor que con Q5_K [−56; −13]; gana en 8 de 10 ventanas.

   > **Corrección (23-12-2026).** Ese Q5_K no estaba calibrado. La sección 64 retiró la comparación por injusta.

- La selección conjunta cambia ese error entre 0 y −3 % frente a la individual, sin intervalo claro salvo a 290 MB (−1 %). La cota dice que a 283–308 MB queda como mucho un 9–17 % por ganar en calibración.
- **En perplejidad no hay diferencia demostrada:** 240 predicciones son muy pocas.
- Solo inglés. El cuantizador del piloto es sencillo, no el de WL27.

**Antecedentes:** SoftWater (arXiv 2608.12026, agosto de 2026) ya asigna precisión por fila con la misma sensibilidad y encuentra que la frecuencia rinde peor. VBQ (2607.02893) ya da 8/4/2/1 bits por fila según frecuencia. No se encontró publicada la cota de optimalidad con el error exacto, aunque sus piezas son conocidas.

### Interacciones LXIII: el prompt largo es una mala referencia

Las cuentas de 24 reintentos, 60,29 % y 695 son correctas. Pero **los 20 casos que pierde el corto son todos palabras negativas**, y el largo responde «negativo» casi siempre: acierta 784 de 801 negativas y 128 de 799 positivas. Responder siempre «negativo» rescataría los mismos 20.

- Elegir el contexto antes de generar permite 40 casos largos en lugar de 24 y sube el techo del oráculo de 60,29 % a 60,77 %. El máximo con este prompt corto es 61,54 %.
- Ajustar el punto de corte del corto con los 400 casos de calibración lo lleva de 1.408 a **1.456 de 1.600** sin gastar un token (118 ganados, 70 perdidos, p = 0,0006). Análisis posterior, no planificado. Baja en negativas (772 a 702) y sube en positivas (636 a 754).

### Sensing: el caso de una anomalía es un código corrector

Seis máscaras para cuatro posiciones es correcto. En general, el mínimo para N posiciones y f lecturas defectuosas es la menor longitud n con A(n, 2f+1) ≥ N+1, el tamaño máximo de un código binario. Es un resultado esencialmente conocido.

| Posiciones | Fallos | Mínimo |
|---|---:|---:|
| 4 | 1 | 6 |
| 255 | 1 | 12 |
| **256** | **1** | **13, exacto** |
| 256 | 4 | entre 23 y 25; abierto |

Vale para una sola anomalía de amplitud conocida, máscaras 0/1 fijadas de antemano y ruido menor de 0,5.


---

## 63. Las dos mejoras de reparto se acumulan en Qwen 0,5B ✓

Protocolo congelado antes de medir (`combinado_05B/`). 180 artículos nuevos y 90 noticias, en inglés, español y chino. Un revisor independiente recalculó todas las cifras desde los datos brutos y revisó código, bytes y solapamiento de textos: coinciden.

| Reparto, unos 174 MB | Perplejidad | Frente al actual |
|---|---:|---:|
| Uniforme | 36,63 | +17,8 % |
| Actual | 31,11 | — |
| Solo capas | 27,93 | −10,2 % [−10,9; −9,6] |
| Solo vocabulario, calibrado en inglés | 31,37 | +0,8 % |
| Solo vocabulario, en tres idiomas | 27,11 | −12,9 % [−13,4; −12,3] |
| **Ambos** | **24,58** | **−21,0 %** [−21,7; −20,2] |

- Mejora en los 180 documentos. En noticias: −21,3 %.
- **Solapamiento medio del 1,0 %** [0,7; 1,3]; en chino no se detecta.
- **No cumple la meta:** un 57 % peor que el AWQ oficial de 4 bits (PPL 15,65), que ocupa 458 MB.

**Lo desfavorable**

- **Palabras raras en chino:** empeoran 0,35 en pérdida, un 41 % en perplejidad, en el 3,9 % de los casos. En inglés y español mejoran de media, pero en inglés empeoran las que bajan a 2 bits.
- **Idiomas no calibrados:** el 84–99 % de las filas de escrituras como la coreana, árabe, hebrea, tailandesa y cirílica quedan a 2 bits. No se probó ninguno; el daño es probable. Calibrar solo en inglés empeoró el chino un 30 %.

## 64. Examen de WL28 a 337 MB: retirado antes de congelar

El diseño anterior comparaba una salida calibrada con un Q5_K sin calibrar. Dos revisores, por separado, dieron a los formatos estándar una matriz de importancia hecha con los mismos textos:

| Salida | MB | KL × 1.000, desarrollo |
|---|---:|---:|
| Q5_K | 375 | 4,75 |
| **Q4_K calibrado** | **307** | **4,86** |
| WL28 anterior | 337 | 2,15 |
| Q5_K calibrado | 375 | 1,77 |

Así que «iguala a Q5_K con 37 MB menos» medía sobre todo calibrar frente a no calibrar. Además, al dejar un idioma fuera de la calibración, WL28 salía entre 2 y 6 veces peor que Q5_K en ese idioma. Los textos del examen no se han medido. El diseño retirado está en `wl28_salida/version_1/`.


## 65. WL28 con bloques estándar: el rival calibrado estaba mal hecho

El segundo diseño deja todas las filas en Q4_K calibrado y pasa a Q6_K las más sensibles. En desarrollo (10 textos por idioma) parecía ganar a Q5_K calibrado: KL ×1.000 de 0,99 con 320 MB frente a 1,77 con 375 MB. **Esa comparación no vale.**

Una revisión independiente comparó mis formatos con el código público de llama.cpp. Faltaba el ajuste ponderado de las escalas de 6 bits (`make_qp_quants`), que solo se usa con matriz de importancia. El error ponderado que añadía mi versión, medido en filas reales:

| Formato calibrado | Error de más |
|---|---:|
| Q5_K (el rival) | +26 a +30 % |
| Mezcla de 320 MB | +9 % |
| Q4_K | +9 a +10 % |
| Q6_K | alrededor de +1 % |

La simplificación favorecía a nuestra mezcla. El revisor **proyecta**, sin haberlo medido con la capa entera, que frente al Q5_K correcto la mezcla de 320 MB seguiría ganando en la media (razón de KL de 0,75 a 0,82), pero perdería en inglés y chino. La de 337 MB seguiría ganando en los seis idiomas.

**Corregido:** los formatos dan ahora los mismos valores que la versión fiel del revisor en filas reales y sintéticas. También tenía cambiado el orden de bytes de Q4_K; ya sigue el de ggml. El desarrollo se repite y el examen sigue sin medirse. Lo anterior queda en `wl28_salida/version_2/`.

**Dato para comparar bien:** según su código, llama.cpp usa por defecto Q6_K sin calibrar en esta capa (447 MB), tanto en Q4_K_M como en Q5_K_M. Q5_K calibrado es un rival más exigente que hay que pedir expresamente.

### 65.1. Desarrollo repetido con el rival corregido

Los mismos 10 textos por idioma. La razón compara el KL con el de Q5_K calibrado; por debajo de 1, la mezcla cambia menos las predicciones.

| Salida | MB | KL ×1.000 | Razón, media de seis | Inglés | Chino |
|---|---:|---:|---:|---:|---:|
| Q5_K calibrado | 375 | 1,23 | 1 | 1 | 1 |
| Mezcla 320 | 320 | 0,94 | 0,76 | 1,06 [0,98; 1,15] | 1,09 [0,94; 1,22] |
| Mezcla 330 | 330 | 0,72 | 0,58 | 0,79 [0,73; 0,86] | 0,75 [0,68; 0,82] |
| **Mezcla 337** | **337** | **0,63** | **0,51** | **0,67 [0,62; 0,72]** | **0,65 [0,59; 0,70]** |
| Q6_K sin calibrar | 447 | 0,87 | 0,71 | | |

Con el error corregido, Q5_K calibrado baja de 1,77 a 1,23, un 30 % menos. La media que proyectó el revisor se confirma (0,76). En inglés y chino, la ventaja de 320 MB deja de estar demostrada. El examen se hará con 337 MB.

**Fuera de la calibración, el punto débil es mayor de lo que parecía.** Al dejar un idioma fuera, la mezcla de 337 MB cambia las predicciones 1,9 veces más que Q5_K calibrado sin ese idioma (entre 1,1 y 3,3), y 2,2 veces más que Q5_K calibrado con él. Frente a Q5_K sin calibrar gana en la media (0,63), pero en hindi sale 2,0 veces peor.


## 66. Examen de WL28 (salida de 337 MB): cumple los cuatro criterios

Protocolo congelado con hashes antes de medir. Una sola ejecución, 340 textos y 87.040 predicciones. Archivo real `mix_337.bin`: Q4_K calibrado en todas las filas y Q6_K en las 33.292 más sensibles. Los rivales son reimplementaciones del algoritmo de llama.cpp, revisadas contra su código.

**Media de los seis idiomas calibrados (inglés, español, chino, coreano, árabe e hindi):**

| Salida | MB | Perplejidad frente a la original | KL ×1.000 |
|---|---:|---:|---:|
| Q4_K calibrado | 307 | +0,24 % [0,16; 0,32] | 4,08 |
| **WL28** | **337** | **+0,01 % [−0,02; 0,04]** | **0,64** |
| Q5_K calibrado | 375 | +0,11 % [0,07; 0,15] | 1,24 |
| Q5_K sin calibrar | 375 | +0,30 % [0,22; 0,38] | 4,29 |
| Q6_K sin calibrar | 447 | +0,06 % [0,02; 0,10] | 0,86 |
| Q6_K calibrado | 447 | −0,01 % [−0,03; 0,02] | 0,39 |

| Criterio | Resultado | Perplejidad | Razón de KL |
|---|---|---:|---:|
| **1. Frente a Q5_K calibrado, 37 MB menos** | **Cumple**, con menos KL en los seis idiomas | −0,10 % [−0,15; −0,04] | 0,51 [0,50; 0,53] |
| 2. Frente a Q4_K calibrado | Cumple | −0,23 % [−0,31; −0,15] | 0,16 [0,15; 0,16] |
| 3. Frente a Q6_K sin calibrar, 110 MB menos | Cumple en la media; **en inglés el KL es peor** (1,13) y en hindi no hay diferencia demostrada | −0,05 % [−0,09; −0,01] | 0,74 [0,71; 0,76] |
| 4. Fuera, frente a Q5_K sin calibrar | Cumple | −0,15 % [−0,31; −0,01] | 0,38 [0,37; 0,40] |

**Fuera de la calibración, frente a Q5_K calibrado, cambia más las predicciones:** 1,23 [1,18; 1,29]. Es peor en ruso (2,24) y código Python (1,18), algo mejor en francés (0,94) y sin diferencia demostrada en alemán y japonés. Sin el ruso, la razón es 1,04 [1,00; 1,07]. En perplejidad no hay diferencia demostrada. Frente a Q6_K sin calibrar, el KL es peor en los cinco grupos (1,67 de media).

**Predicciones escritas**
- Acertadas: 1, 2, 3 y 4 cumplen; más KL que Q5_K calibrado fuera de la calibración.
- Falladas: esperaba 1,9 veces más KL fuera y fue 1,23. También esperaba que algún grupo de fuera saliera peor que Q5_K sin calibrar, y no pasó en ninguno.
- El inglés no salió con perplejidad peor demostrada: +0,08 % [−0,09; 0,25].

**Límites.** Las diferencias de perplejidad son de una décima. El ahorro es un 0,8 % del modelo servido frente a Q5_K y un 2,2 % frente a Q6_K. No se ha medido velocidad, memoria al servir, chat ni tareas. No se ha comparado con archivos escritos por llama.cpp. La idea de repartir precisión por fila ya está publicada.

### 66.1. Verificación independiente

- **Estadística:** con otro código y otra semilla salen los mismos cuatro veredictos. Ningún límite de los intervalos cambia más de 0,011.
- **Desde los pesos:** un segundo revisor recalculó 440 posiciones del examen con todo el vocabulario y su propio lector del archivo. La diferencia máxima de KL para WL28 fue de 0,000012. Al ampliar a 3.719 posiciones, la razón frente a Q5_K calibrado fue de 0,520 y los seis idiomas siguieron por debajo de 1.
- **Solidez:** WL28 cambia menos las predicciones que Q5_K calibrado en 239 de los 240 textos de los seis idiomas.

**Matices que hay que decir junto al resultado**
- La ventaja de perplejidad es mínima y desigual: gana en 142 de 240 textos, y en inglés solo en 16 de 40. Sin los 4 textos más favorables por idioma queda en −0,016 %.
- En ruso apunta a peor perplejidad que Q5_K calibrado (+0,36 %; gana en 3 de 20 textos), pero 11 grupos no bastan para demostrarlo.
- Sin ruso, la razón de KL fuera de la calibración (1,04) está en el límite: según la semilla, el intervalo excluye 1 o no.
- Cuatro textos del examen comparten más del 20 % de sus secuencias de 8 fichas con los de calibración o desarrollo. Al quitar los 15 con más del 10 %, la razón pasa de 0,514 a 0,518.
- La predicción sobre el criterio 3 acertó a medias: inglés e hindi no muestran ventaja, pero el chino sí.
- Frente a Q6_K **calibrado** (447 MB), WL28 pierde: 0,64 frente a 0,39.
- No se han vuelto a generar los estados del modelo ni se ha repetido en GPU. El orden «congelado antes de medir» se apoya en fechas y hashes locales.


## 67. Compensación de error en el códec (Qwen 0,5B, capas internas)

Copia completa en `compensacion_05B/`. Examen de 854 ventanas de WikiText, firmado antes de abrirse. Dos revisores intentaron refutarlo: las cuentas salen igual, no hay textos compartidos entre calibración y examen, y otra implementación escrita desde cero reproduce la bajada del error en tres matrices con los mismos bytes.

| Cambio de perplejidad | 2 bits | 3 bits | 4 bits |
|---|---:|---:|---:|
| Añadir compensación, mismos bytes y misma escala (principal) | −60,2 % | −12,8 % | −3,0 % |
| Quitar después la escala por columna | −15,4 % | −4,0 % | −0,9 % |
| **La mejor versión con compensación frente a la mejor sin ella** | **−52,9 %** | **−11,1 %** | **−2,3 %** |

La última fila es la más justa: la escala anterior del códec era mala y parte de la ganancia venía de ahí.

**Frente a otros, a 3 bits sin escala**
- Un 7,3 % mejor que el GPTQ oficial de 4 bits, con un 24 % menos de bytes internos y un 10 % menos en total. No se puede citar solo: calibramos con el mismo tipo de texto que el examen.

   > **Corrección (23-12-2026).** Solo en WikiText; en Wikipedia, con la misma calibración, sale un 2,2 % peor (sección 70). Los bytes internos son un 25,2 % menos, no un 24 %.

- **Empata con nuestro propio GPTQ de 4 bits** calibrado igual (−0,27 % [−0,6; 0,1]). Un GPTQ más fuerte (asimétrico y con orden de activación) baja entre un 19 y un 32 % el error por matriz a 3 bits, así que ese empate podría volverse derrota.

   > **Corrección (23-12-2026).** En el examen se volvió derrota: 3 bits pierden por 1,90 % calibrando en inglés y por 0,78 % en tres idiomas (sección 70).

- Sigue un 10,4 % peor que el modelo original y un 7,8 % peor que nuestra mejor versión de 4 bits.

**No es un método nuevo.** Hadamard, rejilla y compensación LDL es QTIP (2024), y EXL3 ya lo distribuye. La escala «óptima» está en QuIP (2023). Lo único que no se encontró publicado para pesos de modelos es que cada camino de la rejilla arrastre su propio error dentro del bloque; aplica una idea clásica y habría que compararla con bloques de 16, como QTIP. El rival natural del códec pasa a ser **EXL3**, no solo GPTQ y AWQ.

**Correcciones al informe del agente:** no cita esos trabajos, y su explicación de por qué conviene quitar la escala solo vale sin compensación. El 41 % de las ventanas ya se había usado en otro experimento de vocabulario; en las demás el resultado es igual (−59,6, −12,4 y −2,9 %).

**Pendiente:** la misma comparación en Wikipedia y noticias, en tres idiomas (`compensacion_05B/textos_nuevos/`, protocolo congelado).

> **Corrección (23-12-2026).** Hecha en la sección 70. También está medida ya la perplejidad de los 64 estados.

## 68. Vectores (AQLM, QuIP#) y rejilla de 64 estados (Qwen 0,5B, capas internas)

Trabajo del agente en `vectores_05B/`, comprobado por un revisor independiente: la tabla, los intervalos y los bytes se reproducen, y la referencia es el códec del proyecto. 512 ventanas de WikiText, vocabulario sin comprimir, **sin compensación y con la escala por columna actual**.

| Cambio de perplejidad frente al códec de 4 estados | 2 bits | 3 bits |
|---|---:|---:|
| 64 estados con tabla aprendida, mismos bytes | −23,9 % [−27,1; −20,6] | −4,3 % [−4,9; −3,7] |
| 256 estados, mismos bytes | −32,3 % | −6,1 % |
| AQLM simplificado 2×256, 4,7 % menos de bytes | +54,3 % [47,4; 61,4] | no medido |

**Límites:**
- A 3 bits no llega al 5 % que se fijó antes como mejora útil.
- Las ganancias no se pueden sumar a otras. Cambiar solo la regla de escala mejora otro tanto. En una prueba exploratoria de 16 ventanas con la escala buena, los 64 estados conservan la ventaja a 2 bits (−26,8 %) pero no la demuestran a 3 (−0,3 % [−3,0; 2,5]).
- **No descarta AQLM ni QuIP#.** El AQLM probado solo ponderaba con la diagonal, sin ajuste fino y con parte de las filas. Falla sobre todo en los MLP; en `k_proj` y `v_proj` ganó al códec un 7,1 % (64 ventanas de calibración). E8 no llegó al examen del modelo entero.
- Comparte las 512 ventanas con la prueba de compensación (sección 67): no son dos confirmaciones independientes.
- Es la idea de QTIP (más estados), no un método nuevo.

**64 estados con compensación** (`compensacion_05B/estados64/`): entre un 15 y un 21 % menos de error ponderado reservado que la compensación de 4 estados, en tres matrices y con los mismos bytes. Un revisor lo reprodujo con código propio y no encontró fallos en la rejilla, los bytes ni el decodificador. Cerca de la mitad de la mejora viene de la tabla aprendida. Falta la perplejidad.

**El rival de 4 bits era flojo.** El GPTQ propio es simétrico y sin orden de activación. Uno reforzado baja su error un 11–29 % en tres matrices, y nuestros 3 bits quedan por detrás en las tres. En los `down_proj` de los bloques 2 y 3, con una columna extrema, el asimétrico no mejoró al simétrico; por eso el rival nuevo elige por matriz, solo con calibración. Entra en el examen por `ENMIENDA2.md`, congelada antes de abrir pérdidas. La frase «3 bits igualan a 4» depende de ese rival (criterio F1).

## 69. Reparto de bits en varias rondas (Qwen 0,5B, archivo completo a 3 bits)

Trabajo en `rondas_05B/`. Un revisor reprodujo los bytes con fórmula propia, cada elección de la mochila con otro resolutor y los intervalos por ventana, bloque y artículo. No pudo refutarlo.

| Reparto | Bytes | Perplejidad | Frente al sencillo |
|---|---:|---:|---:|
| Partida | 185.250.503 | 49,77 | |
| Sencillo, una ronda | 185.236.167 | 44,40 | referencia |
| Mejor de una pasada | 185.227.975 | 43,98 | −0,9 % [−1,4; −0,5] |
| **Varias rondas** | **185.121.479** | **42,92** | **−3,3 % [−3,7; −2,9]** |
| Original | | 23,86 | |

**Límites:**
- La mejora es del procedimiento completo, no solo de repetir: hizo 354 medidas frente a 190, y 6 de 48 grupos acabaron con patrones que los controles no podían elegir.
- Casi todo llega en la primera ronda adicional, pero eso solo se midió en validación.
- Las 512 ventanas ya las habían usado ese día las secciones 67 y 68.
- El muestreo de 8 grupos al azar del protocolo no llegó a ejecutarse.
- **No es nuevo.** AMQ (2025) publica la búsqueda voraz que mide, fija y vuelve a medir, y ScaleBITS (2026) intercambia bits recalculando la sensibilidad. EXL2, EXL3 y llama.cpp ya reparten bits con tope de tamaño.

**Decisión: no seguir afinando el reparto en el códec antiguo.** Se estima, sin medirlo, que la compensación sola daría una perplejidad de 33 a 36 con esos bytes, frente a 42,92.

### 69.1. El siguiente rival es EXL3

Hay archivos EXL3 públicos de este mismo modelo. El crítico escribió un descodificador para CPU y comparó cuatro matrices de la capa 3. Error ponderado en activaciones reservadas, nuestro / EXL3:

| Texto de prueba | 3 bits | 4 bits |
|---|---:|---:|
| Del mismo tipo que nuestra calibración | 0,78–0,97 | 0,80–0,98 |
| WikiText en inglés | 0,96–1,16 | 0,97–1,17 |

EXL3 ocupa además un 3,2 % menos a 3 bits y un 2,4 % menos a 4. **Es casi un empate y lo decide el texto de calibración.** Es un piloto de una capa, sin `o_proj` ni `down_proj`, con un descodificador sin contrastar con el programa original. Protocolo en borrador: `exl3_05B/PROTOCOLO_BORRADOR.md`.

**Otras correcciones:** en el 0,5B, comps3 con el vocabulario sin comprimir ocupa 412 MB, más que un Q4_K_M completo de llama.cpp (398 MB). «25 % menos de bytes internos» no es un ahorro de producto. Los pesos del 7B tampoco están en este Mac: se leían por partes de internet.

**Incidencias:** el crítico leyó en memoria unos 10 MB de tensores públicos de Hugging Face sin que el usuario lo hubiera autorizado; no guardó nada ni envió datos. Su piloto llegó a 1,6 GB de memoria, por encima de los 700 MB pedidos.

## 70. Examen en Wikipedia y noticias: 4 bits gana, 3 bits no llega

`compensacion_05B/textos_nuevos/`. 180 artículos de Wikipedia creados entre el 19 y el 22 de diciembre de 2026 y 90 noticias, en inglés, español y chino. Solo se comprimen las capas internas del 0,5B. Criterios congelados antes de abrir pérdidas; todos los hashes coinciden.

| Pérdida de perplejidad frente al original | MB internos | Calibrado con WikiText en inglés | Calibrado con Wikipedia en 3 idiomas |
|---|---:|---:|---:|
| comps4 (64 estados, compensado) | 184,5 | +3,97 % | **+2,05 %** |
| compn4 (4 estados, compensado) | 184,5 | +4,54 % | +2,32 % |
| gptqf4 (GPTQ reforzado) | 187,2 | +16,13 % | +7,29 % |
| comps3 | 139,8 | +18,33 % | +8,12 % |
| GPTQ oficial / AWQ oficial | 186,9 / 185,9 | +20,51 % / +19,10 % (calibración desconocida) | |

| Criterio | Resultado | Veredicto |
|---|---|---|
| 1. compn4 / GPTQ propio de 4 bits | −15,67 % | cumple |
| 2. compn4 / oficiales | −13,25 % y −12,22 % | cumple |
| 3. compn3 / oficiales de 4 bits | +2,18 % y +3,39 % | **no cumple** |
| E1. comps / compn a 3 y 4 bits | −3,91 % y −0,55 % (inglés a 4 bits: +0,41 %) | cumple |
| E2. comps3 / GPTQ propio de 4 bits | −4,54 % | cumple; leer junto a F1 |
| E3. comps3 / oficiales de 4 bits | −1,81 % y −0,65 % | **no demostrado** |
| **F1. comps3 / gptqf4** | **+1,90 % [1,28; 2,53]** | **no cumple** |
| **F2. comps4 / gptqf4** | **−10,47 % [−11,00; −9,94]** | **cumple** |

**E3 depende de la semilla.** Con la congelada (7) sale «cumple» por 0,001 puntos; con un millón de réplicas, el intervalo frente a AWQ es [−1,280; +0,002]. Se da como no demostrado. El chino empeora frente a los dos (+3,50 % y +4,24 %), y en las noticias pierde frente a AWQ (+1,33 %).

**Verificación independiente.** Un revisor recalculó en CPU, con código propio, las pérdidas del original y de los dos archivos oficiales en los 180 textos (diferencia máxima 0,0000036), los bytes de todos los brazos y la capa 0 de cuatro. No repitió las capas 1 a 23 de nuestros brazos.

### 70.1. Cómo decirlo

- **La cifra principal es −4,9 % [−5,2; −4,5], no −10,5 %.** La segunda solo aparece cuando los dos métodos se calibran en inglés y se examinan sobre todo en otros idiomas: GPTQ sufre más ese desajuste. Con calibración adecuada, la ventaja es de un 5–6 % (5,9 % en noticias).
- **A 4 bits los bytes son casi iguales:** un 1,5 % menos en las capas internas y un 0,6 % en el modelo completo. A 3 bits, un 25 % menos en las internas, pero solo un 10 % en el modelo completo.
- **Calibrar en tres idiomas ayudó más que los 64 estados en español y chino; en inglés, no.** Además cambian la fuente y el formato, no solo el idioma.
- **64 estados con tabla aprendida:** 0,3–0,7 % a 4 bits y 2–5 % a 3.
- El mérito es del conjunto (rotación, niveles no uniformes, rejilla y compensación). No está separado: ensayo en marcha, `ENSAYO_ROTACION.md`.

   > **Corrección (23-12-2026).** Separado en la sección 70.2.

- No decir «el mejor GPTQ»: faltan grupos de 32 y rotación en el rival. Frente a EXL3 no ganamos: sección 71.

### 70.2. Rotación o rejilla: a 4 bits, unos dos tercios de la ventaja son de la rotación y los niveles

> **Corrección (23-12-2026).** Vale para la perplejidad y frente a gptqf4. Medido frente al original, en el examen de EXL3, quitar la rejilla sube la KL de 0,042 a 0,075: la rejilla sí pesa a 4 bits.

Ensayo exploratorio sobre los mismos textos ya abiertos (`ENSAYO_ROTACION.md`, `analisis_r.txt`). «Sin rejilla» = Hadamard, compensación y niveles escalares, con los mismos bytes que comps. Calibración en tres idiomas; examen de Wikipedia y, entre paréntesis, noticias.

| Versión de 4 bits | Frente al original | Frente a gptqf4 |
|---|---:|---:|
| gptqf4 (sin rotación) | +7,29 % | referencia |
| uni4: sin rejilla, niveles uniformes | +4,70 % | −2,42 % (−3,31 %) |
| rot4: sin rejilla, niveles aprendidos | +3,67 % | −3,37 % (−4,34 %) |
| comps4: rejilla de 64 estados | +2,05 % | −4,88 % (−5,93 %) |

- **A 4 bits**, rot4 conserva el 69 % [64; 73] de la ventaja de comps4 (noticias, 73 %; calibrando en inglés, 75 % y 67 %). La rejilla añade un 1,56 % [1,30; 1,82].
- **A 3 bits la rejilla sí importa:** comps3 es un 7,16 % [6,69; 7,64] mejor que rot3. Sin ella, 3 bits quedan un 8,55 % por detrás de gptqf4.
- El revisor había predicho −3,4 % para rot4 y entre −2,1 y −2,5 % para uni4, a partir del error por matriz.

**Límites:** descriptivo, en textos ya vistos. La versión sin rejilla sigue necesitando deshacer la rotación al servir; su velocidad no se ha medido. Rotar y compensar con niveles escalares es la idea de QuIP (2023): tampoco es un método nuevo.

## 71. Frente a EXL3 en el 0,5B: no ganamos

Protocolo congelado antes de abrir el examen (`exl3_05B/PROTOCOLO.md`): 193 artículos de Wikipedia, la calibración por defecto de EXL3 rehecha para nuestros brazos y todo medido en el mismo motor. La medida es la KL frente al modelo original. Como gastamos 0,100 bits más por peso, para ganar había que bajar de **0,87**, no de 1.

| | 3 bits | 4 bits |
|---|---:|---:|
| Bytes internos, EXL3 | 135.284.736 | 180.013.056 |
| Bytes internos, nuestros | 139.776.000 | 184.504.320 |
| KL de EXL3 | 0,16442 | 0,04203 |
| KL nuestra | 0,15939 | 0,04234 |
| **Razón nuestra / EXL3** | **0,969 [0,953; 0,986]** | **1,007 [0,987; 1,028]** |
| Inglés / español / chino | 0,947 / 0,966 / 0,987 | 1,009 / 0,951 / 1,053 |
| Noticias (descriptivo) | 1,016 [0,995; 1,039] | 1,004 [0,977; 1,031] |
| Perplejidad, EXL3 / nuestra | +13,86 % / +12,00 % | +2,91 % / +3,33 % |

**Veredicto: no ganamos.** Los dos intervalos quedan enteros por encima de 0,87. A igual tamaño (estimación por el factor de error por bit), nuestro error sería un 11,2 % [9,4; 13,0] mayor a 3 bits y un 15,5 % [13,0; 18,1] a 4. La versión sin rejilla (rot4, KL 0,07462) queda un 78 % peor que EXL3.

El 0,969 a 3 bits **no es una ventaja**: gasta un 3,3 % más de bytes y no se repite en las noticias.

### 71.1. Dos revisores intentaron tumbarlo y se mantiene

- **La medida.** Con lector, modelo y KL propios, 36 de los textos dan 0,0388247 frente a 0,0388246. El análisis rehecho sale igual, y el umbral queda a unos 12 errores típicos.
- **Nuestro códec.** La capa 0 de comps4, rehecha aparte, coincide (error ponderado a menos del 0,12 %). La media precisión, la amortiguación, las filas de fichas al azar y el orden dentro de la capa no explican el resultado.

**Matices del protocolo, sin efecto en el veredicto:**
- El archivo EXL3 trae su propia capa de salida de 8 bits y la prueba la cambia por la original. Con la suya, su KL subiría cerca de un 0,4 % (estimado con ruido).
- Los bytes de EXL3 del protocolo tenían 672 de más; la tabla lleva los medidos.
- Los sesgos y normas no son idénticos en todas las capas: en la 8 cambia un valor en 3·10⁻⁸.
- El umbral exacto es 0,8745.

### 71.2. Por qué, y qué se puede mejorar

Medido en pocas matrices y contra una emulación de EXL3, no contra sus archivos: a 4 bits ganamos en atención (error ponderado 0,92) y empatamos o perdemos en la red MLP (1,01 y 1,09), que tiene el 88 % de los pesos cuantizados. Encaja con el empate, pero no se ha probado que sea la causa.

| Cambio | Error en datos gaussianos | Qué falta |
|---|---|---|
| 1. No reiniciar la rejilla cada 128 pesos (mismos bytes) | 0,951 a 4 bits; 0,953 a 3 | Unirlo a la compensación y medir la KL |
| 2. Lo anterior con miles de estados | 0,906 y 0,890 | Codificar cuesta decenas de veces más |
| 3. Escalas por fila y columna en vez de una por grupo | empeora cerca de un 1 %, pero ahorra casi 0,125 bits por peso | Protocolo y textos nuevos |

**Ninguno se ha probado en KL.** Aunque el 1 se trasladase entero, quedaría cerca de 0,96 y 0,92: no basta. Con el 2 y el 3 juntos, el revisor estima 0,92 a 4 bits y 0,87 a 3 a igual tamaño; es una estimación, no un resultado.

### 71.3. Límites y cómo decirlo

- Solo el 0,5B. Nada del 7B, de velocidad ni de memoria al servir.
- No se ejecutó el programa original de EXL3 (exige otra GPU). Se supone que sus archivos usaron la calibración por defecto.
- Los revisores no comprobaron el archivo de 3 bits ni las capas 1 a 23 de nuestros brazos.
- **Se puede decir:** «mejor que un GPTQ reforzado y al nivel de EXL3, gastando algo más». **No se puede decir:** «mejor que EXL3» ni «lo mejor que existe».

---

## 72. La matriz incluye Cognition Zero: 199 filas más, 32 favorables

`MATRIZ_INTERACCIONES.md`, `.csv` y `.json` pasan de 338 a 537 resultados. Los 338 de Interacciones no han cambiado. Los de Cognition Zero se cuentan aparte: 81 reproducidos, 118 solo leídos o repetidos en parte; 32 favorables, 112 neutrales y 55 desfavorables.

**16 resultados dejaron de ser favorables** al ponerles un rival más fuerte o contar todos los costes. Los que más cambian la lectura:

| Resultado | Qué se decía | Qué queda |
|---|---|---|
| H71, agrupar estados iguales | Ahorra hasta un 60 y un 65 % | Se comparó con una versión lenta. Con la versión que dice haber usado, pierde en 6 de 8 casos (en 4 de 8 al repetirlo en este Mac) |
| H133, coste de aprender una red | Ahorra un 79,60 % | Se repite, pero sin hacer experimentos se ahorra un 83,22 % |
| H123, certificado compacto | 66,57 % menos consultas | Un método clásico gasta otro 7,3 % menos |
| H106/H107, elegir preguntas | 45,29 % menos preguntas | Una palabra al azar de 20 bits usa menos preguntas; el método solo gana en bits |
| H77, refinar preguntas | 5,69 y 6,58 % menos | En los mismos lotes, identificar cada regla cuando hace falta gasta menos |

**Límites.** Casi todo son simulaciones del propio proyecto. Los signos se decidieron con una regla escrita después de conocer los rivales. La búsqueda de rivales no fue igual de intensa en todas las filas: de H1 a H64 no hay código y no se midió ningún rival nuevo.
