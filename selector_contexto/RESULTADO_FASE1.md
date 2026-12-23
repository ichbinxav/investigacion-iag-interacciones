# Selector de contexto, fase 1: coste frente a calidad de la respuesta

> **Corregido tras la revisión (23-12-2026). Manda este recuadro si contradice al texto.**
> - **La tabla pareada de abajo usa la variante I, la mejor de las 12.** Eso es justo lo que el propio texto llama trampa. La política principal, E, sí tiene respuestas (en la carpeta de la campaña). Con E, por [programa propio](pareado_E.py):
>   - **Frente a todo el contexto, en las 3.205 preguntas: +11,5 puntos [+10,0 a +13,0] y −54,7 % de coste [−55,4 a −54,0].** Es la cifra más firme de todo esto.
>   - Frente a BM25 con dos documentos, en 400: +6,0 puntos [+1,2 a +10,8] y +39,8 % de coste. La ventaja de acierto sale casi entera de una mitad de las preguntas (+10,7) y no de la otra (+1,5): es frágil.
> - `pareado_salida.txt` estaba vacío por un error mío al guardarlo; ya está regenerado.


23 de diciembre de 2026. [Criterio escrito antes](PREREGISTRO.md) (huella en `PREREGISTRO.sha256`). **No se ha generado ninguna respuesta nueva:** todo sale de las 350 preguntas ya generadas en `politicas_contexto/resultados`, recontadas con [programa propio](pareado.py) y comparadas pregunta a pregunta.

## El resultado

| Método | Respuestas correctas | Entrada (tokens) | USD por 1.000 preguntas |
|---|---:|---:|---:|
| **Selector, 12 variantes** | **39,1 a 42,0 %** | 403 a 576 | 0,99 a 1,33 |
| BM25 por documentos | 34,3 % | 324 | 0,82 |
| BM25 o TF-IDF dentro de un plan | 28,0 a 30,0 % | 481 a 501 | 1,15 a 1,18 |
| **Contexto completo** | **26,3 %** | 1.186 | 2,55 |

Comparado pregunta a pregunta, con intervalos del 95 % por remuestreo:

| | Calidad | Coste |
|---|---|---|
| **Selector frente al contexto completo** | **+15,7 puntos** [+10,9 a +20,6] | **−61,1 %** [−64,7 a −57,7] |
| **Selector frente a BM25 por documentos** | **+7,7 puntos** [+2,6 a +12,9] | **+20,6 %** [+13,2 a +28,2] |

## Qué dice

1. **Mandar todo el contexto es lo peor de todo.** Da menos respuestas correctas que cualquier selección, y cuesta el doble. Con un modelo pequeño, el contexto largo estorba. Este efecto ya estaba descrito fuera.
2. **Frente al contexto completo ganamos en las dos cosas a la vez,** calidad y coste, con los intervalos enteros a favor. Es la primera vez que lo medimos pareado y con respuestas reales, no con evidencia reunida.
3. **Frente a BM25 no hay ganador claro:** damos 7,7 puntos más de respuestas correctas, pero costamos un 20,6 % más. Ninguno domina al otro.
4. **Pero BM25 no puede comprar nuestra calidad mandando más.** Su versión más barata acierta un 34,3 % con 324 tokens, y mandarlo todo baja al 26,3 %. Su curva empeora al crecer. **Esto es un indicio, no una prueba:** faltan sus puntos intermedios.

## Qué NO dice

- **No cumple el criterio que escribí.** Pedía costar un 20 % menos a igual calidad frente al mejor rival. Frente a BM25 costamos más, no menos. **La victoria, si existe, es «más respuestas correctas al mismo precio», no «más barato».**
- **Elegir la mejor variante sería trampa.** Las variantes se eligieron mirando estas mismas preguntas. Por eso publico el rango de las 12, no la mejor.
- **El modelo es muy pequeño:** acierta el 26,3 % incluso con todo el contexto delante. Con un modelo grande el orden podría cambiar.
- **Las 350 preguntas son de desarrollo**, vistas muchas veces. Esto no es validación externa.
- ~~La política principal, E, no está en esa carpeta.~~ Está en la carpeta de la campaña; ver el recuadro.

## Qué falta para cerrarlo

1. **La curva de BM25 por presupuesto** (2, 3, 5 y 7 documentos). Es lo único que decide el punto 4, y necesita generar respuestas.
2. **Preguntas nuevas.** Estas están gastadas.
3. **Contar la caché de prefijo**, porque puede cambiar el ganador cuando el contexto se repite.
4. Un modelo mayor, cuando haya disco.
