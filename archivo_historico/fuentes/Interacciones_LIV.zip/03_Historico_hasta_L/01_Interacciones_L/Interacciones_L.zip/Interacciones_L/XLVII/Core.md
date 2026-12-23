# Interacciones Core · elegir y certificar una lectura

| Afirmación | Estado |
|---|---|
| Separación óptima entre cambios opuestos para una sola lectura no negativa | Demostración elemental bajo los supuestos siguientes |
| Mejor reducción lineal de error en un paso | Resultado clásico aplicado |
| Mejor secuencia universal, novedad científica, patente y viabilidad física | No demostradas |

## 1. Qué parte de la decisión se puede resolver exactamente

Supongamos que ya conocemos las sumas de varias celdas disjuntas de tamaños n₁,…,nₖ. Una celda es un conjunto de posiciones, no necesariamente píxeles. Queremos detectar si algo cambió respecto a una referencia conocida. Los cambios más difíciles entre los que afectan a dos posiciones son +A y −A dentro de la misma celda. Sus sumas se anulan. Permitimos una sola lectura adicional, con pesos no negativos que suman uno. Exigimos la mayor señal mínima posible por unidad de amplitud, entre todas las parejas que pueden anularse. Suponemos que existe al menos una celda de tamaño dos o más.

**Proposición.** El margen máximo es 1/D, con D = Σⱼ nⱼ(nⱼ−1)/2.

**Prueba.** Ordenemos los pesos de cada celda. Si el margen es d, el primero vale al menos cero, el segundo al menos d y el último al menos (nⱼ−1)d. Sumando en todas las celdas se obtiene 1 ≥ dD. Asignar en cada celda los pesos 0,1,…,nⱼ−1 divididos por D alcanza la igualdad. Toda solución óptima debe saturar cada una de las desigualdades. Por tanto, todas las soluciones son permutaciones internas de esos pesos. El argumento requiere libertad para asignarlos a cada posición. No cubre pesos negativos, restricciones ópticas adicionales ni costes que varíen con la máscara.

**Qué aporta al diseño.** Aprender el orden interno puede mejorar la reconstrucción sin empeorar el margen. Si usamos como aproximación al beneficio la correlación con una dirección conocida, ordenar en el mismo sentido es óptimo por el intercambio de parejas desordenadas. Eso no resuelve el criterio general de riesgo.

Para XLVII se usan ocho grupos de 16 y cuatro de 4. D = 984. El canal medido íntegramente ya detecta sus cambios directamente. En presencia de hasta dos cambios cualesquiera en el cubo, si las lecturas básicas no cambian, ambos tienen la misma amplitud y signo contrario dentro del mismo grupo. Por la proposición la lectura adicional cambia. Tres cambios (1,−2,1) sobre rangos sucesivos dan un contraejemplo. Detectar cambios no significa reconstruirlos.

**Ruido.** Si cada lectura adicional tiene error absoluto ≤ e en cada fecha, una variación observada superior a 2e certifica una diferencia. Se garantiza detectar un par equilibrado cuando |A| > 4eD. Para amplitud 512 hace falta e < 0,13009 aproximadamente. Para dos cambios arbitrariamente pequeños no existe garantía con ruido. Si las condiciones de iluminación o registro cambian, también puede cambiar la referencia.

## 2. Cómo elegir entre los diseños admisibles

Sea r el error de una reconstrucción y C = E[rrᵀ] su segundo momento condicional. Una adquisición a entrega la innovación z = aᵀr + ruido, de media de ruido cero, varianza σ² y ruido incorrelado con el residual. La actualización por bz minimiza el error cuadrático esperado con b = Ca/(aᵀCa+σ²). Se verifica expandiendo E||r−bz||² y completando el cuadrado en b. La reducción esperada de error es ||Ca||²/(aᵀCa+σ²).

En un paso, descartar las medidas incompatibles con el instrumento o el margen y maximizar esa reducción menos λ por el coste total, incluyendo la opción de parar con valor cero. Si la vigilancia es obligatoria, quitar la opción de parar hasta cumplirla. El coste incluye exposición, cálculo, transmisión y tiempo en una unidad común. λ convierte esas unidades en error. Para una secuencia, el valor de las opciones futuras puede cambiar la decisión. No se afirma optimalidad global. Si el error está en un subespacio de suma cero por grupo, se pueden centrar los pesos dentro de cada grupo para el cálculo, manteniendo físicamente los pesos originales.

## 3. Qué ejecutamos

core.py recibe candidatos y un evaluador de incertidumbre. joint.py estima C sobre 512 teselas v0, sin mirar v1 para ajustar los pesos. Se evaluaron 17 órdenes, el natural y las ordenaciones de 16 direcciones principales. El coste simulado es igual y λ vale cero. Los niveles de ruido 0, 0,1, 1 y 10 solo afectan a la puntuación calculada. La evaluación de imagen usa mediciones exactas. Se usa una máscara común por bloque para facilitar la repetición temporal. Cada bloque aporta un escalar adicional. El operador se simula a partir de los residuos, equivalente por linealidad a restar del valor adquirido la proyección de la predicción. Se guardan los pesos físicos y C. La comparación lineal se añadió después de ver la proyección ortogonal. Todo el ensayo conjunto en v1 es exploratorio.

El código permite comparar una actualización lineal con una proyección ortogonal. En condiciones exactas ambas conservan la lectura si el denominador es positivo. Las estadísticas empíricas de C pueden requerir recalibración. La elección de cada medida futura y la calibración en un instrumento no se han automatizado.

## 4. Originalidad y decisión de producto

La adquisición secuencial y el diseño experimental óptimo tienen antecedentes claros. Véanse [Info-Greedy Sensing](https://arxiv.org/abs/1407.0731), [diseño A-óptimo](https://arxiv.org/abs/1308.4084) y [diseño orientado al objetivo](https://doi.org/10.1088/1361-6420/aad210). La prueba de separación es elemental. No atribuirse como invención la suma ponderada, la ordenación, el cálculo de segundo momento ni la actualización lineal. La hipótesis de producto es poder cambiar de reconstructor y conservar el mismo contrato de vigilancia. La prueba comercial debe comparar contra una máscara fija sencilla y un actualizador igual de potente, medir precisión efectiva y confirmar que las ponderaciones espectrales no multiplican las exposiciones.
