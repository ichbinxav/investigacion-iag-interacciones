# Escrito antes de calcular (23-12-2026)
1. Techo por cambio único: si en mayoría de n (monótona) el techo sube hacia 100 % al crecer n mientras el ahorro óptimo baja, la prueba DESCARTA no sirve ahí.
2. Dígitos de "estructura": rival = regresión logística reentrenada con k píxeles fijos para imitar al modelo completo (entrena con 600, elige C con otros 600, mismos 300 + 297 de examen, mismo límite por regla). Si algún k <= 20 (ahorro >= 68,7 %) pasa con riesgo <= 10 %, el ahorro adaptativo anunciado no tiene ventaja. Repito además el producto de matrices por otra vía (einsum en enteros/float) por los avisos.
3. "geometria": busco cuadrícula con mayoría y lados no múltiplos donde baste <= 50 %; y árbol con H = 2w donde leer niveles de arriba abajo no llegue al mínimo.
4. "aprender_coste": simulo el proceso entero uso a uno (la prueba original solo lanza monedas); la promesa cae si se incumple > 6,5 % en 2.000 repeticiones. Miro cuántos usos dura la regla si falla poco.
5. "aprender_coste": las 3 medias sobre la cota son ruido si distan < 3 errores típicos del valor teórico.
