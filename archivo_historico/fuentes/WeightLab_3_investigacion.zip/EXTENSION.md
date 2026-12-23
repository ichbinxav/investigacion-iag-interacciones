# Cuánto se puede ahorrar si se relaja la tasa

En 160M, con el núcleo GPTQ de 4 bits intacto y un límite de 3,35 bits por peso para toda la red, se obtiene un archivo de 67.965.835 bytes frente a 77.184.505 bytes de la referencia completa. El ahorro es del 11,94 %. Los datos de la segunda muestra se habían usado para otros controles, pero no para elegir los niveles de esta variante. No hay un conjunto externo de confirmación independiente.

| Muestra | Objetivos | PPL g4 | PPL 3,35 | Aumento | IC bootstrap 95 % |
|---|---:|---:|---:|---:|---:|
| Test A | 3.072 | 74,65 | 75,67 | 1,36 % | 0,26 a 2,54 % |
| Test B | 3.072 | 69,72 | 71,46 | 2,50 % | 0,99 a 4,08 % |
| A + B | 6.144 | 72,14 | 73,53 | 1,93 % | 0,99 a 2,94 % |

La PPL combinada se calcula exponenciando la pérdida media de todos los objetivos. El límite de 2 % se cumple en la estimación puntual conjunta y se supera en la segunda muestra. El límite de 2,5 bits se incumple en ambas. Haría falta comparar con más cuantizadores, modelos de otras familias y corpus nuevos antes de hablar de equivalencia de calidad.

La diferencia entre 3,35 y 2,5 bits importa. Para 160M implica pasar de 67.965.835 bytes a un máximo de 50.725.920. Las dos mejores variantes probadas a esos presupuestos difieren en más de 30 puntos de perplejidad en A. No se demostró que esa distancia sea irreducible.

El modelo de 3,35 bits se puede reconstruir a partir de los datos originales con pack.py y budget.py. Los tres archivos del paquete de pesos corresponden exclusivamente a tasas ≤ 2,5. Los resultados completos están en RESULTADOS.md y pareados.txt.

## Límite condicionado por el tamaño del núcleo

Sea N el número de pesos originales y C la suma de bytes ya codificados del núcleo, sin las dos tablas ni el índice global. Mantener el núcleo intacto en este formato impone bits/peso ≥ 8C/N porque cada componente adicional ocupa un número no negativo de bytes. Es una cota por contabilidad, no un límite universal de información.

| Modelo | Tope total de bytes a 2,5 | Núcleo g4 | Núcleo nf |
|---|---:|---:|---:|
| 70M | 22.008.320 | 8.814.591 | 9.240.366 |
| 160M | 50.725.920 | 39.638.110 | 41.550.748 |
| 410M | 126.666.880 | 141.121.176 | 147.805.200 |

En 410M hacen falta al menos 21.138.320 bytes de reducción sobre el núcleo de la mejor referencia local NF4 incluso suponiendo tablas e índice gratuitos. El resultado orienta el siguiente experimento hacia la compresión conjunta de las transformaciones internas con calibración de salidas de capas y más datos. No permite atribuir a la escala el cambio de calidad por sí solo, dado que también se modificaron el reparto de precisión, la división de la Hessiana y el volumen de calibración.

En las otras dos redes probé también un presupuesto intermedio. En 70M a 3,099 bits se obtuvo +2,11 % de perplejidad frente a g4 y en 410M a 3,650 bits +2,06 % frente a nf. Solo se evaluó la muestra A en esos dos puntos. Las tasas no se deben interpretar como mínimos demostrados.
