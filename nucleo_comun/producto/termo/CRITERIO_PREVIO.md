# Criterio escrito antes de medir (23-12-2026)
Magnitud: **bits transmitidos** (o guardados) para que el receptor, que ya tiene las consultas, reproduzca las decisiones de un modelo lineal. No es tiempo, dinero ni energía.
1. **Teoría (prueba A).** Debe haber 0 incumplimientos de: errores del perceptrón ≤ 1/γ² (2/γ² con varias clases), decodificación idéntica, y conflicto entre los modelos de la construcción inferior. Un solo fallo refuta.
2. **Certificado dual de tablas (B).** Se cuenta en cuántas tablas pequeñas el certificado lineal cierra los bits exactos (cota inferior = óptimo). Sin umbral: es descriptivo.
3. **Método (C, D).** Éxito = menos bits que el MEJOR de tres rivales: decisiones comprimidas sin modelo; modelo cuantizado con entropía ideal más correcciones, eligiendo bits por peso en el examen (a favor del rival); codificación secuencial con regresión logística en línea. Gana si baja al menos un 10 % en dígitos. Se publica lo que pierda.
4. Ajuste: paso de la logística y orden del perceptrón solo con 300 consultas de ajuste. Examen: 897 distintas. Maestro entrenado con otras 600.
5. Predicción: con γ fijo, nuestros bits no crecen con la dimensión d y los del modelo cuantizado sí; con d pequeña o muchas consultas gana el modelo cuantizado.
