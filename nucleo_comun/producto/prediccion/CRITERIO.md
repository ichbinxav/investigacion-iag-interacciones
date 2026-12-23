# Criterio escrito antes de medir (23-12-2026)
Unidad: un caso resuelto por la referencia cuesta 1. Intentar el pronóstico y fallar pierde L; acertar gana g.
1. Monedero: en TODA secuencia probada, coste acumulado <= (1+eps)t en cada t, y casos no intentados <= T(1-eps/L)+1. Un solo incumplimiento refuta el teorema.
2. Utilidad: con acierto estable q > L/(L+g), el monedero debe quedar a menos de 1 punto de «intentar siempre» con T=5000. Con q menor, se anota lo que pierde. Rivales: nunca, siempre, seguir al marcador, Hedge (azar, tasa habitual sqrt(8 ln2/T)). No hay parámetros ajustados con estos datos.
3. Ventanas pequeñas: se calcula exactamente si obedecer un pronóstico perfecto sin gastar de más empeora el peor exceso G(n). Cualquier empeoramiento se conserva.
4. Votos reales (bosque de 101 árboles, cáncer de mama de scikit-learn, mitad ajuste y mitad examen): éxito del pronóstico = ahorrar >= 5 % de votos leídos frente a parar en cuanto la mayoría es segura en orden fijo. Si no, se declara que no compensa.
