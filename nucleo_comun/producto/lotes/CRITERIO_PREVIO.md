# Criterio escrito antes de medir (23-12-2026)

**Parte 1, comprobar teoremas** (n = 8, B = 2, 3, 4, óptimo exacto por programación dinámica). Éxito: cero violaciones de
(a) cota por bloque ≤ óptimo; (b) cota por consulta ≤ óptimo; (c) emparejar ≤ techo(B/2) × óptimo y ahorro ≥ ahorro óptimo / (2·techo(B/2) − 1);
(d) en familias contiguas (ventanas iguales, prefijos), ordenar y cortar ≤ (2 − 1/B) × cota por bloque; (e) con B = 2, emparejar = óptimo.
Una sola violación tumba el teorema.

**Parte 2, utilidad** (n = 120, B = 4 y 8, cuatro familias sintéticas, coste = bloques leídos). Semillas de desarrollo 0-2; de examen 100-109, que no se miran antes de fijar el código.
Rival principal: voraz por solape bien hecho (abre lote y añade siempre la consulta que menos bloques nuevos aporta, con las dos semillas habituales, quedándose la mejor), más orden de los datos + corte óptimo.
Éxito: el método no pierde de media en ninguna familia y gana al menos un 3 % en dos. Si no, se dice que lo aportado es el certificado, no el ahorro.
Se da también el hueco certificado (coste / cota inferior), el tiempo de planificar y una caché LRU de igual memoria de bloques. No se convierte a energía.
