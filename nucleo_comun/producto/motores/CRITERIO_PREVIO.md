# Criterio escrito antes de medir (iluminación, 23-12-2026)
Datos sintéticos: 30 días de ajuste y 30 de examen, otra semilla. Un paso = 10 s, 10 h por día. Franja principal de 10 puntos porcentuales sobre la luz pedida; se informan también 5 y 20.

- **P1, órdenes por radio con luz natural.** Rival: enviar al salir de la franja, con la posición de la orden dentro de la franja ajustada en ajuste. Propuesta: la misma regla, pero recordando qué órdenes habrían valido desde el último reinicio (idea conocida de Yi y Zhang), con su posición también ajustada. Ambas incluyen un latido si pasan 30 min sin enviar.
  Éxito: al menos un 20 % menos de mensajes en examen, intervalo del 95 % por días entero por debajo de 1, y luz media no más de 1 punto mayor. Ninguna viola la franja en los instantes leídos.
- **P2, lecturas de luz.** Rival: periodo fijo ajustado. Propuesta: siguiente lectura según margen y velocidad reciente, ajustada. Ambas eligen en ajuste lo más barato con ≤ 2 % del tiempo fuera de franja. Éxito: al menos un 20 % menos de lecturas en examen, y ≤ 2 % fuera también en examen.
- **P3, presencia.** Se cuentan mensajes: repetir cada 60 s mientras hay movimiento, frente a avisar solo de ocupado/libre (ya normalizado). No se cuenta como avance propio.
- **P4, comprobación de teoremas** en casos pequeños por fuerza bruta. Un solo desacuerdo los tumba.
