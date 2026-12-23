# Criterio escrito antes de medir (23-12-2026)
Decisión: cada minuto, ¿la suma de errores de 100 servidores supera T? Respuesta exacta exigida. Datos sintéticos.
- Datos: una semana de ajuste, otra de examen (otra semilla) y otra con tráfico x1,5. T = 1,3 / 2 / 4 veces la media en hora punta.
- Rivales: enviar todo; enviar solo si cambia; enviar solo si no es cero; márgenes locales conocidos (iguales, proporcionales, media+z·desviación) con presupuesto ajustado, consultando a todos en la duda y también con parada temprana.
- Nuestro: márgenes óptimos por programación dinámica + parada temprana. Mismo ajuste de presupuesto. Todo se elige en la semana de ajuste.
- Dos cuentas separadas. A: mensajes propios (valor = 1, consulta = 2). B: bits añadidos a un paquete que se envía igualmente, con código ideal por servidor y franja horaria para TODOS los métodos; cada consulta añade 15 bits (B1) o 15+640 bits de dos cabeceras (B2).
- Éxito: 0 errores y >=20 % menos que el rival MÁS barato, en los tres T, en examen. 0-20 %: empate. Más: derrota.
- Suelo: en un caso independiente con distribución conocida, los minutos con tráfico deben coincidir con el suelo del teorema (±3 errores típicos).
- Segunda prueba: 300 servidores-minuto de 10.000 latencias; bytes reales (zlib) de crudo, histograma del 1 % y contador; fracción de preguntas «p99 > T'» que el histograma decide con certeza. No hay umbral de éxito: es descriptiva.
