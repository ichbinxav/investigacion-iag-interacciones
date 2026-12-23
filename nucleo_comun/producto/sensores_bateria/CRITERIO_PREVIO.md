# Criterio escrito antes de medir (23-12-2026)
Sistema simulado: nevera con sonda, señal cada 10 s, alarma a 8 °C. Física: T' <= (A-T)/tau, A=30 °C, tau=600 s.
Tarea: detectar toda superación que dure D o más, con retraso <= D. D = 10, 60 y 300 s.
Regla nuestra: volver a medir en t + tiempo_mínimo_hasta_8°C + D (redondeado hacia abajo).
Rivales con la MISMA garantía: periodo fijo D; dos y tres ritmos por distancia al umbral, ajustados en semillas 0-1. Examen: semillas 10-14, cuatro tipos de uso.
1. Teoría: sin ruido, la regla debe igualar el mínimo calculado a posteriori en TODOS los casos (un solo fallo la refuta) y 0 detecciones tardías.
2. Éxito en lecturas: >=20 % menos que el mejor rival ajustado, sumando el examen.
3. Éxito en energía: >=10 % menos de carga total del nodo (reposo, radio, vigilancia, autodescarga) que ese rival con el mismo latido.
4. Perder: se informa de cada caso en que no se llegue, de ruido ±0,2 °C y de hipótesis física falsa (sonda 3 veces más rápida; ambiente a 45 °C).
5. Curva ±0,5 °C: envíos al cambiar, regla de punto medio y mínimo a posteriori, sin umbral de éxito (exploratorio).
