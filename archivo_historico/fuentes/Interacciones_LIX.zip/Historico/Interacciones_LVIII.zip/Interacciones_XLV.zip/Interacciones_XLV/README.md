# Interacciones XLV · auditoría de ocho proyectos públicos

| Afirmación | Evidencia propia | Estado |
|---|---|---|
| Menos preguntas que la división de Google en carga eléctrica | 9.994 frente a 10.743 | Exploratorio. Una regla fija mejora ambas |
| Menor error en la escena de AdaHSI | 0,018285 frente a 0,021109 | Mismo agregado, una escena |
| Selección por coste | Motor/real45.csv | Prototipo, tarifas hipotéticas |
| Garantía inferior al 5 % con uno a trece errores | Public/math45.log | No alcanzada |
| Ocho reproducciones completas | Siete repositorios y un registro DOI | No alcanzadas |

## Cómo reproducir
El código anterior y sus dos informes se conservan en el repositorio. Véase XLIV.md. Para los nuevos resultados, desde la raíz en Linux, ejecutar en una copia de trabajo.

    (cd Motor && bash run45.sh > nueva.csv)
    (cd Public && bash repeat.sh)

El primer comando compila el selector y realiza 30 pasadas. El segundo comprueba los resultados OR almacenados, la simulación de costes y los certificados. Para la ejecución con Internet usar en una copia nueva (cd Public && bash repeat.sh public). Este último descarga el código de terceros por revisión, extrae y ejecuta partes de los proyectos, y termina con un ensayo de CertainSync limitado a 90 segundos que puede expirar. Revisar antes el código externo. No se incluyen los archivos de terceros descargados. Public/revisions.txt identifica sus revisiones y Public/source.sha256 los hashes de los ZIP de rama que se descargaron. Los ZIP por revisión pueden diferir en nombres y hash.

Entorno utilizado, Python 3.12 y dependencias de requirements.txt, GCC 14, Go 1.23.6, JAX y jaxlib 0.12.2, gin-config, absl-py, PyTorch 2.6.0 CPU, Cython 3.3.2, scikit-image 0.26, OpenCV headless, matplotlib, scikit-learn, multiprocess, spams-bin, statsmodels, numba y xxhash. Google usa NumPy 2.5.5 en su entorno JAX. Los directorios opcionales /tmp/pkg y /tmp/torch se anteponen a los paquetes instalados. Las dependencias se instalaron por separado. No se garantiza compatibilidad con otras versiones. La descarga UJI no forma parte del script. Las matrices generadas son ejemplos matemáticos sin contenido experimental biológico.

## 1 · Preguntas binarias en electricidad

Google Research, https://github.com/google-research/group_testing. Ocho tests unitarios del archivo group_selectors_test.py superados tras adaptar el arnés de prueba y cuatro llamadas obsoletas de JAX y NumPy. Los tests originales sin adaptaciones fallaron. Véanse google.sh y google6.log.

Aplicación nueva. Sobre las 325 filas de bloques de Motor/series.bin, 41.600 horas alemanas de Open Power System Data, se pregunta si existe alguna superación del umbral en un intervalo de hasta 16 horas. Se exige identificar los 2.638 positivos, con respuestas exactas. Ninguna consulta conoce el valor verdadero fuera del simulador. Se reutilizan datos previamente vistos en XLIV. No se mide precisión diagnóstica, duración de ciclos ni coste físico. DOI 10.25832/time_series/2020-10-06.

Se usó SplitSelector y la rutina _split_groups de SplitPositive. Se variaron los tamaños nominales de 2 a 16, con subdivisión binaria o individual. Algunos tamaños dan la misma partición. sweep.py memoriza divisiones idénticas. Los seis casos comunes coinciden bloque a bloque en los dos ejecutores. Ningún error de reconstrucción.

| Política | Preguntas |
|---|---:|
| Mejor ajuste retrospectivo de Google, nueve grupos iniciales y subdivisión binaria | 10.743 |
| XLIV, mezcla de prefijos | 12.890 |
| XLV, selección en línea | 9.994 |
| División fija con inferencia, ancho 16 | 9.975 |

Si el padre es positivo y su mitad izquierda es negativa, el lado derecho es positivo y puede omitirse esa pregunta. XLV elige entre divisiones con esa inferencia de anchos 4, 8 y 16 y el árbol aleatorio de XLIV. Usa solo las pérdidas acumuladas de bloques cerrados y arranca con 16. Puede reconstruir las pérdidas de los otros planes una vez conocido el bloque. La simulación evalúa todos para medir las pérdidas. Las consultas contrafactuales no se cobran y no se ha comparado el coste de cómputo. El ahorro del 6,972 % tiene intervalo descriptivo de 5,95 a 8,30 % por remuestreo de 41 grupos temporales. Selección posterior y dependencia temporal impiden una conclusión confirmatoria. En esta serie conviene el fijo de 16. No se ha superado al conjunto de los algoritmos de Google.

## 2 · Imagen espectral

https://github.com/bemc22/AdaHSI, archivo data/patch_9.mat, modelo publicado m=32, s=400. Se ejecutaron las celdas de inferencia en CPU omitiendo una importación de visualización innecesaria y compilando el módulo de conectividad. El notebook usa tres bandas normalizadas. Se reprodujo su error y se amplió la evaluación a las 162 bandas originales. La reconstrucción por medias reproduce la demostración con desviación máxima inferior a 0,00001. Se usan las 378 etiquetas efectivas de la proyección del código. No se suman nuevas exposiciones. La lectura se simula a partir del cubo incluido en el repositorio.

Para cada banda se ajusta por mínimos cuadrados la pendiente b entre medias de gris y medias espectrales de las regiones. Cada píxel se estima con la media espectral de su región más b por su desviación respecto a la media gris local. La suma de esas desviaciones es cero, por lo que todas las medias adquiridas se conservan. Si g e y son los residuos reales de gris y objetivo, la mejora en error cuadrático es 2b〈g,y〉−b²||g||². Puede ser negativa si el contraste local contradice el global.

| Ensayo | RMSE inicial | RMSE XLV | Reducción |
|---|---:|---:|---:|
| Tres bandas normalizadas | 0,068880 | 0,048179 | 30,05 % |
| 162 bandas sin normalizar | 0,021109 | 0,018285 | 13,37 % |

En 134 bandas mejora. En las otras 28 no mejora. La modulación multiplicativa adicional da 0,019005, frente a la que XLV reduce el error un 3,78 %. Una única escena sin validación externa. No se afirma novedad de la inyección de detalle. Ver ada.py, ada2.log, summary.npz.

https://github.com/Hanyuyuan6/SHSI. Port numérico de la transformación y adquisición complementaria de SHSI.m sobre un recorte central 64 × 64 del mismo cubo. No se ejecutó MATLAB ni se usó la imagen original del artículo. Conocida la suma total T de cada grupo por la primera máscara positiva, cada diferencia es 2P−T. Bastan 4.096 exposiciones positivas frente a 8.192 del par completo en ausencia de ruido. A 20 dB el RMSE empeora de 0,08666 a 0,13827.

Con errores independientes centrados de varianzas v y w en positivo y negativo, la ortogonalidad da MSE por píxel (v+w)/64 para pares. Para la lectura simple es (1+63×5)v/4096, porque 63 coeficientes contienen dos veces la lectura positiva menos el total. La correlación por reutilizar el total no altera la traza. Se selecciona la opción barata cuyo RMSE teórico no supere 0,03, o se marca la banda sin resolver. A 40 dB, 153 bandas simples y 9 dobles. A 20 dB, 74 simples, 6 dobles y 82 sin resolver. Se suponen conocidas las varianzas que genera el simulador según la potencia de cada banda. El sensor necesitaría calibración real. No implica ahorro físico si mide todas las bandas a la vez.

Universitat Jaume I, DOI 10.5281/zenodo.18412991. Solo metadatos de DataCite en doi.json. La página, la API y el acceso por DOI devolvieron 403. No se obtuvieron las lecturas ópticas ni se ejecutó su notebook.

## 3 · Sincronización

https://github.com/yangl1996/riblt. Go test con -bench=. -benchtime=100ms -count=1 superado. A diferencia 100.000 se midieron 1,351 símbolos por diferencia en una sola iteración. Prueba añadida public_test.go con los 15 pares de capturas de Ethereum del proyecto CertainSync. Se comprobó igualdad exacta de conjuntos tras aplicar las diferencias. Los identificadores de 32 bytes se rellenaron a 64 para reutilizar el símbolo de prueba. En total 14.890 símbolos para 10.880 diferencias. No se midieron bytes serializados ni latencia de red. No se revalidaron las cifras publicitadas del artículo.

https://github.com/toto9820/Rateless-Set-Reconciliation-with-Listing-Guarantees. Protocolo reducido, universo 256. La función original run_trial_total_cells_vs_diff_size obtuvo 32, 32 y 48 celdas OLS para diferencias de 4, 16 y 32. Extended Hamming completó la primera con 15 celdas y no completó la segunda en 90 segundos. La tercera no se inició. El criterio original para esos ensayos es el tamaño de la diferencia. No se deduce una victoria de XLV en sincronización.

## 4 · Dos núcleos estadísticos

https://github.com/douglasyao/FR-Perturb y https://github.com/ShalekLab/compressed_screening. Se ejecutaron funciones matemáticas de factorización y regresión sobre matrices aleatorias con coeficientes conocidos, a 256 y 128 filas. Véanse numeric.py, fr.log y ridge.log. Son pruebas de funcionamiento. No son las tareas de los artículos, no se reprodujeron experimentos biológicos ni se acreditó ahorro en laboratorio.

## 5 · Motor y teoría

Véase Motor/real45.csv para el selector real en C++ y Public/selector.log para una evaluación retrospectiva distinta. Motor/choose45.cpp parte de los precios y perfiles de CPU de XLIV. Selecciona entre seis modos de sumas y actualiza costes en las primeras cuatro posiciones de cada tramo de 32 si el valor potencial modelado justifica la revisión. Solo usa alternativas recalculadas después de verificar la salida. Se realizaron cinco pasadas por tarifa y nivel de protección sin fallos inyectados. Con f=0 y tarifa de 0,01, 10 o 10.000 unidades por consulta frente a una por microsegundo de CPU se obtuvieron 30.948, 16.414 y 16.244 lecturas respectivamente. Con f=2 fueron 43.774, 29.240 y 29.070. Cero discrepancias. La selección más frecuente puede encarecer el cálculo. DEEP fijo necesita 16.229 en limpio. No hay dominio universal ni garantía de rentabilidad. Los modos ópticos y binarios tienen reglas independientes, sin conversión automática entre instrumentos.

Para la teoría de OR se modifica el juego de seis posiciones de XLIV cobrando un separador por bloque en el numerador y el denominador. Esto suma d=f+1 al coste de hoja y cambia C a C+1. Los certificados verificados de ambas direcciones dan exceso escalado 53/135 con d=2 y 53/136 con d=3 y d=21. Se aplica monotonía y estabilización a partir de 21. Para la cota inferior basta la distribución de d=21, válida para todo d≥3 por monotonía de cada árbol. Su normalizador Z es 9/34. Para d=2 se usa Z=4/15. En los 18 bloques de seis se cargan exactamente 18 separadores. El último bloque de dos tiene certificado esperado 3/2 y exceso medio 1/2. Si A es el exceso escalado local, la cota inferior es 1+(18A/Z+1/2)/[d(18/Z+3/2)]. Son 1+9/(23d) para d=2 y 1+54/(139d) para d≥3. Con las cotas superiores de XLIV, la brecha máxima garantizada es 32,146 % para f=1, 21,736 % para f=2 y 5,11875 % para f=13. Para f=14 baja a 4,787 %. Se trata del coste limpio con obligación de resistir fallos. Las cotas no prueban imposibilidad del 5 % en el tramo abierto.

Se ejecutaron también relajaciones de precios de testigo para bloques mayores sin mejorar la cota principal. Para regenerar los candidatos de seis posiciones, compilar Teoria/six.cpp como biblioteca compartida six.so desde Public, con los enlaces creados por repeat.sh, y ejecutar PYTHONPATH=Teoria OPENBLAS_NUM_THREADS=1 python3 improve.py 21 3 2. Los certificados incluidos se comprueban sin regenerarlos. No hay revisión externa ni reivindicación de prioridad.
