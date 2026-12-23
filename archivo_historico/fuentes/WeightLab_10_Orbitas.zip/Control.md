# Auditoría independiente del punto de partida y las muestras

## Identidad y presupuesto

El origen que figura en `source.py` es [Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4). Se trata de **recompresión**. La referencia ya contiene el error de GPTQ. El Qwen2.5-7B base BF16 empleado en ensayos locales anteriores es otro modelo. Para interpretar las pérdidas hay que usar la cabeza de salida H, distinta de la tabla de entrada E. La rutina genérica `model.metrics` usa la tabla de entrada como salida y por sí sola resulta inadecuada aquí.

Se verificaron los nombres, tipos, dimensiones y desplazamientos contiguos de 927 tensores de dos cabeceras locales. Los 69 intervalos únicos de `download.log` y `fetch.log` cubren las cargas sin huecos ni solapamientos. Las huellas de intervalos repetidos concuerdan. Esta comprobación de registros no acredita la procedencia de todos los bytes ante un tercero. La URL usa la rama mutable `main`.

| Concepto | Recuento |
|---|---:|
| Parámetros antes de cuantizar | 7.615.616.512 |
| Pesos de las 196 proyecciones GPTQ | 6.525.288.448 |
| Códigos de cuatro bits | 3.262.644.224 bytes |
| Escalas, ceros e índices de grupo | 131.977.216 bytes |
| Entrada y salida FP16 independientes | 2.179.989.504 bytes |
| Normas y sesgos FP16 | 666.624 bytes |
| Carga de tensores | 5.575.277.568 bytes |
| Cabeceras de ambos archivos | 103.576 bytes |
| Total de los dos archivos según cabeceras | 5.575.381.144 bytes |
| Techo de 2,5 bits por parámetro | 2.379.880.160 bytes |

Los cuatro bits nominales describen el índice de los pesos de las proyecciones. Con metadatos las proyecciones cuestan **4,161804 bits por peso**. La referencia completa cuesta **5,856788 bits por parámetro**, incluidas ambas cabeceras. El recuento excluye el tokenizador, la configuración externa y el código de ejecución. Al comparar deben computarse las tablas, correcciones, permutaciones y demás componentes específicos del candidato. La ejecución con reconstrucción FP32 requiere memoria adicional.

## Desempaquetado y separación

Se comprobó `kernel.so` contra un desempaquetador NumPy que usa explícitamente los índices de grupo y el cero almacenado más uno. Para los bloques 0 y 3 se revisaron las siete proyecciones, con tres franjas de 256 entradas por proyección al principio, centro y final. Hubo igualdad exacta en **76.283.904 valores FP32**. Por bloque se inspeccionaron 227.584 palabras de ceros y 40.448 entradas de grupo. Todos los ceros empaquetados eran 0x77777777 y los grupos seguían el orden de entrada de 128 en 128. Queda fuera de este control la comparación integral de logits con otro motor GPTQ.

Se reprodujeron exactamente las 46 ventanas de 129 identificadores, sin añadir tokens especiales. Proceden de [WikiText-2 raw v1](https://huggingface.co/datasets/Salesforce/wikitext/tree/b08601e04326c79dfdd32d625aee71d232d685c3/wikitext-2-raw-v1). Las filas de la columna de texto se concatenaron con dos saltos de línea. La copia local del tokenizador coincide en SHA-256 con [Qwen2.5-0.5B](https://huggingface.co/Qwen/Qwen2.5-0.5B/blob/060db6499f32faf8b98477b0a26969ef7d8b9987/tokenizer.json), según el manifiesto local. En esta auditoría no se descargó el tokenizador Instruct para verificar equivalencia. La comparación emparejada utiliza los mismos identificadores.

| Archivo | Selección original | Uso previsto |
|---|---|---|
| cal7.npy | Seis posiciones equiespaciadas a partir del token 300 de los primeros 150.000 caracteres de validación. Generador de WL7 en big/refit7.py | 768 entradas de ajuste |
| test7.npy | 24 posiciones equiespaciadas desde el token 8.000 de los primeros 350.000 caracteres de prueba. Generador de WL7 en big/score7.py | Primeras ocho ventanas, 1.024 predicciones. Las otras 16 quedan para exploración |
| extra.npy | Desde el carácter 500.000 de prueba, una ventana por segmento entre 16, evitando segmentos de 24 tokens compartidos con otros lotes. Generador de WL9 en extra9.py | Exploración, 2.048 predicciones |

El tramo idéntico más largo entre ajuste y prueba primaria fue de cuatro tokens. Entre dos lotes distintos cualesquiera, incluyendo la reserva y extra, llegó a seis. En `blocks.py`, las decisiones del cuantizador y del corrector se ajustan sobre las primeras 768 entradas. Se muestran diagnósticos de prueba durante el ajuste. Los cambios que dependan de ellos deben considerarse exploratorios.

La prueba primaria reutiliza las **96 posiciones objetivo de WL12**. En los registros históricos, cuatro secuencias de 25 identificadores coinciden con las filas 1, 3, 4 y 7 de test7 en posiciones 96, 64, 54 y 31, con índices desde cero. El contexto anterior puede cambiar. Se ha reexpuesto un 9,375 % de las posiciones y estos lotes también se usaron en otras ramas. Ocho ventanas de prosa inglesa permiten una comparación local con incertidumbre elevada. No certifican seguimiento de instrucciones ni independencia frente a decisiones previas.

## Comprobaciones reproducibles

Desde el directorio de esta nota, ejecutar `python -B audit10.py` para las cabeceras, identificadores y separaciones. Si existen los registros de descarga también se comprueba su cobertura. El archivo histórico de puntuaciones se busca en el directorio indicado por W12. Sin él se reconstruye la anterior regla de selección de fragmentos.

La opción `--kernel` requiere la biblioteca local, el fragmento original todavía presente en WLSRC y las escalas correspondientes. WLAUDITLAYER selecciona el bloque y por defecto vale cero. La opción `--corpus` requiere los dos textos de WikiText en WLCORPUS, el tokenizador y test.npy de la ronda previa en WL9, y la biblioteca tokenizers. Los controles se ejecutaron por separado en modo lectura con OPENBLAS_NUM_THREADS y OMP_THREAD_LIMIT fijados en 1.
