# ¿Basta redondear una sola fracción? Hasta 5 canales sí, siempre. Con 6, casi siempre
23-12-2026. C_r = mínimo de preguntas (se pueden repetir) para leer cada canal al menos r veces. ρ = ese coste si se permitieran fracciones de pregunta. Regla: C_r = ⌈r·ρ⌉.

## Resultado
1. **Hasta 5 canales la regla se cumple para todo r.** Demostrado con ayuda de ordenador: 7.020 familias (208 salvo renombrar canales), cada una con un certificado entero. No hay contraejemplo.
2. **Con 6 canales falla en 95 clases de 16.143** (28.552 familias de 7.785.062, el 0,37 %). Las otras 16.048 clases la cumplen para todo r, también con certificado.
3. **Todos los fallos son de una sola pregunta de más**, y solo en valores de r para los que r·ρ ya es entero. Por tanto, con 6 canales o menos, ⌈rρ⌉ ≤ C_r ≤ ⌈rρ⌉+1 siempre.
4. **Los dos triángulos no son la causa típica:** es la única clase con fallo que se parte en trozos independientes. Las otras 94 son conexas, y sumar redondeos por trozos no las arregla.

El punto 1 ya lo afirmaba la nota H118 del traspaso, con otra búsqueda cuyos archivos no tenemos. Aquí se ha rehecho desde cero. Coinciden las 7.020 familias y también los 10.767 planes que cita, contados por familia etiquetada (`contraste_planes.log`). Lo nuevo respecto al traspaso es la clasificación de 6 canales.

## Por qué basta un número finito de casos (demostrado a mano)
Sea ρ = p/q irreducible. La regla vale para todo r **si y solo si** vale para r = 1,…,q. Si vale en q, entonces C_q = p. Para r = kq+j se juntan k planes de orden q y uno de orden j: salen kp+⌈jp/q⌉ = ⌈rp/q⌉ preguntas. Menos es imposible, porque C_r ≥ rρ. No hace falta la base de Hilbert completa.

Por esto la comprobación anterior de 5 canales hasta r=2 no bastaba: hay 37 clases con q = 3, 4 o 5. La de 4 canales hasta r=6 sí llegaba (q ≤ 3), aunque usaba decimales para hallar ρ.

Cada certificado lleva (a) pesos enteros por canal que prueban ρ ≥ p/q y (b) un plan de ⌈jp/q⌉ preguntas para cada j = 1..q. Una pregunta contenida en otra se puede quitar sin cambiar nada; por eso solo se cuentan familias sin inclusiones.

## Los fallos de 6 canales
«123» es la pregunta que lee los canales 1, 2 y 3. «Clases» es salvo renombrar canales.

| ρ | Clases | Familias | Falla cuando | Familia mínima que lo provoca |
|---|---:|---:|---|---|
| 2 | 79 | 25.850 | r impar | 135 245 236 146 |
| 2 | 1 | 30 | r no múltiplo de 3 | 123 245 345 236 146 156 |
| 2 | 8 | 2.112 | solo r = 1 | contienen alguna de las dos anteriores |
| 3 | 1 | 10 | r impar | 12 34 35 45 16 26 (dos triángulos) |
| 3/2 | 1 | 10 | r = 2, 6, 10… | 1234 2345 2346 1256 1356 1456 |
| 7/3 | 1 | 60 | r = 3, 9, 15… | 123 124 125 345 16 26 |
| 7/4 | 4 | 480 | r = 4, 12, 20… | 1234 2345 236 246 346 156 |

**El caso más sencillo** son cuatro preguntas de tres canales: 135, 245, 236, 146. Cada canal está en dos y cada par de preguntas comparte un canal. Media pregunta de cada una suma 2, pero dos preguntas enteras nunca cubren los seis canales: hacen falta 3.

**Criterio completo.** Decimos A ≤ B si, tras renombrar canales, cada pregunta de A cabe en alguna de B. Una familia de 6 canales falla exactamente cuando queda entre una mínima y una máxima del mismo ρ. Hay 6 mínimas (la columna de la derecha) y 13 máximas (en `clasificar6.log`: 9 con ρ=2 y una por cada uno de los otros cuatro valores). Añadir preguntas puede arreglar el fallo.

**Por qué los fallos se repiten para siempre.** Si bastaran rρ preguntas, cada una debería aprovecharse al máximo y los canales con peso quedarían cubiertos justo r veces. Un argumento de divisibilidad (vector `y` de cada certificado) lo hace imposible en los restos indicados. En las 8 clases de «solo r = 1», planes exactos para r = 2 y r = 3 cubren todos los r ≥ 2.

**Consecuencia para rondas con fallos.** Como Q_f = C_{f+1}+f (teorema del traspaso, no revisado aquí), en esas 95 clases el coste adaptativo es una ronda mayor que el atajo cuando r = f+1 está en la columna «Falla cuando».

## Cómo se ha comprobado
- `generar.py` busca; `verificar.py` no comparte código con él, usa solo enteros y biblioteca estándar.
- Inventario completo: hasta 5 canales se construye por inducción y cada familia se tacha una vez hasta vaciarlo. En 6, las órbitas de clases distintas suman 7.785.062, igual que un cálculo aparte con números de Dedekind.
- Contraste sin podas ni pesos: 600 valores (4 y 5 canales, r=1..3) y todos los fallos de 6 canales dentro del primer periodo.
- Control negativo: 540 certificados estropeados a propósito, 540 rechazados.
- Los decimales solo se usaron para proponer soluciones; ninguna conclusión depende de ellos. No hay azar ni semillas.

## Límites y lo desfavorable
- Es una demostración por casos con ordenador, no una explicación conceptual de por qué el límite está en 5. Nadie externo la ha revisado, y los dos programas los escribió el mismo agente.
- Vale para la misma exigencia r en todos los canales y preguntas de igual coste. No se ha probado con exigencias distintas por canal.
- Con 7 o más canales no hay clasificación, solo se sabe que hay fallos (basta añadir canales sueltos).
- **Novedad: no se afirma.** Es un caso particular de la «integer round-up property». Baum y Trotter (Mathematical Programming 22, 1982, 141–147, doi 10.1007/BF01581034) ya demostraron que esa propiedad se comprueba en un número finito de pasos para demandas cualesquiera; solo he leído el resumen. El caso de las cuatro preguntas equivale a cubrir las aristas del grafo completo K4 con vértices, un objeto clásico. No encontré la tabla de 6 canales, pero fueron pocas búsquedas.

## Archivos y repetición
`CRITERIO.md` (escrito antes), `generar.py n clasesn.jsonl.gz`, `clasificar6.py 12`, `certificar6.py`, `verificar.py 5` (4 s), `verificar.py 6` (30 s), certificados `clases1..6.jsonl.gz` y `certificados_fallos6.json`, lista de fallos `fallos6.json`, salidas `.log`, `SHA256SUMS`. Todo se ejecuta desde esta carpeta.
