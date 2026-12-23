# WeightLab 25 · Resultados

La meta de 2,5 bits con un aumento de perplejidad inferior al 2 % frente a un control fuerte de cuatro bits sigue abierta. Los dos bancos miden magnitudes distintas y no se combinan.

## Qwen2.5-7B-Instruct · solo 1.024 filas de salida

Se evaluaron 504 posiciones sobre activaciones guardadas. Se usan las mismas filas y posiciones para todos los métodos. Una reducción positiva indica menor error frente a 16 patrones y escalas recortadas. El MSE es error cuadrático medio de puntuaciones. La KL compara distribuciones restringidas. Top-1 es coincidencia con el máximo BF16 dentro de estas filas.

| Patrones y ajuste | Bits por peso | MSE | Reducción | KL | Top-1 /504 |
|---|---:|---:|---:|---:|---:|
| 16 inicial | 2.49920 | 0.155599 | 0.00% | 0.07832 | 354 |
| 16 log | 2.49920 | 0.158615 | -1.94% | 0.07906 | 351 |
| 32 inicial | 2.49920 | 0.150533 | 3.26% | 0.07557 | 341 |
| 32 log | 2.49920 | 0.153589 | 1.29% | 0.07613 | 338 |
| 64 inicial | 2.49920 | 0.149965 | 3.62% | 0.07774 | 339 |
| 64 log | 2.49920 | 0.151817 | 2.43% | 0.07819 | 339 |
| 128 inicial | 2.49920 | 0.155211 | 0.25% | 0.07739 | 343 |
| 128 log | 2.49920 | 0.149201 | 4.11% | 0.07559 | 350 |
| 256 inicial | 2.49920 | 0.199604 | -28.28% | 0.08551 | 349 |
| 256 log | 2.49920 | 0.149802 | 3.73% | 0.07465 | 346 |
| Fijo 2 bits | 2.13536 | 0.379486 | -143.89% | 0.18450 | 282 |
| Fijo 3 bits | 3.13536 | 0.097587 | 37.28% | 0.04708 | 386 |
| Fijo 4 bits | 4.13536 | 0.024798 | 84.06% | 0.01201 | 435 |

El menor MSE mixto corresponde a 128_log. Su reducción es del 4.11% con intervalo descriptivo de 2.77% a 5.34%. Gana en 18 de 21 ventanas. Al excluir la ventana con solapamiento, la reducción queda en 4.07%. Frente al control de 16 gana 73 coincidencias y pierde 77. El máximo de coincidencias mixtas corresponde a 16_swap0.5 con 354. La búsqueda y las mediciones son exploratorias, la selección se hace entre resultados observados.

## Pythia-70M · modelo completo

| Variante | Bits físicos por peso | Perplejidad | Frente a safe |
|---|---:|---:|---:|
| Control local safe | 3,92072 | 114,856 | Referencia |
| Histórico negative | 2,49397 | 121,978 | +6,20 % |
| Histórico más sesgo de salida | 2,49969 | 121,927 | +6,16 % |
| Histórico más ajuste de estados | 2,49956 | 122,181 | +6,38 % |
| Recodificación simple plain | 2,29096 | 190,664 | +66,00 % aprox. |
| Recodificación corregida joint | 2,49196 | 149,752 | +30,38 % |
| Joint más ajuste de estados | 2,49754 | 148,530 | +29,32 % |

Se evaluaron 8.064 predicciones en 63 ventanas. La corrección de rango 18 mejora plain en las 63 ventanas, reduce un 21,46 % la perplejidad y cuesta 1.769.470 bytes adicionales incluyendo la variación de índice. Recupera 351 aciertos y pierde 186 respecto a plain. Frente al histórico negative pierde en las 63 ventanas de perplejidad, gana 154 aciertos y pierde 341. Al excluir dos ventanas por solapamiento se mantiene el orden de los controles y variantes principales. La transformación final de rango 24 mejora joint otro 0,82 % pero no resuelve el deterioro.

El sesgo de salida histórico se eligió en desarrollo. Reduce la perplejidad de prueba un 0,041 %, con intervalo descriptivo para el cambio de −0,469 % a +0,378 %. Solo gana 30 ventanas. No hay evidencia sólida para añadir esa complejidad. Para acercarse al objetivo la perplejidad debería bajar de 117,153 en este banco. Hold ya fue empleado en estudios anteriores y se necesitaría una réplica nueva.

## Decisión

Mantener el histórico como referencia de tamaño reducido y evitar recomprimir pesos previamente deteriorados como ruta principal. Validar desde BF16 en un conjunto nuevo, congelar las variantes antes de abrir la prueba y comparar a igual tamaño. No se ha ejecutado Qwen completo, ni medido consumo eléctrico, rendimiento en GPU o ventaja frente a un sistema externo. Los tiempos locales se obtuvieron con actividades concurrentes y se incluyen solo para trazabilidad.
