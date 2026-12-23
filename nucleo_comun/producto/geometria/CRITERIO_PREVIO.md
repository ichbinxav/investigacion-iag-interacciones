# Escrito antes de medir (23-12-2026)
1. Juegos exactos: en todas las cuadrículas pequeñas, t·d ≤ R ≤ N − mu·E (E = ventanas disjuntas en rejilla). Un solo caso fuera refuta el teorema.
2. Cota de lectura por colores: ninguna celda leída en un turno c > max(a_e+s_e) de sus ventanas. Una sola violación la refuta.
3. Utilidad: ajuste = foto "china" + mapas sintéticos semilla 1; examen = foto "flower" + mapas semilla 2. Con el ajuste solo se elige el orden de colores (seguido o disperso). Éxito: en el examen, lecturas <= 0,95 veces las del MEJOR rival de cada caso (leer todo, regla de la derecha por filas, voraz «la celda que está en más ventanas sin decidir») en más de la mitad de los casos. Si no, se dice que no gana.
Las lecturas no son tiempo ni energía.
