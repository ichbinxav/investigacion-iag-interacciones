# WeightLab · Handoff técnico y plan de investigación

**Responsable** Xavier Martínez Contero  
**Última versión ejecutada** WeightLab 27  
**Corte del traspaso** 22 de diciembre de 2026

## Qué estamos construyendo

WeightLab comprime pesos de modelos de lenguaje intentando conservar su comportamiento. Interacciones aporta el principio de asignar información y esfuerzo donde cambian el resultado. En WeightLab eso significa decidir qué filas, grupos y capas necesitan más precisión examinando activaciones, errores conjuntos y su efecto en las predicciones. La rama de tokens, memoria y caché de Interacciones AI queda documentada en los archivos históricos vinculados. Sus ahorros se evalúan por separado de la compresión de pesos.

El objetivo técnico es un **7B completo desde pesos originales BF16 o FP16, en torno a 3 bits efectivos físicos y con menos de un 2 % de aumento de perplejidad frente a un control fuerte de 4 bits**, manteniendo también el comportamiento por tarea. A largo plazo se quiere llegar a 2,5 bits con la misma calidad. Los escalones orientativos son 3 bits con <2 %, 2,75 con <3 % y 2,5 con <5 %. La compresión adaptativa por consulta puede seguir como rama aparte. Distinguir bytes almacenados, bytes residentes y precisión activa por consulta.

## Qué funciona hoy

Resultados pareados en Qwen2.5-7B-Instruct, 7.615.616.512 parámetros, 28 bloques, 144 predicciones reservadas repartidas en seis ventanas. Las otras 96 posiciones se usaron para calibración. Las cifras disponibles corresponden a predicción del siguiente token en CPU. El conjunto histórico ya se usó en iteraciones anteriores.

| Configuración | Bits efectivos | Perplejidad ↓ | Aciertos de 144 |
|---|---:|---:|---:|
| Original BF16 | 16,000 | 71,90 | 37 |
| GPTQ Int4 oficial | 5,857 | 76,89 | 36 |
| AWQ oficial | 5,852 | 93,88 | 35 |
| GPTQ oficial + salida WeightLab calibrada para GPTQ | 5,096 | 77,45 | 36 |
| WeightLab 26, Qwen mixto archivado | 2,985 | 25.299,42 | 8 |
| WeightLab 27 E8 y salida escalar de 3 bits | 2,828 | 227,08 | 24 |
| WeightLab 27 E8 y salida exportada de 5,125 bits | 2,971 | 102,49 | 37 |
| WeightLab 27 E8, cinco bloques protegidos y salida exportada | 3,402 | 82,24 | 33 |

- **Ganancia más defendible hoy.** Sustituir solo la proyección final de GPTQ por el archivo de WeightLab reduce **723.805.616 bytes de pesos**, aproximadamente **12,98 %**, con **+0,72 % de perplejidad** y todos sus 36 aciertos conservados en el ensayo. La salida exportada ocupa **366.189.136 bytes** y se volvió a leer para verificar predicciones y pérdidas. La configuración se eligió entre varias tras examinar la evaluación. Falta réplica independiente.
- **Salida para el cuerpo BF16.** El segundo archivo ocupa **349.157.968 bytes**, aproximadamente **5,125 bits por peso de la salida**. En el cuerpo BF16 mantiene sus 37 aciertos y obtiene 71,86 de perplejidad. Ese recorte es del 68 % de la capa y del 4,86 % del modelo BF16 completo. Aplicado directamente a GPTQ pierde un acierto. La versión calibrada específicamente para GPTQ consigue cero pérdidas observadas con una salida ligeramente mayor.
- **Rama de 3 bits.** El valor 2,971 es un presupuesto obtenido de los bytes E8 codificados y decodificados por matriz, el archivo real de la salida y el cálculo de las demás partes escalares. El modelo completo de WeightLab 27 a 2,971 no se exportó como un único archivo. Empata los aciertos totales de BF16, con cinco perdidos y otros cinco ganados. Frente a GPTQ su perplejidad es un 33,3 % mayor.
- **Auditoría.** Se contrastaron los bloques 0, 26 y 27 con Transformers 4.46.3. La diferencia relativa en norma L2 quedó por debajo de 5,5 × 10⁻⁶. El evaluador común en FP32 ejecutó los checkpoints oficiales GPTQ y AWQ completos. Los checkpoints llamados Int4 conservan las dos matrices de vocabulario a 16 bits, por eso su tamaño efectivo total es cercano a 5,85.
- **Pendiente.** Calidad en tareas reales y textos externos, comparación al mismo tamaño con IQ3 y QTIP, VRAM, rapidez en GPU, energía, ahorro neto, novedad y patentabilidad. Los experimentos de CPU acreditan bytes y calidad en el protocolo, con alcance limitado.

## Qué aprendimos y qué conservar

| Familia | Evidencia y uso |
|---|---|
| WL1–12 y Órbitas | Diccionarios, codificación entrópica, protección selectiva, reparto de bits, correcciones de bajo rango e importancia por gradientes/Fisher. El índice enlaza los archivos originales. |
| WL13–18 | Direcciones importantes, corrección multicapa, rotaciones y trabajo desde BF16. WL13 tuvo experimentos parciales sobre la salida. |
| WL19–22 | Hadamard, trellis y refinamiento de códec. WL20 prueba sensibilidad y destilación KL. WL21 redujo error del codificador al mismo tamaño. WL22 propone la integración y campañas Leonardo. |
| WL23–25 | Asignación por interacciones y residuos. WL25 histórico logró 2,494 bits y +6,20 % en Pythia frente a su control anterior. La recomposición conjunta ensayada empeoró a +30,38 %. El control más fuerte de WL26 cambia la comparación del método histórico. |
| WL26 | Pythia-70M completo comprimido a 3,483 bits obtuvo +1,53 % en la evaluación histórica y +1,46 % en una muestra externa larga frente a un control interno de 3,983 bits. A 3 bits el deterioro rondó 4–5 %. En Qwen, la corrección conjunta mejoró un bloque, pero la primera cuantización mixta de 2,985 bits falló en el modelo completo. |
| WL27 | Auditoría del evaluador, E8 para el Qwen completo, sensibilidad por bloques y salida empacada con precisión por fila. Es el punto de partida principal. |

Los cinco bloques más sensibles según la perturbación local y las ventanas de calibración fueron 26, 27, 1, 3 y 0. La protección a 5 bits redujo perplejidad al combinarse con la salida comprimida, con el coste de más bits y menos aciertos en la muestra. Evalúa el efecto final y conserva el control escalar. Las mejoras en error local o número de predicciones correctas pueden coexistir con una perplejidad peor.

## Cómo recuperar y reproducir

1. Ejecuta `python3 recuperar.py` desde el traspaso. Los comandos del evaluador se lanzan desde `trabajo/WL27`. `python verify.py` recomputa métricas guardadas usando NumPy y verifica alineación. Esta verificación es más rápida que repetir la inferencia.
2. En Linux, `bash reproduce.sh audit` compara tres capas con PyTorch CPU 2.6.0 y Transformers 4.46.3. El código de investigación también requiere NumPy, SciPy, g++ con OpenMP y _Float16. Revisa la toolchain de macOS antes de compilar. El archivado separa las licencias y evita guardar credenciales o cachés.
3. `bash reproduce.sh bf16`, `bash reproduce.sh GPTQ-Int4` y `bash reproduce.sh AWQ` repiten los recorridos completos. `WL27_CACHE` controla el directorio de descargas por rangos. Se guardan checkpoints por capa. Evita ejecutar varios procesos que escriban los mismos checkpoints o archivos temporales. Descargas y evaluadores pueden consumir varias decenas de GB de tráfico y espacio.
4. `bash reproduce.sh head-opt`, `bash reproduce.sh hybrid-opt`, `bash reproduce.sh export` y `bash reproduce.sh export-gptq` cubren selección, calibración y exportación. Los estados de `reanudacion/` permiten reutilizar los cuerpos ya ejecutados. Para reevaluar con los archivos de salida, descomprime los ZIP separados. Los scripts de exportación/evaluación incluyen rutas históricas `/mnt/data/WL27_Qwen_Head_5bit.bin` y `/mnt/data/WL27_Qwen_GPTQ_Head.bin`. Cambia esas rutas en tu copia si tu equipo no usa `/mnt/data`.
5. Para repetir el modelo mixto de WL26 se necesitan las siete partes de sus pesos, el manifiesto del ZIP WL26 y su decodificador. No necesitas ese modelo para comprobar los resultados de WL27.

## Qué ejecutar a continuación

### A. Réplica independiente del híbrido GPTQ

Congela el archivo exportado de 366.189.136 bytes. Fija por adelantado el split, el modelo exacto y el comparador. Usa textos nuevos y suficientes predicciones agrupadas por documento, añade al menos una tarea de comprensión y una de generación o razonamiento. Ejecuta con el mismo tokenizer, longitud de contexto y precisión de cómputo. Cuenta pérdidas y ganancias por ejemplo, perplejidad y un intervalo pareado por documento. Predefine qué caída en tareas y qué aumento de PPL son tolerables. El tamaño de 13 % se mide en pesos. Mide pico de VRAM, tokens por segundo, latencia y coste del decodificador para saber cuánto se traduce a inferencia.

### B. Comparación fuerte a unos 3 bits efectivos

Usa el mismo Qwen y el mismo conjunto para BF16, GPTQ, AWQ y llama.cpp con GGUF IQ3_XXS, IQ3_XS o el candidato de tamaño más cercano. Incluye escalas, tablas, índices, correcciones y ambos vocabularios en el tamaño. Reporta tamaños físicos y calidad en una frontera de Pareto. Separa la evaluación del códec usando un evaluador común de la medición del producto con los mejores kernels de cada método. Si hay un QTIP compatible con el mismo modelo, intégralo. En caso contrario, usa un modelo base compartido para una comparación separada y etiqueta cualquier control interno inspirado en trellis. Usa las cifras publicadas con otros protocolos solo para elegir comparadores.

Con el banco histórico, **78,43** es el máximo de perplejidad para quedar dentro del +2 % de GPTQ y **76,89** para igualarlo. Frente a BF16, el umbral +2 % es **73,34**. Los valores absolutos se recalculan con las nuevas muestras. El umbral para ganar a IQ3 se determinará al medirlo a igualdad de tamaño.

### C. Optimización de WeightLab

- Parte de los originales. Abla metódicamente rotación Hadamard, E8 con propagación de error, trellis, sensibilidad tipo Fisher, asignación de bits, destilación KL y residuos de bajo rango. Pruébalos individualmente y combina solo los que aporten una mejora a mismo tamaño.
- Usa la pérdida lingüística y KL en calibración como objetivo de asignación. Amplía la calibración a dominios variados. Separa las decisiones por grupo de la elección de qué bloques proteger. Compara protección de los extremos, asignación por sensibilidad y compensación intercapas con un presupuesto exacto de bytes.
- Explora la frontera desde el mejor punto reproducible de 3,5 hacia 3,25, 3,0 y 2,75 bits. Conserva todos los resultados adversos. Al acercarte al objetivo, exporta y vuelve a leer un archivo completo que incluya las tablas y correcciones.
- Documenta versión de código y modelos, hardware, memoria, semillas, hashes, tiempos y alternativas. Conserva los históricos. El siguiente experimento puede llamarse **WeightLab 28**.

## Qué haría falta para una afirmación comercial

La promesa inmediata a verificar es una capa de salida físicamente más pequeña para un checkpoint desplegable existente. El valor requiere calidad preservada en datos externos y ahorro de memoria o coste del servicio medido. La hipótesis de plataforma incluye compresión del modelo completo y la optimización de contexto de Interacciones, medida cada una por separado y luego conjuntamente. El 13 % de pesos no es un 13 % demostrado de VRAM, precio, energía o velocidad. Antes de divulgar una posible invención, documenta las diferencias y realiza la revisión de antecedentes correspondiente.
