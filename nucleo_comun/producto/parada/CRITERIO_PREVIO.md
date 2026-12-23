# Criterio previo (escrito antes de medir, 23-12-2026)
Pregunta: «¿al menos K de n sensores están en estado bueno?», en todo instante, con cambio máximo por paso conocido.
Q = coste de lecturas; L = cota inferior que calcula el propio método; OPT = mínimo conociendo la señal futura.

1. Validez (casos pequeños, OPT exacto por programación dinámica): éxito solo si en TODOS L <= OPT <= Q <= max(K, n-K+1)·L para el método con presupuesto, y L <= OPT <= Q para el método libre. Un solo fallo refuta la demostración o el código.
2. Señal adversaria: el cociente Q/OPT debe acercarse a n-K+1.
3. Utilidad (n=8, señales sintéticas; semillas 0-5 de ajuste, 100-109 de examen; ajuste de lambda por separado para cada método y K): éxito de AHORRO si el método con presupuesto lee al menos un 10 % menos que el mejor rival ajustado. No lo espero: el mejor rival usa ya la misma fecha límite. Éxito de CERTIFICADO si L/Q >= 0,5 de media en el examen (el mínimo queda acotado a un factor 2).
Rivales: lectura completa al caducar, cada sensor con su propia fecha límite, periodo fijo sin fallos (elegido viendo el examen, a su favor), y libre (fecha límite + mejor pronóstico).
4. Romper: sensores ligados entre sí, ruido, y cota de velocidad falsa. Se conservan los fallos.

## Añadido tras ver los resultados de prueba.py y antes de medir mixto.py
El método con presupuesto pierde frente al libre. Se prueba una mezcla: lecturas libres mientras su coste F <= beta·Y + n, con Y = coste ya respaldado por la cota (suma de y·|U|). Semillas nuevas 200-209, lambda=1, beta en {0, 1, 3}. Éxito: en casos pequeños, Q <= (1+beta)·M·L + n + c_max sin fallos; y con beta=3 leer como mucho un 10 % más que el libre.
