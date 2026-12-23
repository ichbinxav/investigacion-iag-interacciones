# Piloto de revisión humana por tandas

> **Corregido tras la revisión (23-12-2026).** Manda este recuadro si contradice al texto.
> - La regla aprendida **no cumplió el criterio fijado antes** y por eso se usa la sencilla. No es que la sencilla gane: la aprendida gana en 3 escenarios, pierde en 3 y empata en los 2 bancos reales.
> - El 58 % es lo que detecta el proceso de revisor **y** árbitro, cuando los dos deben discrepar. Una sola persona discrepa en el 74 % de los errores, con más falsas alarmas.
> - Con menos de 30 controles no conviene dar certificado: sin corregir por controles, el de errores totales falló hasta el 6,25 % en CIFAR-10H, por encima del 5 %.

23 de diciembre de 2026. Material listo para un cliente y prueba del programa. Aún no se ha usado con ningún cliente.

## En pocas palabras

- **El certificado aguanta.** En las pruebas nunca falló más de lo prometido cuando los controles del revisor eran errores reales.
- **Revisar por daño esperado es mejor que revisar al azar**, entre un 11 y un 44 % menos de coste de errores en simulación, un 12 % en un clasificador real de dígitos y **solo un 3 % en CIFAR-10H**.
- **Mi idea de aprender la prioridad durante la semana 1 no superó el criterio.** El programa sale con la regla sencilla: (1 − confianza) × coste.
- **El certificado cuesta.** Dedicar todo el cupo a lo menos seguro suele dejar menos errores, pero no permite saber cuántos quedan, y a veces declara limpio un lote que no lo está.
- **El punto débil es la persona.** En CIFAR-10H, revisor y árbitro solo detectaron el 58 % de los errores reales del sistema.

## Qué hay en la carpeta

| Archivo | Para qué |
|---|---|
| `PROTOCOLO_CLIENTE.md` | Dos semanas, papeles, muestra, parada y criterio de éxito |
| `plantillas/` | Reunión inicial, tabla de consecuencias, controles, lote y hoja diaria |
| `revision.py` | El programa. Solo necesita Python; no usa internet |
| `ejemplo_simulado/` | Piloto completo inventado, con su certificado |
| `PREREGISTRO.md`, `pruebas/` | Criterios previos, código, registros y resultados brutos |

## Qué se midió

Coste de los errores que quedan en la semana 2, con el mismo cupo para todos. Negativo es mejor.
«Regla sencilla» = lista «siempre persona» + (1 − confianza) × coste + muestra al azar. Los pares dan revisor perfecto / revisor que omite el 10 %.

| Banco | Tipo de prueba | Regla sencilla frente a azar con la misma lista | Aprendida frente a sencilla |
|---|---|---:|---:|
| S1 confianza bien calibrada | simulado | −44 % / −37 % | **+5,3 %** / +4,1 % |
| S2 confianza inflada | simulado | −40 % / −33 % | +2,2 % / +2,4 % |
| S3 un tipo falla con mucha confianza | simulado | −19 % / −16 % | −21 % / −17 % |
| S4 la confianza no informa | simulado | −13 % / −11 % | −15 % / −11 % |
| S5 el fallo aparece en la semana 2 | simulado | −19 % / −16 % | −4 % / −3 % |
| S6 sistema muy bueno | simulado | −43 % / −36 % | **+22 % / +16 %** |
| CIFAR-10H, votos reales | medido | −2,9 % (−3,7 a −2,2) | −0,3 % (−1,0 a +0,3) |
| Dígitos, clasificador real | medido, revisor supuesto perfecto | −12 % (−14 a −10) | −1,1 % (−2,7 a +0,5) |

Frente a ordenar solo por confianza, sin costes, la regla sencilla deja entre un 8 y un 23 % menos de coste en simulación, un 5 % menos en dígitos y lo mismo en CIFAR-10H.

### Criterios fijados antes

| Criterio | Resultado |
|---|---|
| 1. El certificado falla como mucho el 5 % | **Se cumple.** Máximo 4,8 % con revisor perfecto, 1,25 % con revisor imperfecto corregido y 0 % en CIFAR-10H con controles reales |
| 2. La regla aprendida mejora al menos un 20 % al azar con lista | **No se cumple** en CIFAR-10H (−3,3 %), dígitos (−13 %) ni S5 con revisor imperfecto (−18,4 %) |
| 3. La aprendida no pierde más de un 5 % y gana un 10 % en S3 y S4 | **No se cumple:** pierde en S1 y S6. Por eso queda apagada |
| 4. Controles inventados: el certificado falla más del 5 % | **No confirmado** en CIFAR-10H (máximo 2,0 %) |
| 5. Menor confianza sin muestra al azar | En S3 y S5 dice «limpio» en el 3–5 % de las repeticiones, y **siempre se equivoca**. En S4 lo dice en el 21–25 % y se equivoca en 1 de cada 11 o 12 |

### El revisor y los controles

Detección en CIFAR-10H: **58 %** en errores reales del sistema, 72 % en errores que otra persona ya había encontrado y 99 % en errores inventados. Las personas fallan en las mismas imágenes que el sistema.

En CIFAR-10H los controles inventados no rompieron el certificado porque la cuenta lleva margen y había pocos errores. Un cálculo posterior muestra que eso no basta: con esa misma detección, el certificado sería falso el 13 % de las veces si el 2 % de los casos son errores, y el 28 % si lo son el 5 %. Con controles reales no pasa del 0,3 %. **Por eso los controles deben ser errores reales.**

### Lo desfavorable

- **Se consigue menos veces de lo que gustaría.** Con 60 al azar al día y tolerancia del 2 %, la regla sencilla obtuvo el certificado en S1 el 80 % de las veces con revisor perfecto y el 41 % con el imperfecto, aunque la tasa real rondaba el 0,4 %.
- **En CIFAR-10H, con controles reales, no lo obtuvo nunca**, aunque solo quedaba un 0,76 % de errores graves: con un 58 % de detección, la cota sube al 5,4 %.
- **La muestra al azar quita cupo.** Poner todo el cupo en lo menos seguro dejó un 23 % menos de coste en S1 con revisor perfecto, un 11 % menos en CIFAR-10H y un 63 % menos en dígitos. En S3, S4 y S5 dejó más.
- La tolerancia del 0,1 % no se puede certificar con 400 casos al día, ni revisándolo todo.

## Por qué vale la cuenta (demostrado)

En cada tanda quedan M casos tras apartar los dirigidos, con E errores desconocidos, y se sortean a. La regla y la lista se fijan antes de la semana, así que los sorteos no dependen unos de otros.

1. Los errores detectados son una suma de variables independientes de sí o no: la hipergeométrica lo es, y sigue siéndolo si el revisor detecta cada error con cierta probabilidad.
2. Su media es al menos f · s · E total, con f la menor fracción a/M y s la detección media del revisor.
3. Por el teorema de Hoeffding (1956), ver k o menos es como mucho tan probable como en una binomial con la misma media, siempre que k no pase de la media menos 1. El programa impone esa condición.
4. Por tanto, con el límite superior exacto de la binomial, p, quedan como mucho n · p / (f · s) − k errores.
5. El riesgo del 5 % se reparte: 4 % para el sorteo y 1 % para estimar s con los controles.

Se enumeraron además 52.596 configuraciones pequeñas de forma exacta: en ninguna se superó el riesgo declarado.
**Supuestos:** el revisor acierta o falla cada caso por separado; los controles son al menos tan difíciles como los errores reales; el sistema no cambia durante la semana. Con menos de 30 controles, el certificado avisa de que supone un revisor perfecto.

## Antecedentes

No hay novedad estadística. Sortear una muestra de lo no revisado es la «prueba de elusión» de la revisión documental, y hay reglas de parada con garantía publicadas ([Lewis, Yang y Frieder, 2021](https://arxiv.org/abs/2108.12746)). La cota de Hoeffding está resumida en [Tang y Tang](https://arxiv.org/pdf/1908.10024); no se consultó el artículo original de 1956. La búsqueda fue breve y no se buscaron productos parecidos.
Del trabajo propio se usaron dos lecciones: en Covertype la última ronda dirigida no encontró nada y quedaba una excepción (IX), y en CIFAR-10H importa cómo se compran los votos (LII y LV).

## Límites

- En CIFAR-10H el «sistema» son 3 votos humanos, no una IA; confianza, revisor y árbitro salen de otros votos. Los costes son inventados y se reparten al azar.
- Las repeticiones de CIFAR-10H y dígitos reutilizan las mismas imágenes: los intervalos miden el sorteo, no otros clientes.
- Los escenarios simulados los elegí yo antes de medir.
- El certificado no cubre los casos que revisó una persona, ni semanas futuras.
- El certificado se refiere a dos cifras, cada una al 95 % por separado.
- El tiempo por revisión no se ha medido. A 1,5–2 minutos, 106 casos son entre 2 h 40 min y 3 h 30 min al día (supuesto).
- Tras medir se cambió el programa: aprendizaje apagado, sin cifras parciales, configuración protegida y mensajes. Las funciones medidas no cambiaron: un tramo repetido dio un archivo idéntico.

## Cómo repetirlo

`pruebas/banco.py ESCENARIO DETECCIÓN REPETICIONES INICIO votos.npz`, luego `pruebas/analizar.py`. Semillas: 1000 + número de repetición. Los votos no se copian aquí por tamaño; proceden de `cifar10h-raw.zip`, SHA-256 `4b0283f9b2ae72a616eeb4a2a38474cc2a238eb041bfb8df5ead3a8a47f35aa3`, y ahora están en una carpeta temporal que puede borrarse. El programa se prueba entero con `pruebas/extremo_a_extremo.py`.
