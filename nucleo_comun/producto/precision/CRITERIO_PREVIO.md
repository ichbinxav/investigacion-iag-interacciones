# Criterio escrito antes de medir (23-12-2026)
Unidad: bits de entrada leídos, del más alto al más bajo. Referencia: leer los p bits de todos los datos.
Datos: cáncer de mama y dígitos (scikit-learn), partidos en ajuste del modelo / ajuste de rivales / examen (1/3 cada uno, semilla 0); y sintéticos.
1. Exhaustivo pequeño: 0 violaciones de la cota Q <= C + suma de bits hasta el siguiente bit útil. Una sola la refuta.
2. Decisiones distintas de la referencia con el método exacto: 0. Una sola lo invalida.
3. Éxito práctico: en examen, al menos un 10 % menos de bits que el MEJOR rival con 0 cambios en el tramo de ajuste.
   Rivales: precisión fija uniforme; presupuesto fijo repartido de forma óptima; cascada de dos etapas (barato y, si el margen es pequeño, leer todo). Se ajustan solo en el tramo de ajuste. Se publican también sus cambios en examen.
4. Se publican también la distancia al certificado mínimo C (calculado sabiendo todos los bits) y las comparaciones añadidas.
