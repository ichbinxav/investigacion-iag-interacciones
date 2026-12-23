# Piloto de dos semanas: qué debe revisar siempre una persona

> **¿Qué pasa cuando el sistema se equivoca, y cuáles de esos errores tendría que revisar siempre una persona?**

Al terminar, el cliente tiene la lista de casos que siempre revisa una persona, la lista de errores encontrados y un certificado que dice cuántos errores graves pueden quedar, como máximo, en lo que nadie revisó a propósito.

## Antes de empezar

1. Reunión inicial con `plantillas/reunion_inicial.md`. Sale `consecuencias.csv`: tipos de caso, qué pasa si fallan, coste, grave sí o no, siempre persona sí o no.
2. 60 **controles**: errores reales del sistema, conocidos por reclamaciones, devoluciones u otra vía que no sea revisar casos. No valen los inventados: son demasiado fáciles.
3. Dos personas formadas (revisor y árbitro) y alguien con autoridad para parar el sistema.
4. El sistema queda en una versión fija durante cada semana.
5. Se rellena y firma `config.json`: tolerancia, cupo y muestra. **Desde ahí no se cambia hasta acabar la semana**; el programa lo impide.

## Tamaño de muestra

Ejemplo: 400 casos al día, 40 dirigidos, 5 días y 60 de 60 controles detectados.

| Tolerancia de errores graves | Al azar al día si se admiten 0 graves en la muestra | 1 grave | 2 graves |
|---|---:|---:|---:|
| 5 % | 14 | 21 | 28 |
| **2 %** | 34 | **51** | 66 |
| 1 % | 66 | 98 | 122 |
| 0,1 % | imposible | imposible | imposible |

Con 57 de 60 controles, el 2 % pide 37, 56 y 72. Con 35 de 60 pide 74, 112 y 143: **un revisor flojo duplica el trabajo.**
Propuesta de partida: **60 al azar + 40 dirigidos + 6 controles al día**, tolerancia del 2 %. Se aprueba con hasta 1 grave en 300. Si la tasa real es del 0,2 %, se consigue unas 9 de cada 10 veces; si es del 1 %, no llega a 3 de cada 10.
Para otros números: `python3 revision.py planificar --casos 250 --tolerancia 0.03 --dirigidos 25 --acertados 57`.

## Cada día (10 tandas)

| Paso | Quién | Qué |
|---|---|---|
| 1 | Cliente | Deja el lote del día en `lotes/lote_01.csv`: `id;tipo;decision;confianza` y, si quiere, `enlace` |
| 2 | Programa | `revision.py preparar CARPETA 1`. Elige y mezcla. **El revisor no ve la decisión del sistema, ni la confianza, ni por qué le toca cada caso** |
| 3 | Revisor | Rellena `colas/cola_01.csv`: respuesta, minutos y nota. Si duda, escribe `NS` |
| 4 | Programa | `revision.py cerrar CARPETA 1`. Si hay discrepancias, crea `colas/arbitraje_01.csv` |
| 5 | Árbitro | Decide las discrepancias; se repite `cerrar` |
| 6 | Responsable | Corrige los errores, comenta los graves ese mismo día y anota en `hoja_diaria.csv` |

Qué elige el programa: primero todos los de «siempre persona», aunque superen el cupo; después los de mayor daño esperado, (1 − confianza) × coste; y por último una muestra al azar de todo lo demás.
Si una respuesta solo puede juzgarse como buena o mala (un texto, por ejemplo), se pone `"modo": "juicio"`; entonces el revisor sí ve la decisión y escribe `si` o `no`.
La carpeta `privado/` no se enseña a los revisores.

## Semana 1 y semana 2

- **Semana 1:** se aprende. El viernes, `revision.py aprender` saca `informes/tabla_por_tipo.csv` y se vuelve a hacer la pregunta central con esos datos. El cliente puede pasar tipos a «siempre persona» o cambiar costes.
- **Semana 2:** se comprueba con esa lista ya fija. Al final, `revision.py certificar CARPETA 2`.

## Reglas de parada

- **Parar el sistema y revisarlo todo** si el programa escribe `PARAR`: la tasa de errores graves fuera de lo dirigido supera la tolerancia casi con seguridad. Con 60 al azar por día y tolerancia del 2 %, salta con 6, 9, 11, 13 y 15 graves acumulados en la muestra tras 1, 2, 3, 4 y 5 tandas. Es un freno para fallos grandes: con un 15 % de graves salta el primer día 9 de cada 10 veces; con un 5 %, solo en 6 de cada 10 semanas.
- **Parar ese tipo de caso** si aparece un error que no se puede deshacer fuera de la lista «siempre persona». Se añade a la lista y se empieza una semana nueva.
- **No se para antes por ir bien.** El certificado se calcula una sola vez, al acabar la semana; el programa no enseña cifras parciales.
- Si no se demuestra, **no se repite la cuenta**: se hace otra semana con casos nuevos.

## Criterio de éxito (se firma antes)

1. Certificado de la semana 2: `CUMPLE`.
2. El revisor y el árbitro detectan al menos 48 de los 60 controles.
3. Lo elegido por riesgo contiene al menos el doble de errores por cada 100 revisados que lo elegido al azar. El certificado trae las dos cifras.
4. Al menos 9 de las 10 colas se cierran en el día.

| Resultado | Qué se hace |
|---|---|
| Se cumplen los cuatro | Seguir con esta regla y un certificado cada semana |
| Falla el 1 y hubo pocos graves en la muestra | Falta muestra: otra semana con más casos al azar |
| Falla el 1 y hubo muchos graves | El sistema no está listo: ampliar «siempre persona» o corregirlo |
| Falla el 2 | Mejorar las instrucciones o el revisor antes de fiarse de ninguna cifra |
| Falla solo el 3 | La confianza del sistema no sirve para elegir: revisar por tipo y al azar |
| Falla solo el 4 | Bajar el número de casos dirigidos, nunca la muestra al azar |

Los umbrales 48 de 60, el doble y 9 de 10 son propuestas razonables, no resultados medidos.
