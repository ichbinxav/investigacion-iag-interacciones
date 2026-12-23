# Criterio escrito antes de medir (23-12-2026)

Umbral de interés s0 = 50 % de lecturas; confianza 95 % en total (2,5 % para descartar, 2,5 % para seguir).
1. **Teorema del cambio único.** En las 65.536 funciones de 4 bits, coste medio óptimo >= influencia total. Un solo caso en contra lo refuta.
2. **Falsos descartes.** Paridad de la mitad de los bits (ahorro alcanzable exacto = 50 %, el peor sitio): descartar <= 2,5 % en 20.000 repeticiones, salvo ruido (<= 2,9 %).
3. **Falsos «sigue».** 16 reglas, todas con riesgo justo en el límite: aprobar alguna <= 2,5 % (<= 2,9 % con ruido).
4. **Descarte rápido.** Paridad completa descartada con 6 casos.
5. **Dígitos (scikit-learn).** Modelo con 600 imágenes, reglas con 600, examen en 597 no usadas. Prueba con m = 300 del examen; las otras 297 comprueban. Éxito: el veredicto no lo contradicen las 297. «Indeciso» se cuenta como no resuelto, no como éxito.
6. **Donde debe fallar.** (a) «al menos n-1 unos» con todo unos: el cambio único debe dar techo 100 % aunque hacen falta n-1 lecturas. (b) Estructura oculta con cambios inadmisibles: debe descartar mal. Si no falla, he entendido mal el límite.
