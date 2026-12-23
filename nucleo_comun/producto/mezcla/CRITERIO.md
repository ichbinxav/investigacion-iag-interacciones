# Criterio escrito antes de medir (23-12-2026)
Tres ahorros: L = leer solo lo más informativo; B = menos bits por lectura; P = parada temprana. Se prueban las 8 combinaciones.
Coste en «bits equivalentes»: cada lectura cuesta a + bits; la parada paga además 1 por lectura (supuesto). No es energía.

**Factor de choque** = fracción de coste que queda con los tres / producto de las tres fracciones por separado.
- Entre 0,9 y 1,1: se multiplican. Más de 1,1: se estorban. Menos de 0,9: se ayudan.

**Éxito al 50 %**: ahorro de coste >= 50 % y fallos en examen compatibles con lo prometido
(simulado: 1 %, con error de muestreo de 3 desviaciones; dígitos: exceso de fallo <= 3 %, y como mucho el 5 % de los repartos por encima, con holgura de muestreo indicada).
Se exige contra (1) el método fijo ya ajustado y, aparte, contra (2) el mejor ahorro usado solo y contra (3) el mejor método sin parada (L+B). Si solo cumple (1), se dice.

Datos: simulados, ajuste y examen con semillas distintas; dígitos de scikit-learn, 20 repartos en entrenamiento / ajuste / examen.
Se conservan todas las filas, también las que pierden. La combinación «apilada sin volver a ajustar» se incluye para ver si rompe la garantía.
