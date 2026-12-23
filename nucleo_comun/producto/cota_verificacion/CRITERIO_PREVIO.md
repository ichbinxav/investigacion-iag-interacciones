# Criterio escrito antes de medir (23-12-2026)
1. **Teorema 1 (tamaño de la prueba).** Funciones al azar de 5 y 6 bits, costes 1. Falla si una sola familia crítica de gemelos supera C(L-1+s, s), o si U > s·L con bloques mínimos disjuntos.
2. **Teorema 2 (gemelo observado).** (a) Cálculo exacto en un caso pequeño, también con lectura adaptativa: falla si la distancia entre los dos mundos supera la probabilidad de ver un gemelo. (b) Simulación con M valores: falla si la frecuencia de gemelos no concuerda con la fórmula (4 errores típicos).
3. **Árboles de decisión sobre dígitos** (mitad ajuste, mitad examen, 300 imágenes). Utilidad: mínimo exacto y demostrado en al menos el 95 % de las imágenes, con mediana de gemelos <= 50 y comprobación mediana < 10 ms. Se informa también lo que gana el rival: leer el camino del árbol, y enviar solo la respuesta.
4. **Desde datos.** Se espera que en dígitos basten pocos píxeles para que no quede ningún gemelo en la muestra, aunque esos píxeles acierten mal en el examen. Si hacen falta más de 10, mi lectura del Teorema 2 en datos reales queda en duda.
Se publica todo, también lo que salga mal. Los costes son lecturas, no energía.
