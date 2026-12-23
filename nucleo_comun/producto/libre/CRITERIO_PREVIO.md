# Criterio escrito antes de medir (23-12-2026)

Idea: quien ya leyó los datos deja una **pista** corta y no fiable; el siguiente lector la usa para saber dónde mirar y comprueba la respuesta por sí mismo.

**Parte A, casos pequeños.** Éxito: en todos los casos, 1/v ≤ K ≤ ⌈ln|X|/v⌉ y, en mayoría de 3 y 5, v = C(c,m+1)/C(n,m+1). Un solo fallo tumba el teorema.

**Parte B, dígitos de scikit-learn.** Diez tareas «¿es la cifra d?» con un clasificador lineal de pesos enteros. Tres grupos separados: entrenar el clasificador, ajustar los órdenes de lectura y examen. Todos los métodos dan exactamente la respuesta del clasificador completo.
- Medida: bits por imagen = 5 por píxel leído + bits de pista. No cuenta lo que gasta quien escribe la pista; se informa aparte.
- Rivales sin pista: orden por |peso|, mejor orden único ajustado, y lector que adivina él mismo la respuesta según lee y elige el orden. Se toma el mejor de los tres en el grupo de ajuste.
- Tamaño de pista (0 a 6 bits) elegido en el grupo de ajuste.
- Éxito: al menos un 20 % menos de bits que el mejor rival en 7 de 10 tareas del examen.
- Se conservan las tareas en que se pierde.
