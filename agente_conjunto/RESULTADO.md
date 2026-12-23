# Resultado del examen del agente conjunto

23 de diciembre de 2026. Criterio, agente, rivales y análisis estaban congelados antes de abrirlo. Se pasó una vez: 60 vidas de 10 mundos con 17 configuraciones de agente y rivales, más 10 vidas de excepciones raras con tres de ellas. 0 mundos con error.

> **Revisado.** Un revisor aparte intentó tumbarlo y no pudo con los tres criterios. Sí corrigió varias frases, sobre todo lo que se decía «fuera de la biblioteca». Este texto ya lo recoge.

## Veredicto: pasa los tres criterios

| Criterio | Hacía falta | Salió |
|---|---|---|
| **C1.** Nota que falta algo | Avisar en el 50 % de los mundos ajenos | **100 %** (300 de 300) |
| **C2.** No se alarma en falso | Como mucho el 1 % | **0 de 300**; límite superior 1,2 % |
| **C3.** Le sirve para actuar | Más tareas que el mejor rival | **98,4 % frente a 96,7 %**: +1,7 puntos [+1,2 a +2,3] |

En los mundos con leyes ajenas falla 64 tareas de 2.400; el mejor rival, 146. Predice bien el 91 % de los efectos de las acciones ajenas; el rival, el 75 %. Señala 594 de las 600 acciones ajenas y ninguna de las 1.200 normales; el rival, 543.

El revisor rehízo todas las cifras con su propio programa y le cuadran. Un [segundo recuento](recuento_posterior_salida.txt), mío, cubre los tres criterios y los grupos de abajo.

## Lo que NO demuestra

**No inventa mecanismos desde cero.** Elige y combina piezas de una biblioteca que escribió quien lo construyó. Quien escribió el examen no la vio, pero coincidió con ella en buena parte. *(Análisis posterior: este reparto se hizo después de abrir el examen.)*

| Familias del examen | Tareas: agente / rival | Ventaja | Predicción: agente / rival |
|---|---|---|---|
| El mecanismo ya estaba en la biblioteca (F1, F2, F5, F8, F10, F12) | 98,8 / 93,0 | **+5,8** [+4,2 a +7,4] | 96,9 / 68,7 |
| Cabe en una tabla de dos variables (F3, F7, F11) | 99,3 / 99,8 | −0,5 [−1,1 a 0,0] | 98,9 / 96,6 |
| F4 y F6, solo los 31 mundos que la biblioteca no puede escribir | 85,5 / 83,1 | +2,4 [−2,0 a +6,6] | 60,6 / 49,4 |

- **Fuera de la biblioteca no hay ventaja demostrada en tareas.** El intervalo incluye el cero. En los 15 mundos de F6 no hay ninguna señal; en los 16 de F4 predice mejor, pero la biblioteca tenía una pieza parecida. Son pocos mundos: tampoco prueba que no la haya.
- **Corrección:** antes ponía aquí +2,7 [+0,5 a +4,9] para F4, F6 y F9 juntas. Estaba mal agrupado. F9 cabe en una tabla de tres variables, que tienen los dos, y parte de F4 y F6 sí se podía escribir.
- De las 83 tareas de ventaja, 69 salen del primer grupo. Ahí la biblioteca tenía la explicación exacta en las 57 acciones que miró el revisor.

**Parte de la ventaja es de planificar, no de aprender mejor.** El agente planifica teniendo en cuenta lo que recuerda del episodio; el rival solo lo hace en el primer paso. Con la forma de planificar del rival en F1, F8 y F10, la ventaja total baja de +1,7 a **+1,2** [+0,6 a +1,7]. Sigue pasando. No es trampa: para planificar así hace falta la explicación que el rival no tiene.

**Falta un rival de su misma clase.** Se comparó con catálogo, tablas y bosques. Ninguno busca leyes dentro de condiciones ni cosas ocultas. No sabemos si ganaría a otro método que sí lo haga.

**La alarma no es mérito solo del agente.** Los rivales comparten la misma pieza de sospecha y avisan en el 95 %. Además, el examen solo admitía leyes ajenas bien visibles: la mejor del catálogo tenía que fallar en al menos el 25 % de los casos. Con solo 100 observaciones sí hay mérito propio: el agente avisa en el 89 % y los rivales en alrededor del 30 %.

**Con excepciones raras falla.** Si la ley solo se rompe entre el 1 y el 10 % de las veces, avisa en 11 de 100 mundos. Sus tareas quedan igual que las de los rivales (97,9 % frente a 98,2 %).

## Qué pieza aporta

| Se le quita | Cambio en tareas | Conclusión |
|---|---|---|
| Inventar leyes | **−1,9** [−2,4 a −1,4] | Aporta casi todo. Sin ella empata con el rival (96,5 y 96,7) |
| Memoria | 0,0 [−0,3 a +0,3] | No se nota |
| Comprobación aparte | −0,2 [−0,5 a +0,2] | No se nota |
| Elegir qué explorar | 0,0 [−0,3 a +0,4] | No se nota |
| Método de reserva | −0,2 [−0,6 a +0,2] | No se nota |

La memoria no ayudó en vidas de 10 mundos: de los primeros a los últimos solo sube de 98,3 a 98,5. Las tareas estaban cerca del techo (99,3 %), así que quedaba poco sitio para ver mejoras.

## Con un tercio del presupuesto

Con 100 observaciones en vez de 300 mantiene la ventaja: 97,9 % frente a 95,8 % (+2,0 [+1,6 a +2,6]). Avisa en el 89 % de los mundos ajenos y los rivales en alrededor del 30 %.

## Pronóstico frente a lo ocurrido

| Pronóstico escrito antes | Salió |
|---|---|
| C1 por encima del 85 % | 100 % |
| Entre 0 y 2 falsas alarmas | 0 |
| Ventaja de +1,5 a +3 puntos | +1,7 |
| Casi todo lo aporta inventar | Sí |

## Qué cambia para lo siguiente

1. **El hueco es el de siempre:** crear piezas que nadie le haya dado. F6 y parte de F4 son el ejemplo.
2. **La memoria tiene que guardar piezas que sirvan dentro de otras leyes.** Hoy guarda leyes y explicaciones enteras. Hay que medirla por observaciones gastadas, no por tareas.
3. **La alarma necesita otra prueba para excepciones raras.**
4. **El próximo examen debe exigir que el mecanismo no esté en la biblioteca,** y comprobarlo con un programa. Las reglas de automejora ya lo piden para al menos 4 de las 6 operaciones.

## Límites

- Mundos artificiales y pequeños: 5 variables, 5 valores y 6 acciones.
- Que quien construyó el agente no vio el examen se apoya en su palabra y en las fechas de los archivos, que lo apoyan pero no lo prueban.
- El examen lo escribió otra IA, no una persona de fuera.
- El oráculo no sirve para comparar predicciones: su programa responde siempre «no cambia nada». Solo vale como techo en tareas.
- La predicción mide también lo que cada método aprende durante la propia prueba. Es igual para todos.
- Gasto de cálculo: 3,8 s por mundo de media, 16,5 como máximo; el rival, 2,4. Solo en aprender gasta unas 6 veces más (2,4 frente a 0,4).
- Hubo un trozo que no arrancó y un reinicio del Mac. Está en [INCIDENCIAS.md](INCIDENCIAS.md).

**Pasar este examen no es tener una IAG.**

Archivos: [análisis](ANALISIS_salida.txt), [criterio](PREREGISTRO.md), [familias](examen/FAMILIAS.md), [diario](DIARIO.md), [programas del revisor](revision_examen/grupo3.py), huellas en `RESULTADOS.sha256`.
