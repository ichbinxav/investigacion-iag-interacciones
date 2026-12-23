# Interacciones XLVI · ¿Cuándo basta la mitad de datos espectrales?

| Afirmación | Resultado | Estado |
|---|---|---|
| Mitad de valores, misma calidad o mejor en dos métricas | 2.344 de 2.713 frente a medias, 896 frente a bicúbica, 0 frente a red completa | Simulación sobre imágenes reales |
| Superar a AdaHSI con menos de la mitad de valores | Sí en una escena exploratoria | Falta réplica externa |
| Reducir lecturas registradas por un instrumento | Resultado favorable con filtrado clásico en parte del ensayo de Glasgow | Reanálisis retrospectivo |
| Mitad de exposiciones, de energía o de euros en producción | Sin evidencia | Requiere instrumento y costes |
| Ocho proyectos reproducidos íntegramente o patente confirmada | Pendientes | Véanse los límites al final |

## Prueba principal · Sentinel-2

Se ajustaron dos redes de la misma arquitectura durante siete épocas sobre 3.776 teselas de EuroSAT MS. Se evaluaron nueve alternativas en las 2.713 teselas de prueba de 64 × 64. No se repiten nombres ni imágenes idénticas entre conjuntos. Puede haber correlación geográfica. Las teselas multiespectrales no equivalen a otras tantas campañas de adquisición independientes. Datos de [EuroSAT](https://doi.org/10.5281/zenodo.7711810). El protocolo interno, su adenda y los hashes constan en XLVI. No hubo prerregistro externo.

En diez bandas ajenas al RGB, el control usa 256 medias de 4 × 4 por banda. XLVI alterna rectángulos de 4 × 8 y 8 × 4 entre bandas. Una red estima el detalle y una corrección obliga a respetar las medias medidas. La versión estricta también promedia pares de píxeles de la guía y la interpola. Se evalúan las diez bandas objetivo. Mejor o igual exige que no aumente ni el error cuadrático medio en raíz (RMSE, unidades del archivo) ni el ángulo espectral medio (SAM, grados) en la misma tesela. No se concede tolerancia.

| Reconstrucción | Valores espectrales + guía disponibles | RMSE medio ↓ | SAM medio ↓ | Teselas donde XLVI estricto iguala o mejora ambas |
|---|---:|---:|---:|---:|
| Medias constantes | 2.560 + 12.288 | 121,85 | 1,922 | 2.344 |
| Bicúbica corregida | 2.560 + 12.288 | 83,87 | 1,555 | 896 |
| Inyección lineal de detalle | 2.560 + 12.288 | 134,71 | 2,153 | 2.523 |
| Red completa | 2.560 + 12.288 | 55,59 | 1,183 | 0 |
| XLVI con RGB completo | 1.280 + 12.288 | 72,32 | 1,548 | — |
| XLVI estricto | 1.280 + 6.144 | 77,31 | 1,632 | — |

Las medias y la bicúbica ignoran la guía. El 50 % total compara presupuestos con la guía disponible en ambos sistemas. Si el competidor solo adquiere las 2.560 medias, 7.424 valores cuestan más en número de escalares. Si el RGB ya está disponible, el contraste principal con RGB completo reduce a la mitad los valores espectrales y gana en RMSE en 2.553 teselas frente a medias, en ambas métricas en 2.369 y frente a bicúbica en ambas en 1.503. Contando la guía completa la reducción total es solo del 8,62 %.

El ensayo estricto empeora respecto a la red completa un 39,08 % en RMSE y un 37,92 % en ángulo. Su reconstrucción acumuló 8,34 s frente a 7,06 s de la red completa, excluyendo carga y evaluación, en una pasada CPU. El proceso alcanzó 1.017.932 KiB de memoria residente. No se midió latencia de cámara. Las diferencias entre redes mezclan cambio de máscara, presupuesto y entrenamiento. No permiten atribuir causalidad a la alternancia por sí sola.

## Escena hiperespectral AdaHSI

En patch_9 de 120 × 120 y 162 bandas se reutilizaron las asignaciones de los autores de XLV. Se comparó una partición común con dos particiones distintas alternadas por banda, difusión guiada y reproyección. Se exploraron varios tamaños sobre la misma escena.

| Método | Regiones por banda | RMSE ↓ | SAM ↓ |
|---|---:|---:|---:|
| AdaHSI | 378 | 0,021109 | 7,039 |
| XLVI común | 189 | 0,019276 | 7,072 |
| XLVI alternado | 189 | 0,017732 | 6,688 |
| XLVI alternado | 144 | 0,018246 | 6,999 |
| XLVI alternado | 378 | 0,017055 | 6,324 |

Con 14.400 valores grises, 144 regiones bajan el total de 75.636 a 37.728. En un espectrómetro que registra todas las bandas juntas, alternar particiones puede exigir dos series de máscaras. Debe contarse el número real de exposiciones y la luz que recibe cada canal.

Una garantía universal de reconstrucción exacta es imposible aquí. En dos píxeles de una misma región de una banda objetivo se puede sumar y restar la misma cantidad pequeña conservando la guía, el resto de bandas y todas las medias. Las dos escenas producen la misma entrada. Por desigualdad triangular, para al menos una el error euclídeo es como mínimo la mitad de su distancia. La consistencia de las medias no garantiza detectar una anomalía local.

## Mediciones físicas archivadas

[Glasgow 1215](https://researchdata.gla.ac.uk/1215/). Un objeto, 99 condiciones de ruido por canal, 5.120 lecturas frente a 2.560. RMSE normalizado medio.

| Canal | Original | Mitad simple | Mitad con variación total | Completo con variación total | Mitad adaptativa propia |
|---|---:|---:|---:|---:|---:|
| 0 | 0,8626 | 0,9168 | 0,8166 | 0,7624 | 0,8839 |
| 1 | 0,7262 | 0,8060 | 0,6583 | 0,5983 | 0,7685 |

Con media adquisición y variación total se mejora al original en 76 y 90 condiciones respectivamente. El filtrado es clásico y se exploró después de evaluar la política propia, que pierde en media. Con filtrado en ambos presupuestos gana el completo.

[Glasgow 1133](https://researchdata.gla.ac.uk/1133/). Se reprodujeron cuatro reconstrucciones con correlación superior a 0,999999. La referencia contenía lecturas de A. Para comparar se excluyeron esas 35 filas y quedaron 162. Con 17 repeticiones y variación total frente a 35 originales solo mejora C, de 0,17839 a 0,16030. Usar cleanGT.log para esta conclusión.

SECOM. De 471 muestras temporales de prueba, 26 tenían fallos. Tanto 295 como 590 variables detectaron solo tres en las 47 alertas prioritarias. Descartar este selector para inspección crítica.

## Estado de los ocho proyectos

| Proyecto | Evidencia y límite |
|---|---|
| Google Group Testing | XLV, ocho pruebas adaptadas y comparación en datos eléctricos. Una regla fija ganó a ambas |
| MIT Rateless IBLT | XLV, ejecución y 15 instantáneas de Ethereum sin victoria demostrada |
| UJI | Descarga de Zenodo 18412991 bloqueada por HTTP 403 |
| Compressed Perturb-seq | Solo matrices sintéticas en XLV. Sin validación experimental |
| Compressed Phenotypic Screening | Solo matrices sintéticas en XLV. Sin validación experimental |
| Sparse Hadamard | Adaptación parcial en XLV. Falta réplica original en MATLAB |
| CertainSync | XLVI, 60 pruebas Go del criterio de terminación con EGH y OLS, universo 256. No prueban superioridad ni cubren la variante pendiente de XLV |
| AdaHSI | XLV y XLVI, una escena con asignaciones del modelo publicado |

Otros recursos. Se obtuvo código de Technion. Los datos de Technion y microscopía de Zenodo 4774776 y 18325335 devolvieron 403. No se ejecutaron los demás casos sugeridos como PLOS, WM-811K o SWaT.

## Decisión

La siguiente prueba útil es una cámara con máscaras programables por banda. Comparar a igual duración y fotones, con el mismo reconstructor robusto en ambos brazos, registrando defectos locales y saturación. No hay base para prometer un ahorro monetario. Revisar la nota de propiedad industrial antes de divulgar.

Dentro del ZIP, XLVI/README.md describe cómo repetir los ensayos, XLVI/Patentes.md documenta antecedentes, XLVI/test_results.csv contiene 24.417 filas y XLVI/summary.log las comparaciones. XLV.md y XLIV.md conservan los resultados históricos. Los datos originales se descargan por separado.
