# Interacciones XLVII · decisión de adquisición y vigilancia

| Pregunta | Respuesta | Evidencia |
|---|---|---|
| ¿Supera XLVI con la mitad de los valores? | Sí, con rediseño de las bandas adquiridas | 8.115 de 8.118 teselas en ambas métricas |
| ¿Supera al control de 14.848 valores con la nueva guía? | No, ninguna tesela en ambas métricas | scores.csv y dense.csv |
| ¿Cuánto añade adaptar la selección? | Alrededor de 5 % de reducción del RMSE | Control fijo con igual presupuesto |
| ¿Puede una lectura vigilar cambios y ayudar a reconstruir? | Sí, en un modelo lineal concreto | Core.md, joint.csv y audit.log |
| ¿Se puede sustituir por una regla simple? | Casi todo el beneficio de la máscara aprendida se reproduce con orden natural | 640 teselas, comparación exploratoria |
| ¿Se ahorró tiempo de cámara o electricidad? | Sin medir | Adquisición simulada en datos reales |

## Imaging · prueba principal

En [EuroSAT MS](https://huggingface.co/datasets/giswqs/EuroSAT_MS) se reajustó la red de XLVI con 3.776 teselas y se evaluó sobre las 2.713 anteriores y las 5.405 de validación añadidas. Se comprobaron nombres y hashes sin coincidencias exactas. No son 8.118 escenas hiperespectrales independientes. La tarea es reconstruir diez bandas, con una banda infrarroja observada directamente en XLVII. Las imágenes RGB ya no son necesarias. La mitad de valores solo aplica si el sistema de referencia debe adquirir la guía RGB. Si ya estaba disponible, la comparación de coste cambia radicalmente.

| Método | Valores | RMSE en 2.713 | Ángulo | RMSE en 5.405 | Ángulo |
|---|---:|---:|---:|---:|---:|
| Red XLVI con RGB | 14.848 | 55,59 | 1,183° | 56,21 | 1,201° |
| XLVII sin segunda ronda | 7.168 | 15,20 | 0,359° | 15,33 | 0,362° |
| Selección fija | 7.424 | 14,89 | 0,351° | 15,01 | 0,354° |
| Selección adaptativa | 7.424 | 14,16 | 0,340° | 14,27 | 0,343° |
| Nueva guía y malla densa | 14.848 | 8,63 | 0,199° | 8,68 | 0,201° |

El control denso corregido fue reproducido con dos implementaciones que coinciden en todas las filas. El valor preliminar 8,30 corresponde a 16.384 valores y queda excluido. En el conjunto nuevo el RMSE adaptativo es un 64,4 % superior al denso. Frente a la selección fija, la mejora del RMSE es 4,90 % y se igualan o mejoran ambas métricas en 5.353 de 5.405 casos. No se ha comparado contra todos los métodos publicados. Se hicieron múltiples ensayos internos sin validación externa ciega.

**Separación espacial.** 742 teselas del entrenamiento anterior están en la lista espacial de prueba de [TorchGeo](https://huggingface.co/datasets/torchgeo/eurosat/tree/main). Se reiniciaron ambas redes con los mismos pesos aleatorios y tres épocas. Por memoria se limitó el entrenamiento a 766 teselas de la lista espacial de entrenamiento de los primeros 20 lotes. Se evaluaron 1.578 de prueba espacial disponibles en los otros tres archivos. RMSE de 63,79 con la arquitectura de adquisición RGB, 23,64 con selección fija y 22,37 con selección adaptativa. La ventaja sobre la fija es del 5,35 %. Las listas separan los grupos, sin auditoría propia de distancias. Este subconjunto se solapa con la evaluación principal.

**Mismas lecturas.** En 640 teselas con la misma máscara y los mismos valores, la bicúbica corregida dio 36,90, la red con los pesos anteriores 34,95 y la reajustada 13,58. Excluyendo las dos bandas mejor observadas, XLVII dio 14,89 frente a 27,39 del XLVI original con RGB. El ruido sintético de desviación 20 elevó 13,58 a 17,16. La calibración de una cota nominal del 95 % del RMSE cubrió 2.566 de 2.702 ejemplos, pero solo el 55,56 % de SeaLake. No usar para autorizar paradas críticas.

**Transferencia hiperespectral.** En una escena [Indian Pines](https://github.com/ZhangQuan-hub/HyperspectralDatasets) dividida en 60 recortes, el RMSE pasó de 134,22 a 115,34 y el ángulo empeoró de 1,112° a 1,187°. No hay una victoria conjunta ni réplica de AdaHSI en cientos de escenas. En XLVI, 144 regiones corresponden a 37.728 valores y 13,56 % menos RMSE. Con 189 son 45.018 valores y 16,00 % menos RMSE.

## Core · anomalías y ventaja defendible

Con una referencia limpia, XLVII adaptativo detectó cambios al comparar reconstrucciones en 640 de 640 incrementos aislados y 85 de 640 pares opuestos contiguos. Solo en 85 incrementos se recuperó al menos la mitad de la amplitud en el píxel correcto. Son anomalías inyectadas de amplitud 512. La máscara de tablero detectó 156 de 640 pares separados por dos columnas con umbral 0,1. El recuento provisional 158 incluía dos residuos de redondeo por debajo del umbral. La máscara ponderada de 1 a 16 detectó los 1.920 cambios ensayados. Se sustituye la segunda ronda adaptativa y se asume una lectura conjunta de bandas.

El diseño posterior optimiza el peor margen y conserva 7.424 valores. El archivo Core.md demuestra el resultado para grupos arbitrarios. Se comprobaron las 984 parejas de posiciones que podrían anular su media. Con pesos exactos, el peor par equilibrado de amplitud 512 cambia la lectura en 0,5203. Un instrumento con ruido suficiente puede ocultarlo. Tres cambios pueden cancelarse incluso sin ruido.

| Variante sobre 640 teselas | RMSE |
|---|---:|
| Base | 14,5928 |
| Orden natural y proyección | 14,0638 |
| Orden aprendido y proyección | 14,0214 |
| Selección adaptativa de detalle | 13,5834 |
| Orden natural y actualización lineal | 13,6517 |
| Orden aprendido y actualización lineal | 13,5599 |

Se realizó la actualización lineal después de observar la primera comparación. La mejora aprendida frente al orden natural es del 0,67 % y gana en 386 de 640 casos. La diferencia frente a seleccionar detalle es solo 0,17 %. No se ha demostrado una ventaja empresarial defendible por reconstrucción. La contribución a examinar es imponer una garantía de vigilancia al margen del algoritmo elegido. Su originalidad no está verificada.

## Decisión y archivos

Separar el contrato de medición del reconstructor. El motor experimental evalúa acciones por reducción esperada de error, ruido, coste y margen. Se probaron cambios de precio, ruido y parada en ejemplos sintéticos. Los precios reales, la optimización móvil, la destilación, el aprendizaje integral del instrumento, la validación RGB convencional y el ensayo físico siguen pendientes. No se demuestra una reducción de exposiciones o euros.

Methods.md documenta el protocolo y los límites. Core.md contiene pruebas y antecedentes. repeat.sh reproduce la campaña y descarga datos por separado. Los CSV, registros, pesos, pruebas y scripts acompañan al informe. La ejecución principal acumuló aproximadamente 38,81 s de inferencia y selección adaptativa frente a 31,41 s de la red anterior en 8.118 teselas, bajo carga compartida. No incluye todo el procesamiento ni mide tiempo de instrumento.
