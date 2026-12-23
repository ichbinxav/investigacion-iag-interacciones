# Selector de contexto: respuestas reales del modelo

> **Corregido tras la revisión (23-12-2026). Manda este recuadro si contradice al texto.** Un revisor aparte rehízo las cifras (cuadran) y tumbó una conclusión. Lo comprobé con [programa propio](comprueba_revisor.py).
> - **Era falso que «tener toda la evidencia no cambia el acierto».** Lo dije con 10 casos. Donde sí falta a menudo (BM25 con dos documentos, 203 preguntas): con la evidencia entera acierta el **63,9 %** y sin ella el **28,2 %**. Frente a mandarlo todo en esas mismas preguntas: +27,9 puntos con evidencia entera y +7,0 sin ella. Es una asociación, no una prueba: esas preguntas también son más fáciles.
> - **Lo que vale es tener toda la evidencia y además poco texto.** Nuestro recorte la tiene, pero manda demasiado.
> - **Frente a la política histórica E, en las 400:** nosotros 40,0 % con 767 tokens; E 42,2 % con 475. Diferencia −2,2 puntos [−6,5 a +2,0]: indistinguibles en acierto, y E cuesta menos.
> - **El acierto «contiene la solución» está inflado** en las preguntas de elegir entre dos. Con una regla más estricta baja a 34,5 %, 30,5 % y 27,5 %, y **las diferencias se mantienen:** +7,0 [+3,5 a +10,5] frente a todo y +4,0 [+0,5 a +7,5] frente a «siempre 7».
> - Retiro la frase «hace falta un modelo de 7B para saber cuánto vale la garantía». Lo primero es un buscador mejor.


23 de diciembre de 2026. 400 preguntas de la mitad de medir, en el orden congelado. Qwen2.5 0,5B, mismo protocolo que la campaña. [Análisis](analiza_gen.py) escrito y con huella antes de abrir las respuestas; [salida](analisis_gen.txt).

## Lo que sale

| Qué se le manda al modelo | Respuestas correctas | Tokens de entrada | USD por 1.000 |
|---|---:|---:|---:|
| **Parar por umbral**, garantía del 2 % | **40,0 %** | 767 | 1,73 |
| Siempre 7 documentos, misma garantía | 35,0 % | 938 | 2,07 |
| Todo el contexto | 31,2 % | 1.200 | 2,59 |

- **Frente a mandarlo todo:** +8,8 puntos de aciertos [+5,0 a +12,5] y un 33 % menos de coste [−35,3 a −31,3].
- **Frente a «siempre 7»:** +5,0 puntos [+1,5 a +8,5] y un 17 % menos de coste.

Es la tercera medida de hoy que dice lo mismo: **con un modelo pequeño, elegir el contexto da más aciertos y cuesta menos que mandarlo todo.**

## Lo que no sale

En las 174 preguntas que además tienen respuestas de los planes antiguos:

| | Correctas | Tokens |
|---|---:|---:|
| Nuestro umbral con garantía | 39,1 % | 736 |
| Plan histórico I | 40,8 % | 390 |
| Filtro histórico de documentos | 42,0 % | 554 |
| BM25, dos documentos | 39,7 % | 298 |
| Todo el contexto | 25,3 % | 1.204 |

- **Con un acierto indistinguible (intervalos de ±7 puntos), el plan I y BM25 cuestan la mitad que el nuestro;** el filtro histórico, tres cuartos.
- ~~Con este modelo, tener toda la evidencia no cambia el acierto.~~ **Falso; ver el recuadro.**
- BM25 con dos documentos solo conserva la evidencia entera en una de cada cuatro preguntas, y aun así acierta lo mismo.

## Qué significa

A este modelo el contexto largo le estorba, y cuando el contexto es corto la evidencia completa le ayuda mucho (ver el recuadro). El recorte ideal es corto **y** completo.

Lo que sí queda firme: recortar el contexto mejora las respuestas y abarata, y nuestro recorte con garantía es demasiado prudente para un lector tan pequeño.

## Límites

Un solo modelo, muy pequeño. Preguntas de los bancos de siempre. Acierto medido como «la respuesta contiene la solución»; en coincidencia exacta todos rondan el 3–4 %, así que casi nunca responde limpio.
