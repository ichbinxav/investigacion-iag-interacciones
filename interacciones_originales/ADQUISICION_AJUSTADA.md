# Adquisición inicial: prueba exploratoria en XXXV/XXXVIII

El script `optimiza_adquisicion.py` compara tamaños de grupo 1–16 y el árbol de XXXVIII. Elige el menor coste de reconstrucción más refuerzo en el primer tercio de `concrete.csv`, con las etiquetas definidas en XXXV. Mide después el resto, sin elegir de nuevo. Cada bloque tiene hasta 128 posiciones; las consultas son simuladas sobre los datos guardados. La calibración y el tiempo del optimizador no están sumados al coste de evaluación.

| Modelo supuesto | Grupo elegido | Coste total en evaluación | Árbol XXXVIII + refuerzo óptimo | Mejora frente al árbol |
|---|---:|---:|---:|---:|
| Coste unitario | 10 | 144 | 272 | 47,1 % |
| 1 + 0,5·(longitud−1) | 3 | 840,5 | 842,5 | 0,2 % |
| 1 si longitud ≤8; 4 si >8 | 8 | 199 | 317 | 37,2 % |

Con una inversión inicial fijada por bloque, la política elegida gastó respectivamente 245 frente a 476, 1.148,5 frente a 1.174 y 287 frente a 509; recuperó los seis bloques en cada caso. El mejor grupo *retrospectivo* en la evaluación unitaria fue 16 y habría gastado 120, pero la calibración eligió 10. Esto muestra el coste de aprender: **la política no alcanza siempre el mínimo después de ver los datos**. La muestra tiene solo seis positivos en 687 bits de evaluación, y el modelo con salto de coste fue añadido exploratoriamente. No se debe extrapolar el porcentaje a sensores reales.

La tarea general del producto puede requerir solo una decisión `Y(x)`; en tal caso estas políticas que reconstruyen todos los bits miden demasiado por diseño. Véase `DECISION_MINIMA.md`.
