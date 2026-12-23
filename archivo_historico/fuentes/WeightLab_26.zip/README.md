# WeightLab 26 · Pruebas locales de compresión

La meta de 3 bits físicos y menos de un 2 % de aumento de perplejidad sigue abierta. El resultado más estable de los probados para Pythia fue WL350. En Qwen la cuantización escalar mixta falló. Los modelos usan códecs distintos. Esto impide atribuir la diferencia solo al tamaño del modelo.

## Pythia-70M

Pesos originales FP16 de EleutherAI recuperados para esta ejecución. 70.426.624 parámetros. Mismo evaluador causal en CPU y comparación por posición. La cifra física incluye cabeceras internas, permutación, escalas y datos comprimidos en el archivo .bin, excluye ejecutable, tokenizador y datos de evaluación. WL400 es el mejor control interno de aproximadamente 4 bits en el corte histórico. No se ha realizado una comparación con los mejores cuantizadores de terceros. La referencia safe del ensayo anterior obtuvo 114,856 de perplejidad. Frente a ella, negative obtuvo +6,20 %. Al cambiar a WL400, negative pasa a +11,22 %. El método anterior y el nuevo a 2,5 bits son distintos.

| Variante | bits/peso | PPL histórica | cambio | PPL externa larga | cambio |
|---|---:|---:|---:|---:|---:|
| Original |16|107,929|−1,59 %|40,143|−1,18 %|
| WL400 |3,983|109,675|0 %|40,623|0 %|
| WL350 |3,483|111,350|+1,53 %|41,216|+1,46 %|
| WL345 |3,433|110,736|+0,97 %|41,485|+2,12 %|
| Balance |3,000|114,064|+4,00 %|42,641|+4,97 %|
| WL300 |2,986|114,225|+4,15 %|42,605|+4,88 %|
| WL250 |2,488|125,444|+14,38 %|46,700|+14,96 %|

La precisión cuenta el siguiente token más probable. En la prueba larga WL350 pierde 330 aciertos de WL400 y gana 285. El saldo es de 45 menos sobre 16.384. Ahorra 4.400.510 bytes por modelo frente a WL400. El tamaño en disco no predice la memoria ni la latencia en inferencia porque aquí se reconstruyen matrices en coma flotante.

El barrido construye desde los originales una familia de codificaciones E8 con presupuesto por matriz, realimentación de error y rotaciones seleccionadas en calibración. Se aprovechan el orden y presupuestos del vocabulario de negative. Se probaron nueve presupuestos globales y alternativas de reparto según sensibilidad. Reservar un 14,89 % de parámetros en los bloques de mayor precisión relativa dio +6,09 % de PPL histórica. El barrido balance explora 18 combinaciones de presupuesto del cuerpo y prioridades del vocabulario y escoge una según dev. Consultar sweep.json. Los resultados son exploratorios y el corte histórico se ha usado en iteraciones anteriores. No se ha demostrado un óptimo.

### Datos e incertidumbre

WikiText-2 histórico, 12 ventanas de calibración, 8 para desarrollo y 63 para evaluación de 128 predicciones. LAMBADA en inglés se lee desde getext.py. Los dos cortes external y fresh usan 512 ejemplos cada uno, predicen el último token de una palabra de un token con 32 de contexto. Las PPL en estos cortes son específicas de esta tarea. WL350 cambia −0,19 % y −2,56 %, WL345 cambia +7,66 % y +6,76 %. Long selecciona 256 ejemplos adicionales de al menos 65 tokens a partir del índice 4000, excluyendo ambos cortes previos, y predice las últimas 64 posiciones con contexto creciente dentro de la ventana. Estos ensayos no evalúan conversación ni seguimiento de instrucciones.

stats26.json guarda las diferencias respecto a WL400 y los intervalos descriptivos de bootstrap pareado por ventana o ejemplo, con 10.000 remuestreos. WL350 da [0,79 %, 2,28 %] en hold y [1,01 %, 1,91 %] en long. La selección de variantes y la posible dependencia entre textos limitan su interpretación. Cada NPZ incluye predicciones, objetivos y pérdida media por ventana o ejemplo. No hay garantía poblacional del 2 %.

## Qwen2.5-7B-Instruct

Pesos BF16 originales de Qwen, operaciones en FP32, 7.615.616.512 parámetros, 28 bloques. Se procesaron también embeddings, salida y normalización. El evaluador CPU propio aplica RoPE, atención causal agrupada y RMSNorm. Falta contraste token a token con Transformers. Se utilizaron las ventanas tokenizadas históricas fair20. Cuatro ventanas para las proyecciones de calibración y seis para la comparativa emparejada, 24 predicciones por ventana. No son preguntas respondidas.

| Procedimiento | bits/peso | PPL | aciertos de 144 |
|---|---:|---:|---:|
| Original BF16 |16|71,90|37|
| Escalar fijo |4,126 estimados|460,93|30|
| Variable sin corrección |2,413 estimados|202.809,34|1|
| Variable con corrección |2,454 estimados|132.372,86|0|
| Archivo mixto |2,985 medidos|25.299,42|8|

Las tres variantes estimadas simulan cuantización por grupos de 128 en memoria. La corrección de rango 48 se ajusta sobre 96 posiciones. El estudio aislado del primer bloque en metrics.json utilizó otro ajuste y 480 posiciones para calibración. Ahí la corrección conjunta baja el error cuadrático un 13,18 % respecto a la local al mismo coste. El efecto aislado no garantiza mantener la calidad final.

El archivo mixto asigna a cada conjunto de 64 grupos 19 grupos de 2 bits, 36 de 3 y 9 de 4. Incluye escalas FP16 e indicadores, con vectores auxiliares en BF16. En Q, K, V, gate y up se evalúan intercambios mediante cuatro proyecciones de activaciones. El tamaño incluye los 30 ficheros .w y mix_manifest.json, sin el contenedor ZIP, código ni tokenizador. Sobre las 21 ventanas posteriores a las primeras 20 hay 34 aciertos de 504 y PPL 28.899,51. Las 144 posiciones comparables forman parte de esas 504. La segunda evaluación desde los archivos verificó las 504 predicciones y reprodujo las pérdidas dentro de la tolerancia de replay.py. El archivo se entrega para diagnóstico. No usarlo para inferencia de producción. Es un formato propio de investigación.

validate.py comprueba la distribución de bits de todos los bloques y la equivalencia del decodificador C++ con una lectura Python en 8 bloques de 8.192 pesos por cada uno de los 30 archivos. Esto comprueba el empaquetado. No valida por sí mismo la lógica del modelo. No se midieron GPU, energía, velocidad de un kernel comprimido ni costes comerciales.

## Reproducción en Linux

Usar un directorio nuevo. Se necesita Python con requirements.txt, g++ con OpenMP y _Float16, curl y soporte HTTP Range para reconstruir desde los modelos originales. La revisión de resultados solo requiere NumPy.

1. Ejecutar `sha256sum -c SHA256SUMS` y `python audit.py` para comprobar los ficheros y recalcular las métricas guardadas.
2. En una copia, ejecutar `bash rebuild70.sh` para regenerar Pythia. Se usa el control histórico incluido como plantilla de índices. Las bibliotecas numéricas y la arquitectura pueden alterar las elecciones de cuantización.
3. Para repetir la inferencia de Qwen desde el archivo guardado, extraer las siete partes en qwen/weights, conservar una copia de las licencias repetidas y ejecutar `cd qwen && bash replay.sh`. Se verifican tamaños y hashes antes de decodificar. No mezclar con cachés de otras ejecuciones. La prueba vuelve a escribir los JSON en la copia.
4. Para reconstruir Qwen desde Hugging Face en otra copia limpia ejecutar `cd qwen && bash regenerate.sh`. Usar espacio suficiente para descargas de decenas de GB, compilación y archivos temporales. El script reúne en una ejecución fases que aquí se hicieron por partes, con reanudación tras presión de memoria. El flujo agregado desde cero no se ha repetido íntegramente. La fase de salida aquí usó streamhead.py en fragmentos. Los repositorios de origen podrían cambiar.

Pesos y transformaciones sujetos a las licencias y avisos adjuntos. Los datos tokenizados históricos se incluyen para reproducibilidad según NOTICE.txt.

## Archivos de Qwen en la biblioteca privada

- [WL26_Qwen_3bit_1de7.zip](https://chatgpt.com/library?file_id=libfile_fde3_f-4f95917efdb881918aabe73442cb3d52_351b526fe74c8191b828a889b2e9461b&account_id=personal)
- [WL26_Qwen_3bit_2de7.zip](https://chatgpt.com/library?file_id=libfile_fde3_f-5f7fac320d248191a4d477a18f122ba9_351b526fe74c8191b828a889b2e9461b&account_id=personal)
- [WL26_Qwen_3bit_3de7.zip](https://chatgpt.com/library?file_id=libfile_fde3_f-c189ac381bd4819194be113925ab02f6_351b526fe74c8191b828a889b2e9461b&account_id=personal)
- [WL26_Qwen_3bit_4de7.zip](https://chatgpt.com/library?file_id=libfile_fde3_f-52ed58117dac8191bc7e7db1831f574a_351b526fe74c8191b828a889b2e9461b&account_id=personal)
- [WL26_Qwen_3bit_5de7.zip](https://chatgpt.com/library?file_id=libfile_fde3_f-d283d648134481919ab077a6bd9d987b_351b526fe74c8191b828a889b2e9461b&account_id=personal)
- [WL26_Qwen_3bit_6de7.zip](https://chatgpt.com/library?file_id=libfile_fde3_f-2e2389b4019c8191a781e5d0ad44aad9_351b526fe74c8191b828a889b2e9461b&account_id=personal)
- [WL26_Qwen_3bit_7de7.zip](https://chatgpt.com/library?file_id=libfile_fde3_f-5d3720d36b188191ad3cec926b304351_351b526fe74c8191b828a889b2e9461b&account_id=personal)

