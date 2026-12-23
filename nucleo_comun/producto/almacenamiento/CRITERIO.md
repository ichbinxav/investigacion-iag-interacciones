# Criterio escrito antes de medir (23-12-2026)
Grupo de n fragmentos (k bastan; r = n-k+1 fallos lo pierden), fallos silenciosos que solo se ven al leer. Datos sintéticos, tasas exageradas.
- **A (rival)**: verificación completa periódica del grupo, los n a la vez, cada T. Se escalona entre grupos.
- **B**: mismos fragmentos y mismo periodo, repartidos en el tiempo dentro del grupo.
- **C**: B y, si aparece uno malo, se lee el resto del grupo. Todas esas lecturas se cuentan, y las k de reparar.
- **D**: C con periodo más largo, elegido SOLO con la semilla de ajuste 1: el mayor cuya pérdida no supera la de A.
Examen: semillas 101-104. **Éxito** de D en un caso: pérdidas D/A con límite superior del 95 % <= 1,10 y al menos 10 % menos lecturas, contándolo todo.
Predicción: B/A = r/2^(r-1) aprox. (r=2: 1; r=3: 0,75; r=5: 0,31) si los fallos son raros e independientes. Sin ventaja con r=2 ni con golpes simultáneos a todo el grupo. Se conservan todos los casos.

## Enmienda tras la primera tanda (no borra nada)
La primera tanda (4+1, 3 copias, 4+2) dio **D sin éxito en los tres casos**: con fallos tan exagerados, reparar cuesta más lecturas que lo ahorrado, y con r=2 no hay ventaja. Se cortó por tiempo antes de 10+4.
1. Los tres casos de 10+4 se lanzan con el mismo código, criterio y semillas, uno por turno (`resto.py`).
2. Como simular fallos raros exige demasiado cálculo, se añade un cálculo exacto (`exacto.py`) para A y B, que descuenta las k lecturas de cada reparación de B. Primero debe reproducir B/A de la simulación dentro de su margen de error. Esto se decidió DESPUÉS de ver la primera tanda; no es una confirmación independiente.
