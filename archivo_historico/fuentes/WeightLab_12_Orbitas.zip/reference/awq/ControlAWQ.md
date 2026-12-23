# Segundo control con AWQ

El control emplea los pesos de [Qwen2.5-7B-Instruct-AWQ, revisión b2503754](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-AWQ/tree/b25037543e9394b818fdfca67ab2a00ecc7dd641). Se comprobó la igualdad byte por byte de las dos cabeceras y de la configuración local con esa revisión. Cada solicitud de pesos comprueba la longitud y el intervalo HTTP. El registro `download.log` indica el fragmento, fichero, inicio, final excluido y SHA-256. Se leen las 28 capas completas y toda la cabeza de salida. De la tabla de entrada solo se leen los intervalos que contienen identificadores necesarios.

## Qué se cuenta

| Componente | Bytes |
|---|---:|
| Índices de cuatro bits en 196 proyecciones | 3.262.644.224 |
| Escalas FP16 en grupos de 128 entradas | 101.957.632 |
| Ceros empaquetados | 25.489.408 |
| Entrada y salida FP16 independientes | 2.179.989.504 |
| Normalización y sesgos | 666.624 |
| Cabeceras de ambos ficheros | 82.368 |
| **Dos ficheros completos** | **5.570.829.760** |

Las proyecciones cuestan 4,15625 bits por peso. La tasa para 7.615.616.512 parámetros es 5,852007 bits por parámetro antes de añadir la configuración, el tokenizador y otros ficheros externos. Para contabilizar el modelo se incluye la tabla completa de entrada aunque se omitan descargas durante la inferencia.

## Cómo se valida el lector

La configuración declara AWQ GEMM. En una palabra de 32 bits las ocho salidas se almacenan en el orden 0, 2, 4, 6, 1, 3, 5 y 7, de menor a mayor peso binario. El orden se aplica tanto a códigos como a ceros. Para la entrada i y la salida j se usa el grupo g = ⌊i/128⌋. Se reconstruye el peso con la expresión `(codigo[i,j] - cero[g,j]) * escala[g,j]`. El cero se lee directamente. La convención se contrastó con [AutoAWQ, función dequantize_gemm](https://github.com/casper-hansen/AutoAWQ/blob/main/awq/utils/packing_utils.py#L555-L578).

Una prueba sintética independiente empaqueta 64.512 pesos y sus ceros, comprueba dos palabras conocidas y evalúa cortes con desplazamientos de entrada y salida. En la inferencia se compara el lector C++ con el cálculo NumPy de la primera y última fila de cada grupo en todas las columnas. La comprobación exige igualdad exacta en FP32. Sobre logits sintéticos se contrasta el cálculo por franjas con la normalización directa de SciPy.

## Comparación

Se utilizan las ocho primeras filas de `test7.npy` y de `extra.npy`. Cada ventana contiene 129 identificadores y produce 128 pérdidas causales, con atención independiente entre ventanas. Los dos lotes son exploratorios y se mantienen separados. El modelo AWQ conserva sus propias escalas, ceros, normalizaciones, sesgos y tablas. La atención y la normalización se importan de `../model.py`. Se multiplican las matrices en FP32 y se acumula el denominador de la distribución de 152.064 clases en FP64. No se ajusta la temperatura. La ejecución comprueba el empaquetado y la aritmética local. Queda pendiente contrastar los logits con una instalación externa de AutoAWQ. La reconstrucción FP32 puede diferir en redondeo de un motor nativo FP16.

Los archivos `score_main.npz` y `score_extra.npz` contienen los identificadores, las etiquetas y para cada posición la pérdida en nats, la predicción, su probabilidad y el acierto. El ensayo de [GPTQ nominal](../gptq/ControlGPTQ.md) empleó las mismas ventanas en ambos lotes. La columna de vocabulario E8 corresponde a la variante «matched» de la ronda anterior.

| Lote | Pérdida media AWQ | Perplejidad AWQ | Aciertos AWQ | Perplejidad GPTQ nominal | Perplejidad GPTQ con vocabulario E8 |
|---|---:|---:|---:|---:|---:|
| Principal | 3,112023 | 22,466453 | 428/1.024 | 20,919470 | 21,923679 |
| Adicional | 3,010554 | 20,298643 | 451/1.024 | 19,321264 | 20,254689 |

La perplejidad de AWQ superó la de GPTQ nominal en un 7,39 % en la prueba principal y un 5,06 % en la adicional. En cada lote GPTQ nominal obtuvo menor pérdida en siete de las ocho ventanas. Estas muestras son pequeñas y el resultado no establece qué cuantizador es mejor en general.

La comparación exacta del lector cubrió 101.957.632 pesos. Además, se compararon los SHA-256 de las doce franjas de entrada utilizadas y de las diecinueve de salida con los registros de GPTQ de la ronda anterior. Coincidieron los 31 intervalos. El archivo `gptq_ranges.log` conserva las filas correspondientes de los registros `download.log` y `fetch.log` de esa ronda.

## Réplica

Desde este directorio y con los requisitos de Python de la carpeta superior, ejecutar `python -B audit.py` para comprobar los registros y las pérdidas guardadas. Se necesita Python 3.11 o posterior. Ejecutar `bash run.sh --test` para las pruebas sintéticas con un compilador g++ compatible con _Float16.

Para repetir la inferencia en una copia de la carpeta del experimento, ejecutar `bash run.sh`. Esto reemplaza los registros y las predicciones de esa copia, utiliza curl y dos hilos BLAS, transfiere aproximadamente 5,19 GB y mantiene los pesos en un directorio temporal bajo TMPDIR. Conviene disponer allí de 2 GB libres. El programa elimina el directorio temporal al salir. Para contrastar los hashes de intervalos de una repetición con el registro original, utilizar `python -B audit.py --compare /ruta/a/la/carpeta/awq/original`. La comparación de hashes cubre los intervalos empleados, no los bytes del vocabulario de entrada que nunca se solicitaron.
