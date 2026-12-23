# Criterio escrito antes de medir (mantenimiento industrial, 23-12-2026)
Todo es sintético. Ajuste: 60 historias de avería. Examen: 300 historias nuevas, otra semilla. Una historia = máquina sana y luego avería progresiva hasta cruzar la alarma.

- **P1, cuándo medir.** La alarma debe verse como tarde D después de cruzarse (D = 1, 8 y 24 h) y el sensor da señal de vida al menos cada 24 h. La velocidad máxima de empeoramiento g se toma de las historias de ajuste (la mayor vista). Error de lectura: ±10 %.
  Rivales: (a) periodo fijo D; (b) dos ritmos, lento por debajo de un nivel y D por encima, con el mismo g y el nivel ajustado en ajuste. Propuesta: esperar D + ln(T/x_max)/g.
  **Éxito:** al menos un 20 % menos de lecturas que (b), con el intervalo del 95 % por historias bajo 1, y además al menos un 10 % menos de carga de batería (deducida de las cifras de un fabricante). Tardías: se informan todas; no más del 5 % en el examen.
  **Casos en que debe perder y se conservan:** averías repentinas y máquinas con carga variable.
- **P2, cuántas muestras por medida.** 25.600 muestras (1 s), alarma sobre el valor eficaz de la aceleración, escala ±16 g, alarma 1 g, riesgo 0,1 % de callar una alarma. Propuesta: muestras al azar con prueba de riesgo y, si no basta, leerlo todo.
  Rivales con las mismas muestras: tramo seguido corto y muestreo regular. Rival fuerte en otra pregunta: valor eficaz de 10–1000 Hz muestreado a 2.560 Hz.
  **Éxito:** al menos un 50 % menos de muestras que leerlo todo con fallos ≤ 0,1 % (0 en 3.000), y menos muestras que el rival fuerte.
- **P3, teoremas en casos pequeños** por fuerza bruta. Un desacuerdo los tumba.
