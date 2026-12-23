# Criterio fijado antes de extraer (23-12-2026)
- Unidad: un resultado con cifra o teorema de H1–H140 (o de las ramas h82/h90/h100/h110/h120/h118_lab/h130). Las hipótesis sin cifra ni teorema se listan aparte, no como fila.
- Exito: (1) mismas 13 columnas, separador, codificación y vocabulario cerrado que MATRIZ_INTERACCIONES.csv; (2) cada fila lleva una cita literal localizable en su fuente (línea) y todas las cifras del campo Resultado aparecen en esa fuente; (3) relectura independiente de 30 filas elegidas por sorteo con semilla fija; se publica el número de errores hallados y se corrige; (4) cada fila se cruza con las 338.
- Rival fuerte del cruce: similitud de texto automática (TF-IDF) sobre las 338 filas. Un repetido o contradicción que marque yo a mano y que no salga entre los más parecidos se justifica; los más parecidos que yo descarte se publican también.
- Fracaso: más de 3 de 30 filas con una cifra, comparador o signo equivocado obliga a releer todas.
- Estado: "reproducido" solo si lo ejecutó teoremas.py (ya hecho) y para el tramo exacto ejecutado. El resto, "documentado". Simulaciones se indican en Respaldo.
