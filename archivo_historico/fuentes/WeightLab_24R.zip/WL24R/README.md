# WeightLab 24R · Interacciones y cuantización a tamaño fijo

Reconstrucción experimental a partir de WL23 tras la desconexión de WL24. CPU local. La pregunta es cuánto error se puede eliminar sin aumentar el archivo de pesos.

## Diseño

Se usan las últimas 5.120 filas disponibles tras excluir por semilla las tres muestras de WL23 del fragmento H17 de Qwen2.5-7B-Instruct. Son 18.350.080 pesos BF16 de la proyección final. En los estados históricos de WL20 las primeras 480 posiciones calibran y las 504 restantes evalúan. Se reutilizan las mismas 21 ventanas de evaluación entre variantes. El ensayo es exploratorio. Una comprobación adicional elimina ventanas que comparten secuencias de ocho tokens con calibración u otras ventanas anteriores.

La muestra ocupa 5.728.912 bytes, equivalentes a 2,497607 bits por peso con escalas, sesgos, permutación, cabecera e índices. El código y las tablas deterministas del decodificador se comparten. Los binarios representan únicamente esta submatriz en el orden que reproduce run.data(). Requieren el lector correspondiente.

Cada fila tiene 28 grupos de 128. Diez reciben 3 bits y el resto 2. La referencia reconstruye la asignación conjunta voraz de WL23 con el formato común actual. Para los residuos proyectados r de los grupos se minimiza la semisuma de la energía de su suma y la suma de sus energías. Se ensayan intercambios uno por uno, hasta 16, y después ajustamos las escalas a la vez con mínimos cuadrados sobre los errores de salida. El ajuste penaliza cambios relativos según la energía de cada grupo y limita cada multiplicador a [0,5, 1,5].

En multi y wide cada grupo elige previamente entre 4 o 16 patrones de signos antes de Hadamard y trellis. Se minimiza el error proyectado local de calibración. Guardamos el índice en el signo de la escala positiva y uno o tres bits bajos de su mantisa FP16. Se sacrifica precisión de escala y se aumenta el trabajo de codificación. La decodificación recupera el patrón mediante la semilla fija 2401. Sin medición de aceleración ni de consumo.

## Qué significa el óptimo

exact.cpp enumera 13.123.110 asignaciones por cada una de las primeras 32 filas en dos órdenes de canales, 839.879.040 en conjunto. Para el orden natural, el método voraz iguala la máscara óptima en 16 filas y los intercambios en 23. La brecha agregada del objetivo de calibración baja del 0,787 % al 0,410 %. Esta enumeración en coma flotante se limita a códigos y escalas fijos, antes del reajuste. No establece el óptimo global de cuantización. optimum.json informa de coincidencias de objetivo, brecha agregada, MSE en evaluación y máscaras idénticas.

## Reproducción

En una copia limpia, Linux x86-64, Python con NumPy 2.3.5 y SciPy, GCC C++17 y OpenMP. Ejecutar `sha256sum -c MANIFEST.sha256` antes de `bash reproducir.sh`. El script regenera resultados y sobrescribe las salidas locales. Puede haber variación numérica según plataforma. Para leer binarios basta compilar codec.cpp como indica el script y ejecutar verificar.py. Los JSON contienen bytes, bits por peso y error cuadrático medio. Solo las variantes con .bin se releyeron físicamente. Los controles fijos indican tamaño calculado con su decodificador específico.

audit.txt contiene MSE, divergencia KL de las distribuciones restringidas y coincidencias de la máxima puntuación con la referencia BF16 de esta muestra. Las ganancias y pérdidas son frente a 0_greedy. Los intervalos son descriptivos, con 10.000 remuestreos emparejados de ventanas, sin corrección por selección de variantes. controls.log muestra bits nominales, MSE, KL y coincidencias. Comparar únicamente dentro de la muestra. Estas cifras no miden respuestas correctas, perplejidad del 7B, energía o velocidad de inferencia del modelo completo.

## Diagnóstico adicional en Pythia-70M

En un ensayo separado, p70check.py reevalúa tres modelos completos históricos del archivo WeightLab_Cancelacion.zip. La variante negative fue elegida en investigación previa con acceso a estos resultados de prueba. Este ejercicio sirve como control de perplejidad, no como validación independiente ni aplicación del codificador nuevo a todo Pythia. En la raíz de la extracción original, copiar p70check.py y pythia.sha256, ejecutar `sha256sum -c pythia.sha256`, `bash setup.sh` y `OPENBLAS_NUM_THREADS=3 OMP_NUM_THREADS=3 python p70check.py` con zstandard instalado. Los pesos históricos de Pythia se conservan aparte.

Ajustamos un multiplicador positivo de las puntuaciones de salida sobre 8 ventanas de desarrollo, desde 0,75 hasta 1,25 en pasos de 0,05. Se evalúan 63 ventanas de 128 predicciones de WikiText-2. El fichero p70.log indica variante, número de parámetros, bits físicos originales por parámetro, factor escogido, perplejidades sin y con ajuste, y acierto top-1 inalterado por el factor. Un multiplicador almacenado aparte añadiría cuatro bytes en FP32.

## Resultados de la ejecución

| Variante | Bits físicos por peso | MSE | Coincidencias sobre 504 |
|---|---:|---:|---:|
| Referencia conjunta WL23 reconstruida | 2,4976 | 0,206311 | 316 |
| Intercambios y reajuste | 2,4976 | 0,189535 | 319 |
| Cuatro patrones y reajuste | 2,4976 | 0,174829 | 340 |
| Dieciséis patrones y reajuste | 2,4976 | 0,164995 | 349 |
| Tres bits fijos más metadatos | 3,1338 | 0,103105 | 385 |
| Cuatro bits fijos más metadatos | 4,1338 | 0,026337 | 445 |

La variante wide_swap0.5 reduce el MSE en las 21 ventanas, un 20,03 % agregado, intervalo bootstrap descriptivo del 18,46 al 21,46 %. Al retirar la ventana 14 (índice desde cero), mejora en las 20 restantes y reduce un 19,73 % el MSE. La KL baja de 0,10732 a 0,08514. Gana 99 coincidencias y pierde 66. Los intercambios sin reajuste en orden natural solo reducen el MSE un 0,15 %. Ordenar por desviación descendente empeora el MSE un 32,96 % incluso con reajuste. La mejor variante de 2,5 conserva un error de puntuaciones 6,26 veces el de cuatro bits fijos. Queda abierta la validación en capas internas, con activaciones nuevas y modelo completo.

En Pythia histórico los tres modelos eligen 0,95 en desarrollo. En las 8.064 predicciones de prueba el mejor control de cuatro bits pasa de 114,856 a 114,598 y el comprimido de 121,978 a 121,985. La brecha aumenta del 6,20 % al 6,45 %. Se descarta el ajuste global como solución suficiente en esta prueba. No se ha medido la perplejidad de wide_swap0.5.
