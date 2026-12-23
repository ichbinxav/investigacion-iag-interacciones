# Criterio escrito antes de medir (23-12-2026)
Tarea: elegir entre 18 configuraciones de una red pequeña. Referencia: entrenar las 18 durante 27 épocas y quedarse con la mejor en validación.
Coste: épocas de entrenamiento (con reanudación) más lecturas de validación, contando cada ejemplo leído como 1/3 de uno entrenado. No es energía.
Fallo: la elegida acierta en examen (datos de prueba) más de 2 puntos menos que la elegida por la referencia.
Idea (A): en las épocas 1, 3 y 9, descartar las que queden a más de un margen m de la mejor; el margen se elige con tareas de ajuste.
Rivales habituales (B): número fijo de supervivientes (una época y las k mejores; eliminación sucesiva con factor 2, 3 y 4; las mismas empezando en la época 3). También probar menos configuraciones al azar.
Ajuste idéntico para A y B: la política más barata cuyo límite superior exacto (95 %, corregido por el número de políticas de su familia) de fallo no pasa del 10 %.
Éxito, todo a la vez, en tareas de examen no usadas en el ajuste: 1) fallo de A ≤ 10 %; 2) coste de A ≤ 50 % de la referencia; 3) A cuesta al menos un 10 % menos que el B elegido.
Si falla el 3, la idea NO aporta ahorro frente a lo habitual, aunque ahorre frente a entrenarlo todo.
Segundo examen, con cambio de origen: tareas sintéticas; se informa salga como salga.
