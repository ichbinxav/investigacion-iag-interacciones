# Criterio escrito antes de medir (23-12-2026)
Sin ejecutar modelos. Solo ruido gaussiano y tres matrices reales con Hessianas ya capturadas (`compensacion/capt`: 12.q_proj, 6.up_proj, 0.o_proj; primeras 256 filas; se calibra con `_cal` y se mide con `_res`).

**Pregunta.** ¿Que cambios concretos del codec de 64 estados compensado (comps) tienen posibilidades de cerrar el 11-15 % de error que le falta frente a EXL3 a igual tamano?

**Medida.** E = tr(e H_res e') / tr(W H_res W'). A igual tamano: En = E * 4^(bits por peso reales - bits nominales). Media geometrica de las tres matrices, a 3 y a 4 bits.

**Referencia.** comps tal como esta (motor64, FP16 por grupo de 128). Antes de medir, mi motor debe reproducir sus bytes.
**Rival fuerte.** Un codificador al estilo EXL3 v0.0.38 reimplementado aqui: Hadamard por los dos lados, teselas 16x16, ventana de 16 bits, codigo mcg, cola circular, amortiguacion 0,025, escalas FP16 por fila y columna, misma Hessiana.

**Una mejora "tiene posibilidades"** si En / En(comps) <= 0,90 a 3 bits y <= 0,87 a 4 bits (lo que hace falta para igualar 1,11 y 1,15). Entre eso y 0,97: ayuda parcial. Mas de 0,97: no merece la pena.
Se publica todo lo probado, tambien lo que falle. Es error por matriz, no perplejidad: no demuestra que el modelo entero mejore.
Semillas: 7 (examen gaussiano), 11 (tablas), 5 (signos del rival).
Wed Dec 23 05:34:01 CET 2026

## Añadido despues de ver resultados (exploratorio, no cuenta como confirmacion)
El cierre circular salio peor en dos matrices. Se añade: ordenar las columnas por energia antes de agrupar de 128 en 128 (una permutacion por matriz, 16 bits por columna, contada en los bytes), con el orden de cuantizacion directo e inverso; y el estado encadenado con ventana ancha.
Segundo añadido exploratorio, tras ver que el rival gana mucho en up_proj: Hadamard tambien por el lado de salida (sin escalas de salida), con 64 y 256 estados y con ventana ancha circular.
Tercer añadido exploratorio: el rival sigue ganando en up_proj aun con ventana ancha; se prueban escalas por columna (FP16 por columna, contada): la de EXL3 (1/RMS de la columna de pesos) y la de QuIP ((H/Ew2)^1/4).
