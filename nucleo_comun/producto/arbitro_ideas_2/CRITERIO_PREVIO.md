# Criterio previo (antes de calcular)
Cada bloque de `contra.py` intenta refutar una frase. Refutada si:
1. lotes T1 como mínimo del problema: sumas de prefijos exactas con menos lecturas que L1.
2. incremental T2 con memoria finita: perezoso con 1 ancla por encima de la cota.
3. prediccion «con azar, sin tope seguro»: una regla con azar que respeta el tope SIEMPRE y cuyo peor caso medio mejora a toda regla determinista.
4. prediccion: cuánto pierde el monedero en su propio peor caso (se anota).
5. dificultad: mitad con A < a* saltándose la primera etapa; mitad con c = 0,5 sin reutilizar; gemelos hallados por coincidencia que declaran imposible algo posible.
6. imposible T2 con alfa > 0 (no comprobado por su autor): programa lineal frente a fórmula. Refutado si difieren > 1e-7.
7. parada T3: adversario real contra el método; se espera cociente >= n. Si sale menor, sospecha sobre el teorema.
