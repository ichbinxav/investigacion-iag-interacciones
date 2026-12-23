# Criterio, escrito antes de medir (23-12-2026)
Datos: dígitos de scikit-learn, clasificador lineal L1. Ajuste: 897 imágenes. Examen: 900. Unidad de coste: una lectura de píxel.
Cuatro ahorros: V (no leer píxeles casi constantes en ajuste), Z (coeficiente nulo en todas las clases), P (parada exacta por cotas al recorrer los píxeles en orden fijo), F (no leer las filas impares).
1. **Teoremas**: cero violaciones en casos pequeños al azar. Una sola los tumba.
2. **Un registro para todas las combinaciones**: muestra de 323 imágenes con devolución; error <= 0,10 en las 16 a la vez en al menos el 95 % de 200 sorteos.
3. **Predicción**: el registro debe tener menos error máximo que «sumar» y «multiplicar» ahorros aislados.
4. **Intento de romperlo**: ejecutar de verdad P después de quitar píxeles (cotas y decisión recalculadas). Si la diferencia con el registro pasa de 0,02 en alguna combinación, la hipótesis «cada ahorro actúa igual con o sin los demás» falla en un sistema real y hay que decirlo.
5. Además se anota si la respuesta sigue siendo la original en cada combinación.
