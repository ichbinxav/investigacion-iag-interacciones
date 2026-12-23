# Criterio previo (escrito antes de medir)
1. `exacto.py`: en 300 problemas pequeños al azar, la fórmula del teorema 1 coincide (1e-9) con la búsqueda exhaustiva de reglas (programa lineal), y el teorema 2 (dualidad) con el programa lineal de paradas. Una sola discrepancia lo refuta.
2. `escalera.py`: horquilla de la media de dificultad crítica mu* cuando las etapas NO reutilizan trabajo; éxito si el ancho es < 0,03.
3. `digitos.py` (dígitos de scikit-learn; coste = píxeles leídos; referencia = respuesta del modelo con los 64): ajuste 50 %, calibración 25 %, examen 25 %, 10 repartos. Riesgo pedido: 5 % de discrepancias con la referencia, confianza 95 %.
   Éxito: coste medio <= 0,5 de la referencia Y menor que el del mejor rival fijo (menos píxeles leídos siempre, elegido con la misma calibración y garantía), con discrepancia de examen <= 5 % en al menos 9 de 10 repartos. Lo contrario es fracaso y se publica igual.

## Cambio posterior a la primera salida (antes de la segunda)
`digitos.py` ordenaba los píxeles con la varianza de todos los datos, examen incluido. `digitos2.py` usa solo ajuste. Añade, sin cambiar el criterio, un rival con ventaja: el fijo más corto que cumple el 5 % mirando el propio examen. `salida_1.txt` se conserva.
