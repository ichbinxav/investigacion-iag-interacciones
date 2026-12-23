# Criterio previo (escrito antes de medir, 23-12-2026)
Tarea: decidir si una nota lineal de 64 píxeles de 4 bits (dígitos de scikit-learn) pasa de 0. Diez tareas: «¿es un 0?»… «¿es un 9?».
Tercios separados: entrenar pesos / ajustar rival / examen. Se cuentan BITS LEÍDOS de los píxeles, más los avisos de cambio; aparte, operaciones y píxeles tocados.
Patrones: P = precisión de más (planos de bits, parar al decidir); L = leer de más (píxeles enteros por peso, parar al decidir);
PL = los dos; R = recalcular (secuencia de 8 imágenes, 3 píxeles cambian cada vez, con aviso de cuáles); RPL = los tres.
- C1. Los métodos certificados no cambian ninguna decisión del examen.
- C2. PL lee como mucho la mitad de los bits de la lectura completa, en la media de las diez tareas.
- C3. PL lee menos bits que el mejor recorte fijo (m píxeles, b bits) ajustado con ≤1 % de decisiones distintas, en al menos 6 de 10.
- C4. «Los ahorros se multiplican» queda desmentido si lo leído de verdad difiere ≥10 % del producto en al menos 5 de 10 tareas (P×L frente a PL; R×PL frente a RPL).
Se publica todo, también lo que se pierda.
