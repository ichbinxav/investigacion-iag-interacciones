# Comprobación del control GPTQ nominal

Se vuelve a calcular [Qwen2.5-7B-Instruct-GPTQ-Int4, revisión e9c932ac](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4/tree/e9c932ac1893a49ae0fc497ad6e1e86e2e39af20) sin comprimir de nuevo el vocabulario. El objetivo es obtener la referencia de cuatro bits nominales en el lote adicional y contrastar la medición principal de Órbitas 10.

## Presupuesto y procedencia

Las dos cabeceras y la configuración de la ronda anterior coinciden byte por byte con la revisión indicada. La ejecución compara cada intervalo de pesos contra su SHA-256 en los registros de la ronda anterior antes de usarlo. El archivo `ranges10.log` conserva esos registros sin duplicados. En `download.log` se indican nombre, identificador de fichero, inicio, final excluido, SHA-256 y origen de cada franja, que puede ser la caché en modo lectura o una descarga. Las peticiones comprueban también la longitud y el intervalo HTTP.

| Componente | Bytes |
|---|---:|
| Índices de cuatro bits | 3.262.644.224 |
| Escalas FP16 | 101.957.632 |
| Ceros empaquetados | 25.489.408 |
| Índices de grupo | 4.530.176 |
| Vocabularios de entrada y salida FP16 | 2.179.989.504 |
| Normalización y sesgos | 666.624 |
| Cabeceras de ambos ficheros | 103.576 |
| **Dos ficheros completos** | **5.575.381.144** |

La referencia ocupa 5,856788 bits por parámetro en los dos ficheros de pesos para 7.615.616.512 parámetros, antes de añadir la configuración, el tokenizador y otros archivos externos. En las 196 proyecciones, incluidos sus metadatos de cuantización, la tasa es de 4,161804 bits por peso. La entrada cuenta completa aunque solo se lean las franjas que contienen los identificadores utilizados.

## Lector y cálculo

El nuevo lector C++ interpreta explícitamente los índices de grupo y los ceros empaquetados. La palabra de códigos contiene ocho entradas consecutivas de una misma salida. La de ceros contiene ocho salidas consecutivas del mismo grupo. Para cada peso se resta el cero almacenado más una unidad y se multiplica por la escala del grupo. Una prueba sintética usa grupos no ordenados y ceros variados. Se verifican también cortes con desplazamientos de columna.

En las matrices reales se comprueba que todos los ceros empaquetados valen 0x77777777 y que los índices avanzan en orden de 128 en 128. Esto permite un segundo cálculo NumPy con el cero constante 8 y el grupo obtenido por división entera. Se exige igualdad exacta del lector con ese cálculo en la primera y última fila de cada grupo y todas las columnas.

Se evalúan las ocho primeras filas de `test7.npy` y de `extra.npy`. Cada una tiene 129 identificadores y aporta 128 predicciones. La atención se limita a su propia ventana. Se multiplican las matrices en FP32, dividiendo las proyecciones grandes por columnas de salida y conservando la dimensión de entrada completa. La cabeza se recorre en franjas, se puntúan las 152.064 clases y se acumula el denominador en FP64. No se aplica temperatura ni ajuste con las etiquetas.

La nueva implementación comparte la atención, la normalización, las muestras y el mismo origen de pesos con la anterior. La prueba contrasta el lector y la repetibilidad numérica. No sustituye una validación de logits con otro motor GPTQ. El lote adicional ya se había utilizado en análisis exploratorios.

## Resultados

| Lote | Pérdida media GPTQ | Perplejidad GPTQ | Aciertos GPTQ | Perplejidad AWQ |
|---|---:|---:|---:|---:|
| Principal | 3,040680 | 20,919470 | 445/1.024 | 22,466453 |
| Adicional | 2,961206 | 19,321264 | 452/1.024 | 20,298643 |

En las 1.024 posiciones del lote principal, la pérdida, la predicción, su probabilidad y el acierto coincidieron exactamente con los de GPTQ nominal en Órbitas 10. En el adicional, la medición nominal completa por primera vez el anterior control GPTQ con vocabulario E8. Para los dos lotes, la menor perplejidad media entre los controles corresponde a GPTQ nominal. El criterio estricto de degradación inferior al 2 % se evalúa con las pérdidas completas, antes de redondear las cifras.

En los 28 bloques se compararon exactamente 101.957.632 valores del lector con el cálculo NumPy. Los 62 intervalos de pesos utilizados coincidieron con las huellas previas. Se reutilizaron 24 intervalos de la caché y se descargaron 38.

## Réplica

Desde este directorio, con Python 3.11 o posterior y los requisitos de la carpeta superior, ejecutar `python -B audit.py` para comprobar los registros, el orden de las etiquetas y las pérdidas guardadas. Se necesita `../GPTQ.npz` para contrastar la medición de Órbitas 10. Los archivos `score_main.npz` y `score_extra.npz` incluyen identificadores, etiquetas, pérdida por token en nats, acierto, predicción y probabilidad de esa predicción.

Ejecutar `bash run.sh --test` para las pruebas sintéticas con g++ y soporte de _Float16. En una copia del experimento, `bash run.sh` repite las mediciones y reemplaza los registros y resultados de esa copia. El programa utiliza un hilo BLAS, descarga con curl y elimina sus temporales en TMPDIR al salir. Sin caché transfiere aproximadamente 5,19 GB y necesita alrededor de 1 GB temporal. Opcionalmente, GPTQ_CACHE indica una carpeta de franjas sin modificar de Órbitas 10. Los hashes se exigen en ambos casos.
