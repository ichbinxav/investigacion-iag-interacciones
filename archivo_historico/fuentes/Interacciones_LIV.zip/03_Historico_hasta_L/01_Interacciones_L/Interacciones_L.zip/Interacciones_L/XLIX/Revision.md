# Revisión preliminar y uso industrial

| Candidato | Tecnología anterior identificada | Decisión |
|---|---|---|
| C23 y la cota de rango | [Full spark frames](https://borisalexeev.com/pdf/spark.pdf), códigos de máxima distancia y matrices de Cauchy | Usar como referencia. No reivindicar la matriz ni el argumento de rango |
| Q56 y B86 | [Diseños basados en códigos](https://ieeexplore.ieee.org/document/6283601/), [adquisición codificada de señales enteras con cuantización](https://arxiv.org/abs/1601.06899) | Comparar en detalle la realización física del producto modular, las hipótesis de amplitud y la tolerancia a filas defectuosas. El parentesco científico es fuerte |
| Validación aleatoria | Anticoncentración elemental por condicionamiento y cola binomial | No hay base para atribuir novedad a la demostración elemental |
| Priorización en gran escala | Asignación separable de recursos con retornos decrecientes | Usar como componente de software |
| Detección espectral | [Comparaciones publicadas en ABU](https://www.cs.memphis.edu/~lanwang/paper/SPIE2024_unsupervised_HS_AD.pdf) | Comparar con modelos especializados en condiciones iguales antes de afirmar superioridad |
| Controlador de adquisición | [US20060029279A1](https://patents.google.com/patent/US20060029279A1/en), [WO2022235246A2](https://patents.google.com/patent/WO2022235246A2/en), [US20110107164A1](https://patents.google.com/patent/US20110107164A1/en) | Antecedentes temáticos. No se ha hecho un análisis jurídico de cada reivindicación, familia y territorio |

La guía [OEP G-II 3.3](https://www.epo.org/en/legal/guidelines-epc/2026/g_ii_3_3.html) distingue los métodos abstractos de sus contribuciones técnicas. La revisión no es exhaustiva, no establece libertad de operación y no permite concluir que haya una solicitud justificable. No se ha divulgado ni enviado el trabajo a terceros para revisión.

## Hipótesis para un artículo

Estudiar la frontera de detección bajo pesos físicamente realizables, cuantización de los cambios y fallos de lectura. Para atribuir una contribución original se necesita comparar con códigos concatenados, sensores de sumas cuantizadas y diagnóstico de fallos, y mejorar la brecha 23–56 con pruebas o una construcción específica para un sensor. Una revisión externa debería intentar romper la independencia de la referencia, verificar el paso discreto y comprobar la saturación. Se ha empleado IA para generar, ejecutar y revisar los programas y redactar los argumentos. No hay revisión humana externa.

## Piloto propuesto

Un banco de sumas digitales programables con referencia repetible permite validar primero la lógica. Antes de usar una cámara, registrar la precisión por nivel de peso, respuesta a patrones densos, no linealidad, estabilidad de la referencia y saturación. Medir ciclos por producto escalar, fotones, energía, latencia y tasa de falsos negativos sobre cambios ocultos al operador. Contabilizar las recalibraciones. El coste máximo admisible por lectura ponderada para Q56 frente a 256 lecturas unitarias sería 256/56 veces el coste individual si el resto fuera idéntico. Frente a 128 sería 128/56. Son umbrales de equilibrio con prestaciones equiparables, no ahorros realizados.
