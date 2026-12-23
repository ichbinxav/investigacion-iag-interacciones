# Criterio escrito antes de medir (23-12-2026)
**A. Evaluaciones** (`prueba_a.py`). Decisión: ¿el candidato acierta más ejemplos del banco que el líder, cuyos aciertos ya se tienen? Unidad: ejemplos evaluados con el candidato.
Desarrollo: datos sintéticos. Examen: digits (candidatos de sklearn en orden al azar, y puntos de control de una red en su orden).
Rivales: todo; parada exacta en orden al azar; prueba de signos por etapas (riesgo 5 % por candidato).
Éxito: 0 decisiones distintas de la evaluación completa y al menos 30 % menos evaluaciones que la parada exacta al azar, en los dos escenarios de examen. Si la prueba de signos gasta menos, se dice, con sus errores.
**B. Ejecuciones** (`prueba_b.py`). Decisión: qué configuración de 9 usar. Unidad: épocas de entrenamiento. Fallo: la elegida acierta en validación más de 1 punto menos que la mejor tras entrenar todas.
300 tareas sintéticas: 150 de ajuste, 150 de examen. Rivales: reducción sucesiva y mejor configuración fija (sin buscar). Todos se ajustan con la misma prueba de riesgo (10 %, 95 % de confianza).
Éxito: la regla propia (eliminar por margen) gasta al menos 10 % menos que la mejor reducción sucesiva y cumple el riesgo en el examen.
**C. Datos** (`prueba_c.py`). SVM en digits: ¿reentrenar solo con los vectores soporte da la misma respuesta? Éxito: 0 predicciones distintas. Contraste: el mismo número de ejemplos al azar.

**Nota antes del examen de A:** el primer intento se cortó a los 45 s tras el desarrollo, sin llegar a digits. Se lanza el examen aparte (`prueba_a2.py`, mismas funciones) con 30 órdenes de candidatos y 10 de puntos de control, en vez de 100 y 20.

**Añadido tras ver el examen de A (exploratorio):** `prueba_a3.py` compara con una submuestra fija del mismo coste y con ella más grande, y calcula ejemplos con la fórmula.
