# Criterio escrito antes de medir (23-12-2026)

Tarea: vigilar CO2 en una sala. Obligación: leer en todo instante de la rejilla en que el valor real sea ≥ 1000 ppm. Fallo = instante así que no se leyó.
Datos: sintéticos (balance de ventilación). 20 días de ajuste y 40 de examen, semillas distintas, por familia: `rara` (sala poco usada), `oficina`, `aula` (cerca del umbral; espero perder). Rejillas de 1 y 5 minutos.
Tope físico de subida L = aforo × 18 L/h ÷ volumen. Error del sensor acotado ±75 ppm.

Método G: esperar hasta el primer instante en que el valor podría haber llegado al umbral.
Rivales: R0 periodo fijo; R1 dos velocidades con la misma garantía, con espera k ajustada; R2 dos velocidades sin garantía (zona y k ajustadas con ≤ 1 % de fallos en ajuste).
Rival de referencia para el ahorro: **R1**.

Carga por batería (mC), sensor + placa + radio, con cifras publicadas, eligiendo para CADA método el mejor modo del sensor. Es un modelo, no vatios medidos.

Éxito: G gasta ≤ 50 % de la carga total de R1 en el examen con 0 fallos, en al menos 2 de 3 familias con rejilla de 1 minuto. Éxito menor: lo mismo contra R0.
Previsión: éxito menor sí, éxito principal no.
Prueba de estrés: 12 personas en sala de aforo 6 (hipótesis rota). Se contarán los fallos. También G con L estimado de los datos en vez de físico.
