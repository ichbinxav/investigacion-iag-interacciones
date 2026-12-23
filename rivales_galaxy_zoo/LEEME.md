# Rivales para el examen de Galaxy Zoo

23 de diciembre de 2026. Construidos por una conversación distinta de la que hace el núcleo, para que no se pueda decir que el rival era flojo. Tarea: `nucleo_comun/v2/TAREA_GALAXY_ZOO.md`. **El examen no se ha abierto.**

Cada rival decide, con los votos vistos de una galaxia, si pide otro o para con la respuesta más votada. Todos se calibraron solo con las 3.000 galaxias de calibración, para prometer como mucho un 2 % de fallos con confianza del 95 % (Clopper-Pearson). Dentro de cada familia se va del ajuste más seguro al más barato y se para en el primero que no cumple.

| Rival | Ajuste elegido | Votos por galaxia (resto de desarrollo, 42.608) | Fallos | Garantía |
|---|---|---:|---:|---|
| **Umbral de probabilidad del modelo** | 0,019 | **10,78** | 1,38 % | con ventaja |
| Parada óptima con modelo de votos | λ = 250 | 11,35 | 1,13 % | con ventaja |
| **Parada óptima, estricta** | λ = 270 | **11,58** | 1,05 % | limpia |
| Umbral de probabilidad, estricta | 0,017 | 11,61 | 1,03 % | limpia |
| Ventaja de m votos | m = 5 | 11,91 | 1,31 % | limpia |
| Dos señales | 4 unánimes, o ventaja de 6 | 13,08 | 0,86 % | limpia |
| Regla Beta (Adaptive-Consistency) | 0,94 | 13,22 | 0,89 % | limpia |
| Número fijo | 32 votos | 31,70 | 1,50 % | limpia |
| Pedir todo el panel | | 39,32 | 0 % | |

**Versión afinada (segunda pasada, con rejillas más finas).** Hay dos números a batir:

- **10,78 votos**, el rival más duro. Va «con ventaja»: su modelo se ajusta con las mismas 3.000 galaxias con las que se prueba el riesgo, así que su garantía del 95 % no es estricta.
- **11,58 votos**, el mejor con garantía limpia: el modelo se ajusta con 1.500 galaxias y el riesgo se prueba con las otras 1.500.

La regla sencilla de «ventaja de 5» queda a un 3 % del mejor rival limpio y a un 10 % del más duro.

## Uso

`decide.decide(rival, a, b, c)` devuelve `('pedir', None)` o `('parar', respuesta)`. Lee `tablas.npz`. Los nombres son `fijo`, `ventaja`, `beta`, `posterior`, `optima`, `dos_senales`, `posterior_estricta` y `optima_estricta`.

## Cómo está hecho el modelo

Mezcla sobre una rejilla de proporciones de voto (paso 1/40), ajustada con las 3.000 de calibración. La probabilidad de fallar al parar usa una aproximación normal de los votos que faltan y el tamaño medio de panel restante. La parada óptima minimiza votos + λ × fallo por programación dinámica.

## Límites

- Las rejillas se afinaron una vez, mirando solo calibración y desarrollo. No se han tocado más.
- El modelo es una aproximación; la promesa de riesgo no depende de él, porque se calibra contando fallos reales.
- La regla de dos señales se eligió en una rejilla de dos parámetros con corrección de Bonferroni.
- No vigilan cambios: si los datos del examen son distintos, no avisan.
- Las reglas no saben cuántos votos tiene el panel de cada galaxia.
