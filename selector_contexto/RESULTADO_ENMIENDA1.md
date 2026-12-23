# Selector de contexto: parar con garantía frente a mandar siempre k

> **Corregido tras la revisión (23-12-2026). Manda este recuadro si contradice al texto.** El revisor reprodujo todas las cifras y no encontró fugas. Lo que cambia (sus cálculos; no los he repetido yo):
> - **Los intervalos del ahorro eran demasiado estrechos:** no contaban el azar de las 539 preguntas de calibrar. Al repartir de nuevo calibrar y medir 599 veces, el ahorro de UMBRAL frente a FIJO a α = 2 % va de −27,5 % a −0,5 % (mediana −15,5 %), y el contexto enviado, del 52 % al 74 %. **El criterio «parar ahorra al menos un 15 %» se cumple en el 55 % de los repartos: no está demostrado.**
> - **El segundo salto sí aguanta:** PUENTE manda entre un 12 % y un 39 % menos que FUERTE.
> - **A igual fallo real, bien calculado:** por frases UMBRAL ahorra −11,9 % [−16,6 a −4,2], −16,7 % [−23,3 a −5,1] y −13,6 % [−19,2 a −5,0] a 1, 2 y 5 %. Por documentos, −8,9 %, −7,4 % y −12,5 %, y solo el último es significativo. Mi «+1,8 % (pierde)» era un fallo de mi rejilla.
> - **«Sirve con cualquiera» solo vale en la comparación registrada.** A igual fallo real, BM25 y CLAS pierden: sirve en 3 de 5.
> - **La garantía:** por frases, 4 de 40 casos pasan el límite corregido, todos del buscador FUERTE; 15 de los 40 por documentos son triviales, porque mandan el 100 %. Lo demostrado es que **se cumple de media para PUENTE** (16 casos de 16). En HotpotQA falla más de lo prometido: 4,3 %, 8,8 % y 19,3 % a α = 2, 5 y 10 %.
> - **«BM25 no puede garantizar nada» vale para este montaje:** una sola consulta, y bancos cuyos distractores se eligieron por parecerse a la pregunta. No se probó un BM25 de dos pasadas.
> - **Huellas:** `medir.py` se amplió después de la primera salida para añadir lo posterior. La parte registrada está en `medida_doc_registrada.txt`, idéntica a las primeras líneas de `medida_doc.txt`. PUENTE lleva dos rasgos que la enmienda no describía (si el documento está entre los tres primeros de la primera pasada y, por frases, si la frase nombra el título de otro documento).


23 de diciembre de 2026. [Criterio](PREREGISTRO.md) y [enmienda](ENMIENDA_1.md) escritos antes de medir. Todo se mide en 1.619 preguntas que no se usaron para entrenar ni para calibrar. Programas: [rasgos](prep.py) y [medida](medir.py). Salidas: [por documentos](medida_doc.txt) y [por frases](medida_frase.txt).

## En corto

- **Con garantía de dejarse algo necesario en un 2 % de las preguntas como mucho, basta con mandar el 62 % del contexto.** Con un 5 %, el 40–45 %. Medido fuera de muestra, y la garantía se cumple.
- **Lo que más pesa es el buscador, no la regla de parada.** Añadirle el segundo salto recorta un 25 % más de contexto. La regla de parada añade entre un 6 y un 13 % frente a un rival fijo bien hecho.
- **El buscador clásico (BM25) no puede dar ninguna garantía** sin mandarlo casi todo: en estas preguntas deja un documento necesario en el último puesto demasiadas veces.
- **Nuestro selector reconstruido es peor que el histórico:** para fallar un 1 % necesita el 71–77 % del contexto, y el histórico marcaba el 37–45 %. El histórico estaba ajustado mirando estas mismas preguntas, así que no son comparables, pero hay margen de mejora en el buscador.

## Los cuatro criterios de la enmienda

| Criterio | Resultado | ¿Cumple? |
|---|---|---|
| **La garantía vale** (como mucho 2 casos de 40 por encima del límite) | 8 de 40 por encima | **No, tal como lo escribí.** El límite estaba mal planteado: no contaba el azar de las 539 preguntas de calibrar. Con el límite correcto son 2 de 40, lo esperable por azar *(posterior)* |
| **Parar ahorra** (al menos 15 % menos que FIJO con el mejor buscador, α = 2 %) | −19,6 % [−20,9 a −18,3] | **Sí en este reparto; no demostrado** (ver el recuadro) |
| **Sirve con cualquiera** (ahorro en 4 de 5 buscadores) | Sí en DENSO, CLAS, FUERTE y PUENTE; no en BM25 | **Sí** |
| **El segundo salto aporta** | PUENTE manda un 25,4 % menos que FUERTE [−26,6 a −24,2] | **Sí** |

## Las cifras, por documentos

| Buscador | Regla | Garantía 2 %: fallos reales | Contexto enviado |
|---|---|---:|---:|
| BM25 | cualquiera | 0,0 % | 100 % |
| DENSO | UMBRAL / FIJO | 1,2 % / 0,0 % | 95,8 % / 100 % |
| FUERTE | UMBRAL / FIJO | 2,4 % / 2,0 % | 83,0 % / 92,8 % |
| **PUENTE** | **UMBRAL** / FIJO | **2,0 %** / 1,2 % | **61,9 %** / 77,1 % |

Por frases, PUENTE con UMBRAL manda el 61,2 % con un 1,8 % de fallos; con garantía del 5 %, el 40,5 %.

## La comparación más dura *(posterior)*

FIJO solo puede elegir números enteros de documentos, así que se pasa de prudente. Si se le deja mezclar dos tamaños para clavar el mismo porcentaje real de fallos, la ventaja de UMBRAL baja:

| Buscador | Fallos reales 1 % | 2 % | 5 % |
|---|---:|---:|---:|
| PUENTE, por documentos | ~~+1,8 %~~ −8,9 % | ~~−5,8 %~~ −7,4 % | ~~−10,2 %~~ −12,5 % |
| PUENTE, por frases | −8,9 % | −9,7 % | −12,9 % |
| FUERTE, por frases | −7,4 % | −5,1 % | −8,0 % |
| BM25 y CLAS | pierde entre un 1 y un 5 % | | |

**Conclusión honesta:** con un buen buscador, parar por umbral ahorra entre un 7 y un 17 % frente al mejor rival fijo, con claridad solo por frases. Con un buscador flojo no ahorra nada.

## Límites

- **La garantía es de media, no por banco.** A α = 2 %, en HotpotQA falla un 4,3 % y en 2Wiki un 0,6 %. Para un cliente hay que calibrar por tipo de pregunta.
- Mide evidencia conservada, no respuestas finales. Eso viene después, con generación.
- Los buscadores entrenados usan solo 1.047 preguntas.
- Calibrar un buscador por predicción conforme ya está publicado. Esto mide cuánto vale en nuestros datos, no reclama la idea.
- La mitad de medir ya está vista: cualquier mejora del buscador hay que validarla con preguntas nuevas.
