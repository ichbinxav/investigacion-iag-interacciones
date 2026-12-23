# Criterio escrito antes de medir (23-12-2026)

Decisión: elegir uno de 64 haces cuya potencia no quede más de 3 dB por debajo del mejor. Datos sintéticos (`prueba.py`).

- **Coste:** haces medidos. El total de energía E, si se usa, cuenta como una medida más.
- **Datos:** 1.500 casos de ajuste, 1.500 de calibración, 3.000 de examen. Tres entornos: visión directa, rebotes, muy disperso.
- **Rivales, todos con el mismo orden aprendido de los datos de ajuste (vecinos más próximos según posición con error):** barrido de 64; K fijo; parada por umbral respecto a la potencia prevista; jerárquico 8+8. K y umbral se eligen en calibración: el más barato con límite superior de riesgo (95 %) <= 1 %.
- **Nuestros:** certificado exacto por energía total (orden aprendido y orden sin aprender); regla de riesgo que para según la fracción de energía sin explicar.
- **Éxito del certificado exacto:** 0 fallos en examen y al menos un 20 % menos de medidas que el rival más barato entre los que cumplen el 1 %, en los tres entornos. Entre 0 y 20 %: empate. Más caro: derrota.
- **Éxito de la regla de riesgo:** lo mismo, con fallos <= 1 % (se admite ruido de muestreo hasta 1,5 %).
- **Error de medida:** se repite con error acotado de ±0,5 dB en cada lectura y el margen que pide el teorema.
- **Barrido compartido:** con 1, 4 y 16 móviles por celda se cuenta la unión de haces, no la suma.
- Se informa de todo, gane o pierda. No se cambia ningún parámetro tras ver el examen.
