# WeightLab 8 · Órbitas

**Cuaderno privado de resultados · 20 de diciembre de 2026**  
Continuación de WeightLab 7. Esta rama es independiente del archivo WeightLab_8.zip dedicado a correcciones de bajo rango.

## Decisión

**Se cumple el presupuesto de 2,5 bits en dos modelos completos. Sigue sin cumplirse el umbral de calidad.** Hay dos resultados que justifican continuar. Una protección del vocabulario mejora la predicción multilingüe en dos tamaños de Pythia. En una matriz de Qwen2.5-7B, regularizar con más fuerza las estadísticas de una calibración pequeña permite reducir el error de salida un 44,6 % al mismo límite de 2,5 bits. La prueba de Qwen abarca una proyección y no mide la calidad del modelo completo.

A 2,9993 bits, el control anterior de Pythia-70M obtiene +1,16 % de perplejidad frente a la referencia en 20.224 predicciones de WikiText-2. El intervalo exploratorio del 95 % es [0,67 %, 1,67 %]. En una prueba multilingüe su perplejidad pasa de 40,65 a 88,23. El resultado en inglés no puede presentarse como equivalencia general de capacidades.

## 1. Prueba de la meta principal

El original tiene $N$ parámetros aprendidos únicos. Medimos $8B/N$ con los bytes necesarios para desplegar la representación, incluidos índices, coeficientes de proyección, sesgos, escalas, tablas de entropía, cabecera, directorio, orden del vocabulario, tokenizador y configuración. Como en las referencias, se excluyen el código común del motor y los estados de ejecución. Cada archivo straight es autónomo para el lector. El ZIP de entrega reúne varios modelos y controles, por lo que su tamaño no mide la compresión de uno solo.

La pérdida $L$ es la media del logaritmo negativo de la probabilidad del siguiente token real, en nats. El aumento relativo de perplejidad es $100[\exp(L_c-L_4)-1]$. El criterio del proyecto exige un archivo de como máximo 2,5 bits y que la estimación y el extremo superior del intervalo pareado del 95 % sean inferiores a +2 %. Comparadores E8 locales safe y ref a 3,97091 y 3,98627 bits totales, respectivamente. No se ejecutó una competición contra las mejores implementaciones externas. El incumplimiento frente a esta referencia basta para descartar una victoria sobre un conjunto de alternativas que incluya esta y otras mejores.

### Muestra final reservada de WikiText-2

Se conservó la compresión original del cuerpo y se protegieron las filas del vocabulario. La variante se llama straight en los archivos. El desplazamiento 15/16 se fijó después de los diagnósticos y antes de puntuar esta muestra. Ninguna posición de estas ventanas sigue a los prefijos seleccionados. Es un control especialmente útil del efecto fuera del caso que motivó la intervención.

| Modelo | Parámetros | Bytes | Bits efectivos | PPL ≈4 bits | PPL protegida | Variación e IC 95 % | Acierto protegido / ≈4 bits |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pythia-70M | 70.426.624 | 21.988.960 | 2,49780 | 114,05 | 122,95 | +7,80 % [6,18, 9,54] | 23,97 / 24,22 % |
| Pythia-1B | 1.011.781.632 | 315.935.539 | 2,49805 | 29,19 | 38,15 | +30,67 % [24,06, 37,38] | 33,84 / 38,04 % |

Se evaluaron 8.064 predicciones en 70M y 2.048 en 1B con ventanas de 128. Las bases de baja precisión sin protección dieron 122,9557 y 38,14535 frente a 122,9489 y 38,14532 protegidas. La diferencia es irrelevante en esta muestra. El original de 70M obtuvo 107,01. Los dos originales se midieron en la primera muestra, descrita más abajo.

Los archivos representan cerca del 15,61 % de los bytes de sus parámetros FP16. En 1B son 315,94 MB en lugar de 2.023,56 MB de pesos FP16 y 504,15 MB del control empaquetado. El ahorro de almacenamiento frente a ese control es aproximadamente el 37,3 %. No se midió un ahorro económico o energético equivalente.

### Qué significa el resultado a tres bits

Se comprobaron las mismas huellas digitales en los tres ensayos de 70M. En la primera muestra de esta ronda se obtuvo +1,21 % [0,03, 2,41] con 4.096 predicciones. En la última se obtuvo +1,06 % [0,33, 1,80] con 8.064. El agregado posterior incluye 8.064 predicciones de la ronda 7. Agrupa las ventanas por sus 63 intervalos de procedencia, conservando el número de tokens en el cociente al remuestrear. La PPL agregada fue 116,02 frente a 114,68 y el acierto 24,02 % frente a 24,06 %. Se pasa la regla numérica en ese agregado. Es un análisis posterior en un corpus ya utilizado. Se conserva en three.py y three.json. No prueba equivalencia en otros idiomas, arquitecturas o tareas.

## 2. El error que cambió la investigación

En la primera muestra de esta ronda, la recodificación por bandas con corrección acumulada (joint) produjo 144,70 frente a 117,70 en 70M y 44,81 frente a 33,75 en 1B. Los originales FP16 dieron 110,25 y 32,09. La degradación de joint fue del 22,94 % y 32,77 %. En 1B todas las capas habían reducido el error de calibración local. Esa reducción no se trasladó a una ventaja sobre la base de baja precisión.

En una ventana de 70M aparecieron las grafías 詩聖. Dos caracteres se dividían en cuatro tokens. Las dos continuaciones produjeron pérdidas de 105,57 y 487,69 nats. Al usar estados internos originales y la salida comprimida, esas pérdidas fueron 9,09 y 7,82. Con estados comprimidos y la salida original fueron 94,99 y 483,14. Este cruce situó gran parte del problema antes de la proyección final. Los resultados sin corregir siguen en diagnose.log y probe.log. El texto se usó para formular la hipótesis, de modo que la recuperación en él se considera exploratoria.

La regla nueva en este prototipo utiliza los bytes del vocabulario. Se reservan representaciones más precisas para 409 filas de entrada que terminan con un carácter pendiente y para 75 filas de salida que empiezan en continuación. Las 484 filas seleccionadas suponen aproximadamente el 0,48 % de las dos tablas juntas. Las reparaciones cuestan 186.378 bytes en 70M y 1.983.442 en 1B antes de la variación de directorio. Se contabilizan incluso las filas antiguas que quedan tapadas. Se comparte un eje de proyección que se repetía en cada bloque. En 70M se redondean además sus coeficientes a FP16. En 1B straight se conservan en FP32. La regla no añade una máscara en inferencia ni usa etiquetas futuras.

## 3. Replicación en 16 lenguas

Se probaron dos grupos de ocho corpus [Universal Dependencies](https://universaldependencies.org/) versión 2.15. El primero incluye árabe, inglés, español, hindi, japonés, coreano, ruso y chino. El segundo comprende griego, persa, francés, hebreo, tamil, turco, ucraniano y vietnamita. Se usaron 512 predicciones por idioma en 70M y 128 en 1B. La PPL por grupo es la exponencial de la media de pérdidas con el mismo peso por idioma. No se promedian las perplejidades.

| Panel y modelo | Base ≈2,5 | Protegida ≈2,5 | Control ≈4 | Cambio frente a base | Acierto base → protegida |
|---|---:|---:|---:|---:|---:|
| A · 70M | 126.768,11 | 127,01 | 40,65 | −99,90 % | 15,72 → 18,14 % |
| B · 70M | 2.694,65 | 142,09 | 31,93 | −94,73 % | 14,70 → 16,31 % |
| A · 1B | 39,92 | 35,33 | 16,09 | −11,50 % [−14,67, −8,22] | 23,24 → 26,76 % |
| B · 1B | 26,79 | 25,46 | 11,25 | −4,96 % [−5,90, −4,01] | 25,29 → 26,86 % |

Las enormes diferencias de 70M reflejan un fallo extremo de esa compresión inicial. Una respuesta casi imposible puede dominar la media de pérdida y la exponencial amplifica el efecto. El cambio en aciertos es mucho más modesto. En 1B el coste de la versión protegida sube de 2,48555 a 2,49805 bits. En 70M baja de 2,49953 a 2,49780. Se respeta el mismo tope. Los bytes no son idénticos en esta comparación.

### Controles que separan el efecto

Con el cuerpo por bandas se compararon las filas elegidas con igual número de filas aleatorias emparejadas por bloque de rango. En 70M, 21.975.266 bytes protegidos frente a 21.975.504 aleatorios dieron PPL 130,01 frente a 84.942,79 en A, y 140,10 frente a 2.788,52 en B. En 1B se usaron flujos de igual longitud, 315.883.702 bytes. En A la PPL fue 39,27 frente a 44,28, una variación de −11,31 % [−16,10, −6,26]. El control aleatorio 1B se puntuó sustituyendo los registros en memoria y verificando la huella del flujo completo. Solo se usó una semilla de selección y el emparejamiento aproxima la frecuencia.

En 70M y A con la representación por bandas se midieron cuatro alternativas. Sin reparaciones y con el eje ya compartido, 85.114,99. Protegiendo solo salida, 77.431,22. Protegiendo solo entrada, 145,35. Con ambas, 130,01. La entrada explica la mayor parte del rescate. El ajuste de la salida aporta otro 10,56 % de reducción frente a la entrada sola. No se extrapola esta relación a otras familias.

En la primera versión 1B con bandas se insertaron filas de salida sin restar la media común. Se detectó la inconsistencia, se corrigió y se repitió la medición. El resultado inicial de 39,44 se conserva como 1000_utf. La comparación válida usa 1000_utfc, 39,27. El archivo 1000_straight también incorpora la corrección.

## 4. Demostración y alcance

Sea $A$ el conjunto de posiciones marcadas y $C$ el conjunto de tokens que empiezan por continuación. En cada caso marcado se comprueba que la etiqueta pertenece a $C$. Para esas posiciones,

$$
-\ln q(y)=-\ln q(C)-\ln q(y\mid C).
$$

Si la pérdida acumulada en las demás posiciones es $R$ y hay $T$ predicciones, cualquier intervención que deje esas posiciones idénticas tiene perplejidad al menos $\exp(R/T)$. La prueba es que cada pérdida restante es no negativa. Incluso eliminando toda la pérdida marcada de 1B en A, el mínimo optimista sería **26,45**, muy por encima del umbral **16,41**. Se tendría que recortar además más de 0,5527 nats de media por posición no marcada. En B, el mínimo optimista sería 20,03 frente al umbral 11,47.

La prueba acota una clase local de arreglos en muestras fijas. Los cambios de pesos pueden modificar también otras predicciones. No hay demostración de imposibilidad para la compresión general. El anexo Fronteras.md prueba asimismo el límite de un ajuste de masa, la interacción entre dos cambios y el coste exacto de índices. TeoriaOrbitas.md prueba la simetría y las condiciones del reparto óptimo bajo un modelo separable de ruido.

## 5. Qué se aprendió al escalar a Qwen2.5-7B

Del [modelo base de Qwen](https://huggingface.co/Qwen/Qwen2.5-7B) se procesaron embeddings, normalizaciones, atención y las proyecciones de entrada de la MLP del primer bloque para obtener activaciones reales. Se comprimió íntegra la proyección descendente, de 3.584 × 18.944, con **67.895.296 pesos**, aproximadamente el 0,89 % del total del modelo. Los índices explícitos de 16 bits, las tablas, las escalas y la cabecera se incluyeron en el coste de la matriz. Las 37 bandas de 512 columnas se multiplicaron una por una. La métrica es la razón de energías $\|Y-\hat Y\|_F^2/\|Y\|_F^2$, también denominada NMSE aquí.

Se calibró con 16 ventanas de 32 tokens de validación. En una primera prueba de 16 ventanas, la regresión entre bandas mejoró la NMSE de calibración de 0,005394 a 0,000573 frente al reparto plano. En prueba **empeoró** el error un 8,17 %. Ordenar por importancia manteniendo la tasa uniforme lo incrementó un 61,95 %. Un barajado no dio una mejora clara. La compensación excesiva de unas pocas activaciones es una explicación compatible con estos controles.

Se ensayó entonces una alternativa más conservadora. Para cada canal se contrajo su segundo momento hacia la media de canales, con pesos iguales. Se ordenó usando la raíz de ese momento multiplicada por la raíz del segundo momento del peso. Se asignaron bits por bandas con la ley logarítmica del anexo y se elevó la carga diagonal de 0,12 a 2 veces la media de la diagonal del Gram. La variante pooled redujo la NMSE un 46,16 % en la primera muestra. La carga diagonal fuerte por sí sola ya la reducía un 34,77 %. No se atribuye toda la mejora al orden de canales.

Se congeló la variante y se evaluó en otras 16 ventanas de test sin solapamiento de tokens con las primeras. Se verificaron las huellas SHA-256 de los flujos comprimidos repetidos. Fue necesario reproducir el mismo número de hilos en el control plano. Una primera ejecución con un hilo diferente cambió cuatro bytes de longitud y se excluyó por fallar esa comprobación. Se conserva el registro.

| Representación | Bits de la matriz | NMSE en ventanas reservadas |
|---|---:|---:|
| Plana, límite 2,5 | 2,48716 | 0,021026 |
| Regularizada, límite 2,5 | 2,47835 | 0,011649 |
| Plana, límite 4 | 3,98543 | 0,002046 |
| Regularizada, límite 4 | 3,98306 | 0,000849 |

El cambio de la regularizada frente a la plana a 2,5 bits fue −44,60 % [−45,76, −43,15]. La mejora también favorece los cuatro bits. La NMSE de la regularizada a 2,5 sigue siendo 13,72 veces la de la regularizada a cuatro. La selección de secuencias con todos sus identificadores por debajo de 20.000 limitó la descarga y sesga la prueba. No se ha ejecutado un modelo de 7B íntegro ni se han convertido estos errores en PPL.

## 6. Ejecución y rigor

En el motor de CPU, el producto E8 directo para la variante de 70M con bandas y protección reprodujo las 16 decisiones de mayor probabilidad de la referencia decodificada en un fragmento que incluye el fallo. La máxima diferencia relativa en norma de logits fue $6,74\times10^{-5}$ redondeada al alza. El máximo de memoria residente de proceso fue 63,6 MiB frente a 421,9 MiB del modo con matrices FP32 precargadas. Se observaron 2,47 frente a 75,23 posiciones por segundo después de la primera. El prototipo directo ahorra memoria frente a ese modo, pero es demasiado lento para defender una ventaja industrial. Son 16 posiciones forzadas en CPU compartida. No se midió una implementación optimizada de cuatro bits, ni VRAM, consumo eléctrico o generación sostenida en GPU.

Se utilizaron 12 ventanas de calibración de 128 predicciones para los ajustes nuevos de 70M y seis para 1B. El desarrollo de 70M usó otras ocho. Los pesos iniciales se heredaron de la serie previa. Las pruebas nuevas de WikiText-2 usan desplazamientos 7/8 y 15/16 dentro de 63 intervalos para evitar las posiciones ya registradas. En la primera, después del diagnóstico, straight obtuvo PPL 125,93 frente a 117,70 en 70M y 43,61 frente a 33,75 en 1B. Son aumentos respectivos del 6,99 % y el 29,22 %. El análisis de esta muestra tras elegir la reparación es exploratorio.

Se calcularon intervalos percentiles con 30.000 remuestreos pareados, semilla 8149, por ventanas y dentro de cada idioma en los paneles. Con solo dos ventanas por idioma en 1B, los intervalos no capturan la incertidumbre entre idiomas ni garantizan independencia por documento. No hay corrección por selección múltiple, réplicas independientes del entrenamiento ni validación por terceros. No se controló exposición durante el preentrenamiento. Los resultados se refieren a los archivos y contextos incluidos. No se midieron MMLU, código, matemáticas, instrucciones ni contexto largo. La memoria disponible obligó a reintentos y a reanudar por capas la referencia original de 1B. Se conservaron los fallos y los resultados completos por separado.

## 7. Originalidad, publicación y protección

**Recomendaría preparar una réplica privada antes de presentar una patente o enviar un artículo.** El objeto que merece contraste es usar el estado de los bytes del tokenizador para asignar precisión de forma distinta a entrada y salida, medir el coste total y demostrar qué parte de la pérdida corrige. Los resultados de la matriz grande merecen una réplica como técnica independiente.

[Jang y colaboradores](https://aclanthology.org/2025.emnlp-main.919/) ya distinguen tokens incompletos. [Moon y colaboradores](https://proceedings.mlr.press/v306/moon26a.html) tratan la validez UTF-8. [Chung y colaboradores](https://aclanthology.org/2020.findings-emnlp.433/) ya usan precisión según frecuencia. [US12792960B2](https://patents.google.com/patent/US12792960B2/en) describe selección de filas por importancia aprendida. [PermuQuant](https://arxiv.org/html/2605.09503v1), [WaterSIC](https://arxiv.org/abs/2603.04956) y [Qronos](https://arxiv.org/abs/2505.11695) documentan componentes próximos de la segunda línea. La revisión no demuestra prioridad, libertad de explotación ni actividad inventiva. Los archivos permanecen privados. Antes de divulgar conviene revisar con un profesional los artículos [54](https://www.epo.org/en/legal/epc/2020/a54.html) y [56](https://www.epo.org/en/legal/epc/2020/a56.html) del Convenio sobre la Patente Europea.

## 8. Qué queda listo para continuar

| Estado | Resultado |
|---|---|
| Demostrado bajo hipótesis | Simetría de las MLP, reparto óptimo para ruido separable, cota de cambios restringidos a las posiciones marcadas. |
| Observado en este entorno | Tamaño real, recuperación multilingüe, falta de ventaja en texto sin prefijos y reducción de error de una matriz Qwen en ventanas reservadas. |
| Refutado en la configuración ensayada | Que la regresión por bandas baste para cumplir el 2 %, que corregir solo las predicciones marcadas pueda resolver las muestras UD y que el lector directo ya sea competitivo en velocidad. |
| Inconcluso | Prioridad científica y patentabilidad, utilidad en otras familias y posibilidad de 2,5 bits con calidad general comparable. |
| Sin validación externa | Todo resultado numérico propio. |

**Siguiente ensayo con capacidad de cambiar la decisión.** Aplicar la regularización de Qwen a un bloque completo, luego a todas las capas, midiendo la pérdida en posiciones ordinarias y reservando paneles lingüísticos y tareas desde el principio. En paralelo, comparar la regla de bytes frente a selección por sensibilidad con igual número de bytes y varias semillas en un segundo tokenizador. Detener la línea de reordenamiento si solo mejora calibración. Mantener el arreglo UTF-8 como protección específica si no aporta mejora medible en el resto del vocabulario.

El ZIP de investigación contiene INSTALL.md, el protocolo por etapas, los dos anexos matemáticos, Research.md, las matrices de anterioridades, programas, registros de fallos, resultados por ventana y las tablas principales alltests.csv, all_languages.csv, bounds.csv, budget.csv, layer7.csv y qwen_hold.csv. El ZIP de pesos incluye 70_straight, 1000_straight, la variante 70_utf con bandas y los tres controles de 70M. El archivo de partida de 1B se recupera sin recalibrar a partir de 1000_straight. La referencia de cuatro bits de 1B puede regenerarse con los pesos originales y el código incluido.
