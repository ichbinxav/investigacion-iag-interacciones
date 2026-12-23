# Interacciones XXVI | Elegir relaciones y certificar decisiones

21 de diciembre de 2026. Investigación exploratoria. Se separan dos problemas. Al predecir umbrales de variables se necesita un supuesto sobre las relaciones entre ellas. Al certificar alertas OR basta observar testigos positivos o agotar los elementos de una alerta negativa. Las dos garantías son distintas.

## 1. Seis vías ejecutadas

1. **Interacciones.** Se ajustó ridge lineal y ridge con términos cuadrados y productos cruzados de las anclas, penalización 0,01. El modelo aprende coeficientes con ambos signos. No se infiere causalidad.
2. **Selección.** Se compararon anclas equiespaciadas y QR, proximidad al umbral, ganancia prevista entre hasta 16 candidatos y dos estrategias por etapas. Cada consulta queda guardada y se reutiliza. La segunda etapa empieza si los puntos dudosos superan el coste de sus anclas pendientes y queda más de uno. Se intersectan las cotas de los dos modelos. Una contradicción provoca lectura completa.
3. **Alarmas.** Se añadió una auditoría de una variable omitida al azar, se probaron contradicciones y se insertó una alteración invisible en un canal omitido por cada espectro de maíz del modelo simple. El control de un solo punto no constituye garantía. El caso OR se verifica aparte.
4. **Mínimo.** Se resolvió cobertura entera de testigos sobre la respuesta conocida del modelo simple, un árbol de decisión minimax para catálogos pequeños y una regla exacta para ventanas OR. Véanse las pruebas más abajo.
5. **Ruido.** Se propagaron márgenes de error de las anclas a los productos y a la regresión. Las decisiones dudosas quedan pendientes. El ruido y las alteraciones son simulaciones sobre observaciones reales.
6. **Descubrimiento de estructura.** Se exploraron 40 configuraciones por partición. Cinco tamaños iniciales de 2, 3, 4, 6 y 8, dos diseños, cuatro clases de modelo. Las clases combinan predictor lineal con límites individuales, árbol de distancias o grafo completo y predictor cuadrático con grafo. Usamos el número medio estimado de consultas en el ajuste con residuos de exclusión individual. Para ahorrar cálculo con más de 120 variables ambiguas se usa el recuento directo. La evaluación interna estima el coste de manera aproximada y puede favorecer modelos sobreajustados. No usa las respuestas de calibración ni de prueba para elegir. De las 33 particiones, 24 eligieron grafo lineal y 9 cuadrático. Las configuraciones están en candidatos.csv y modelos.csv. El menú es finito y de diseño humano.

## 2. Resultados y controles

Se conservaron los pliegues 2026 de XXV y los cortes de Coffee, Meat y Beef. El coste cuenta coordenadas reveladas en la prueba. Se excluyen el entrenamiento completo, la calibración y el cálculo. Las decisiones son comparaciones con umbrales del ajuste, sin inferir diagnósticos, identidad de alimentos ni amplitudes exactas. El percentil 99 reutiliza la estructura seleccionada para el 90 y cambia el umbral. Debido a empates, discreción y estimación con pocos casos, la incidencia no tiene por qué ser del 1 %.

| Datos | Vectores | Posibles | Lecturas P90 | Lecturas P99 |
|---|---:|---:|---:|---:|
| Maíz | 240 | 168.000 | 2.657 | 1.710 |
| Beef | 30 | 14.100 | 5.242 | 3.673 |
| Coffee | 28 | 8.008 | 6.683 | 5.844 |
| Meat | 60 | 26.880 | 23.129 | 20.368 |
| Dígitos | 240 | 15.360 | 15.339 | 15.275 |
| Vino | 178 | 2.314 | 2.236 | 2.041 |
| Tabla numérica | 442 | 4.420 | 3.749 | 3.558 |
| Total | 1.218 | 239.082 | 59.035 | 52.469 |

Con dos anclas iniciales se recuperaron los 32.426 positivos en P90 y los 14.251 en P99, sin falsos positivos. En P90 se leyeron todas las coordenadas de 379 vectores, en 24 por contradicción. La reducción agregada fue del 75,31 % y del 20,69 % excluyendo maíz. La versión simple sin etapas necesitó 61.829 lecturas en P90 sin errores. La versión por etapas con hasta cuatro anclas iniciales necesitó 57.289 y perdió un positivo de Coffee. Elegir la de dos tras esta comparación hace que el resultado sea exploratorio.

En maíz, XXV hizo 2.434 lecturas. XXVI con cuatro anclas hizo 2.418 y con dos, 2.657. El remuestreo pareado de 10.000 réplicas por muestra, agrupando instrumentos, da una diferencia media de −0,067 lecturas para cuatro anclas frente a XXV y un intervalo percentil del 95 % de −1,17 a +0,85. Gana en 8, empata en 45 y pierde en 27. No se demuestra superioridad. Las dos etapas no mejoran todos los dominios. Los ensayos reutilizan conjuntos conocidos.

## 3. Qué es exacto

**Certificado individual del modelo simple.** Tras fijar anclas, predicción h y umbral t, el residuo r satisface por hipótesis límites de amplitud y |r_i−r_j| ≤ d(i,j). Las distancias proceden de los máximos entre residuos de ajuste, caminos del árbol o suma de amplitudes. Calibramos con el máximo del cociente de desviación observado sobre los límites base en la muestra de calibración. En un vector nuevo intercambiable, cada envolvente por separado tiene cobertura marginal mínima m/(m+1) para m casos de calibración. Para dos modelos se puede usar la cota de unión de los riesgos. La selección retrospectiva de una política ganadora no hereda automáticamente esa cobertura. Con deriva o muestras relacionadas la simetría no está garantizada.

Con valores observados, cada i impone r_i−d(i,j) ≤ r_j ≤ r_i+d(i,j). Los extremos máximos inferiores y mínimos superiores son alcanzables por la desigualdad triangular. Por ello, para cada j inicialmente ambiguo hay que leer al menos un i cuyo límite fuerce la etiqueta correcta de j. Cubrir todos esos conjuntos minimiza el certificado con anclas fijas. En 1.199 vectores compatibles, el simple gastó 60.859 frente a un certificado retrospectivo mínimo de 59.617, un exceso del 2,08 %. Los 19 restantes no están cubiertos. Este mínimo no es una cota para la cascada ni prueba que se pueda descubrir con ese coste.

**Catálogo cerrado.** Para un conjunto S conocido de patrones binarios distintos, el mínimo de consultas en el peor caso vale cero con un solo patrón. En otro caso es 1 más el mínimo, entre columnas que separan S, del máximo de los dos costes recursivos tras observar 0 o 1. Todo algoritmo debe empezar con alguna columna y resolver ambas ramas. Elegir la que minimiza la expresión construye un algoritmo que alcanza la cota. Se usaron hasta 12 patrones por catálogo tomados de las propias etiquetas de prueba y se ensayó cada índice oculto. En 33 catálogos y 271 patrones, la regla voraz de dividir de forma equilibrada igualó el peor caso óptimo en los 33. Se contabilizaron 923 consultas frente a 924 sumando recorridos. Es un ejercicio de identificación con alternativas conocidas.

**Ruido y excepciones.** En el modelo simple de maíz con ruido gaussiano de desviación 0,001, 0,005 y 0,02 en unidades estandarizadas hubo 7, 61 y 271 errores. Con tolerancia de 4,5 desviaciones hubo cero errores emitidos y 134, 797 y 3.404 posiciones pendientes. La gaussiana no está acotada. Los 240 cambios adversos aislados pasaron inadvertidos por construcción. Si cualquier valor omitido puede cambiar libremente, dos sistemas que solo difieren ahí producen el mismo historial. Ninguna regla de parada puede garantizar recuperación universal sin leer todo.

## 4. Auditoría independiente del ejemplo de agua

Se ejecutó ventanas.py sobre las 171 observaciones finales de XX. Los 15 subconjuntos no vacíos y anchos 7, 14, 30 y 60 originan 8.655 decisiones. Las 165 ventanas de ancho siete por cuatro parámetros individuales dan 660 decisiones suficientes. Cada ventana larga es unión de las ventanas de siete contenidas y la disyunción de parámetros se compone por OR. Esta reducción elimina redundancia de decisiones, sin recortar por sí sola el 92 % del gasto.

**Certificado óptimo sin programación entera.** En cada parámetro, medir la unión de todas las ventanas negativas es obligatorio. En las positivas, recorrer por final creciente. Si aún no hay testigo en la ventana, elegir el positivo más a la derecha conocido por el oráculo retrospectivo. Cualquier óptimo incluye algún testigo de la primera ventana pendiente. Sustituirlo por el positivo más a la derecha conserva cobertura de toda ventana posterior que contenía al sustituido, ya que el final posterior no es menor. El coste se mantiene si el precio es fijo por parámetro. Inducción y suma por parámetro completan la prueba. Con coste variable por fecha, restricciones de acceso o máscaras sin individuales la demostración puede dejar de valer.

| Procedimiento | Lecturas | USD simulados | Eventos individuales no leídos |
|---|---:|---:|---:|
| Panel | 684 | 9.405 | 0 |
| Reciente primero | 606 | 7.935 | 24 |
| Certificado retrospectivo | 587 | 7.555 | 24 |

Los tres dieron las mismas 6.522 alertas positivas y 2.133 negativas. Había 63 eventos individuales. Las ventanas se basan en observaciones completas consecutivas, no necesariamente días consecutivos. Tarifas históricas de Urbandale de XX, 5, 20, 20 y 10 USD por prueba. Sin costes de implantación ni de conservación. No se han verificado aquí tarifas actuales.

El texto nuevo aportado estima 7.855 USD en ocho semillas y 7.865 en dos. Su media es 7.857, 78 USD menos que la referencia, un 0,98 %. Queda a 302 USD del certificado y recupera el 20,53 % de la brecha de 380 USD. Estos datos de la política Markov no se han reproducido. El código de XX es distinto. El modelo de dependencias puede cambiar el orden de prueba, sin cambiar la necesidad de los testigos. La reducción lógica separa restricciones por parámetro, pero la política óptima informativa puede acoplarlos. Las muestras retrospectivas disponibles simultáneamente y una operación diaria con fechas límite requieren protocolos distintos. Una simulación pareada con varias alternativas seleccionadas necesita control de selección múltiple o confirmación con escenarios nuevos. Diez semillas miden variación de simulación, no replicación externa.

## 5. Originalidad y fuentes

La identificación binaria óptima, la adquisición adaptativa y la selección no voraz tienen antecedentes. Véanse https://doi.org/10.1137/0123019 , https://ijcai.org/proceedings/2026/860 y https://proceedings.mlr.press/v235/valancius24a.html . La cobertura de intervalos por extremo es una aplicación de una regla clásica. No se acredita prioridad. Es defendible preparar una nota experimental sobre la brecha entre adquisición y certificación, los fallos ocultos y la comparación preregistrada de políticas. Falta una validación independiente con políticas congeladas. No se ha enviado ninguna publicación.

Datos heredados de XX y XXV. Corn, Cargill y Eigenvector, https://software.eigenvector.com/Data/Corn/index.html . Coffee, Meat y Beef de https://www.timeseriesclassification.com/ , particiones TRAIN y TEST. Las series pueden estar preprocesadas. Meat incluye réplicas. Las 240 adquisiciones de maíz representan 80 muestras por tres instrumentos. Wine, Digits y variables de load_diabetes sin objetivo clínico de scikit-learn. Water Treatment Plant de UCI, https://archive.ics.uci.edu/dataset/106/water+treatment+plant . Las condiciones para redistribuir las bases originales deben comprobarse antes de publicar los datos. Véase LEEME.md para reproducción.
