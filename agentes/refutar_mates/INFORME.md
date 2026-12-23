# Revisión de matemáticas, máquinas de estados y leyes nuevas

23-12-2026. El agente revisor se cortó al cerrarse la sesión. Sus programas y salidas estaban guardados; terminé la última prueba y escribí este informe a partir de ellos. No es un veredicto redactado por ese revisor.

| Trabajo | Comprobación con código propio | Lectura |
|---|---|---|
| Demostraciones | Fórmula de rondas en 40 y 340 casos: 0 distintos. Estrella con f = 1 y 2: 255 conjuntos cada una, 0 fallos. Con 3 símbolos: 1.022 casos, 0 fallos. Costes distintos: 213 y 1.020 casos, 0 fallos | Se sostienen |
| Redondeo | 16.143 clases, 7.785.062 familias, 95 clases con fallo, exceso máximo 1. Demandas desiguales con 4 y 5 canales: 8.000, 0 fallos | Se sostiene |
| Máquinas de estados | 361.903 frente a 331.931: 1,090 [1,059; 1,123]. 300 corridas repetidas, 0 diferencias | Se sostiene |
| Leyes nuevas | 781 de 810, 0 falsas alarmas y 0 de 540 trampas: iguales | Se sostiene, con un dato mal |

**Error encontrado:** el catálogo de `leyes_nuevas` tiene **355** leyes, no 405. No cambia ninguna otra cifra.

**Condiciones que no se pueden olvidar**
- El «si y solo si» de la estrella exige f ≥ 1 (sin fallos no vale en 28 de 255 conjuntos) y preguntas de un canal. Con preguntas por grupos, 12 de 24 casos sin estrella alcanzan igualmente el máximo.
- «El azar no ayuda» solo vale con estrella: sin fallos y sin ella, la media baja en 36 conjuntos.

**Sin comprobar aquí:** las fuentes citadas en los antecedentes de los teoremas.
