# Interacciones XLVIII · vigilancia y detección espectral

| Afirmación | Estado | Evidencia |
|---|---|---|
| Detectar hasta 15 cambios arbitrarios sin ruido en 256 posiciones | Demostrado para las máscaras descritas | Teoria.md y certify.py |
| Cuatro filas defectuosas y hasta siete cambios suficientemente grandes | Garantía suficiente con ruido acotado y referencia | raw.py, raw.csv |
| Mayor AP media con media adquisición espectral | Resultado exploratorio, sin superioridad estadística concluyente | 13 escenas ABU |
| Mejor reconstrucción óptica con garantía | Mejora frente a máscaras iniciales, inferior a Cake Cutting | Glasgow 1215 |
| Ahorro en un instrumento nuevo, coste, energía y patente | No validados | Solo evaluación retrospectiva |

## Ocho vías

### 1 y 2 · cambios simultáneos, ruido y fallos

Una anomalía es aquí un cambio de valor respecto a la misma escena registrada antes. Con 120 proyecciones ideales y 256 variables, toda diferencia con hasta 15 componentes no nulas da alguna respuesta. Se construye una diferencia de 16 componentes invisible. La garantía depende de la matriz. No determina el mínimo universal.

La versión de 128 lecturas incluye nueve mediciones de referencia de flujo total por fecha. raw.csv resume 149.760 pruebas simuladas, con 11.520 sin cambio y 138.240 con cambio. Se detectaron 130.538 cambios y no se observaron falsas alarmas. Los 56.832 cambios dentro de la garantía se detectaron todos. Los 7.702 omitidos tenían amplitud individual 1. Los escenarios repiten fondos y señales entre variantes de fallo y no son observaciones independientes. Se ensayan errores del total, lecturas atascadas y borrado de las respuestas más fuertes. El ensayo complementario noise.csv contiene 55.296 casos de otro protocolo y no se suma al principal.

### 3 · estrategia óptima

En 60 problemas simulados con cinco variables, nueve acciones OR ruidosas, costes de 1 a 3 y presupuesto 6, la política exacta redujo el riesgo esperado medio de 0,7979 a 0,6821 frente al criterio de un paso. Las primeras acciones difieren en 46 casos. La mejora del 14,50 % corresponde a la función de pérdida con coste incluido, sin precios reales.

### 4 · detección con etiquetas reales

En [Airport–Beach–Urban](https://github.com/sxt1996/Airport-Beach-Urban-ABU) se evaluaron 155.000 píxeles y 1.539 positivos anotados en 13 escenas. El presupuesto reducido conserva las bandas de índices impares desde cero, 14.212.500 valores frente a 28.515.000. Es un subconjunto retrospectivo fijo. La tarea es detectar píxeles infrecuentes sin referencia temporal. **El teorema diferencial no certifica este ensayo.**

| Detector | Bandas | AP media | ROC AUC media | Aciertos en 1.550 alertas |
|---|---|---:|---:|---:|
| RX de Spectral Python | Mitad | 0,3683 | 0,9546 | 406 |
| Ledoit-Wolf | Mitad | 0,3808 | 0,9631 | 409 |
| XLVIII inicial | Mitad | 0,3579 | 0,9663 | 340 |
| RX con contraste | Mitad | 0,4309 | 0,9441 | 491 |
| Ledoit-Wolf con contraste | Mitad | 0,4950 | 0,9637 | 543 |
| XLVIII con contraste | Mitad | 0,5066 | 0,9678 | 542 |
| XLVIII con contraste | Todas | 0,4930 | 0,9653 | 522 |

AP es la precisión promedio de la curva precisión-exhaustividad, promediada por escena. Se marcan los píxeles con mayor puntuación hasta el 1 % de cada escena. XLVIII con contraste deja 997 positivos fuera del presupuesto. La alternativa de contexto gana en AUC con 0,9727 usando todas las bandas. No hay un ganador en todas las métricas.

La primera variante combina distancia global robusta con distancia al fondo de un anillo local. Se ajusta la covarianza cuatro veces retirando en cada iteración el 5 % de mayor puntuación respecto al total inicial. La variante posterior resta la media de la puntuación logarítmica en una ventana de 15 × 15. Se aplicó la misma idea a métodos sencillos. Sin etiquetas en el ajuste de cada escena, con exploración de variantes tras resultados parciales. La diferencia de AP frente a Ledoit-Wolf con contraste gana en 8 de 13 escenas. El intervalo bootstrap pareado por escena del 95 % con 10.000 remuestreos es [−0,0575, 0,0823], sin corrección por selección posterior. No hay prueba ciega ni comparación completa con redes recientes.

### 5 · calibración

Sobre los resultados anteriores de EuroSAT, calibrar el percentil por categoría en v0 y evaluar en v1 elevó la cobertura de SeaLake de 55,56 % a 94,44 %. La cobertura global pasó de 94,97 % a 95,15 % y la cota superior media del RMSE de 43,95 a 19,10. La categoría se tomó de la etiqueta real. Solo es utilizable si el tipo de escena ya se conoce. No se calibra la detección de anomalías ni se valida en una nueva muestra independiente.

### 6 · integración

Los experimentos usan operadores matriciales y una interfaz de comparadores que devuelve el nombre y la puntuación por píxel. Las métricas se calculan aparte. Es código de investigación y aún falta una interfaz de adquisición en tiempo real. Los tiempos de scores.csv incluyen inicializaciones y cálculos compartidos, en especial trimRX, por lo que se excluyen del ranking.

### 7 · reproducción óptica física

[Glasgow 1215](https://researchdata.gla.ac.uk/1215/) contiene mediciones de fotones. Se conservaron 120 de 256 patrones, 2.400 de 5.120 lecturas incluyendo pares y repeticiones. Son 99 condiciones del mismo objeto por canal. Se seleccionaron máscaras con 25 condiciones y se reservaron 74 para comparar. Todos usan el mismo filtrado por variación total. El RMSE normalizado medio es menor cuando la reconstrucción es mejor.

| Máscaras | Canal 0 | Canal 1 |
|---|---:|---:|
| Inicial certificable | 0,9849 | 0,8736 |
| Elegida entre 9.600 propuestas certificables | 0,8395 | 0,7006 |
| Cake Cutting | 0,7884 | 0,6297 |
| Todas | 0,7655 | 0,5999 |

Los patrones se usan como filas de Walsh con pares de lecturas complementarias. El modelo de ruido con nueve totales no se validó físicamente aquí. No se realizaron nuevas capturas ni se midió ahorro eléctrico. La coherencia de la selección se comprueba en planar.csv. Los resultados no prueban una ventaja general en reconstrucción.

### 8 · originalidad

La aportación a investigar es la elección entre máscaras con garantía común y su validación por instrumento. La prueba y antecedentes están en Teoria.md. La ventaja de AP frente a un control sencillo resulta insuficiente para afirmar una barrera competitiva. No divulgar como descubrimiento original ni como patente concedida.

## Reproducción

En una copia limpia con Python 3.12 instalar requirements.txt y ejecutar bash repeat.sh. El archivo tree fija la revisión de ABU. Los datos públicos se descargan y verifican con data.sha256. archive contiene resultados de XLVII para recalibración. El entorno original utilizó Spectral Python y PyOD en deps. La instalación normal también es válida. El código de Glasgow deriva del análisis de XLVI. La versión de referencia se identifica en el repositorio de datos. Los programas bench.py, variant.py, extra.py y sus versiones de bandas completas corresponden a comparaciones separadas. Los datos de terceros no se redistribuyen en el ZIP.
