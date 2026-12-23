# Criterio fijado antes de medir ningún método estándar (23-12-2026)
Hasta aquí solo se han ejecutado los dos métodos del proyecto (copias literales de `compact.py` e `inquire.py`), para calibrar el generador de autómatas, que es una reconstrucción porque falta `worlds.py`.

**Pregunta.** ¿El método compacto certifica con menos preguntas que el mejor método estándar, con la misma cota (7 estados), los mismos autómatas y el mismo contador?

**Contador.** El de `compact.py` (`PrefixSession.direct`) para todos: cuenta cada palabra enviada; una palabra que es prefijo de otra ya preguntada no se cobra. También se suman símbolos de entrada y de salida. Todo se cobra: aprender, analizar contraejemplos y probar.

**Rivales.** Aprendizaje L* (tabla, con análisis Rivest-Schapire) o TTT (árbol de discriminación) × conjunto de prueba W, Wp o HSI. Se permiten: orden alfabético o al azar, y elegir los identificadores por su coste calculado sin preguntar. Extra declarado: método H.

**Elección del rival principal.** La combinación L*/TTT × W/Wp/HSI con menos consultas en el lote de desarrollo (semilla 900001). Queda congelada antes del lote final.

**Lote final.** Semillas 101 a 105, 200 autómatas por semilla (40 por familia). 1.000 en total.

**Medida principal.** Cociente de consultas totales compacto / rival, con intervalo del 95 % por remuestreo pareado de autómatas dentro de cada familia (10.000 repeticiones).
- GANA el compacto: extremo superior < 1 y cociente ≤ 0,95.
- PIERDE: extremo inferior > 1 y cociente ≥ 1,05.
- Resto: EMPATE práctico.

**Condición previa.** Todo método debe acertar todos los autómatas (equivalencia comprobada por producto de estados). Un fallo descalifica. Además, prueba exhaustiva con autómatas pequeños.

**Secundarias.** Símbolos de entrada y salida; resultados por familia; cotas 5, 6, 8 si caben en tiempo; contador sin compartir prefijos.
