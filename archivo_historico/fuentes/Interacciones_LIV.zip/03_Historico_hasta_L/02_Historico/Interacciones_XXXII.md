# Interacciones XXXII — Auditoría de información y adquisición residual

Investigación interna, 21 de diciembre de 2026. Se conservan las hipótesis de mediciones colectivas exactas especificadas en XXXI. Los datos proceden de conjuntos reales; la adquisición, los fallos y los costes instrumentales se simulan. No se ha certificado superioridad comercial, novedad ni ahorro económico físico.

## 1. Auditoría del supuesto exceso de información

Para N=820.864 y K=23.654, log2 C(N,K)=154.657,680824 bits. Es el límite para un árbol binario que garantiza resolver TODAS las configuraciones con K positivos, o el límite de longitud esperada bajo distribución uniforme y sin información lateral. No es una cota por entrada individual. Una decisión adaptativa puede terminar antes en entradas estructuradas y más tarde en otras. La media observada no equivale al peor caso.

La adquisición del banco XXX se reconstruyó exactamente con callbacks mediante los 27 planes originales y coste histórico calculado solo después de reconstruir el bloque. La marca de plan se selecciona antes de obtener las respuestas. No se utiliza el rótulo de la fila para escoger las siguientes mediciones. La función simulada recibe el vector oculto exclusivamente para contestar el OR solicitado. Los resultados predichos se comparan con la etiqueta solo en la auditoría. Se reproduce el total de 59.975 consultas. Ello descarta algunos mecanismos de fuga en este camino de ejecución, no certifica el origen de las señales auxiliares: algunas son muy correlacionadas con el objetivo, otras podrían exigir mediciones posteriores/costosas. Véase procedencia_XV.md. No se afirma que todas estén disponibles antes de una adquisición industrial.

| Variante | Consultas OR adaptativas | Recuento por mitades | Momentos, t≤6 |
|---|---:|---:|---:|
| Original | 59.975 | 30.948 | 18.136 |
| Indicador constante | 68.646 | 35.709 | 18.308 |
| Indicador permutado dentro de bloque | 68.844 | 55.459 | 24.795 |
| Posiciones positivas permutadas dentro de bloque | 97.035 | 60.800 | 26.268 |

Cada variante conserva los 23.654 positivos y los recuentos por bloque. El último control conserva también los indicadores originales pero rompe la relación entre el indicador y la etiqueta y parte de la estructura espacial/temporal. La suma de log2 C(128,K_b) sobre bloques es 67.429,85 bits si se proporcionan los recuentos de todos los bloques gratuitamente y se asume uniforme toda configuración compatible en cada bloque. No se proporcionaron dichos recuentos a los planes OR. Las distribuciones reales son no uniformes y los bloques no son independientes. No se atribuye la reducción a una transgresión de la cota.

3 controles sintéticos uniformes a escala completa, con K exacto y posiciones escogidas sin reposición, semilla 20261221. En cada control se reaprende desde cero el experto OR sin indicador, y se incluye una búsqueda por grupos con tamaño estimado a partir de densidad conocida. Los algoritmos conservan todas las etiquetas.

| Control | OR adaptativo | Búsqueda binaria por grupos | Recuento | Momentos |
|---|---:|---:|---:|---:|
| 1 | 182.858 | 160.088 | 125.398 | 30.594 |
| 2 | 182.809 | 160.056 | 125.153 | 30.602 |
| 3 | 182.847 | 160.189 | 125.165 | 30.632 |

El OR y la búsqueda por grupos están por encima del límite de 154.658. Los recuentos y momentos dan respuestas de múltiples bits; su número de consultas no es comparable directamente a la cota binaria. En el control 1, los momentos tienen 369.746 bits de rango nominal. El límite es una necesidad de información, no una predicción de coste. La búsqueda por grupos implementada es una heurística clásica de bloques y búsqueda binaria, no reproducción exacta de Hwang ni comparación contra todos los métodos avanzados. En los datos reales los momentos usan 165.327 bits de rango para esa política fija.

Bibliografía: Aldridge, Johnson y Scarlett, Group Testing: An Information Theory Perspective, 2019, https://arxiv.org/abs/1902.06002.

## 2. Reconstrucción residual: diseño adaptativo de la medición

Sea z una hipótesis construida a partir de historial y señales auxiliares disponibles, y x el vector binario desconocido. Definimos d_i=|x_i−z_i|. Para pesos no negativos a_i se cumple

sum a_i d_i = sum a_i z_i + sum a_i(1−2z_i)x_i.

Prueba: para z_i=0 el sumando es a_i x_i y para z_i=1 es a_i(1−x_i). De este modo el instrumento mide sumas firmadas del vector ORIGINAL x, nunca mide el vector residual directamente. Tras añadir el desplazamiento conocido, se puede usar el mismo decodificador exacto por recuentos y momentos de XXXI sobre d. La corrección x=z XOR d es exacta aunque la hipótesis inicial sea mala, siempre que las sumas sean exactas. Si hay t discrepancias o n−t discrepancias, medir el recuento y los t' = min(t,n−t) momentos en F_131 permite reconstruirlas cuando la rama de momentos está habilitada; para densidades mayores se subdivide. Verificación exhaustiva en 87.380 pares (hipótesis, verdad) para n=1…8, más el banco principal. Pesos firmados acotados por 130, suma de rango máximo 16.640 para 128 posiciones; el instrumento necesita resolución entera exacta y soportar signo. La identidad es elemental, su aplicación y combinación con recuperación algebraica son una línea de ingeniería, no una nueva ley matemática.

Si t≤n/2 es conocido gratuitamente y el peso absoluto está acotado por W, una medición firmada puede tener un rango de hasta 2tW+1 valores (si solo se admiten pesos 0…W, tW+1). Así, el límite de recuento para recuperación exacta de soporte es ceil(log2 C(n,t)/log2(2tW+1)) para pesos con signo general. En el espacio residual de sumas no negativas sobre d se aplica el límite con tW+1. Para n=128,W=130, t=1,2,3,4,8,16, las cotas no negativas son 1,2,3,3,5,7 medidas, frente a t momentos; la medición inicial del recuento se contabiliza aparte. No se afirma optimalidad general.

Predictores: todo cero; bloque reconstruido anterior; probabilidad por rango; frecuencia por posición; umbral de indicador entrenado en hasta 32 bloques anteriores, con ambas direcciones. Se elige el predictor por coste acumulado descontado de sus reconstrucciones previas; se actualizan las métricas exclusivamente a partir del vector reconstruido. El código recibe señales auxiliares y funciones de medición. En 6.413 bloques con 23.654 positivos, el residual total es 17.870; 17.530 consultas, 162.096 bits de rango y 1.413.016 participaciones. 2.687 consultas son firmadas y 2.025 de estas son ponderadas. El predictor todo cero se elige 4.103 veces y el umbral 2.310. La mejora frente a XXXI en consultas es pequeña, aunque en acero y algunos dominios mayor. No se fuerza la hipótesis si el residuo es denso.

## 3. Selección condicionada por un recuento medido y adaptación temporal

XXXI elige una política antes de toda medición. Se añade una selección tras medir el recuento global, que es la primera solicitud de cada una de las políticas de la subcartera. Se restringe a planes con esa primera solicitud, por tanto no se cobra dos veces. El recuento guía el contexto (t=min(c,128−c), clases exactas hasta 8 y intervalos posteriores). Los costes previos condicionados se suavizan con el historial global y se descuentan. Se reproducen las trayectorias sobre la tabla de 40 políticas exactas de XXXI; este nuevo selector se evalúa por repetición retrospectiva de decisiones, sin proporcionar costes futuros y con el coste de la consulta de recuento incluido. No es todavía un despliegue instrumental ni el ensayo API del selector de 40 planes.

| Estrategia | Consultas tarifa 0 |
|---|---:|
| XXXI | 17.644 |
| Recuento + momentos (predictor residual) | 17.530 |
| Selector condicionado + descuento 0,95 | 16.333 |
| Selector condicionado sin descuento | 16.780 |
| Selector híbrido previo entre XXXI, condicionado y residual | 16.548 |

La política condicionada emplea 7,43% menos consultas que XXXI, aunque fuerza medición cuantitativa incluso cuando sería cara. El híbrido elige antes del bloque con el historial descontado de los tres métodos, y puede volver a la política binaria. Usa una simulación de costes contrafactuales sobre vectores ya reconstruidos. El híbrido no gana siempre al mejor fijo retrospectivo (ni al condicionado en tarifa 0).

En un control de deriva construido concatenando tramos de 32 bloques de fuentes diferentes, sin reiniciar memoria, solo se usaron expertos estáticos que no dependen de aprendizaje previo. Los contextos están disponibles a partir del recuento global incluido en el coste. El líder global acumulado empleó 18.201 consultas; descuento 0,8, 16.998; contextual acumulado 17.241; contextual descuento 0,99, 16.669. El mejor plan fijo retrospectivo 18.136. Es un cambio de distribución provocado por nosotros, no un fallo de planta observado.

### Precios hipotéticos

Tarifas de XXXI (precio OR, recuento, ponderada, bit nominal, inclusión), más recargo firmado de 0, 0,5 y 2 en los tres escenarios, solo para la política residual. No son precios en euros. Las tarifas se aplican al coste simulado; gasto de CPU, hardware, señal auxiliar, latencia y preparación excluidos. Se recalculó la referencia XXXI desde selected.csv, que presenta pequeñas diferencias de redondeo/selección en tarifas 1 y 2 respecto al informe previo; se usa el archivo como dato de referencia.

| Tarifa | XXX OR | XXXI | Híbrido XXXII |
|---|---:|---:|---:|
| (1,1,1,0,0) | 59.975 | 17.644 | 16.548 |
| (1,1.3,2,.05,.002) | 65.284,72 | 36.907,864 | 35.208,746 |
| (1,2,5,.1,.01) | 77.527,34 | 70.277,240 | 68.563,960 |

Reducciones del híbrido respecto a XXXI: 6,21%, 4,60% y 2,44%. Respecto a XXX, 72,41%, 46,07% y 11,56%. No se alcanzó un 20–35% adicional de coste frente a XXXI. La ganancia del 67,09394% si 90.038 operaciones cuestan 3 veces una individual es aritméticamente correcta, pero no es ahorro demostrado. La comparación física debe separar adquisición exacta, agrupación, preparación, precisión, peso y latencia.

## 4. Fallos simultáneos y correlacionados

Modelo: cinco vías sobre un vector estable, hasta dos vías arbitrariamente defectuosas y otras tres exactas. El productor A reconstruye la hipótesis; si dos vías distintas B y C confirman independientemente mediante el contraste firmado global, al menos una de A,B,C está sana y la hipótesis es exacta. Si falla la conformidad o hay error algebraico, se adquiere por mayoría de cinco respuestas en cada consulta, exacta si al menos tres son sanas. Las comprobaciones se detienen al detectar discrepancia, coste de recuperación variable. Es una garantía determinista condicionada, incluso si las dos vías averiadas están correlacionadas. No se garantiza independencia de cinco sensores físicos.

Se selecciona cada décimo bloque por fuente (644 bloques, 939 positivos). Diez pares de vías y tres modalidades de fallo (ocultar el primer positivo, todo cero, todo uno; ambas vías devuelven conjuntamente el mismo vector falso), 19.320 escenarios; cero discrepancias. Coste limpio con verificación de dos vías sobre esta muestra: 2.728 consultas; coste agregado de todos los escenarios: 214.950. Cuando tres vías comparten la misma ceguera, se omite un positivo en 93 bloques: prueba del límite. Ningún algoritmo puede garantizar la verdad si dos estados físicos producen todas las mismas respuestas de todas las vías observables.

## 5. Evaluación adicional reservada

Imagen MRI de ejemplo de Matplotlib s1045.ima.gz, 256×256 enteros uint16. Se usa solo como matriz cuantitativa, con objetivo artificial píxel≥32768 y señal auxiliar de la fila previa, 512 bloques. 65.536 posiciones, 8.159 positivos, sin errores de reconstrucción. No es una evaluación clínica ni 65.536 pacientes. Fuente https://matplotlib.org/3.6.0/gallery/specialty_plots/mri_demo.html. No se usó esta imagen en las comparativas XXX/XXXI. El controlador residual se inicializó sin aprendizaje y se actualizó con resultados recuperados. No se introdujo información de la fila objetivo al predictor salvo la consulta simulada.

| Método | Consultas |
|---|---:|
| OR adaptativo | 12.364 |
| Momentos fijos | 2.523 |
| Residual | 1.916 |
| Residual, más contraste de segunda vía | 2.428 |

La reducción frente a los momentos fijos es 24,06% sin verificación adicional, y frente al OR 84,50%. Comparación entre capacidades distintas. Se probó la API residual sin etiquetas de entrada en 139 bloques del banco previo; en una discrepancia con verificación exacta externa se rechaza el resultado y no se actualiza el modelo. El callback de validación puede ser el mismo sensor en los ensayos, no prueba independencia física.

## 6. Estado de las propuestas

Aprendizaje activo, conteo informacional, diseño dinámico y optimización robusta: implementaciones experimentales con pruebas y limitaciones. Detección/adaptación de cambios: descuento de historial y contextos; no detector formal de rupturas con tasas de falsas alarmas certificadas. Optimización submodular: no se acredita para todas las distribuciones; la dependencia entre medidas puede romper las hipótesis, no se incorporó un algoritmo definitivo. Inferencia causal: no demostrada con estas etiquetas observacionales; exige intervenciones o un modelo causal identificado. Verificación formal: teoremas algebraicos y argumentos de conteo, comprobaciones exhaustivas; no prueba mecanizada en Lean/Coq ni garantía de todo el software. Paralelismo y optimización instrumental: pendientes del modelo de hardware, coste de preparar mediciones y acceso a un dispositivo. No se ha comparado con sistemas comerciales ni accedido a mejores algoritmos propietarios. La prueba general de la conjetura de ventanas de XXXI para anchos arbitrarios permanece abierta.

El resultado matemático de residuo y contraste es elemental y relacionado con distancias de Hamming y recuperación dispersa. No se acredita originalidad de esa identidad, patentabilidad ni libertad de operación. Para una aportación potencial debemos demostrar una realización instrumental reproducible y una ventaja de coste frente a comparadores científicos bajo idénticas capacidades, una prueba de causalidad o seguridad independiente donde se aplique y una revisión especializada. La arquitectura software no debe afirmar resultados físicos sin esa prueba.

## 7. Reproducción

Python 3.12 y requirements29.txt. Las matrices reducidas del banco anterior se incluyen. xxxi contiene las tablas de referencia y el informe de XXXI. Ejecutar python audit32.py, python uniform.py, python gate.py, python residual.py, python hybrid.py, python stress32.py, python theorem32.py, python drift.py, python api_test.py, python holdout32.py, python verify32.py. Los controles uniformes pueden tardar minutos. holdout32.py usa la muestra instalada en Matplotlib. controller32.py ofrece una interfaz de adquisición residual de tamaño 128 con callbacks exactos y verificación opcional. Se incluyen resultados intermedios. El método GBS de audit32 es búsqueda binaria en grupos de tamaño ajustado por una estimación de densidad, no un algoritmo Hwang publicado. En el banco principal se usan etiquetas derivadas de señales y fenómenos reales; no se infiere que los positivos sean incidentes industriales de seguridad. Se conserva procedencia_XV.md para las definiciones. No se ha comercializado el prototipo.
