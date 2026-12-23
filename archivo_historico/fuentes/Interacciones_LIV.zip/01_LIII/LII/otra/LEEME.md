# LII · Derivación de etiquetas por mayoría con un presupuesto histórico

| Hallazgo | Alcance |
|---|---|
| 12.620 votos registrados, 1.262 decisiones | Dos colecciones reales de Snow et al. (2008) |
| 0 cambios frente a la mayoría de diez | Certificado por tarea, con desempate idéntico. Regla estándar |
| 9.139,93 votos esperados en orden aleatorio uniforme | Cálculo exacto sobre los votos históricos y desempates fijados |
| 6,09 USD evitables de 21,86 USD, un 27,87 % | Escenario bruto con pago proporcional hipotético. Ninguna factura ahorrada |

## Fuentes

La [tabla 3 de Snow et al.](https://ai.stanford.edu/~ang/papers/emnlp08-MechanicalTurk.pdf) documenta 8 USD en 8.000 etiquetas de inferencia textual y 13,86 USD en 4.620 etiquetas de orden temporal. Se usa esta tabla y la descripción de 800 pares, aunque la misma sección contiene una frase que indica 100. El protocolo preliminar contiene una errata al llamarla tabla 1. Los [cuadernos de CrowdTruth](https://github.com/CrowdTruth/CrowdTruth-core/tree/1330d5d275b01d93618513ca0956a0b559dd94a2/tutorial/notebooks) atribuyen [ambos conjuntos](https://github.com/CrowdTruth/CrowdTruth-core/tree/1330d5d275b01d93618513ca0956a0b559dd94a2/tutorial/data) a esos experimentos. Cada elemento de la copia tiene diez respuestas, sin exclusiones. Ningún texto individual, identidad ni valoración individual se incluye en el paquete.

## Garantía

En cada tarea se fija una moneda de desempate antes de leer los votos. Si se han contado s unos tras t respuestas, el total final está entre s y s+10−t. Al coincidir las decisiones de los extremos, por monotonía la decisión queda fijada. En caso contrario, dos continuaciones admitidas producen decisiones diferentes y toda regla exacta con ese mismo orden y sin información extra debe continuar. Si se requiere reconocer los empates como tercera categoría, la progresión sigue siendo monótona en orden negativo, empate, positivo. Se verificaron las 1.024 secuencias binarias para las tres reglas. La etiqueta de referencia experta nunca interviene en la decisión. La mayoría coincide con ella en 717 de 800 y 430 de 462 tareas, tanto antes como después de parar.

El script exact.py añade un control matemático posterior al protocolo. En orden aleatorio uniforme, si hay w votos para la opción ganadora se necesita su voto número r, donde r es 5 si gana el desempate y 6 en otro caso. La media del índice de ese voto es 11r/(w+1). Los 10−w votos contrarios se reparten entre w+1 huecos intercambiables y se consumen r huecos y r votos favorables. Con esto se calculan 5.825,83 y 3.314,10 lecturas esperadas. Se usa w solo al evaluar los registros completos.

## Costes

En 100 permutaciones la media empírica fue 9.146,08 votos. Al prorratear los costes de 2008, el ahorro bruto medio habría sido 6,075 USD. Si se deben pagar grupos de diez por ronda, redondeando al alza cada cola pendiente, la media baja a 5,864 USD. Para grupos de veinte baja a 5,606 USD. Ambos escenarios suponen reagrupación flexible entre tareas. No está documentada esa capacidad ni se han observado comisiones, coordinación, integración, cómputo y demora del método secuencial. Un pago cerrado por adelantado impediría todo ahorro sobre ese contrato. La condición de ahorro neto es que el coste marginal evitable supere todos los sobrecostes. La cifra original corresponde a dos trabajos específicos y no es una cotización actual.

El orden del fichero dio 8.680 consultas, inusualmente favorable. Los campos temporales no permiten reconstruir el orden de adquisición y se recomienda el resultado aleatorio. Los votos de los registros se mantienen fijos, un cambio del reparto de tareas podría cambiar las respuestas. Las 100 permutaciones no equivalen a 100 campañas independientes. El protocolo local se escribió antes del cálculo de resultados, sin registro externo. La demostración ilustra una regla de mayoría conocida. No acredita novedad ni una mejora frente a esa regla. No sirve para justificar ahorro óptico.

## Reproducción

En Python 3.12 con curl y acceso web, ejecutar python run.py y python exact.py desde esta carpeta. También admiten como primer argumento una carpeta local con rte.standardized.csv y temp.standardized.csv. Se verifican las huellas SHA-256. summary.csv contiene totales por método y permutación. El índice cero corresponde al orden de archivo. stages.csv da el número de solicitudes en cada ronda para ese orden y exact.csv las expectativas de la regla binaria en orden aleatorio.
