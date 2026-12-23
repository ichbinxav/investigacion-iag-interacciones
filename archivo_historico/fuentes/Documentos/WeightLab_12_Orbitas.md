# WeightLab 12 · Órbitas

**Prueba privada del 21 de diciembre de 2026**  
Qwen2.5‑7B‑Instruct · 7.615.616.512 parámetros · 28 bloques · 152.064 clases

## Resultado a 3,5 bits efectivos

**Variantes que cumplen puntualmente en ambos lotes** — F, C, S, P, G. **Con respaldo estadístico simultáneo** — ninguna.

**F fue la mejor en las dos muestras.** Frente a los controles más exigentes de los cuatro disponibles, incluido el punto de cuatro bits efectivos de Órbitas 11, obtuvo −0,16 % en A y +0,14 % en B. La mejora observada no permite afirmar que tenga la misma calidad en textos nuevos. En el análisis primario, los límites superiores simultáneos para F fueron +4,15 % y +3,47 % frente a los tres controles fijados originalmente.

Frente a GPTQ‑Int4, el mejor de los tres controles originales, el menor aumento en el peor de los dos lotes corresponde a **F · Gradientes al cuadrado** con −1,83 % y +0,14 %. Es una regla descriptiva para responder a un límite que debe cumplirse dos veces. La menor perplejidad al agrupar los 2.048 objetivos corresponde a F (19,9336, −0,85 % frente al control emparejado). La media conjunta no sustituye al criterio por lote.

**Frente a Órbitas 11.** El punto anterior a 3,5 bits dio 22,9307 en la muestra principal. El mejor de los cinco de esta edición en esa muestra es F con 20,5374 (−10,44 % respecto al anterior). Cambiaron la codificación y el reparto, por lo que la diferencia no aísla un mecanismo. No se repitió aquel punto de 3,5 en la segunda muestra.

| Vía | Bytes | Bits/peso | PPL A | Δ A | PPL B | Δ B | Cumple ambas |
|---|---:|---:|---:|---:|---:|---:|:---:|
| F · Gradientes al cuadrado | 3.331.827.443 | 3,4999950 | 20,5374 | −1,83 % | 19,3475 | +0,14 % | Sí |
| C · Compensación entre capas | 3.331.832.035 | 3,4999998 | 20,5653 | −1,69 % | 19,4053 | +0,44 % | Sí |
| S · Error de salida | 3.331.819.827 | 3,4999870 | 20,9184 | −0,01 % | 19,5261 | +1,06 % | Sí |
| P · Ocho modos principales | 3.331.831.030 | 3,4999987 | 20,9618 | +0,20 % | 19,4731 | +0,79 % | Sí |
| G · Asignación global | 3.331.830.491 | 3,4999982 | 20,7206 | −0,95 % | 19,5613 | +1,24 % | Sí |


Un valor positivo indica peor perplejidad. A y B son 8 ventanas de 128 predicciones cada una en WikiText‑2 raw en inglés. Son los mismos textos que en pruebas previas. En las cinco variantes se puntuó cada posición con todas las clases. El primer bloque es el 0 y el último es el 27.

### Qué significa «4 bits» aquí

| Referencia archivada | Bits/peso | PPL A | PPL B |
|---|---:|---:|---:|
| GPTQ | 5,85679 | 20,9195 | 19,3213 |
| AWQ | 5,85201 | 22,4665 | 20,2986 |
| GPTQ-E8 | 3,96149 | 21,9237 | 20,2547 |
| BF16 original | 16 | 19,5629 | sin registro |

Los controles oficiales GPTQ‑Int4 y AWQ tienen proyecciones nominales de cuatro bits y vocabulario FP16. Su tasa es la del archivo safetensors con cabeceras, excluidos los JSON externos. GPTQ‑E8 utiliza las tablas de Órbitas 10. Los controles se recuperaron de los registros de Órbitas 11 y se cotejaron las entradas y etiquetas. GPTQ‑Int4 fue el mejor de los tres en ambos lotes. La comparación solo cubre estas implementaciones. No establece cuál es la mejor técnica disponible en general.

Para cada lote se calcula la NLL media de predicción del token siguiente. Su exponencial es la perplejidad. La condición exacta es $L-L_{ref}<\ln(1,02)$, aproximadamente 0,01980263 nats. Los dos umbrales de PPL son 21,337860 y 19,707689. El 2 % se aplica a la razón de perplejidades. Ningún resultado afirma equivalencia en razonamiento o comprensión general.

| Vía | Acierto A | Acierto B | Superior A | Superior B | Δ vs GPTQ‑E8 A | Δ vs GPTQ‑E8 B |
|---|---:|---:|---:|---:|---:|---:|
| F | 42,58 % | 44,34 % | +4,15 % | +3,47 % | −6,32 % | −4,48 % |
| C | 42,68 % | 44,82 % | +3,72 % | +3,54 % | −6,20 % | −4,19 % |
| S | 42,77 % | 44,24 % | +5,47 % | +6,14 % | −4,59 % | −3,60 % |
| P | 42,48 % | 44,34 % | +6,12 % | +5,59 % | −4,39 % | −3,86 % |
| G | 43,07 % | 43,85 % | +4,83 % | +5,04 % | −5,49 % | −3,42 % |


Las columnas «Superior» son límites superiores unilaterales aproximados del aumento de PPL frente al control más exigente. Se remuestrean ventanas emparejadas dentro de cada lote 100.000 veces, con semilla 20261221. Se toma el percentil 95 del máximo de las desviaciones de NLL centradas y divididas por sus errores estándar observados para 5 × 2 × 3 contrastes. Se incorpora el peor control para cada variante y lote. Solo hay ocho ventanas por lote. El método no corrige la reutilización histórica de textos, posibles dependencias entre fragmentos ni el diseño anterior. Los contrastes secundarios se muestran por separado.

### Sensibilidad al incluir el modelo de cuatro bits de Órbitas 11

El control interno de 3,999988 bits reales consiguió PPL 20,5694 y 20,0239. Si se añade a los tres controles iniciales, la mejor referencia cambia a WL11 en A y es GPTQ en B. La comparación limitada a los dos modelos de hasta cuatro bits efectivos selecciona WL11 en A y WL11 en B. Este control procede de una rejilla elegida en textos ya vistos.

| Vía | Mejor de cuatro A | Mejor de cuatro B | Mejor ≤4 bits A | Mejor ≤4 bits B |
|---|---:|---:|---:|---:|
| F | −0,16 % | +0,14 % | −0,16 % | −3,38 % |
| C | −0,02 % | +0,44 % | −0,02 % | −3,09 % |
| S | +1,70 % | +1,06 % | +1,70 % | −2,49 % |
| P | +1,91 % | +0,79 % | +1,91 % | −2,75 % |
| G | +0,73 % | +1,24 % | +0,73 % | −2,31 % |


Los límites superiores secundarios para 40 contrastes y la sensibilidad a quitar una ventana están en effective12.json. Este contraste se fijó antes de leer las pérdidas de los cinco modelos y se presenta por separado del protocolo inicial.

## Qué demuestra el 2 % sobre estas ventanas

Con las pérdidas almacenadas se pueden demostrar los 40 contrastes individuales sin depender del redondeo de la tabla. Para cada lote y control se resta su NLL de la del candidato. La degradación relativa es estrictamente inferior al 2 % si la diferencia media es menor que $\ln(1,02)$. Se convirtieron los valores binarios archivados en fracciones y se acotó el logaritmo por sumas alternadas. Las cinco variantes satisfacen la desigualdad en ambos lotes frente a los cuatro controles. Toda mezcla de los dos lotes con las mismas ponderaciones para los modelos conserva la desigualdad por convexidad de la combinación de NLL.

Para comprobar si el resultado depende de una ventana, se calcula cuánta masa del promedio uniforme es posible redistribuir a las ventanas más desfavorables antes de tocar el límite. Se trata de variación total entre distribuciones de peso sobre los mismos ocho textos de cada lote. El anexo certificado12.md contiene la prueba y la verificación por programación lineal.

| Vía | Redistribución segura en A | En B |
|---|---:|---:|
| F | < 12,7453 % | < 16,2028 % |
| C | < 11,8100 % | < 11,7565 % |
| S | < 1,5339 % | < 4,8156 % |
| P | < 0,4954 % | < 6,4739 % |
| G | < 8,4337 % | < 4,7575 % |


Para F, eliminar cualquier ventana y repartir su peso entre las otras siete desplaza el 12,5 %. Permanece por debajo del umbral en los dos lotes frente a las cuatro referencias. Esta propiedad no se extiende a eliminar palabras selectivamente ni a añadir documentos. Las bandas estadísticas responden a una pregunta diferente.

La exportación de F consta de 267 archivos y 3.331.827.443 bytes. Se comprobaron los tamaños y huellas, y se repitieron desde disco las primeras 128 predicciones de cada lote. Coincidieron 256 de 256 resultados top 1. La diferencia máxima de NLL fue 4.59e-08 nats con una segunda normalización de probabilidades.

## La ley que se puso a prueba

Si el daño local es $a_i 2^{-2r}$, aumentar la tasa en $h$ multiplica la energía del error por $2^{-2h}$. La igualdad se deduce al dividir las dos expresiones. **El supuesto sobre el daño hay que medirlo**. El experimento incluye 2.212 franjas de entrada de 512 canales. Se usaron 2.191 con medidas positivas y una diferencia superior a 0,05 bits. En cada una se decodificaron las dos alternativas y se compararon sus salidas sobre 64 posiciones reservadas. Los casos excluidos siguen contando para los bytes y la evaluación completa.

En 2.191 franjas descendió el error. La mediana del salto fue 0,9394 bits. La proporción de energía restante fue del 26,57 % observado y 27,19 % predicho. El error relativo absoluto mediano fue 2,28 %. El exponente estimado por mínimos cuadrados sin intercepto fue 2,0402 y al omitir un bloque varió de 2,0327 a 2,0410.

| Predicción del cociente de energías | Error relativo absoluto mediano |
|---|---:|
| Ley fijada, exponente 2 | 2,285 % |
| Constante de 1/4 | 6,103 % |
| Mediana de los otros bloques | 0,990 % |
| Exponente de los otros bloques | 1,143 % |


El 92,65 % de saltos está entre 0,90 y 0,98 bits. Una constante estimada con los demás bloques es por tanto una prueba importante. Dos medidas por franja no identifican una curva completa ni permiten extrapolar hasta un bit. El equilibrio de beneficios marginales se demuestra para una relajación convexa y separable. No se deduce la misma regla para flujos indivisibles o pérdidas no separables.

### Prueba adicional con saltos de precisión mayores

Tras observar la poca variación del salto, se comprimieron otras ocho veces las mismas 45 franjas seleccionadas de Q, K y V en cinco bloques. Las consignas van de 1,75 a 5,25 bits en incrementos de 0,5. Los 315 contrastes comparan las otras siete tasas con la primera. El salto real va de 0,44 a 3,47 bits. La pendiente ajustada con origen fijo fue 2,1896. Disminuyó la energía en 315 de 315 pasos consecutivos.

| Tasa objetivo final | Salto real mediano | Queda según fórmula | Queda observado | Error mediano de fórmula | Error mediano de mediana por salto |
|---:|---:|---:|---:|---:|---:|
| 2,25 | 0,467 | 52,374 % | 43,166 % | 21,430 % | 1,528 % |
| 2,75 | 0,954 | 26,636 % | 20,398 % | 30,619 % | 1,520 % |
| 3,25 | 1,450 | 13,390 % | 9,955 % | 35,632 % | 1,858 % |
| 3,75 | 1,947 | 6,722 % | 4,917 % | 37,304 % | 1,947 % |
| 4,25 | 2,448 | 3,360 % | 2,439 % | 38,517 % | 1,806 % |
| 4,75 | 2,949 | 1,677 % | 1,223 % | 37,561 % | 1,635 % |
| 5,25 | 3,451 | 0,836 % | 0,612 % | 38,501 % | 1,843 % |


El error mediano de la fórmula en esta prueba fue 35,27 %, frente a 88,63 % con una constante global de las otras cuatro profundidades y 1,75 % con una mediana distinta en cada salto aprendida en esas profundidades. Se reutilizaron los contextos auxiliares. Son 45 franjas de atención medidas repetidamente, no 315 experimentos independientes ni ocho modelos completos. Véanse wide12.md y wide12.csv.

### Qué aporta corregir la curva a tasas bajas

Se ensayó la hipótesis $D_i(r)=a_i/(2^{2r}-\kappa)$, que supone un término de realimentación proporcional al propio error. Se fijó un único coeficiente de 3,3899 con los 315 cocientes de Q, K y V. Se mantuvo fijo al pasar a 36 franjas de O y del MLP en los bloques 21, 24 y 27 y a las otras 64 posiciones de los mismos contextos. Es una comprobación interna posterior al primer resultado. No hay independencia por documento.

| Predictor entrenado o fijado en QKV | Error mediano desde 1,75 | Error mediano entre tasas vecinas |
|---|---:|---:|
| Exponente fijo 2 | 32,98 % | 2,12 % |
| Exponente estimado en QKV | 9,76 % | 5,77 % |
| Curva corregida con un coeficiente | 3,05 % | 1,13 % |
| Siete medianas de QKV | 1,62 % | 0,79 % |


La tabla mide la precisión al predecir la energía relativa de errores locales. El ajuste no se usó para seleccionar los cinco modelos. Su fórmula se puede reescribir con un desplazamiento de tasa en una familia matemática ya conocida. La derivación, el protocolo y el contraste con [Kipnis y Reeves](https://arxiv.org/pdf/2001.03243#page=18) se detallan en transferlaw.md e IP12.md.

La corrección redujo el error mediano del 32,98 % al 3,05 % cuando se parte de 1,75 bits. La tabla de siete medianas obtuvo el 1,62 %. La forma corregida resume bastante bien el comportamiento con un solo coeficiente, pero no es el predictor más preciso de los ensayados. Los datos no respaldan una ley exacta y universal de exponente dos.

### ¿Se conserva la dirección del error?

Sea $G$ el error agregado en el espacio de respuestas, $a$ el de una franja y $b$ el nuevo. La mejora de norma al cuadrado es exactamente $2\langle G,a-b\rangle-\|a-b\|^2$. Si $b=2^{-h}a$ y $a$ es no nulo, la mejora es positiva si y solo si $\langle G,a\rangle/\|a\|^2>(1-2^{-h})/2$. Para un bit, el umbral es 1/4. Esa regla de signo depende de que se conserve la dirección.

En las coordenadas apartadas del ajuste cruzado, el coseno mediano fue 0,0199. Solo 14 de 2.191 superaron 0,95. La regla direccional acertó el signo en 85,12 % de los casos. Suponer siempre una mejora habría acertado en 51,07 %. La cota del residuo certificó 1 signos. Se trata de proyecciones de gradientes, sin medir directamente el desplazamiento Fisher de los logits. La retropropagación se comparte, de modo que estas coordenadas no son datos independientes.

C cambió 160 decisiones de G. La energía cruzada de C cambió −99,43 % en el ajuste y +26,77 % en las otras coordenadas. El cambio real de perplejidad de C sobre G fue −0,75 % y −0,80 % en A y B. El término conjunto incluye las contribuciones individuales y las cruzadas.

La estimación de la dirección no se sostuvo. La reducción de la energía conjunta en calibración no se trasladó a las coordenadas apartadas. C sí superó a G en las dos muestras de texto. Esto respalda investigar cómo se eligieron las franjas, pero no basta para atribuir la mejora a una cancelación estable entre capas.

### Qué asignación predijo cada objetivo

| Objetivo de calibración | Reparto preferido | ρ con NLL en A | ρ en B |
|---|---|---:|---:|
| F | F | 0,80 | 0,40 |
| C | C | −0,10 | −0,30 |
| S | S | −0,90 | −0,70 |
| P | P | −1,00 | −0,60 |
| G | G | −0,20 | −0,60 |


La correlación de Spearman compara únicamente cinco configuraciones. G queda como máximo a 0,000856 % del óptimo de su función discreta. La cota correspondiente al objetivo conjunto C es 0,385039 %. Ninguno de estos certificados garantiza una determinada perplejidad. Las demostraciones, el contraejemplo y la identificación de los supuestos están en Ley12.md y addendum12.md.

## Contrastes secundarios

### Interacción de los bloques 23 y 27

El contraste original entre 23 y 25 fue inviable. G no eligió ningún ascenso para el 25. Antes de medir la PPL se eligió como sustituto el bloque posterior al 23 con más bytes de ascensos, el 27. El protocolo y su enmienda están en supplement12.md y amendment12.md.

Se retiraron los ascensos de G del bloque 23 (13,82 MB) y del 27 (2,26 MB), por separado y juntos. Los otros 26 bloques se mantienen. El modelo 11 de esta tabla vuelve a ejecutar los últimos cinco bloques desde el estado de G. La diferencia máxima de NLL por token frente a G fue 0 nats y coincidieron 2.048 predicciones de 2.048.

| Precisión retenida | Bits/peso | PPL A | PPL B |
|---|---:|---:|---:|
| Ninguno de los dos | 3,483105 | 20,7284 | 19,6234 |
| Solo 23 | 3,497620 | 20,7670 | 19,6301 |
| Solo 27 | 3,485483 | 20,6762 | 19,5575 |
| Ambos, G | 3,499998 | 20,7206 | 19,5613 |


La interacción $I=L_{11}-L_{10}-L_{01}+L_{00}$ es el cambio en el beneficio de proteger el bloque 23 según esté protegido el 27. Si las contribuciones de NLL fueran exactamente aditivas sería cero. Se informa la media y el error estándar descriptivo entre las ocho ventanas. No se atribuye significación a un único par de bloques.

G daba más beneficio por MB al bloque 23.

**Lote A.** Interacción de +0,000282 nats, error estándar 0,000235. Con el otro bloque a menor precisión, aportaron −0,0001347 y +0,0011143 nats por MB, respectivamente. Con el otro protegido aportaron −0,0001551 y +0,0009895. Un beneficio negativo indica que ampliar la precisión empeoró esa media.

**Lote B.** Interacción de −0,000148 nats, error estándar 0,000120. Con el otro bloque a menor precisión, aportaron −0,0000248 y +0,0014865 nats por MB, respectivamente. Con el otro protegido aportaron −0,0000141 y +0,0015518. Un beneficio negativo indica que ampliar la precisión empeoró esa media.

La predicción del orden falló en ambos lotes. La precisión adicional en el bloque 27 redujo la pérdida media y la del 23 la elevó en estas configuraciones. La interacción cambió de signo entre lotes. Este par no demuestra que los errores se cancelen de manera estable.

### Corrección de activaciones

Se reservaron 401.440 bytes mediante la retirada de 3 ascensos. Se estimaron desplazamientos normalizados por bloque, distinguiendo el primer token del resto y ajustando la intensidad con las seis ventanas de calibración. La ablación conserva el mismo reparto de matrices con la corrección apagada. La prueba es secundaria y carece de ajuste de multiplicidad con las cinco vías primarias.

| Método | Bytes | PPL A | Δ A | PPL B | Δ B |
|---|---:|---:|---:|---:|---:|
| Ablación | 3.331.368.852 | 20,7138 | −0,98 % | 19,5426 | +1,15 % |
| Corrección | 3.331.770.292 | 20,7772 | −0,68 % | 19,5866 | +1,37 % |


La corrección cambió la PPL respecto a las mismas matrices sin ella en +0,31 % y +0,23 % en A y B, respectivamente.

### Control conjunto de las siete configuraciones

Como comprobación adicional después de ver la ablación, se amplía el remuestreo a 56 contrastes. Se incluye el extremo de cuatro bits efectivos de Órbitas 11. El control de menor NLL global por lote es el más exigente. Los límites superiores conservan las limitaciones de las ocho ventanas y del uso repetido de los mismos textos.

| Vía | Δ A | Δ B | Superior A | Superior B |
|---|---:|---:|---:|---:|
| F | −0,16 % | +0,14 % | +5,20 % | +3,65 % |
| C | −0,02 % | +0,44 % | +5,45 % | +3,71 % |
| S | +1,70 % | +1,06 % | +8,07 % | +6,42 % |
| P | +1,91 % | +0,79 % | +7,93 % | +5,86 % |
| G | +0,73 % | +1,24 % | +6,09 % | +5,25 % |
| Corrección | +1,01 % | +1,37 % | +6,29 % | +5,45 % |
| Ablación | +0,70 % | +1,15 % | +6,12 % | +5,16 % |


La ablación sin corrector se escribió en 267 archivos con 3.331.368.852 bytes, equivalentes a 3,4995132 bits por parámetro. Se leyó desde el directorio exportado con un lector separado y una segunda normalización de probabilidades. En la primera ventana de cada lote coincidieron 256 de 256 predicciones. La mayor discrepancia por token fue 4.07e-08 nats. Es una verificación de coherencia en dos ventanas de la prueba, no una evaluación con nuevos documentos.

Durante la prueba principal el sistema terminó el proceso tras el bloque 16. Se reanudó desde la instantánea de ese bloque comprobando la huella de la misma asignación. Los bloques siguientes, el vocabulario y las métricas se completaron sin cambiar el protocolo.

El corrector de activaciones no mejoró a su ablación en ninguno de los lotes. La vía F resultó más precisa en los dos. La elegiría para replicar la prueba en documentos nuevos, conservando el modelo y el umbral fijados antes de mirar los resultados.

## Integridad y alcance

Los pesos de F se entregan aparte, distribuidos en siete archivos ZIP. Descomprimir las siete partes en la misma carpeta para reunir model12. Las huellas de los siete ZIP están en parts12.tsv. La primera parte incluye el lector de CPU, la licencia, instrucciones y las 267 huellas individuales. El directorio del modelo es el objeto al que se aplica la tasa. El contenedor de transporte y el software del lector están fuera del cómputo.

Los 264 intervalos de los cuatro archivos BF16 cubren los 339 tensores. Se volvieron a cuantizar las 196 proyecciones y las dos tablas de vocabulario. Se conservaron sesgos y normalizaciones. Cada candidato contiene 408.949.525 bytes comunes más 196 cargas, cada una con su permutación, longitudes, escalas y códigos. Se serializaron en memoria y se cotejaron sus longitudes y SHA‑256. El máximo es $\lfloor3,5\times7.615.616.512/8\rfloor=3.331.832.224$ bytes. El paquete contiene las pruebas y permite regenerar los modelos. No almacena los cinco archivos de pesos completos.

Se usaron seis ventanas de calibración con 768 posiciones y cuatro auxiliares de 32, excluidas de la selección de flujos. El gradiente firmado se calculó en las primeras 256 posiciones. El estudio secundario usa una parte de esas mismas señales. Las operaciones de inferencia se hicieron en CPU con FP32 y pesos recuperados por matriz. No se midieron latencia de servicio, consumo eléctrico, VRAM, otras familias de modelos o evaluaciones de capacidades.

## Novedad y decisión

El dato más útil para una réplica es el cambio de la vía F frente a Órbitas 11 en la misma muestra. Usar gradientes al cuadrado y redistribuir precisión tiene antecedentes. La hipótesis de que la cancelación estable entre capas explique la mejora no ha quedado demostrada.

Mantendría el trabajo confidencial y aplazaría una solicitud amplia. La regla de [beneficio marginal por parámetro](https://arxiv.org/html/2611.35589v1) y la [compensación entre capas](https://arxiv.org/abs/2607.14630) ya tienen antecedentes. La solicitud europea [EP4677486A1](https://patents.google.com/patent/EP4677486A1/en) trata la selección de precisión por sensibilidad. No se ha establecido la novedad de una implementación más estrecha, ni se ha probado libertad de explotación. El anexo IP12.md documenta fuentes, límites de acceso y criterios de la OEP y el INPI. No se ha presentado ni publicado nada.

Antes de proponer un artículo experimental sobre la discrepancia entre error local y calidad global, convendría fijar un reparto y repetirlo en documentos nuevos, ampliar el rango de saltos de precisión y ensayar otra familia. Para una decisión sobre protección industrial haría falta aislar el procedimiento de interés, reproducir un efecto técnico frente a competidores comparables y revisar las reivindicaciones con un especialista.
