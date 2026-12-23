# XLVI · replicación y límites de la prueba

| Proposición | Evidencia | Alcance |
|---|---|---|
| Menos agregados con guía de imagen | test_results.csv y staggerAll.log | Simulación sobre imágenes existentes |
| Menos lecturas de fotones | controls0.csv y controls1.csv | Subconjuntos de lecturas físicas |
| Rentabilidad industrial y energía | No hay tarifa ni medición eléctrica | Sin demostrar |
| Aportación patentable | Búsqueda dirigida | Sin confirmar |

## Ejecución

En una copia limpia de XLVI, ejecutar bash download.sh y después bash repeat46.sh. Para volver a entrenar utilizar bash repeat46.sh retrain en otra copia. Los scripts escriben resultados en el directorio actual. Se han usado Linux, Python 3.12, PyTorch 2.6.0 CPU, NumPy 2.3.5, pyarrow 27.0, SciPy, scikit-image 0.26, scikit-learn y pandas. Los pesos .pt se abren con weights_only. Los datos de terceros se recuperan desde las fuentes en el script. Se incluyen las asignaciones del modelo AdaHSI obtenidas en XLV, reproducibles con Public/ada.sh. Para reproducir la prueba adicional de CertainSync, copiar bench46_test.go a certainsync/tests del repositorio de Public/revisions.txt. Desde su raíz ejecutar go test ./certainsync/tests -run TestXLVI -v -timeout=90s con Go 1.23.6.

El protocolo está en design.md y addendum.md. Los registros de hash locales documentan versiones, sin sello de tiempo independiente. La carpeta se llamaba src durante la ejecución, por eso los hashes de diseño y código se comprueban desde el nivel superior usando ese nombre. data.sha256 se comprueba desde la carpeta que contiene los datos.

## EuroSAT

https://huggingface.co/datasets/giswqs/EuroSAT_MS y DOI 10.5281/zenodo.7711810. Archivo test completo y primer fragmento de entrenamiento. Se comprobaron nombres y hashes del contenido. Es posible que haya correlación espacial. Las 13 bandas están representadas en 64 × 64 y la resolución óptica nativa cambia según banda. La tarea adaptada es recuperar las diez bandas distintas de las tres visibles. Un modelo obtiene promedios 4 × 4 y otro promedios 4 × 8 u 8 × 4 según la banda. Las dos redes tienen el mismo diseño y presupuesto de siete épocas, con inicializaciones diferentes. Se modifican conjuntamente la resolución y la forma de la máscara. El código aplica el operador de adquisición antes de entregar los tensores al modelo. El método total128 reduce también a la mitad la guía RGB mediante medias y reinterpolación. El predictor cnn128 usa RGB completo. El candidato no estima ni puntúa los valores RGB perdidos. El comparador cnn256 cuenta con una guía completa.

Se resta de cada predicción su media por región y se suma la media medida. La suma de los residuos locales queda en cero. Este paso es una proyección ortogonal sobre el conjunto compatible para agregados exactos y disjuntos, así que no aumenta el error euclídeo frente a una verdad compatible. Con ruido puede reproducir el sesgo. Si la adquisición pierde un contraste de media cero, dos escenas con la misma guía y los mismos promedios pueden diferir en ese contraste, lo que impide una garantía universal. Se informa la media de los RMSE por tesela y del ángulo espectral en grados. Los tiempos de evaluate.log se refieren a los lotes completos en CPU y excluyen lectura de archivo, entrenamiento y cálculo de métricas. El pico RSS en KiB engloba el proceso, no es el coste incremental por método.

## AdaHSI y máscaras

DOI 10.1109/ICASSP49357.2023.10095165. Una escena conocida del proyecto anterior. El plan común fusiona regiones por Ward en posición y gris. El alterno usa una segunda agrupación que penaliza reunir regiones ya emparejadas. Se alternan ambos mapas entre bandas vecinas. El algoritmo ajusta una regresión a las medias, suaviza los residuos en un grafo guiado por gris, regulariza diferencias espectrales y repone las medias después de cada iteración. Con 378 regiones se conserva el mapa original. Se probaron varias alternativas sobre la misma escena. No se declaran resultados confirmatorios. El presupuesto de una guía gris de 120 × 120 se expresa en valores escalares. La vista desde un espectrómetro que registra todas las bandas a la vez puede requerir dos familias de máscaras y por tanto otro número de exposiciones.

## Bancos físicos

Glasgow 1133, DOI 10.5525/gla.researchdata.1133. Matriz de Hadamard, media temporal, centrado y multiplicación. Se contrastó la correlación con la reconstrucción publicada número 35. Las 35 filas compartidas con A se quitaron de las 197 de referencia. Se compara en escala estandarizada. Las variantes son 17 repeticiones, contracción y variación total (TV) con peso 0,65 veces la desviación estimada a partir de las réplicas. Las cuatro condiciones corresponden a un mismo patrón. Ver cleanGT.log.

Glasgow 1215, DOI 10.5525/gla.researchdata.1215. Versión en Python del análisis de MATLAB, diferencias de pares, transformación Hadamard, orientación de columnas y normalización por desviación muestral. En una condición hubo un archivo duplicado por clave, se conserva el último alfabéticamente como en el bucle original. El código original agrega el error cuadrático medio aunque lo etiqueta RMSE. Guardamos el MSE y su raíz. En las tablas se promedia la raíz por condición. Las filas de controls0.csv y controls1.csv siguen el mismo orden por fondo y fluctuación que photons.csv. Los canales 0 y 1 proceden de las columnas 2 y 3. Diez repeticiones de 512 lecturas por condición frente a cinco, o dos pilotos completos más seis medias series de 128 pares. Se comparó TV tras observar el resultado de la regla adaptativa. Es una exploración sobre los mismos 99 niveles de ruido, no una réplica independiente. El objeto de referencia es fijo, iluminado con HeNe. La TV es una técnica existente. No se midió consumo en el instrumento.

## Otros ensayos

SECOM, https://archive.ics.uci.edu/dataset/179/secom. Orden temporal, 70 % para ajustar imputación, importancia de variables y clasificación. Comparadores de 590, 295 y 60 columnas. Se contabilizan aciertos de 26 fallos en las 47 alertas con mayor puntuación. No se conoce el coste físico por columna. CertainSync usa dos esquemas y diez semillas por tamaño de diferencia, universo 256. Se verifica el criterio de terminación del benchmark original, no una validación de igualdad independiente para esas 60 ejecuciones.

Los resultados previos de XLV se identifican en XLV.md. No se reutilizan como experimentos nuevos. No hay un banco de precios unitarios auditados ni se han convertido las lecturas en euros.
