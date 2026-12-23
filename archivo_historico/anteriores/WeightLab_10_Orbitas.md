# WeightLab 10 · Órbitas
## ¿Puede el error de una capa compensar el de las anteriores?

20 de diciembre de 2026 · Cuaderno privado de investigación y borrador de nota técnica

**Resultado.** En Qwen2.5‑7B‑Instruct hemos comprimido el modelo completo por debajo de 2,5 bits por parámetro. La corrección acumulada redujo en un 2,49 % el error cuadrático del último estado oculto. La perplejidad, que era el criterio de éxito, quedó por encima del umbral en las dos muestras. La afirmación de que basta compensar entre bloques para conservar la calidad queda descartada para estas variantes y datos.

| Dato decisivo | Medición |
|---|---:|
| Parámetros originales únicos | 7.615.616.512 |
| Bloques ejecutados y proyecciones cuantizadas | 28 y 196 |
| Vocabulario puntuado por predicción | 152.064 clases |
| Calibración independiente de las posiciones de prueba | 768 predicciones |
| Prueba principal y extensión | 1.024 + 1.024 predicciones |
| Tope a 2,5 bits | 2.379.880.160 bytes |
| Variante de compensación acumulada | 2.364.616.416 bytes |
| Variante con ajuste de salida y temperatura | 2.379.559.550 bytes |
| Tasa efectiva de esta última | 2,4996632 bits |
| Ahorro en disco frente al control de 3,96 bits | 36,90 % |
| Degradación de esta última frente al control de 3,96 bits | +26,09 % principal y +14,70 % en extensión |

La parte más útil del ensayo es la cota de la sección 5. Permite poner fin a una vía de investigación concreta sin probar miles de ajustes de última hora. Aún no hay evidencia de una representación superior a los mejores métodos industriales.

## 1. Qué se midió

Se partió del [checkpoint Qwen2.5‑7B‑Instruct‑GPTQ‑Int4](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4). Este modelo ya está cuantizado. Los 28 bloques, la tabla completa de entrada, la normalización final y la matriz independiente de salida intervinieron en el ensayo. Las activaciones y los productos de inferencia se calcularon en FP32 sobre CPU. El modelo original BF16 y una segunda arquitectura de 7B no se evaluaron en esta ronda.

La métrica principal es $100(\exp(\overline{\ell_c-\ell_r})-1)$, donde $\ell$ es la pérdida logarítmica por token en nats, $c$ el candidato y $r$ el control. Para cumplir el objetivo, el cociente de perplejidades debe ser estrictamente inferior a 1,02 y el tamaño físico, como máximo, $2,5N/8$. El margen es de 0,019803 nats por token. Una subida de perplejidad del 30 % no significa que se pierda el 30 % de las capacidades.

Se usó la referencia nominal como contraste principal y se añadió un segundo control antes de puntuar las salidas. Las matrices internas de GPTQ guardan códigos de cuatro bits y metadatos. Al conservar las dos tablas de vocabulario FP16, los archivos safetensors pesan 5.575.381.144 bytes, o 5,85679 bits efectivos. En la tabla se añaden los JSON de configuración y tokenización. En el control alternativo se preservan exactamente los códigos GPTQ y las escalas del núcleo, se omiten los índices de grupo y ceros que se regeneran sin pérdida, y se emplean las mismas tablas E8 de vocabulario que en WeightLab. Por tanto, este contraste a 3,96149 bits permite aislar mejor el coste de recomprimir el interior. No establece cuál es la mejor cuantización de cuatro bits del mercado.

### Muestra principal

| Variante | Bytes | Bits/peso | PPL ↓ | Frente a GPTQ oficial | Frente al control con vocabulario E8 | Acierto top 1 |
|---|---:|---:|---:|---:|---:|---:|
| GPTQ oficial | 5.582.421.599 | 5,86418 | 20,92 | — | −4,58 % | 43,46 % |
| GPTQ con vocabulario E8 | 3.771.151.081 | 3,96149 | 21,92 | +4,80 % | — | 41,70 % |
| Sin corrector | 2.354.979.040 | 2,47384 | 30,42 | +45,41 % | +38,75 % | 37,89 % |
| Error acumulado | 2.364.616.416 | 2,48397 | 30,16 | +44,15 % | +37,55 % | 37,99 % |
| Error incremental | 2.364.616.416 | 2,48397 | 30,58 | +46,18 % | +39,49 % | 37,60 % |
| Acumulado y salida separada | 2.379.559.546 | 2,49966 | 29,30 | +40,04 % | +33,63 % | 38,28 % |
| Acumulado y salida directa | 2.379.559.546 | 2,49966 | 29,52 | +41,12 % | +34,66 % | 37,70 % |

Los límites de perplejidad para llegar al 2 % son 21,3379 con el GPTQ oficial y 22,3622 con el segundo control. La variante de salida separada perdió en las ocho ventanas frente a ambos controles. Frente al control de 3,96 bits, el intervalo descriptivo de degradación de esa variante es de +23,28 % a +44,80 %. Su divergencia KL media respecto al profesor fue de 0,4099 nats, frente a 0,0448 del segundo control.

### Extensión sobre otros fragmentos

| Variante | PPL ↓ | Frente al control con vocabulario E8 | Intervalo descriptivo del 95 % | Acierto top 1 |
|---|---:|---:|---:|---:|
| GPTQ con vocabulario E8 | 20,25 | — | — | 43,55 % |
| Sin corrector | 25,83 | +27,54 % | +20,78 % a +33,60 % | 41,80 % |
| Solo primera mitad | 25,31 | +24,94 % | +19,34 % a +29,95 % | 41,99 % |
| Solo segunda mitad | 25,65 | +26,63 % | +20,59 % a +32,03 % | 42,09 % |
| Error acumulado | 25,12 | +24,01 % | +19,08 % a +28,47 % | 41,99 % |
| Error incremental | 26,00 | +28,39 % | +22,33 % a +33,39 % | 41,60 % |
| Acumulado y salida separada | 24,42 | +20,55 % | +14,68 % a +25,83 % | 43,07 % |
| Acumulado y salida directa | 24,43 | +20,62 % | +14,60 % a +25,95 % | 42,77 % |

El umbral emparejado de 3,96 bits es 20,6598. La variante de salida separada alcanza 24,42, con una variación +20,55 % y un intervalo descriptivo de +14,68 % a +25,83 %. Se replicó el segundo control y se reutilizaron los archivos comprimidos, sin recalibrarlos. No se repitió el GPTQ oficial con ambas tablas FP16 en esta extensión. En las dos muestras se evitó filtrar posiciones según el vocabulario.

## 2. Qué se cancela realmente

Sea $e$ el error heredado al entrar en un bloque, $d$ el cambio de error causado por aplicar el bloque y $c$ la corrección que se suma a la salida. Entonces

$$
\|e+d\|^2-\|e+d+c\|^2
=-2\langle e,c\rangle-2\langle d,c\rangle-\|c\|^2.
$$

Un producto $\langle e,c\rangle<0$ indica que la corrección contrarresta parte del error heredado. Si la magnitud es excesiva o la corrección amplifica el error nuevo, el coste total puede aumentar. La condición necesaria y suficiente para mejorar ese estado es $2\langle e+d,c\rangle+\|c\|^2<0$. En el archivo blocks.csv se guardan las contribuciones por bloque y el residuo del redondeo en FP32.

| Variante de prueba | Bloques con producto negativo contra el error heredado | Reducen el error bruto | Reducen el error ponderado | Reducción del error cuadrático final |
|---|---:|---:|---:|---:|
| Error acumulado | 21 de 28 | 19 de 28 | 23 de 28 | +2,49 % |
| Error incremental | 6 de 28 | 8 de 28 | 24 de 28 | −14,74 % |

La última columna emplea el estado al final de las 28 capas frente a la misma versión sin correctores y antes de la normalización de salida. Los signos positivos indican reducción. Los recuentos se calculan sumando las ocho ventanas de prueba para cada bloque. No se trata de 28 ensayos estadísticos independientes.

Cada corrector aplica $X\mapsto X+0,5XUV$. Las matrices $U,V$ se obtuvieron por regresión regularizada de rango 24, con el error de cada posición ponderado por la inversa de la energía del estado. Se almacenaron dos factores FP16 por bloque. Los 28 pares, incluidas las cabeceras, añaden 9.637.376 bytes. La alternativa incremental intenta eliminar exclusivamente el cambio de error de ese bloque. Las dos usan la misma capacidad de corrección.

Para $Z$ y $R$ normalizados y $A=Z^\top Z+\lambda I$, el ahorro óptimo en el objetivo penalizado $\|R-ZW\|_F^2+\lambda\|W\|_F^2$ a rango $r$ es la suma de las $r$ mayores singularidades al cuadrado de $A^{-1/2}Z^\top R$. Se obtiene completando el cuadrado y proyectando sobre las direcciones singulares dominantes. Esta igualdad se aplica al óptimo en calibración antes del redondeo y la amortiguación. En Teoria.md se derivan la solución, el efecto de la ganancia, un criterio de estabilidad y un contraejemplo en que reducir el error interno empeora la NLL.

### Cambios de perplejidad en los controles

| Contraste de PPL | Muestra principal | Intervalo del 95 % | Extensión | Intervalo del 95 % |
|---|---:|---:|---:|---:|
| Error acumulado frente a GPTQ oficial | +44,15 % | +31,94 % a +58,07 % | — | — |
| Error acumulado frente a GPTQ con vocabulario E8 | +37,55 % | +27,19 % a +49,03 % | +24,01 % | +19,08 % a +28,47 % |
| Error acumulado frente a Sin corrector | −0,87 % | −2,07 % a +0,62 % | −2,77 % | −4,67 % a −0,86 % |
| Error acumulado frente a Error incremental | −1,39 % | −2,43 % a +0,13 % | −3,41 % | −4,41 % a −2,30 % |
| Acumulado y salida separada frente a Error acumulado | −2,85 % | −3,90 % a −1,62 % | −2,79 % | −3,89 % a −1,77 % |
| Acumulado y salida directa frente a Error acumulado | −2,10 % | −3,00 % a −1,01 % | −2,73 % | −4,05 % a −1,50 % |
| Acumulado y salida separada frente a Acumulado y salida directa | −0,76 % | −1,26 % a −0,25 % | −0,06 % | −0,47 % a +0,32 % |

En la prueba principal, la compensación acumulada reduce la PPL un 0,87 % frente a la misma codificación sin corregir. El intervalo abarca el cero. En la extensión el cambio es de −2,77 %. La corrección adicional de la salida cambia la comparación conjunta frente al modelo sin corregir a −3,69 % y −5,48 %. Esa diferencia no se puede atribuir íntegramente a cancelación entre capas.

Se ensayó además una intervención cruzada en la extensión. Se desactivaron los correctores en los primeros 14 o en los últimos 14 bloques sin volver a estimarlos. La interacción en NLL fue de −0,00023 nats por predicción, con intervalo descriptivo de −0,00153 a 0,00126. El intervalo incluye el cero. La cantidad medida fue $L_{11}-L_{10}-L_{01}+L_{00}$. Una interacción negativa indica que activar ambas mitades reduce más la NLL de lo que predice sumar sus efectos separados. No es el mismo fenómeno que el signo del producto escalar anterior.

## 3. Dónde se pierde la calidad

Se intercambiaron las matrices de salida entre dos recorridos ya calculados. Con el cuerpo y la entrada del GPTQ oficial y solo la salida E8, la PPL fue 21,82. Con entrada y cuerpo comprimidos y correctores acumulados, restaurar la salida completa FP16 produjo 28,91. Estos dos controles se dejaron fuera del presupuesto. Incluso recuperar la matriz final exacta deja al segundo muy por encima del umbral de 21,3379. La pérdida dominante en este contraste se origina antes de la salida. Las diferencias de PPL no son aditivas.

Para separar los dos orígenes, sean $T,X$ los estados finales normalizados del profesor y el candidato, y $W,Q$ sus respectivas matrices de salida. Al centrar cada fila de logits sobre las clases, se mantiene la identidad

$$
TW^\top-XQ^\top=X(W-Q)^\top+(T-X)W^\top.
$$

Se ajustaron 24 direcciones para cada término. Para decidir las ganancias de ambos correctores se reservó sucesivamente una de las seis ventanas de calibración. Se exigió que la mezcla no aumentara el error cuadrático de logits en ninguno de los seis pliegues de ajuste de la salida. Las capas internas ya habían utilizado esas ventanas. Esta garantía finita no se extiende al conjunto de prueba.

Las ganancias seleccionadas fueron **1 para el error local de la cabeza y 0 para el error propagado**. El error conjunto en los pliegues cayó un 18,20 %. Un ajuste directo de 48 direcciones, con la misma cantidad de bytes, obtuvo una ganancia de 0,84375 y una reducción del 15,36 %. Ambos archivos incluyen todas las direcciones, incluso aquellas con ganancia nula. El cambio en PPL de la separación frente al ajuste directo fue −0,76 % en la muestra principal y −0,06 % en la extensión. No hay base para atribuir una ley universal a la preferencia por el término local.

## 4. Ajuste exploratorio de la confianza

Después de ver el contraste principal se probó una sola constante $\beta$ que multiplica todos los logits del ajuste de salida separada. Se eligió minimizando la NLL de los 768 objetivos de calibración. No se eligió el valor con las etiquetas principales ni con la extensión. El mero hecho de añadir esta prueba después de ver la primera muestra la hace exploratoria. La función es convexa porque su segunda derivada es la varianza del logit bajo las probabilidades modificadas. El valor almacenado en cuatro bytes FP32 fue 0,8667794. Un valor positivo deja intacto el orden de las clases, por lo que no recupera aciertos.

| Muestra | PPL ajustada | Cambio frente al ajuste de salida sin temperatura | Frente al control de 3,96 bits | Intervalo descriptivo | Acierto top 1 |
|---|---:|---:|---:|---:|---:|
| Principal | 27,64 | −5,64 % | +26,09 % | +18,10 % a +34,02 % | 38,28 % |
| Extensión | 23,23 | −4,85 % | +14,70 % | +10,28 % a +18,66 % | 43,07 % |

La diferencia principal frente al GPTQ oficial fue +32,14 %. Se ha separado esta prueba de las cinco variantes para no presentar como confirmatoria una decisión posterior.

## 5. Qué queda matemáticamente descartado

**Proposición para los datos registrados.** Sea $z_{ijk}$ la puntuación antes del softmax de la clase $j$ en la posición $i$ de la variante $k$. Se consideran las cinco variantes sin ajuste de temperatura de la sección 1 que caben en 2,5 bits. Incluso si pudiéramos ejecutar las cinco gratis, ninguna combinación $\sum_{k=1}^5 w_k z_{ijk}$ con coeficientes reales no negativos, comunes a todas las posiciones de una muestra, alcanza el objetivo en esa muestra. La suma de los coeficientes puede ser arbitraria. Se permite elegir vectores distintos en las dos muestras.

**Demostración.** Sea $y_i$ el token correcto. En cada posición se conservan 2.401 clases distintas, incluida $y_i$, y se redondean los márgenes hacia abajo de forma que $g_{ijk}\le z_{ijk}-z_{iy_i k}$. Para cualquier distribución auxiliar $q_i$ sobre esas clases, restringir la suma de exponenciales y aplicar la desigualdad de Jensen da

$$
L(w)=\frac{1}{n}\sum_i\log\sum_j \exp\left[\sum_k w_k(z_{ijk}-z_{iy_i k})\right]
\ \ge\ \frac{1}{n}\sum_i H(q_i)+\sum_k w_k v_k,
\qquad v_k=\frac{1}{n}\sum_{ij} q_{ij}g_{ijk}.
$$

En efecto, sobre el soporte de $q_i$ se multiplica y divide la exponencial por $q_{ij}$ y se lleva el logaritmo dentro de la esperanza para obtener una cota por debajo. Los cinco componentes de $v$ son positivos en las dos muestras según las sumas enteras guardadas. Se puede omitir el último término. La entropía media da así una cota inferior $L_*$ para cualquier combinación admisible. El uso de las etiquetas para construir este testigo es exclusivamente diagnóstico.

Calculamos por separado una cota superior $U$ para la pérdida de cada control sobre todo el vocabulario. En cada fila se verifica con enteros la desigualdad $50(L_*-U)>1$. Como $\log(1{,}02)<1/50$, se sigue que $\mathrm{PPL}(w)/\mathrm{PPL}_{ref}\ge\exp(L_*-U)>1{,}02$. Los límites de la tabla se redondean hacia el lado conservador.

| Muestra | Control | NLL máx. del control | NLL mín. de mezcla | Degradación mínima certificada |
|---|---|---:|---:|---:|
| Principal | GPTQ oficial | 3,041248 | 3,210174 | +18,40 % |
| Principal | GPTQ con vocabulario E8 | 3,088137 | 3,210174 | +12,97 % |
| Extensión | GPTQ con vocabulario E8 | 3,008950 | 3,042704 | +3,43 % |

Son cotas, no valores del óptimo. Abarcan la calibración de una temperatura positiva común y todas las combinaciones lineales no negativas de estos cinco conjuntos de logits. No se aplican a un selector dependiente de la entrada, una media aritmética de probabilidades, coeficientes negativos, otros pesos, nuevas correcciones internas o textos futuros. Tampoco establecen una frontera universal para 2,5 bits.

El anexo Certificado.md describe los errores de redondeo, la construcción del testigo y las series que acotan los logaritmos. El programa certificate.py permite verificar la separación sin instalar el modelo. Esa comprobación presupone que los datos intermedios guardados provienen de los logits declarados. Para auditar también su origen se requiere repetir la inferencia. Las desigualdades variacionales son clásicas.

## 6. Reproducibilidad y límites

- **Texto.** Seis ventanas de calibración procedentes de validación y dos lotes de ocho ventanas de prueba de WikiText‑2 raw en inglés. Cada ventana aporta 128 predicciones. Se hicieron 20.000 remuestreos pareados por ventanas, con semilla 20261220. Los intervalos son descriptivos. Los lotes tienen pocos fragmentos y proceden del mismo corpus. Al control no se le ajustó una temperatura independiente.
- **Reutilización.** La muestra principal incluye 96 posiciones de un ensayo anterior. Sin ellas, el ajuste de salida separada sin temperatura da PPL 30,30 frente a 22,74 del control de 3,96 bits. Al retirar las cuatro ventanas afectadas por completo, los valores son 30,98 y 22,84. Repetir el GPTQ oficial sobre el contexto anterior de esas 96 posiciones arrojó 69,83228 de PPL, sin cambios de acierto y con diferencia máxima de 0,000000876 nats por posición. La extensión no constituye una validación externa.
- **Relectura.** Se comprobaron los 298 archivos de pesos. En una instalación separada se repitieron 128 posiciones de la variante acumulada. No cambió ningún token predicho. La mayor diferencia de pérdida fue inferior a 0,00000111 nats. Es una verificación del lector del proyecto.
- **Incidencias.** Tras dos interrupciones por memoria, el cálculo se reanudó desde estados en disco en los bloques 7 y 16, numerados desde cero. Tres de los 1.176 controles de la identidad cuadrática excedieron la tolerancia diagnóstica inicial de tres partes por millón debido al redondeo FP32. El máximo quedó por debajo de 4,234 partes por millón. El control de regresión admite diez. Se conservaron las métricas y el umbral original de calidad.
- **Tamaño.** La tasa de despliegue cuenta archivos de datos completos, escalas, índices, cabeceras internas, configuración, tokenizador y correctores necesarios para una sola variante. La constante de temperatura suma cuatro bytes. El software general de lectura, las dependencias, los envoltorios ZIP y la documentación no son parámetros del modelo. Los cinco ZIP de pesos distribuyen conjuntamente varias alternativas para poder repetir los controles. Su contenido común y opcional, antes de añadir la constante, suma 2.404.140.052 bytes, unos 2,5255 bits por parámetro si se conserva todo. El manifiesto permite comprobar qué usa cada recorrido.
- **Ejecución.** Se descodifica por capas en CPU con matrices FP32 transitorias. No se han demostrado ahorros de RAM máxima, VRAM, energía, latencia o coste por token. Tampoco se validaron razonamiento, código, multilingüismo, seguimiento de instrucciones ni contexto largo. El acierto del siguiente token y la perplejidad miden solo dos aspectos del comportamiento.

El paquete científico incluye el código, protocolos, registros de ejecución, pérdidas individuales, desgloses por ventana y bloque, pruebas numéricas, manifiesto de pesos y documentos de anterioridades. Las instrucciones de reproducción están en README.md. Para puntuar la variante ajustada se usa la política **tempered** y la constante beta.f32 incluida en el paquete científico.

## 7. Novedad, protección y siguiente prueba

**Decisión provisional.** No recomendaría hoy solicitar una patente amplia sobre compensar errores entre capas mediante matrices de bajo rango. [SAES‑SVD](https://arxiv.org/abs/2602.03051) aborda errores acumulados. La solicitud [CN122414276A](https://patents.google.com/patent/CN122414276A/en) incluye la reconstrucción en ventanas de capas y el tratamiento del error acumulado. [US20260044735A1](https://patents.google.com/patent/US20260044735A1/en) describe correcciones del error de cuantización. Estas publicaciones merecen un cotejo elemento por elemento. No implican por sí solas que exista un derecho en vigor en Francia ni resuelven la libertad de explotación.

La separación de dos fuentes de error con control de cada pliegue merece evaluación específica. Aquí la ganancia elegida para el error propagado en la salida fue cero. Falta demostrar una ventaja técnica propia frente a alternativas de los mismos bytes. El certificado de la sección 5 tiene valor como diagnóstico replicable de una vía fallida. No se ha establecido novedad de la desigualdad ni una invención patentable.

Los anexos Precedentes.md y AntecedentesSalida.md distinguen las fuentes consultadas de los registros oficiales que no se pudieron verificar. La revisión no es exhaustiva ni sustituye un dictamen de propiedad industrial. Conviene conservar los materiales en privado mientras se evalúa una eventual solicitud según las orientaciones del [INPI](https://www.inpi.fr/realiser-demarches/propriete-intellectuelle/criteres-de-brevetabilite) y los artículos [54](https://www.epo.org/en/legal/epc/2020/a54.html) y [56](https://www.epo.org/en/legal/epc/2020/a56.html) del Convenio sobre la Patente Europea. No se ha publicado ni depositado nada.

**Siguiente ensayo con mayor valor informativo.** Obtener los pesos BF16 de la misma versión Instruct y comparar dos compresiones del interior, una directa y otra tras GPTQ, manteniendo idénticas las tablas de entrada y salida, el presupuesto total, los contextos y la calibración. Medir a qué profundidad divergen las pérdidas y reasignar parte de los bits de los correctores a las proyecciones sensibles. Fijar antes del ensayo una prueba independiente por documentos y controles fuertes de cuatro bits. Si la mejora persiste, repetir en otra familia y medir recursos de ejecución. Si desaparece, cuantificar la pérdida de la doble cuantización como resultado negativo. El trabajo actual permite plantear una nota metodológica, pero aún no justifica afirmar superioridad industrial ni publicar un descubrimiento original.
