# WeightLab 7 · Compresión a 2,5 bits y calidad en texto nuevo

**Informe privado y borrador de investigación · 20 de diciembre de 2026**

## Conclusión

Se consiguió el tamaño en tres modelos completos. **Ninguno cumplió la tolerancia de calidad.** El resultado más cercano a la calidad solicitada se obtuvo con Pythia-70M a 2,9993 bits. La perplejidad aumentó un 1,25 % y el intervalo del 95 % llegó al 2,04 %. Queda fuera del presupuesto y tampoco deja la incertidumbre por debajo del umbral.

El avance matemático está en una parte acotada del problema. Se pudo comprobar el óptimo global de una asignación de ajustes en la salida de Pythia-70M. Cambiar los ajustes dentro de ese catálogo ya no puede reducir más la divergencia entre distribuciones calculada con las tablas de calibración. Al pasar a texto nuevo, la mejora en perplejidad frente a la base del mismo tamaño fue del 0,03 %, compatible con ruido. Esto permite dejar de invertir en la búsqueda de una combinación mejor del mismo catálogo para el mismo objetivo.

## 1. Qué se midió

| Modelo y ensayo | Parámetros únicos | Bytes de despliegue | Bits por parámetro | PPL original | PPL ≈4 bits | PPL candidata | Aumento e IC 95 % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pythia-70M, dos ramas y salida optimizada | 70.426.624 | 22.004.196 | 2,49953 | 106,73 | 113,81 | 123,31 | +8,35 % [6,62, 10,18] |
| Pythia-1B, dos ramas | 1.011.781.632 | 314.354.119 | 2,48555 | 29,31 | 30,30 | 40,67 | +34,24 % [29,31, 39,55] |
| Qwen2.5-1.5B, calibrado | 1.543.714.304 | 478.728.334 | 2,48092 | 20,24 | 22,65 | 39,40 | +73,98 % [63,27, 84,86] |
| Pythia-70M, control de tres bits | 70.426.624 | 26.403.940 | 2,99931 | 106,73 | 113,81 | 115,22 | +1,25 % [0,46, 2,04] |

Menor perplejidad es mejor. Cada fila usa los mismos tokens para sus tres columnas de calidad. Las PPL absolutas no son comparables entre tokenizadores. Las arquitecturas, tratamientos y muestras cambian. La tabla no demuestra una ley de degradación con el tamaño. El original de Pythia procede de pesos FP16 y el de Qwen de BF16, evaluados con operaciones FP32 de lectores locales.

**El criterio de calidad.** Para pérdidas medias por token $L$ en nats, el aumento es $100[\exp(L_c-L_4)-1]$. El objetivo estricto exige $L_c-L_4<\log(1,02)\simeq0,019803$. La regla conservadora añade que el extremo superior del intervalo pareado quede por debajo del 2 %. Es una condición necesaria para este programa. No resume razonamiento, matemáticas, programación ni multilingüismo.

Se usaron respectivamente 63, 16 y 24 ventanas de WikiText-2 de 128 predicciones, para 8.064, 2.048 y 3.072 predicciones. Las ventanas de Pythia están a 5/8 de los intervalos entre comienzos del ensayo histórico. La calibración y el desarrollo usan la partición de validación. En Qwen se evaluó primero una variante sin calibración y se introdujo una segunda tras ver el mal resultado. Esa comparación sigue siendo exploratoria. Se conservó la misma prueba, sin ajustar sobre sus etiquetas. Faltan una nueva partición realmente externa para Qwen y una réplica independiente. No se conoce toda la contaminación de preentrenamiento.

Los intervalos percentiles remuestrean ventanas emparejadas 20.000 veces con semilla 733207. Dos semillas de remuestreo y otro cálculo agrupando cuatro ventanas aparecen en py/comparativa7.json. La cota superior del control de tres bits llega al 2,30 % al agrupar. No hay corrección por selección múltiple, ni repetición con entrenamientos independientes. La incertidumbre cubre el muestreo exploratorio de texto, no todas las decisiones de investigación.

**Contabilidad.** Se divide el tamaño binario efectivo por el número de pesos únicos y se multiplica por ocho. Las tablas de codificación, escalas, índices, correcciones, sesgos, tokenizador y configuración están incluidos. Las correcciones de Pythia se escriben directamente sobre campos existentes. Los parches sirven para reproducir los experimentos. El archivo desplegable se volvió a abrir y se comprobó su contenido. Qwen comparte pesos de entrada y salida. Cada elemento compartido se cuenta una vez. Los ZIP de investigación, licencias y el programa común son material de distribución, separado de los bytes de despliegue. Los tamaños de Pythia se reproducen con portable7.py.

Los controles son los formatos E8 locales Safe en 70M, Ref en 1B y Ref en Qwen. Las tasas de los controles son 3,971 con empaquetado en 70M, 3,983 de pesos en 1B antes de sumar unos 0,0035 de tokenizador y configuración, y 3,979 con empaquetado en Qwen. La precisión de cuatro bits indica aquí la media de almacenamiento de un formato variable. Falta comparar con las mejores implementaciones externas. Incluso la referencia de Qwen sube de 20,24 a 22,65 frente al original, lo que obliga a tomar en serio esa limitación.

## 2. Qué cambió y dónde falló

### Las ramas de Pythia

Después de comprimir cada bloque, se ajustaron simultáneamente las contribuciones de la atención y de la red de avance. Una regresión de dos variables por canal predice el error acumulado frente a los estados del original. Se reutilizan dos escalas y un sesgo existentes. En la simulación local disminuyó el error cuadrático medio en los seis bloques de 70M y en los dieciséis de 1B. El anexo IP7.md demuestra la fórmula de la ventaja local frente a una sola ganancia. No hay garantía de que disminuir ese error mejore la predicción final.

| Variante | PPL de desarrollo 70M | PPL en la nueva prueba 70M |
|---|---:|---:|
| Paquete previo de 2,5 bits | 132,66 | 123,35 |
| Sólo sesgo, varios pasos | 132,53 | Sin medir |
| Ganancia común | 132,10 | Sin medir |
| Dos ganancias estimadas sin covarianza cruzada | 131,81 | Sin medir |
| Dos ganancias estimadas conjuntamente | 131,81 | 123,91 |
| Ajuste conjunto y proyección por mínimos cuadrados en la salida | 136,77 | Sin medir |
| Ajuste conjunto e igualación de norma en la salida | 130,98 | Sin medir |
| Ajuste conjunto y selección certificada de la salida | 130,76 | 123,31 |

La última fila frente al paquete de partida cambia la PPL en −0,031 % [−0,393 %, +0,341 %]. En 1B, la PPL pasó de 40,704 a 40,670, con cambio de −0,085 % [−1,37 %, +1,35 %]. La exactitud del siguiente token bajó del 33,06 % al 32,76 % en 1B, frente al 36,13 % del control de cuatro bits. La hipótesis de que el ajuste local baste para recuperar la calidad queda descartada en estas configuraciones. Las diferencias entre el ajuste conjunto y el diagonal son demasiado pequeñas para justificar una afirmación de superioridad.

### Qwen2.5-1.5B

En el primer pase se emplearon códigos E8 con codificación entrópica rANS y ajuste de norma o de proyección por fila, sin calibración. El resultado fue 477.992.763 bytes y PPL 72,78, un aumento del 221,40 % frente a la referencia. El segundo pase usó activaciones de seis ventanas de validación, realimentación triangular del error por bloques de ocho, escalado diagonal para las entradas anchas y mayor protección de la matriz de vocabulario compartida. No se reentrenó el modelo.

La segunda variante redujo la PPL **un 45,87 % respecto a la primera** [41,75 %, 49,87 % de reducción] y añadió 735.571 bytes. La exactitud del siguiente token pasó de 28,94 % a 35,45 %, por debajo del 42,45 % del control y del 43,95 % original. Se cambiaron varios factores a la vez. Atribuir toda la diferencia a la realimentación sería prematuro. La referencia de cuatro bits carece de la calibración del segundo pase, lo que podría favorecer al candidato. No hay una prueba de superioridad a igualdad de presupuesto de calibración.

La máquina se quedó sin memoria en varios intentos. El cálculo final procesó los pesos originales por rangos y conservó estados de reanudación. Los 28 bloques y las 151.936 filas del vocabulario quedaron incluidos. Se midió el modelo completo tras abrir el archivo y comprobar su huella. Los registros de fragmentos no representan un tiempo total de compresión.

### Calidad fuera de la métrica principal

En 512 casos adicionales de LAMBADA con la última palabra representada por un token y una ventana de 32 tokens, la referencia de 70M acertó 33, el candidato de 2,5 bits acertó 25 y el de tres bits acertó 29. La perplejidad sobre esas etiquetas aumentó un 19,93 % para el candidato de 2,5 bits. Es una prueba reducida y filtrada, no la puntuación del benchmark completo. Se desconoce la conservación de capacidades más complejas.

## 3. Qué queda demostrado matemáticamente

La salida de 70M se dividió en 50 grupos. Para cada uno se compararon ocho transformaciones de precisión finita de idéntico coste. El problema conjunto tiene $8^{50}=2^{150}$ asignaciones. Si se fija el resto de la red, las masas exponenciales Z y los términos lineales H permiten calcular la divergencia completa sin tratar los grupos como distribuciones independientes.

Una familia de cotas inferiores permite excluir una elección cuando incluso su mejor combinación posible con los otros grupos es peor que la candidata. El verificador, separado del optimizador, descartó las **350 alternativas** en diez rondas. Quedó una sola opción por grupo. En la calibración, la divergencia media bajó de 0,10294047 a 0,10019970 nats por posición. La recomputación de las 50 opciones elegidas desde el fichero produjo una discrepancia máxima de cero en Z y H en esta máquina. Al alterar una tabla de forma deliberada, la verificación falló, como debía.

El objeto matemático certificado son las tablas numéricas guardadas. Se presupone aritmética IEEE 754 y redondeo dirigido efectivo. El resultado no implica que 2,5 bits sean imposibles. No abarca pesos alternativos, logits de otros estados internos o el objetivo de perplejidad en textos distintos. Las demostraciones, el alcance numérico y la verificación reproducible están en Certificado7.md. Teoria7.md recoge otra vía mediante dualidad y redondeo, probada en 40 ejemplos pequeños. Su redondeo acertó 35 óptimos. No se presenta ese procedimiento como óptimo en general.

**Comprobación de estructura compartida.** Se normalizaron las correcciones por capa y se comparó su espectro con 499 permutaciones de canales. En la rama de avance de 1B, el primer modo recoge un 9,54 % frente a un 7,20 % permutado. Los cuatro primeros sólo recogen un 31,14 % y la dimensión de participación es 15,48 sobre 16. Hay una señal de alineamiento, débil para representar todo con pocas direcciones. En 70M, la rama de avance no destacó en esa prueba. Son espectros de correcciones, sin interpretación de entrelazamiento físico ni extrapolación al conocimiento completo de la red.

## 4. Inferencia y viabilidad

Se extendió el producto escalar directo de WeightLab 6 a los bloques de Pythia-70M, incluida la salida proyectada y una caché de claves y valores. Se descomprime el bloque local de entrada que contiene el token. Las matrices internas y de salida se recorren desde sus símbolos. Para una matriz reconstruida $V$ y una dirección $u$ con coeficientes $a$, la identidad utilizada es

$$
 [V+(a-Vu^T)u]x=V(x-u^Tux)+a(ux).
$$

La comparación se hizo contra los mismos pesos previamente descomprimidos a FP32, con un hilo y en procesos distintos. La prueba de 16 posiciones coincidió en las 16 elecciones de máximo, con error relativo máximo de los logits de $3,46\cdot10^{-6}$ respecto al cálculo por lote. En tres generaciones codiciosas de 12 tokens a partir de un solo token, los 36 tokens de ambos lectores coincidieron.

| Medición en CPU | Lectura directa | Pesos reconstruidos a FP32 |
|---|---:|---:|
| Memoria residente al terminar | 54,3 MiB | 323,6 MiB |
| Pico de memoria del proceso | 59,9 MiB | 421,0 MiB |
| Mediana de velocidad tras el primer token | 2,27 tokens/s | 21,26 tokens/s |

Hay menos memoria residente y una ralentización aproximada de 9,35 veces. Las secuencias son cortas, la carga de CPU era variable y la versión densa copia matrices durante el arranque. No se han medido GPU, VRAM, consumo eléctrico ni coste de servicio. El menor archivo no permite afirmar ahorro económico neto. Para el objetivo original de almacenamiento, 100 GB de pesos de 16 bits a 2,5 bits equivalen aritméticamente a 15,625 GB con iguales parámetros. Los resultados de calidad impiden recomendar ese despliegue.

## 5. Integración del historial, novedad y patente

La auditoría separó las pruebas de WeightLab 6, Cancelación y la rama paralela WeightLab 7. Cancelación informó de +6,20 % con 2,494 bits de pesos en otra muestra. La rama paralela informó de +2,0295 % con 2,749745 bits de pesos en su agregado y +1,6633 % en su última muestra. Ninguna cumple los requisitos estrictos. Cambian los conjuntos de prueba y la contabilidad del tokenizador. No se han mezclado sus pérdidas con las de este ensayo. Se incluyen sus resúmenes y huellas en anteriores.

**Recomendación preliminar para Francia y Europa.** Mantener los resultados privados. No recomendaría por ahora el coste de presentar una patente amplia. La selección de tasas, los códigos E8, la corrección por sesgo, la regresión de escalas y la compensación del flujo residual tienen antecedentes. Son relevantes [QwT-v2](https://arxiv.org/abs/2505.20932), [LoaQ](https://arxiv.org/abs/2509.06297), [WaterSIC](https://arxiv.org/abs/2603.04956), [EntroPack](https://arxiv.org/abs/2609.34185), [SoftWater](https://arxiv.org/abs/2608.12026), [US11604987B2](https://patents.google.com/patent/US11604987B2/en) y [EP4835741A1](https://patents.google.com/patent/EP4835741A1/en). La optimización submodular y el descarte por costes reducidos también cuentan con literatura previa.

La cuestión concreta para un especialista es si la gestión de bloques de salida de tamaño fijo, el descarte verificable y la escritura de los campos elegidos para un lector directo aportan una solución técnica novedosa y no obvia. La coincidencia entre lector directo y denso no demuestra que el certificado cause un beneficio de hardware. Faltan un contraste por reivindicación y familia y una ventaja técnica aislada. El anexo IP7.md identifica los solapamientos y la matriz anterior recoge métodos científicos y motores. Las búsquedas web dirigidas a Espacenet y PATENTSCOPE devolvieron principalmente ayuda de las plataformas. Las consultas a publicaciones estadounidenses y agregadores no constituyen una búsqueda integral en USPTO ni un estudio de libertad de explotación. Quedan fuera documentos aún no públicos o no indexados.

Revisar con un consejo de propiedad industrial los [artículos 54](https://www.epo.org/en/legal/epc/2020/a54.html) y [56](https://www.epo.org/en/legal/epc/2020/a56.html) del Convenio sobre la Patente Europea y los [criterios de la OEP para IA](https://www.epo.org/en/legal/guidelines-epc/2026/g_ii_3_3_1.html). Conservar un registro fechado de las aportaciones inventivas humanas y de las divulgaciones realizadas. Esta entrega es privada. No se presentó solicitud ni se publicaron resultados.

## 6. Decisión de investigación

La prioridad de un posible artículo es la diferencia entre resolver exactamente una asignación en calibración y mantener calidad en otra distribución. Se necesita repetir la certificación con catálogos más amplios y otra familia, y comparar contra algoritmos de optimización exacta conocidos. El trabajo no demuestra novedad mundial ni superioridad frente al estado del arte.

La siguiente prueba de compresión debe separar el efecto de realimentación, escalado y presupuesto de vocabulario en Qwen. Conviene mantener fija la tasa, aplicar también la mejor calibración al control de cuatro bits y añadir un comparador externo. Para atacar la pérdida restante, probar corrección conjunta sobre los pesos internos y distinguir la contribución de atención y red de avance con datos nuevos. Se detiene la búsqueda de mejores elecciones dentro del catálogo certificado. Para ejecución, conviene reducir el coste de la decodificación rANS antes de extrapolar los ahorros a GPU.

No se ejecutaron modelos de 7B o mayores, validación independiente, suites completas de capacidades, redes tensoriales adaptativas ni pruebas cuánticas. Los recursos de esta sesión alcanzaron para el modelo de 1.544 millones en CPU con reanudación por capas. El código y los archivos permiten continuar desde ese punto. El proyecto sigue abierto.
