# Auditoría 23: politicas_contexto

23-12-2026. Sección 53 de `AUDITORIA_WEIGHTLAB.md` y carpeta `politicas_contexto/`. No se ha generado ninguna respuesta nueva ni se ha tocado nada de lo existente.

## Veredicto
**Las cifras son correctas; una explicación no.** Los datos no apoyan «leer menos ayuda»: con el mismo recorte, las políticas que buscan con BM25 o TF-IDF no mejoran al contexto completo de forma demostrada. Ayuda quitar estorbo **conservando la evidencia**. Además, el rival de búsqueda era flojo: uno sin entrenar, con un segundo salto, pasa del 27,7 % al 63,7 % de evidencia completa con 42 tokens más.

Lo que se sostiene (ejecutado):
- 15.072 de 15.072 huellas de prompts cuadran con el banco y la plantilla; 66 de 66 cifras comprobadas de `resumen.jsonl` salen iguales, y los aciertos de la tabla de la sección 53 también.
- 14 políticas de selección y `bm25_docs` superan al contexto completo tras corregir por 21 comparaciones (Holm).
- La mejora no viene de preguntas de elegir entre dos opciones: fuera de las 118 cuya solución es sí/no o ya está en la pregunta, I pasa de 29 a 74 aciertos.

## Fallos
**Medios**
1. **«Leer menos ayuda» atribuye mal la causa.** A y `A_bm25` gastan lo mismo (505 y 501 tokens): 140 y 97 aciertos, frente a 91 del contexto completo. Donde ambas conservan toda la evidencia (139 preguntas) la distancia baja a 59 y 50 (p = 0,06) y el completo da 39. (`comprobar.py`, punto 5; esos subgrupos son exploratorios.)
2. **Rival de búsqueda flojo.** `bm25_docs` manda siempre dos documentos y no sigue enlaces, en un banco de preguntas de varios saltos: conserva la evidencia completa en el 27,7 %. Ganarle no demuestra ventaja sobre una búsqueda razonable. Además, tras corregir por 20 comparaciones, ninguna política de selección le gana de forma demostrada (`prior`: 47/25, p = 0,013 sin corregir).
3. **No se dice que el filtro de documentos está entrenado** con etiquetas de evidencia de los mismos bancos, en otras filas (`bridge.py`; informe de LXII). `IAG_TODO_LO_UTIL.md`, línea 112, lo llama «sencillo». `INDICE.md` de reproducibilidad dice lo contrario y también mal: «la evidencia ya marcada». En `bridge.py` las etiquetas de examen solo sirven para puntuar.

**Leves**
4. «No ahorran tokens de salida; casi todas gastan un poco más»: la diferencia no está demostrada (I: +0,65 [−0,53 a +1,83]).
5. Las diferencias de 1 a 4 aciertos con el auditor no son de normalización: `contains` busca letras, no palabras. Con palabras completas salen los números publicados.
6. `analisis.py` y `cruce.py`, los que hacen las tablas, ya no funcionan: buscan las respuestas en una carpeta temporal que no existe. (Otro agente los repitió con las rutas cambiadas.)
7. `cruce.json` suma 19 políticas sobre las mismas 350 preguntas; sus 6.650 parejas no son independientes y no valen para calcular significación.
8. El criterio no tiene huella y todas las fechas de archivo son iguales (copia): que se cambió de 800 a 350 «antes de conocer resultados» descansa en su palabra. El criterio de parada sí es por tiempo.
9. Fuera de mi parte: `selector_contexto/curva.py` llama «calidad» a F1 > 0 porque el campo que busca no existe. `curva.json` da 53,7 % para A; lo correcto es 40,0 %.

## Mejoras medidas
**1. Rival sin entrenar con segundo salto** (`rival_dos_saltos.py`). BM25 con título, más puntos al documento cuyo título aparece en los ya elegidos. Pesos elegidos en 2.855 preguntas; cifras en las otras 350.

| Método | Evidencia completa | Tokens |
|---|---:|---:|
| `bm25_docs` (antes) | 27,7 % | 324 |
| **Dos saltos, 2 documentos** | **63,7 %** | 366 |
| BM25 de un salto, 4 documentos | 54,9 % | 556 |
| **Dos saltos, 4 documentos** | **88,9 %** | 589 |
| `prior`, entrenado | 100,0 % | 576 |

- El filtro entrenado sigue ganando en evidencia; su ventaja es mucho menor de lo que hacía pensar `bm25_docs`.
- **Aciertos: sin medir**, hacen falta respuestas nuevas. En las 189 preguntas donde el rival de 2 documentos manda un texto ya respondido por otra política: 91 aciertos, `prior` 85, `bm25_docs` 61. Es un subconjunto favorable al rival: no permite decir quién gana en las 350.

**2. Confirmación con más preguntas.** De E hay 3.205 respuestas y la sección 53 no lo usa. En las 2.855 fuera de las 350: 852 → 1.163 aciertos, **+10,9 puntos [+9,4 a +12,5]**, y mejora en los dos bancos. No es un examen externo: la política E se eligió mirando la evidencia de ese banco.

**3. Programa que arranca.** `comprobar.py` calcula las rutas, usa palabras completas y corrige por comparaciones. Antes, `analisis.py 350` omitía las 19 políticas y terminaba en error; ahora las cifras salen con una orden.

**4. Texto propuesto para la sección 53.** «Quitar documentos que estorban ayuda a este modelo pequeño si se conserva la evidencia; recortar lo mismo perdiéndola no mejora de forma demostrada. El filtro está entrenado con etiquetas de los mismos bancos. Falta compararlo en aciertos con una búsqueda de dos saltos.»

## Para PHI CORE
- **Ayuda, como hipótesis:** elegir qué recordar por lo que hace falta para la conclusión, no por parecido con la pregunta; seguir enlaces desde lo ya encontrado; y separar dos fallos, «faltaba el dato» y «estaba y no se usó».
- **No ayuda:** las variantes A a L. Ninguna supera al filtro solo (`prior`), y el modelo falla en torno al 60 % aun con toda la evidencia. Elegir contexto no es razonar.
- No he probado nada de esto dentro de `phi_core`.

## Lo que falta
- Generar las respuestas del rival de dos saltos (350 preguntas, 2 y 4 documentos) y de un modelo mayor.
- Solo leído: `runner.py`, `runner2.py`, `bridge.py`, `make_extra.py`, `crossfit.py`. No he repetido respuestas con el modelo.
- No he visto el código que entrena el filtro de documentos (LXII, LXIV), así que no descarto del todo una fuga. No hay señal clara: en 2Wiki deja documentos de más en unas 490 de 1.935 preguntas y pierde alguno en unas pocas.
- No he auditado `selector_contexto` ni `coste_total` más allá de lo citado.
- `rival_dos_saltos.py` tardó 49 segundos, más del límite de 40.
