# Auditoría 04: examinador, mundos de práctica, vida, examina y util/

23‑12‑2026. Originales sin tocar. Un intento anterior con este mismo número se cortó sin informe. Aproveché sus copias, las volví a medir y encontré un fallo en una de ellas (el del tope).

## Veredicto

La base del examen es justa: mismas preguntas, mismo ruido, mismas semillas, y aprendizaje y examen separados. **El resumen no sirve para la prueba de verdad:** se rompe con 12 vidas o más y hacen falta 24. El «0,38 frente a la Nueva» de v3 sale de 2 vidas y 20 de los 96 mundos: es una pista, no un resultado. Faltan además varios controles que REGLAS exige.

## Fallos

**Graves**
1. `util/resumen.py`, tabla `T`: llega a 11 vidas. Con 12 da `IndexError` (ejecutado con datos inventados de 11 y 12 vidas).
2. `util/resumen.py`, `all(m in R[k] for m in ms)`: tira todo mundo que no tenga todas las máquinas. En v3 usa 20 de 96 mundos y deja vacíos cadena, decide e índice. También calla las máquinas de nombre desconocido (`inventora_otra`).
3. `util/resumen.py`: un error del rival cuenta 960, no empate como piden las REGLAS. Simulación sin ningún efecto y con un 10 % de errores del rival: inventa un ahorro del 8 %. En v3 y v4 no hay errores guardados, así que **aún no ha cambiado ningún número**.
4. No encontré programa, en `maquina/` ni en `util/`, para: examinar vidas sin biblioteca (sin eso no se pasa el paso 1), repetir 10 mundos antiguos, falsas alarmas, segunda vida (paso 3), coste total de la vida, ni el mundo de calentamiento. Las máquinas de una vida corren en procesos sueltos y no alternadas, como piden las REGLAS.

**Medios**
5. `examinador.py`, `mundo()`: el tope de 30 s incluye copiar, examinar y los cierres intermedios, que no se cobran. Con tope de 1 s, una máquina con 0,31 s cobrados cae por «tope». En v4 lo máximo cobrado es 15,6 s y no hay topes.
6. El aviso `ITIMER_PROF` llega un 33‑43 % tarde en este Mac (límite 1 s: salta a 1,38‑1,42 s). «30 s» serían unos 40.
7. Las preguntas llevan escritas transiciones reales (previo, acción previa → estado). Una Nueva tramposa que las aprende saca 0,99 con 15 observaciones; la honrada, 0,27, y no llega al 95 % con 120. **Nueva, Memoria y Referencia no hacen esa trampa** (comprobado en un mundo). La Inventora y el Compresor usan el mismo `predice`, pero no los he pasado por el detector.
8. `cerca()` no descarta las parejas que la vida ya usó en el papel «dentro»: 28 de 288 leyes (10 %) en las vidas 1‑12. Y en 8 de esas 12 vidas las seis operaciones no salen por igual (de 3 a 5 usos), porque un mundo rechazado gasta turno.
9. Se aprueba sin saber la ley nueva: en v4, 45 de 344 mundos aprobados (13 %) aciertan menos del 80 % en las leyes ajenas. Reparto parecido entre máquinas (14 de 102, 17 de 124, 14 de 118).
10. `coste_ajeno` no se debe usar: el mundo se corta al aprobar en total, y sale 960 en 308 de esos 344.

**Leves**
11. `igual(a, b)` y `igual(b, a)` pueden discrepar con disfraces max, min y producto. En 876 pares de operaciones reales no pasó nunca.
12. Desde `env.step.__closure__` se alcanza el mundo entero. Ninguna máquina de las leídas lo hace.
13. El cálculo cobrado varía con la carga: el mismo mundo dio 2,40, 1,99 y 1,95 s. A 0,02 s por observación, son unas 22 observaciones de diferencia.
14. `rival_agente.py` y `compara.py` cargan el agente desde una carpeta temporal, que se puede borrar. `compara.py` además ya no encaja con `mundos_practica.py` (leído: recoge 2 valores de `vida`, que da 3).

**Bien:** las huellas de `practica/v4/codigo` coinciden con los programas actuales; las de `CONGELADO_REGLAS` también; los mundos de cada vida van seguidos y sin huecos.

## Mejoras medidas

| Archivo nuevo | Antes | Después |
|---|---|---|
| `resumen2.py`: 24 vidas | se rompe con 12 | intervalo del 95 %: contiene el valor el 94‑96 % de las veces |
| `resumen2.py`: mundos de v3 | 20 mundos, solo «cerca» | cada pareja con todos sus mundos, y avisa de los que faltan |
| `resumen2.py`: 10 % de errores del rival, sin efecto | ahorro falso del 8 % | −5 %, no gana |
| `resumen2.py`: `paso2`, un tipo de cuatro empeora | sin mirar cada tipo pasaría el 99 % | 0 %; si ahorra en los cuatro, pasa el 99,5 % |
| `resumen2.py`: `welch`, control sin biblioteca | no existía | falso positivo 2,7 % |
| `examinador2.py`: tope | cae con 0,31 s cobrados de 1; salta un 40 % tarde | no cae; corta el cierre de 1,2 s |
| `examinador2.py`: `aprende_examinandose` | trampa invisible | detecta la tramposa y absuelve a tres honradas |
| `mundos_corregido.py` (vidas 1‑3) | 6 de 72 parejas repetidas; vida 2 con reparto 5,5,4,4,3,3 | 0 de 72; siempre 4 de cada |
| `examina2.py` | no admite vidas sin biblioteca | las examina (probado con un mundo de la Nueva) |

`examinador2.py` da el mismo coste y las mismas notas que el original en 2 mundos, los dos con la Referencia. Los otros intentos no acabaron en 40 s.

**v3 con las cuentas corregidas** (2 vidas, no decide nada). Ahorro de la Inventora en «cerca»:
- Frente a la Nueva: 59 % [46, 69] en observaciones, pero 25 % contando el cálculo.
- Frente a la Memoria: 60 % [−150, 94]. No gana.
- Frente a la Inventora de otra vida: 60 % [50, 68].

v3 se hizo con el programa anterior y vidas de 60 mundos.

`mundos_corregido.py` cambia los mundos: no se puede mezclar con lo ya corrido en v4. Usar `examinador2.py`, `resumen2.py` y `regresion2.py`; las versiones sin el 2 son del intento anterior.

## Lo que falta

- Programar los controles del punto 4 antes de congelar.
- Probar `examinador2.py` con más mundos y con las máquinas ya vividas.
- No he mirado el motor a fondo (solo leído), ni ejecutado al agente rival, ni `cola.sh`, `vidas.sh` o `freno.sh` (leídos). No he recalculado los g/h/n/r/s y `roles_*.txt` de `practica/`.

## Para PHI CORE

**Ayuda:** el detector de copias que aprenden al examinarse, contar por vidas, el control sin biblioteca y cobrar también el cálculo.
**Ojo:** `Fachada` (`phi_core/nucleo.py`, líneas 119‑123) entrega los métodos del propio mundo, así que `f.step.__self__` llega a `limpio`. Lo he leído, no ejecutado. Si la máquina escribe sus propios programas, el mundo debería ir en otro proceso.
**No ayuda:** presentar el 0,38 como prueba de que aprende a aprender. El paso 3, que es el que lo mide, no tiene programa.
