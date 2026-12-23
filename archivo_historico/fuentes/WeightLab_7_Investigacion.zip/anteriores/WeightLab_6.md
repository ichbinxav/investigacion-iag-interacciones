# WeightLab 6 · Qué parte de un modelo necesita más bits

**Informe privado de investigación y borrador técnico · 20 de diciembre de 2026**

## Resultado principal

En cuatro modelos completos se alcanzó el tamaño. Ninguno quedó por debajo del 2 % de aumento de perplejidad frente a la mejor referencia local de aproximadamente cuatro bits probada en su respectiva comparación. El resultado más cercano a los requisitos de calidad se obtuvo a **3 bits en Pythia-70M**. Se repitió en dos muestras de WikiText-2 con un aumento cercano al 1 %. La incertidumbre en otro corpus y el rendimiento en etiquetas raras impiden generalizar ese resultado.

### Comparación de pesos

| Modelo y ensayo | Parámetros únicos | Bytes | Bits efectivos | PPL original | PPL de control ≈4 bits | PPL comprimida | Cambio e IC 95 % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pythia-70M C124, primera muestra | 70.426.624 | 22.003.472 | 2,49945 | 107,93 | 114,86 | 122,39 | +6,56 % [5,18, 7,97] |
| SmolLM2-360M Comp | 361.821.120 | 112.627.601 | 2,49024 | 18,89 | 22,75 | 72,54 | +218,83 % [193,37, 244,18] |
| Qwen2.5-0.5B Mix, muestra histórica | 494.032.768 | 154.173.505 | 2,49657 | 21,15 | 23,56 | 36,22 | +53,75 % [49,29, 58,53] |
| Pythia-1B Mix | 1.011.781.632 | 313.912.298 | 2,48206 | 27,57 | 28,67 | 37,14 | +29,53 % [23,62, 35,73] |

La PPL menor es mejor. Cada modelo usa su propio tokenizador y muestra. Las tasas permiten comparar tamaño de archivos. Las PPL absolutas no deben compararse entre familias. Se probaron variantes emparentadas con ajustes específicos, sin reentrenar desde cero. El ensayo no establece superioridad sobre cuantizadores comerciales o los mejores métodos publicados.

## 1. Diseño y contabilidad

La métrica es 100·[exp(media de pérdidas por token del candidato menos las del control) − 1]. El límite del 2 % equivale exactamente a una diferencia media inferior a log(1,02) = 0,01980263 nats. El criterio conservador exige que también el extremo superior del intervalo quede por debajo del 2 %. La prueba es exploratoria. Se hicieron 20.000 réplicas bootstrap pareadas de ventanas con semilla 20261220. No se corrigió por selección múltiple ni se garantiza independencia de ventanas del mismo artículo. La incertidumbre no cubre variación de semilla de calibración ni de modelo.

Se cuentan bytes del archivo real, incluidos índices, escalas, tablas, correcciones y metadatos de los pesos. Qwen y Smol incluyen además tokenizador y configuración. Las tasas principales de Pythia siguen la convención previa de pesos y decodificador común, con tokenizador y configuración separados. En Pythia-1B incluso el ZIP entregado de 316.040.112 bytes con tokenizador, licencia y manifiesto equivale a 2,499 bits por peso aproximadamente. La configuración de arquitectura está en el paquete de investigación. El lector especializado es externo en todos los ensayos.

En 70M también se generaron dos paquetes autónomos respecto de configuración y tokenizador. Cuentan el archivo ZIP interno, configuración, pesos y tokenizador LZMA. Se redujo el presupuesto de pesos para hacerles sitio. Sobre la primera muestra, pkg25 da 22.004.206 bytes, 2,49953 bits y +8,22 % [6,81, 9,66]. pkg3 da 26.403.948 bytes, 2,99931 bits y +1,33 % [0,48, 2,26]. El control con su tokenizador usa 3,97091 bits. Esto explica por qué la convención de almacenamiento importa para interpretar el primer hito.

Las referencias E8 protegidas o con realimentación son implementaciones locales. En Pythia-70M la referencia de 3,92072 bits superó al GPTQ local en la evaluación histórica. En Smol y Qwen se usaron las referencias congeladas E8 de 3,98435 y 3,98429 bits, mejores que los controles E8 sin realimentación entre los disponibles. En 1B se construyó una referencia específica de 3,98278 bits. No se ejecutó una comparación exhaustiva con AWQ, AQLM, QuIP#, EntroPack ni con motores GPU.

## 2. Pythia-70M y pruebas de transferencia

Se reconstruyó el original de la huella registrada en WeightLab 5. Había otro archivo de nombre similar cuyos sesgos diferían. Se excluyó. La calibración usa 12 ventanas de 128 predicciones de validación y el desarrollo otras ocho. Las tablas de entrada se ordenan con frecuencias de entrenamiento suavizadas. Se conserva el cuerpo protegido. La salida se centra restando a todas las filas la misma media, operación que preserva exactamente softmax antes de redondear. Se protege una dirección principal y se codifican residuos. Para cada una de 50 partes del vocabulario se almacenaron diez opciones de coste real. Las tres tablas de entrada probadas generan tres problemas separados de elección de presupuesto. C124 obtuvo la mejor PPL de desarrollo de las tres sin ajuste posterior, 131,44 frente a 132,37 y 132,86. Las correcciones de sesgo y las variantes de 3 bits son análisis adicionales.

Las 64 ventanas de rondas anteriores delimitan 63 huecos. La primera evaluación toma una ventana del centro de cada hueco. La repetición toma otra del primer cuarto sin solapamiento. Hay 8.064 etiquetas en cada muestra. Para el análisis conjunto se remuestrean los 63 huecos, manteniendo las dos ventanas de cada uno juntas. El código de la segunda prueba reutiliza los mismos archivos binarios, cuyas huellas se registran en repeat6.log. Son textos del mismo corpus, sin garantía de ausencia en el preentrenamiento.

| Variante | Primera muestra | Repetición | Ambas, 16.128 predicciones |
|---|---:|---:|---:|
| C124, 2,49945 | +6,56 % [5,18, 7,97] | +6,84 % [5,65, 8,04] | +6,70 % [5,71, 7,70] |
| Level3, 2,99954 | +1,00 % [0,14, 1,92] | +1,03 % [0,30, 1,76] | +1,02 % [0,48, 1,58] |

Level3 utiliza la entrada de A3 de WeightLab 5 y redistribuye los bytes restantes de salida. Ocupa 26.405.968 bytes. A3 dio +1,73 % [0,81, 2,68] en la primera muestra. Level3 reduce el tamaño un 23,5 % frente a los 34.515.406 bytes del control protegido. En las 880 etiquetas de frecuencia de entrenamiento ≤5 de la repetición, Level3 aumenta la PPL un 3,01 % y C124 un 14,42 %. El acierto global es 25,60 %, 24,80 % y 25,68 % respectivamente para Level3, C124 y control.

En el ejercicio externo abreviado con LAMBADA se evaluó la última palabra de un solo token tras 32 tokens de contexto. Se excluyeron los 256 ejemplos ya usados. En los 512 siguientes, Level3 dio +1,22 % [−2,02, 4,64] y 35 aciertos frente a 34. En otros 1.024 dio +0,70 % [−1,62, 3,07] y 63 frente a 61. C124 dio +4,15 % y +14,84 % respectivamente. La prueba es diagnóstica, no corresponde al benchmark oficial.

## 3. Qué demuestran las matemáticas

Con estados ocultos congelados y alternativas que afectan a bloques disjuntos de la capa de salida, la KL exacta frente al original se escribe como la media de

$$
\log\left(\sum_g Z_{tg,a_g}\right)-\sum_g H_{tg,a_g}.
$$

Z suma las exponenciales de logits candidatos de ese bloque divididas por el normalizador original. H suma el cambio de logits ponderado por las probabilidades originales. La identidad permite reutilizar las estadísticas de cada alternativa sin ejecutar de nuevo el modelo para cada combinación. El logaritmo impide sumar directamente pérdidas de bloques.

En Teoria6.md se demuestran dos procedimientos para acotar la solución. El primero usa una secante inferior y una tangente superior paralelas. El segundo ordena incrementos del normalizador y combina planos inferiores. En el menú C124 hay 10⁵⁰ combinaciones antes de aplicar el presupuesto. La KL media lograda en calibración es 0,098095 nats y la cota inferior numérica es 0,090553. **A igualdad de tabla de entrada, estados, catálogo y límite de bytes de salida, el margen de mejora de KL es como máximo 0,007542 nats**, sujeto a la precisión de la evaluación numérica. No es una cota sobre la PPL de texto nuevo. No es un límite fundamental de compresión.

La identidad se verificó contra softmax directo sobre 12.365 asignaciones factibles sintéticas. La elección inicial coincidió con el óptimo en 77 de 101 instancias. Tras el refinamiento lo hizo en 84. Otra prueba contrastó las cotas reforzadas en 3.257 asignaciones de 80 instancias. Los contraejemplos están guardados. Las pruebas no dependen de hardware cuántico.

### Controles del mecanismo, misma entrada y catálogo

| Objetivo de selección | KL de calibración | PPL nueva |
|---|---:|---:|
| Error cuadrático de pesos | 0,14891 | 133,34 |
| Frecuencia suavizada y tasa | 0,15592 | 122,33 |
| Tangente en normalizador uno | 0,09950 | 122,25 |
| KL con refinamiento C124 | 0,09809 | 122,39 |

La mejora de C124 frente a WeightLab 4 C es del 4,99 % en PPL [3,02, 6,89] sobre la primera muestra. Sin embargo, frente al control de frecuencia en el mismo catálogo, el cambio es +0,045 % [−1,08, 1,13]. La ventaja de calibración no identifica el componente que mejora la transferencia. La corrección R124 cambió los pesos de salida más allá del catálogo inicial. Redujo la KL de calibración a 0,08209 y empeoró la PPL a 122,84. Integrar un sesgo por canal o una pendiente regularizada y sesgo dio 122,59 y 122,49. No se observa ventaja clara de estas correcciones. Parte de la mejora puede venir del centrado y los formatos candidatos.

## 4. Modelos mayores

**Qwen2.5-0.5B.** Al compartir las tablas de entrada y salida, el certificado anterior no es aplicable sin condiciones adicionales. Se aumentó el presupuesto del cuerpo, se asignó menos al vocabulario y se protegieron cuatro direcciones de las activaciones finales. Se combinaron escalado por canal y realimentación E8. En las 8.160 posiciones de la muestra histórica, Mix bajó de 132,95 a 36,22 frente a WeightLab 4. Se hizo una segunda prueba en otras 4.080 posiciones contiguas del mismo corpus con los tres binarios congelados. La PPL fue 110,95, 38,22 y 24,47 para WeightLab 4, Mix y la referencia. La mejora relativa frente a WeightLab 4 fue 65,56 % [63,30, 67,85]. Queda un aumento de 56,20 % [50,11, 62,63] frente a la referencia. El número de bytes de Mix supera en unos 1,01 MB al archivo anterior, ambos bajo el mismo límite.

**SmolLM2-360M.** Se ajustó cada transformación mediante regresión regularizada sobre el error acumulado de las entradas. El control de igual método, sin la compensación, dio 80,36 frente a 72,54 con ella, a cambio de 4.179 bytes adicionales. Es una mejora del 9,73 % en 8.160 etiquetas. En 26 de 32 ventanas se redujo la pérdida. Sigue muy lejos del control de 22,75. La demostración local, sus hipótesis y un segundo análisis por bloques de cuatro ventanas están en smol/README.md.

**Pythia-1B.** El original usa 2.023.563.264 bytes de pesos FP16. Se recalculó la referencia y el modelo comprimido con 16 capas y ocho cabezas de 256 dimensiones. Cada uno se reabrió desde disco. El ensayo usa 16 ventanas, 2.048 predicciones. La resolución es limitada. El acierto fue 37,94 % en FP16, 36,96 % en la referencia y 33,89 % comprimido.

| Núcleo interno | Vocabulario | PPL | Frente a referencia |
|---|---|---:|---:|
| Referencia | Referencia | 28,67 | 0 % |
| Referencia | Comprimido | 29,63 | +3,34 % |
| Comprimido | Referencia | 35,46 | +23,65 % |
| Comprimido | Comprimido | 37,14 | +29,53 % |

Los híbridos son diagnósticos sin restricción final de tamaño. El efecto de las dos intervenciones no es aditivo. En este modelo, mantener intactas las transformaciones internas comprimidas de Mix y restaurar el vocabulario de referencia todavía deja una diferencia grande. Esto señala dónde concentrar el siguiente experimento, sin demostrar imposibilidad universal.

**Corrección posterior a coste fijo.** Usando solo las activaciones de calibración originales y comprimidas se corrigió secuencialmente la mitad del desfase medio por canal en cada salida residual. Los sesgos de las proyecciones descendentes ya estaban almacenados en FP16. Al sustituirlos, el tamaño siguió en 313.912.298 bytes. Reabierto el archivo, la PPL bajó de 37,14 a 36,67, un cambio de −1,26 % [−2,27, −0,13] frente a Mix, y el acierto subió al 34,23 %. La brecha frente al control de cuatro bits fue +27,89 % [21,95, 34,06]. Esta variante exploratoria reutiliza el test de diagnóstico. El parche de 65.680 bytes reproduce la variante con su huella exacta y se descarta después de aplicarlo.

## 5. Memoria y ejecución

Se aplicó el procedimiento de claves de WeightLab 5 al modelo C124 de 2,49945 bits tras procesar un prefijo de 112 tokens. Se evalúan 16 posiciones posteriores en 16 ventanas. Las seis capas mantienen sus valores sin comprimir. Con claves sin cuantización adicional se obtuvo 55,79 de PPL. Con claves a cuatro bits se obtuvo 60,02. A dos bits, el redondeo dio 123,28, la corrección solo final 119,25 y el ajuste en todas las capas 92,38. La mejora frente al redondeo de dos bits es del 25,06 % [9,98, 38,99]. El deterioro frente a cuatro bits sigue en el 53,92 %. El formato simulado de claves exige 2,286 bits por elemento con escala y mínimo FP16 por canal. No se contabiliza como reducción del tamaño de los pesos.

El prototipo directo rANS/E8 en CPU para la primera proyección MLP de C124 dio una mediana de 13,52 ms frente a 19,38 ms reconstruyendo y multiplicando y 0,336 ms con matriz FP32 ya residente. Son 21 muestras tras calentamiento, tres productos por muestra, un hilo y carga concurrente. El error relativo frente al mismo peso decodificado fue inferior a 5·10⁻⁷. No hay evidencia de aceleración frente a la matriz residente ni mediciones de GPU, energía, memoria de producción o tareas de razonamiento. Las inferencias de PPL reconstruyen las matrices en FP32.

## 6. Publicación y propiedad industrial

El aporte a investigar es la cuantificación del margen de mejora para un menú discreto de salidas, junto con el resultado negativo de transferencia. La calidad todavía no respalda una publicación que afirme superioridad industrial. Un trabajo metodológico requeriría replicar los certificados en más arquitecturas con salidas independientes, estudiar el coste frente a cotas simples y distinguir el centrado de las demás intervenciones.

IP6.md recoge once documentos de patentes y trabajos relacionados. EP4835741A1 y US20260350378A1 ya describen optimización de política de compresión por presupuesto con una opción por grupo. El algoritmo 3 del suplemento de Álvarez-Melis y colaboradores de 2018 antecede al argumento general de ordenación de la variante de claves de WeightLab 5. La especificidad de los bloques de vocabulario, los certificados y la escritura de claves aún no prueba novedad o actividad inventiva. No hay dictamen de libertad de operación, depósito de patente ni publicación. Conservar en privado hasta una revisión profesional.

El siguiente ensayo prioritario es modificar las transformaciones internas de 1B bajo un presupuesto común, con una comparación por capa entre activaciones originales y comprimidas y ensayo final en corpus nuevos. El ahorro de archivo solo tendrá valor comercial demostrado al medir inferencia, memoria residente y coste energético. No se debe extrapolar el resultado de 70M a un modelo de 100 GB.
