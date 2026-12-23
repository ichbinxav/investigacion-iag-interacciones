# Rivales para el examen de Galaxy Zoo

23 de diciembre de 2026. Construidos por una conversación distinta de la que hace el núcleo, para que no se pueda decir que el rival era flojo. Tarea: `nucleo_comun/v2/TAREA_GALAXY_ZOO.md`. **El examen no se ha abierto.**

Cada rival decide, con los votos vistos de una galaxia, si pide otro o para con la respuesta más votada. Todos se calibraron solo con las 3.000 galaxias de calibración, para prometer como mucho un 2 % de fallos con confianza del 95 % (Clopper-Pearson). Dentro de cada familia se va del ajuste más seguro al más barato y se para en el primero que no cumple.

| Rival | Ajuste elegido | Votos por galaxia (resto de desarrollo, 42.608) | Fallos |
|---|---|---:|---:|
| **Parada óptima** con modelo de votos | λ = 250 | **11,35** | 1,13 % |
| Umbral de probabilidad del mismo modelo | 0,015 | 11,81 | 0,95 % |
| Ventaja de m votos | m = 5 | 11,91 | 1,31 % |
| Dos señales | 4 unánimes, o ventaja de 6 | 13,08 | 0,86 % |
| Regla Beta (Adaptive-Consistency) | 0,95 | 13,96 | 0,72 % |
| Número fijo | 32 votos | 31,70 | 1,50 % |
| Pedir todo el panel | | 39,32 | 0 % |

**El más fuerte es la parada óptima: 11,35 votos.** La regla sencilla de «ventaja de 5» queda a un 5 % de ella.

## Uso

`decide.decide(rival, a, b, c)` devuelve `('pedir', None)` o `('parar', respuesta)`. Lee `tablas.npz`. Los nombres son `fijo`, `ventaja`, `beta`, `posterior`, `optima` y `dos_senales`.

## Cómo está hecho el modelo

Mezcla sobre una rejilla de proporciones de voto (paso 1/40), ajustada con las 3.000 de calibración. La probabilidad de fallar al parar usa una aproximación normal de los votos que faltan y el tamaño medio de panel restante. La parada óptima minimiza votos + λ × fallo por programación dinámica.

## Límites

- **Las rejillas de ajuste son gruesas.** El siguiente escalón de cada familia ya no cumplía; con escalones intermedios, alguno podría bajar algo más.
- El modelo es una aproximación; la promesa de riesgo no depende de él, porque se calibra contando fallos reales.
- La regla de dos señales se eligió en una rejilla de dos parámetros con corrección de Bonferroni.
- No vigilan cambios: si los datos del examen son distintos, no avisan.
- Las reglas no saben cuántos votos tiene el panel de cada galaxia.
