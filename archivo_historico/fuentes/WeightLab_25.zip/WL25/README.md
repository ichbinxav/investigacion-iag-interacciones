# WeightLab 25 · Interacciones y compresión de pesos

Este paquete conserva los ensayos locales y una adaptación para un cálculo futuro en Leonardo. Los datos de ambos modelos proceden de investigaciones previas. Son pruebas exploratorias. Leer también RESULTADOS.md.

## Uso

Linux x86-64, GCC con OpenMP y C++17, Python 3.12, numpy 2.3.5, scipy 1.17 y zstandard 0.25. Los experimentos usan CPU. Verificar el paquete extraído con `sha256sum -c MANIFEST.sha256`. Ejecutar en una copia de trabajo porque se regeneran los resultados.

- `bash build.sh` compila las bibliotecas locales.
- `bash replay.sh` compila, relee los pesos de las variantes principales y reproduce la evaluación. `bash replay.sh rebuild` repite además la búsqueda costosa de patrones y la reconstrucción de los dos binarios nuevos de Pythia. El número de hilos puede afectar tiempos y redondeos. Las SVD y descomposiciones pueden producir signos y bytes distintos.
- Para solo auditar Qwen después de compilar, ejecutar `OPENBLAS_NUM_THREADS=1 python refine.py`. Para Pythia, entrar en p y ejecutar `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python compare.py && python stats.py`. Esto decodifica de nuevo todos los pesos y utiliza la misma arquitectura de inferencia que all.py, con evaluación vectorizada distinta.
- El decodificador y el código común quedan fuera del cálculo de bits por parámetro. Se cuentan archivos reales de pesos para las variantes principales, no metadatos de Python ni memoria de la matriz descomprimida. Los formatos son específicos de investigación.

## Qwen2.5-7B-Instruct

De H17 se retiran los tres subconjuntos de 1.024 filas de WL23. Se toman las primeras 1.024 de las 5.120 restantes ya empleadas en WL24R. Son 3.670.016 pesos de la proyección final. Las 480 posiciones iniciales calibran y las 504 siguientes miden fidelidad en 21 ventanas de 24 posiciones. Estados congelados de WL20. Se excluye la ventana de índice 14 como sensibilidad por solapamiento de ocho tokens. Las puntuaciones solo se comparan entre estas 1.024 filas. La referencia usa pesos BF16 expandidos a FP32. La coincidencia mide si el máximo coincide con el de esa referencia restringida. No equivale al acierto del siguiente token real. La comparación con WL24R se recalcula en las mismas filas. El orden de columnas es fijo y por ello se elimina la permutación identidad en todos los formatos nuevos.

run25.py explora 16, 32, 64, 128 y 256 patrones anidados. Para cada bloque de 128 pesos, scan.py ensaya inversiones de signo antes del codificador trellis con transformación de Hadamard, y elige según error proyectado en activaciones de calibración. Se guardan los signos mediante semilla fija e índice. Diez de 28 grupos de cada fila reciben 3 bits y el resto 2. Se prueban asignación voraz, intercambios y tres penalizaciones de ajuste simultáneo de escala. El control principal usa 16 patrones y 0,5 de penalización. El formato inicial guarda el índice en signo y mantisa de la escala FP16. Al pasar a 256 patrones solo quedan tres bits de mantisa.

refine.py toma los códigos y las asignaciones ya guardados con penalización 0,5. Reestima escalas absolutas conjuntamente con mínimos cuadrados sobre activaciones centradas y penalización diagonal de 0,5 hacia la proyección local por grupo en espacio de pesos. Empaqueta el logaritmo en base dos de la escala en el intervalo [-6,2), con 65536/N niveles para N patrones, y el índice en los bits restantes. Recalcula un sesgo FP16 por fila. Tanto el ajuste como la representación cambian en esta segunda variante. No se puede atribuir a uno solo la diferencia de rendimiento.

La representación mixta lleva 16 bytes de cabecera y 2.688 para escalas de canal. Por fila suma tres bytes de asignación, dos de sesgo, 28 escalas de dos bytes y 18×32 + 10×48 bytes de códigos. Los controles de precisión uniforme de qcontrols.py estiman su tamaño sin asignación por fila. results.json aporta bytes, bits por peso y MSE para los formatos iniciales. audit.json contiene por orden MSE, reducción relativa, percentiles 2,5 y 97,5 %, ventanas favorables, KL, coincidencias, ganadas y perdidas, reducción al excluir ventana solapada y bits físicos. per_window.npz y top.npz permiten rehacer las comparaciones. Intervalos descriptivos de 10.000 remuestreos por ventana, sin corrección por búsqueda múltiple.

## Pythia-70M completo

Los 70.426.624 parámetros se cuentan una vez. Los históricos safe y negative se recuperaron de WeightLab_Cancelacion. El segundo ya se escogió en investigaciones con acceso al banco hold. Los modelos nuevos reutilizan sus tablas de entrada, salida, normalizaciones y sesgos. Las 24 matrices de atención y MLP de los seis bloques, 18.874.368 pesos, se vuelven a cuantizar desde negative con trellis de 3 bits y 16 patrones. En esta prueba se pondera el error con la raíz de la energía por canal recortada. No se aplica el barrido completo de Qwen a Pythia.

all.py guarda plain y joint. Ambos llevan idénticos códigos trellis. Joint añade dos factores FP16 de rango 18 por matriz. Se estiman en seis ventanas de calibración mediante regresión regularizada de rango reducido y SVD aleatoria de semilla 25. El objetivo es que las entradas alteradas por capas previas recuperen la salida del modelo histórico en cada proyección. Los códigos de ambos usan las activaciones del recorrido corregido. El log de construcción muestra por matriz el error respecto al profesor antes del ajuste y la distancia al peso de referencia aplicado a las entradas del alumno después. Esas dos columnas tienen objetivos distintos y no sirven para calcular un porcentaje de mejora. La comparación válida se hace al final sobre los mismos tokens. El formato de pesos está en p/all.py. El banco principal contiene 63 ventanas de 128 predicciones de WikiText-2 y el análisis de sensibilidad conserva 61 al retirar coincidencias de ocho tokens con calibración, desarrollo o ventanas anteriores.

bridge.py prueba aparte si una transformación de rango 4 o 24 permite acercar los estados finales a safe. Ajusta sobre las 12 ventanas de calibración y elige entre 14 variantes por perplejidad en ocho de desarrollo, incluyendo dos controles sin corrección. La evaluación lee el archivo de corrección ya serializado. Su coste se suma al modelo. El experimento reutiliza el banco histórico. No se usa un generador de respuestas ni se mide razonamiento.

## Leonardo

remote25.py adapta WL22 a una variante escalable de selección por error de pesos en bloques de 128. remote_codec.py usa una escala logarítmica más amplia y reserva el cero. La asignación global de bits por mosaico, las sensibilidades y la corrección por subespacio proceden de WL22. No reproduce el optimizador exacto de la muestra de salida ni las regresiones de Pythia. Se evalúa en BF16 después de descomprimir. No es un motor de inferencia directa con pesos comprimidos.

Solo se ha probado localmente el códec remoto con tres precisiones y siete cantidades de patrones, además de sintaxis en Python y Bash. El trabajo requiere Slurm, una GPU CUDA, un entorno con PyTorch, Transformers y Accelerate, un checkpoint BF16 local, y cal.jsonl, dev.jsonl y test.jsonl con el campo text. prepare_data.py de WL22 permite preparar por separado los datos fijando una revisión. En la raíz del proyecto en Leonardo compilar codec.cpp según build.sh y exportar WL_MODEL, WL_DATA, WL_OUTPUT (directorio existente independiente) y WL_PYTHON (ejecutable absoluto). Comprobar antes la cuenta, partición, cuota, trabajos existentes, espacio y tiempo de codificación. Ejecutar un piloto con remote25.py --stage pilot antes de reservar la campaña. El coste del codificador CPU a 7B puede superar la ventana Slurm. La partición y tiempo son valores heredados configurables.

El script leonardo.sh define cinco tareas, dos concurrentes como máximo, con referencia BF16, control local de 4 bits y tres variantes de 2,5 bits. Registrar el ID con `sbatch --parsable --account="$WL_ACCOUNT" leonardo.sh` únicamente desde la sesión autorizada. Mantiene directorios separados por trabajo. El control de 4 bits es interno. Hacen falta implementaciones externas bien calibradas, inferencia empaquetada y contadores de energía antes de comparar costes industriales.

## Otra variante del modelo histórico

p/bias25.py mantiene los pesos de negative. Estima por token la frecuencia esperada promedio de la distribución predictiva de safe y del alumno en calibración. Prueba corregir con una fracción de la diferencia logarítmica entre ambas frecuencias suavizadas, o con la diferencia media de puntuaciones centradas. Se elige en desarrollo entre 14 combinaciones de familia, intensidad y temperatura, incluyendo la identidad. El archivo bias25.bin contiene dos escalares FP32 y 50.304 sesgos int8 en el orden original del vocabulario, con un total de 50.312 bytes. Se agrega al coste de negative. Los dos docentes son aproximaciones comprimidas. Ninguno representa la verdad de cada predicción. Los resultados se informan aunque el cambio en desarrollo se invierta en hold.

## Antecedentes técnicos

- [QTIP](https://arxiv.org/abs/2406.11235) estudia cuantización con trellis y procesamiento de incoherencia.
- [QERA](https://arxiv.org/abs/2410.06040) desarrolla reconstrucción de errores de cuantización con factores de bajo rango.

Los controles implementados aquí son internos. No se ha ejecutado una competición contra esos repositorios. No hay conclusión de novedad mundial, patentabilidad ni ahorro energético. El incremento de coste de búsqueda al crecer los patrones es relevante. Comparar de forma controlada desde originales y cronometrar el codificador y la inferencia por separado antes de escalar.
