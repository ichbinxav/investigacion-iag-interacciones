# Criterio, escrito antes de construir el agente, los rivales y el examen (23-12-2026)

**Examen:** 60 vidas x 10 mundos = 600 mundos, 5 del catálogo y 5 con alguna ley ajena por vida, en orden sorteado. Al menos 6 familias ajenas escritas por un agente que no ve ni el agente conjunto ni los rivales. Quien construye el agente y los rivales no ve las familias. Unidad estadística: la vida. Intervalos del 95 % por remuestreo de vidas (10.000).

**Condiciones del examen (las comprueba su autor antes de congelar):** en cada acción ajena, la mejor ley del catálogo falla en al menos el 25 % de las transiciones sin ruido, y al menos dos familias no se pueden escribir con una tabla de hasta 2 variables visibles. Aparte, y sin contar en C1 a C3, 100 mundos con excepciones raras (del 1 al 10 % de las transiciones).

## El agente conjunto pasa si cumple los tres
- **C1. Nota que falta algo:** alarma en al menos el 50 % de los mundos con ley ajena, media de las familias.
- **C2. No se alarma en falso:** alarma en como mucho el 1 % de los 300 mundos del catálogo. Se publica el límite superior.
- **C3. Le sirve para actuar:** resuelve más tareas que el mejor rival en los 600 mundos, con el intervalo entero por encima de 0. El mejor rival se elige **en desarrollo** y se congela; si en el examen otro rival resulta mejor, se publica también y manda el peor caso para nosotros.

Si falla C1 o C2: no se puede decir que nota lo que ignora. Si falla C3: el conjunto no aporta frente a lo conocido.

## Secundarias (no deciden)
- S1. Acierto de predicción en acciones ajenas frente al mejor rival. S2. Acertar qué acción es la ajena.
- S3. **Qué pieza aporta:** el mismo agente sin memoria, sin comprobación aparte, sin inventar leyes, sin elegir qué explorar y sin método de reserva.
- S4. Primeros frente a últimos mundos de cada vida. S5. Con 100 unidades en vez de 300. S6. Excepciones raras. S7. CPU.

## Reglas
- Código, semillas y rivales se congelan con SHA-256 antes de abrir el examen. Se pasa **una** vez. Todo se publica, también lo malo.
- Tras abrirlo no se cambia nada; cualquier análisis nuevo se marca «posterior».
- Los errores de programa cuentan como mundo fallido (sin alarma y sin tareas resueltas).

**Límites conocidos de antemano:** mundos artificiales y pequeños; «otra persona» es aquí otro agente de IA, no alguien de fuera; el rival de modelo de lenguaje no se puede pasar porque no hay ninguno en el disco ni espacio para descargarlo. Pasar este examen **no** sería tener una IAG.
