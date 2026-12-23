# Auditoría 03: `automejora/maquina/motor.py`

23-12-2026. Huella auditada: `ace1c13f…`, la misma que `practica/v4/codigo/HUELLAS.txt`. No se ha tocado.

## Veredicto

**Las cuentas del motor son correctas**, salvo un fallo pequeño en la familia `nci`. **El problema es el cálculo:** en la práctica v4 la Inventora ahorra observaciones, pero al precio de las reglas gasta en total más que la Memoria y que el Compresor. Solo he conseguido una corrección, y no mejora de forma medible el acierto.

## Fallos

**Medio. El ahorro no paga el cálculo.** `coste_total_v4.py`, en los mundos ya vividos por las tres máquinas (tanda sin acabar, a 0,02 s por observación):

| Vida | Mundos | Inventora: obs / total | Memoria: obs / total | Compresor: obs / total |
|---|---|---|---|---|
| 1 | 100 | 25.680 / 50.482 | 31.470 / 49.232 | 27.990 / 41.550 |
| 2 | 81 | 24.000 / 46.052 | 26.520 / 42.210 | 24.600 / 37.041 |
| 3 | 75 | 20.520 / 39.026 | 24.480 / 38.679 | 21.450 / 33.812 |

- En observaciones ahorra del 10 al 18 % frente a la Memoria y del 2 al 8 % frente al Compresor.
- En coste total paga del 1 al 9 % más que la Memoria y del 15 al 24 % más que el Compresor. A 0,2 s por observación gana a la Memoria en las tres vidas; al Compresor, en dos.
- Si sigue así, fallaría «¿Sale a cuenta?», que exige gastar menos que la Memoria.
- Límites: tres vidas de práctica y CPU medida con el ordenador muy cargado, lo que puede inflarla.

**Medio. La Memoria es un rival flojo.** En esas vidas gasta más observaciones que el Compresor (31.470 frente a 27.990, 26.520 frente a 24.600 y 24.480 frente a 21.450). Ganar solo a la Memoria dice poco: hay que publicar al lado el Compresor. No he comprobado si la Memoria gana a la Nueva.

**Leve. `nci` en casillas sin ver** (`_llena`, línea 327, y `dist`). Da 0,2 a cada una de las dos leyes y 0,6 a valores que no existen. En una mezcla a partes iguales, la otra ley pesa 0,714 en vez de 0,5.

**Leve. Un comentario dice de más** (`_entera`). «Lo no visto queda solo como sospecha», pero esas casillas salen con probabilidad 0,84, por encima del umbral de 0,75, y `sabe()` las da por sabidas.

**Leve. Una prueba dejaba un hueco.** `util/prueba_cuentas.py` anula `_cuenta`, así que nunca comprobaba `_rellena`, que es lo que completa las piezas dentro del mundo.

## Lo que está bien

- **Puntuación:** repetí `prueba_cuentas.py 1 6`. Las 21 familias coinciden (error máximo 0,0009 nats).
- **`_rellena`:** `prueba_rellena.py`, con una cuenta escrita aparte dato a dato. En 441 hipótesis de 6 familias, el error máximo es 0,0017 nats al puntuar y 0,00001 al predecir.
- **Tablas nuevas:** en 2 mundos, la predicción cumple la regla de la cadena en las 8 familias que salieron. Esa prueba usa `_llena` del propio motor, no es del todo independiente, y no veía el fallo de `nci` porque `dist` renormaliza.
- **Atajos de búsqueda:** quitarlos multiplica el cálculo por 2 (60 observaciones) o por 3 (180) y no cambia el acierto (+0,0006 ± 0,0012 en 24 mundos).
- **v4:** ningún error ni tope; el mundo más caro costó 15,6 s de los 30.

## Mejoras medidas

| Cambio | Antes | Después | ¿Vale? |
|---|---|---|---|
| Arreglo de `nci` (`crea_motor_corregido.py`, `prueba_nci.py`) | peso 0,714 | 0,500 | Sí, como corrección |
| Prueba de `_rellena` | sin probar | 441 hipótesis | Sí |
| Ruido con evidencia exacta, junto con el arreglo de `nci` | acierto 0,824 | 0,824 (−0,0002 ± 0,0012) | No |
| No guardar la «sospecha» en casillas no vistas: Inventora, leyes ajenas, 120 obs | 0,604 | 0,623 (+0,019 ± 0,027) | Sin decidir: una sola vida |
| Lo mismo en la Memoria | 0,536 | 0,534 (−0,002 ± 0,009) | No |
| Recortar cálculo sin cambiar resultados | 1 | entre 0,84 y 1,09 | No: idéntico en 22 mundos, pero no más rápido |

Los intervalos son entre mundos, no entre vidas. No conviene cambiar `motor.py` a mitad de v4; el arreglo de `nci`, para la versión siguiente.

## Para PHI CORE

**Ayuda:** integrar cada casilla en vez de ajustarla, completar una pieza vieja con los datos nuevos y comprobar cada cuenta con otra escrita aparte. **No ayuda tal cual:** la búsqueda recorre todas las parejas y órdenes de una lista de formas escrita a mano; crece deprisa y no inventa formas nuevas. Lo primero sería elegir qué piezas probar, para que recordar abarate también el cálculo.

## Lo que falta

- No he mirado la exploración (`_elige`), ni probado aparte `_alinea`, `_suma` y `_ordena`; de esas tres solo he leído el código y lo que dijo la revisión anterior.
- No he pasado el examen de práctica ni he medido el arreglo de `nci` por separado en acierto.
- La prueba de la «sospecha» se quedó en una vida de las tres previstas porque el disco se llenó hacia las 11:16. El freno de v4 anotó una pausa a esa hora con 116 MB libres y a las 11:17 siguió; ahora hay 2,4 GB libres y sus 8 procesos corren. Puede repetirse.
