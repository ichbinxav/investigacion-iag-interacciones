# Precisión residual certificada: criterio escrito antes de medir (23-12-2026)

**Pregunta.** ¿Se puede elegir la siguiente palabra (la fila con mayor puntuación) empezando con pocos bits y subiendo solo donde haga falta, con garantía de que sale la misma?

**Datos.** Capa de salida de Qwen2.5 7B (152.064 × 3.584) y 100 estados reales repartidos por todo `wl28_salida/examen_estados.npy`. Los pesos de referencia son los descodificados de `mix_337.bin`: los originales no están en disco. Las direcciones comunes salen de `calib_estados.npy`, que es otro conjunto.

**Método principal (fijado ya).** Parte exacta: 64 direcciones comunes guardadas a 16 bits. Resto: código encajado de 2, 3, 4, 6 y 8 bits por peso, con escala por bloque de 256. En cada nivel se descartan las filas cuyo máximo posible no alcanza el mejor mínimo. Las que quedan suben de nivel. Si tras 8 bits queda más de una, se leen a 16.
- Certificado A, sin azar: norma del error de cada bloque por norma del estado en ese bloque.
- Certificado B, con riesgo 0,001 por decisión: Hoeffding con redondeo aleatorio compartido por columna. Vale si el estado no depende de ese sorteo.

**Coste.** Bits leídos por decisión, con tablas de normas y escalas incluidas. No es tiempo.

**Criterios**
1. Ninguna decisión certificada distinta de la referencia.
2. Certificado A: media de bits por peso ≤ 4 (la mitad de leer todo a 8 bits). Lo mismo para B, aparte.
3. Rival sencillo, sin garantía: todo a 4 bits, con las mismas 64 direcciones, y repasar las 16 mejores a 16 bits. Si gasta lo mismo o menos y acierta las 100, el certificado aporta garantía, no ahorro.

**Predicción.** A no llega a 4 bits de media. B se queda entre 3 y 4,5. El rival acierta las 100.

Otros números de direcciones (0, 16, 256) son exploratorios.
