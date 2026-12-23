# Escrito antes de medir (23-12-2026)

Tarea: responder con garantía a «¿SUM(v) WHERE k1 en rango [y k2 en rango] > T?» leyendo los menos bloques posibles.
Datos sintéticos, 2^20 filas. Semilla 0 = ajuste (elegir el orden de lectura del método propio, «gan» o «mix»). Semillas 1, 2 y 3 = examen, una sola vez.
Tres ordenaciones de la tabla (buena, media, barajada) y dos tamaños de bloque (4.096 y 256 filas).
Margen |T-S|/S repartido por igual en escala logarítmica entre 0,1 % y 100 %, mitad por encima y mitad por debajo.

Rivales: A poda por mínimos y máximos; B = A + sumas por bloque; C = B con parada anticipada en orden de tabla; D = parada anticipada empezando por el intervalo más ancho; F = cubo resumen 64x64 de (k1,k2) y, si no decide, D; M = muestreo de bloques con parada y riesgo 1 %.
Propio: E = parada anticipada por ganancia esperada, con cota inferior certificada; G = cubo y, si no decide, E.
La cota inferior no cuesta lecturas.

Éxito:
1. Ningún error en A-G y ninguna discrepancia de los teoremas en la comprobación por fuerza bruta. M: errores <= 1 %.
2. E lee en total <= 0,80 veces lo del mejor de B, C, D (suma sobre las seis configuraciones, media de lecturas/bloques de cada una).
3. E lee <= 1,25 veces el mínimo posible a posteriori.
4. Frente al rival con cubo: G <= 0,80 veces F.
Si falla cualquiera, se dice.
