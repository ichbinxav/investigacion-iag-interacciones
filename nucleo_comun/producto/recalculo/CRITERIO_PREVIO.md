# Criterio escrito antes de medir (23-12-2026)

**Caso.** Dígitos escaneados reales (scikit-learn `digits`, 64 píxeles de 0 a 16). Tabla de 1.000 dígitos; en cada ronda se sustituyen r filas por otros dígitos reales de una reserva de 500. 200 consultas de examen (97 distintas para ajustar) piden siempre su vecino más cercano exacto. Los datos son reales; el calendario de cambios es simulado. Control desfavorable: la misma tabla con números al azar.

**Métodos.** Rehacer todo; caché normal por resultado (vale si nada ha cambiado); caché incremental bien ajustada (guarda los m mejores y calcula entera la distancia a cada fila cambiada); rehacer con parada temprana; propuesta = incremental + parada temprana certificada. m y el tamaño de bloque se ajustan por separado para cada método, solo con las consultas de ajuste y el 1 % de cambio.

**Unidades.** Cálculos = términos (resta, cuadrado y suma) + comparaciones y consultas a la lista, cada una contada como 1. Tiempo de procesador aparte, en C compilado con optimización. No se mide energía.

**Éxito** (examen, 1 % de filas cambiadas por ronda, 5 calendarios):
1. Cero respuestas distintas de rehacerlo todo.
2. La propuesta hace como mucho el 50 % de los cálculos de la caché incremental ajustada, en los 5 calendarios.
3. La propuesta tarda como mucho el 50 % del tiempo de esa misma caché, en los 5.
Se informa además de dónde deja de compensar y de la distancia al certificado mínimo.
