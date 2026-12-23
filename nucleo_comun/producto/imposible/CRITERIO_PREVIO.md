# Criterio previo (escrito antes de calcular, 23-12-2026)
Comprobaciones exactas en casos pequeños: programación dinámica sobre TODAS las estrategias adaptativas. Se minimiza coste + λ·error.
- A. Dato final (T1): 300 leyes y respuestas al azar, n=3. Éxito: V(n/η) ≥ n(1−P(B_η)) en todos los η. Un solo incumplimiento tumba el teorema.
- B. Suma módulo K uniforme: el óptimo coincide con n(1−δK/(K−1)). Diferencia admitida 1e-9.
- C. Anomalías (T2): n≤6, todo k, α=0: óptimo = fórmula. Diferencia admitida 1e-9.
- D. Máximo por comparaciones (T3), n≤5: óptimo = n(1−δn/(n−1)).
- E. Intento de rotura: máximo con ley CONOCIDA (uniforme). Espero que T3 deje de valer; se anota cuánto se ahorra.
- F. Intento de rotura: paridad de bits muy desequilibrados. Espero que la cota siga siendo cierta pero deje de ser ajustada.
No hay datos de ajuste: nada se ajusta.
