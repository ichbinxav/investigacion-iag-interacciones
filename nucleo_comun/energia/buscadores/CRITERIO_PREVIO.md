# Criterio escrito antes de medir (23-12-2026)

Idea: guardar junto a cada vector una ficha pequeña (primeras coordenadas PCA en 8 bits, error de esa ficha y norma del resto). Una cota inferior descarta vectores sin leerlos enteros y **sin cambiar el resultado** (métodos CERT).

- Datos: trozos de imágenes reales (scikit-learn), vectores sintéticos con espectro decreciente y ruido isótropo (caso adverso, se espera perder).
- 100 consultas de ajuste (eligen nprobe, tamaño de ficha, candidatos) y 200 de examen, distintas. En imágenes, zonas separadas para base, ajuste y examen.
- Escenarios: exacto (se recorre todo) e IVF (nprobe mínimo con exhaustividad ≥ 0,95 en ajuste).
- Rivales: recorrido float32 con NEON; producto de matrices por lotes (solo exacto); abandono temprano por coordenadas; SQ8 entero + repaso; ficha + repaso fijo sin garantía. Los dos últimos, con el mínimo repaso que conserva ≥ 99 % de los vecinos en ajuste.
- Medida: tiempo y energía de CPU que el sistema atribuye al propio proceso (`proc_pid_rusage`, `ri_energy_nj`), sin sudo. No es la energía del equipo ni se sabe si incluye toda la memoria. Mediana de 5 vueltas alternadas.
- ÉXITO = en imágenes y en sintético con espectro, dentro de IVF: energía de CERT ≤ 0,5 × float32 **y** ≤ 0,8 × el mejor rival con ≥ 99 % de acuerdo en examen; y cero discrepancias con el recorrido float32.
- ÉXITO PARCIAL = solo la primera mitad. Lo demás, fracaso. Se publican todas las filas.
