# Criterio escrito antes de medir (23-12-2026)
Modelo: Qwen2.5 0,5B Instruct del disco. 12 peticiones fijas (`mide.py`), 64 palabras-pieza cada una, eligiendo siempre la más probable. Las 6 primeras sirven para elegir k; las 6 últimas, para juzgar.

1. **Cota previa.** ¿En qué parte de los casos el margen basta para saltarse la última capa (a) con una cota de norma calculada solo con los pesos, (b) sabiendo gratis la norma verdadera de lo que falta?
   Predicción: (a) 0 %; (b) menos del 20 %.
2. **Borrador y comprobación.** Bits leídos por palabra frente a leer el modelo entero cada vez, con referencia de 16 bits y con referencia de 4 bits. Borradores: el mismo modelo con menos bits, o solo sus primeras capas.
   Éxito: ahorrar al menos el 30 % en las 6 últimas con la k elegida en las 6 primeras. Predicción: se cumple con referencia de 16 bits y no con la de 4.
3. **Capas.** Predicción: ninguna salida temprana de 18 capas o menos compensa.
Cuenta bits leídos de pesos. No mide tiempo ni energía. Los bits de borrador son prefijos de los completos (código encajado, bloques de 32, escala de 16 bits).

## Añadido antes de la segunda medida (capa de salida del 7B)
Orden nuevo, «centinelas»: leer todo a 2 bits, leer enteras las 64 filas mejores, y subir cada una de las demás solo hasta que su máximo posible quede por debajo de la mejor ya leída. 40 estados al azar (semilla 77), mismas tablas y mismos niveles que `precision_certificada/mide.py`, 64 direcciones. Predicción: sin riesgo baja de 6,3 a entre 5 y 5,6 bits; con riesgo de 1 entre 1.000, de 3,2 a unos 2,9. Éxito: sin riesgo, 4 bits o menos (predicción: no se cumple).
