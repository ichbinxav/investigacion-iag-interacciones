# Del 23 % al 54 % en documentos: qué parte es orden, cuál es parada y cómo cerrarla (23-12-2026)

## Respuesta
1. **La diferencia es sobre todo de parada, no de orden.** En el examen ya publicado, el núcleo gasta 872 tokens y el selector histórico 522. Con el mismo orden por enlaces y una parada perfecta bastarían 426. Ese orden pierde 99 tokens; la parada, 446.
2. **No compiten con la misma información.** El histórico mira los diez documentos y solo cobra los que deja en el contexto. El adaptador cobra todo lo que mira, salvo una puntuación BM25 que sale del texto **sin leer**. Eso incumple el «nunca» del contrato.
3. **Sin mirar nada no leído se llega al 46,5 %** en validación cruzada, cambiando orden y parada. En la misma prueba, la mejor regla sencilla ahorra el 30,7 % y el histórico el 56,0 %. Se cierra un 62 % de esa distancia.
4. **No se cierra del todo.** Con los mismos modelos, dejar ver lo no leído ahorra otros 160 tokens (60,8 %). Además, el histórico falla menos: 0,5 % frente a 1,3 %. A su misma tasa de fallos, el método estricto ahorra solo un 33 %.
5. **Qué usar depende del precio de mirar.** Si leer un documento cuesta menos de un 20 % de lo que cuesta meterlo en el contexto, conviene mirarlos todos. Si cuesta más, el método estricto.

Todo lo nuevo está medido en la mitad de desarrollo. **No está confirmado:** hacen falta preguntas nuevas.

## 1. La cuenta exacta [DEMOSTRADO]
Un caso tiene documentos con coste positivo y un conjunto H necesario. Un orden σ los va leyendo; C_t es el coste de los t primeros. T es el primer t con H ya leído (T = 0 si H está vacío). La política para en τ y falla si τ < T.

> coste = c(H) + [C_T − c(H)] + (C_τ − C_T)⁺ − (C_T − C_τ)⁺

Son, en orden: la evidencia, lo que pierde el **orden**, lo que se lee **de más** y lo que se deja de leer **al fallar**.

*Prueba.* Los dos últimos términos suman C_τ − C_T, porque x = x⁺ − (−x)⁺. Todo lo demás se cancela. El segundo es ≥ 0 porque H está entre los T primeros. El último solo es positivo si τ < T, porque los costes son positivos. ∎

| Examen ya publicado, tokens por pregunta [DEDUCIDO] | Coste | Sobre la evidencia |
|---|---:|---:|
| Solo la evidencia | 326,5 | 0 |
| Orden por enlaces y parada perfecta | 425,7 | 99 (orden) |
| Selector histórico (4 fallos) | 522,2 | 196 |
| Enlace con umbral (35 fallos) | 776,7 | 450 |
| Núcleo (23 fallos) | 872,0 | 545 = 99 de orden + 446 netos de parada |

Fuentes: [examen](../../examen_documentos.json) y [oráculos](../../revision/competidor/oraculos.txt). No he vuelto a abrir el examen.

## 2. Límite del orden
**Proposición 1 [DEMOSTRADO].** *Con un orden σ y riesgo ≤ α, ninguna parada, ni una que adivine, baja de E[C_T] − máx{E[ψC_T] : 0 ≤ ψ ≤ 1, E ψ ≤ α}.*

*Prueba.* Si no falla, gasta al menos C_T; si falla, al menos 0. Se toma ψ = probabilidad de fallar en ese caso. ∎

En el examen ese suelo es 397,6 con el orden por enlaces: por debajo de los 522 del histórico. **El orden actual no impide igualarlo.**

**Proposición 2 [CONOCIDO].** *Si falta exactamente un documento, es el j con probabilidad p_j, y leer otro solo lo descarta, el coste medio hasta encontrarlo es mínimo leyendo por p_j/c_j de mayor a menor.*

*Prueba.* Al intercambiar dos vecinos i, j (i delante) el coste cambia en p_i c_j − p_j c_i. Si p_i/c_i < p_j/c_j, el cambio es negativo: el intercambio mejora. Repitiéndolo se llega al orden indicado. ∎ Es la regla de Smith; una [reseña sobre búsqueda](https://pdf.arxiv.org/pdf/2502.10551) la atribuye a Bellman (1957) y Smith (1956). Solo la he visto en el buscador.

**No vale si faltan varios a la vez [DEMOSTRADO, contraejemplo].** Costes 1, 1 y 1,5. Con probabilidad ½ hacen falta el 1 y el 2; con ½, el 3. Las razones p/c son 0,5, 0,5 y 0,33, así que la regla deja el 3 para el final: 2,75. Empezar por el 3 cuesta 2,5. Por eso mi orden, probabilidad/(tokens + 20), es práctico y no óptimo.

## 3. Límite de la parada
F_t es lo observado tras t lecturas. El orden y el coste c_{t+1} del siguiente se deciden con F_t. Sea p_t = P(T > t | F_t): probabilidad de que aún falte algo.

**Teorema 3 [DEMOSTRADO; herramientas conocidas].** *Toda política con ese orden, que decida con F_t y quizá azar propio, y falle como mucho en una fracción α, lee de más en media al menos Σ_t w_t(α), donde*

> w_t(α) = mín { E[c_{t+1}(1−p_t)(1−φ)] : 0 ≤ φ ≤ 1 función de F_t, E[p_t φ] ≤ α }

*Prueba.*
1. (C_τ − C_T)⁺ = Σ_t c_{t+1}·1{T ≤ t < τ}: se paga cada documento leído después de tenerlo todo.
2. Sea φ_t = P(τ ≤ t | F_t). Decidir si se ha parado en t depende solo de F_t y del azar propio, independiente del caso. Luego la media del sumando t es E[c_{t+1}(1−p_t)(1−φ_t)].
3. Si τ ≤ t y T > t, hay fallo. Por tanto α ≥ P(τ ≤ t, T > t) = E[p_t φ_t].
4. φ_t cumple las condiciones del mínimo, así que cada sumando es ≥ w_t(α). Se suman todos. ∎

Cada w_t es una mochila continua: se para primero donde c_{t+1}(1−p_t)/p_t es mayor. La cota puede ser floja, porque da todo el riesgo α a cada t.

**Corolario [DEMOSTRADO].** *Si p_t > 0 siempre que quede algo por leer y se exige riesgo 0, hay que leerlo todo.* De E[p_t φ_t] = 0 sale φ_t = 0. Así, «cero fallos y ahorro» exige poder descartar con certeza lo no leído.

**Sin supuestos no hay garantía por caso [DEMOSTRADO].** Si una política para sin leer el documento j, se cambia j por otro que sí haga falta, sin tocar nada de lo observado. Hace lo mismo y falla. La garantía solo puede ser estadística, sobre casos parecidos.

**Comprobación** ([programa](comprueba.py), [salida](comprueba.txt)): cuenta exacta, 500 casos; Proposición 2 frente a todos los órdenes, 300; Teorema 3 frente al óptimo exacto, 200. Ningún incumplimiento. El suelo valió de media el 91 % del óptimo en esos casos pequeños.

## 4. Experimento que separa las causas [MEDIDO en desarrollo]
[Plan escrito antes](PLAN.md). 1.573 preguntas, cuatro grupos de validación cruzada, un solo tipo de modelo sin buscar ajustes. El umbral se elige en una mitad con la prueba del 2 % y se mide en la otra; medias de 200 repartos. Referencia: 1.122 tokens.

| Lo que se permite ver para decidir | Orden por enlaces | Orden aprendido |
|---|---:|---:|
| Regla sencilla: enlace con umbral | 778 (30,7 %) | — |
| **Estricta:** pregunta, títulos, longitudes y lo ya leído | 660 (41,2 %) | **600 (46,5 %)** |
| Además, BM25 de lo no leído | 615 (45,2 %) | 605 (46,1 %) |
| Además, histórico y citas entre no leídos | 497 (55,7 %) | 440 (60,8 %) |
| *Histórico solo (fallos: 0,5 %)* | *494 (56,0 %)* | |

Fallos medios de los métodos: entre 1,19 % y 1,29 %. En la columna de enlaces, el **orden** usa BM25 aunque la parada sea estricta. Solo la columna aprendida de la segunda fila es estricta del todo.

**De 778 a 440:**
- mejor parada con información estricta: −118;
- mejor orden, también estricto: −60;
- información de lo no leído: −160.

**Dónde está el gasto que queda** en el método estricto, con el umbral ajustado en todo el desarrollo: 583 = 316 de evidencia + 50 de orden + 221 leídos de más − 3 por fallos. La parada sigue siendo cuatro quintos del exceso. El suelo del Teorema 3, tomando las probabilidades del modelo como exactas, es de 51 leídos de más. No es un certificado: solo indica que no se descarta mejorar.

**Frente a la regla sencilla:** razón 0,791 [0,772; 0,810]. El intervalo no incluye la variación por aprender el modelo ni por elegir el umbral con estos mismos casos. Entre los 200 repartos, el 90 % central va de 0,70 a 0,85.

**A igual tasa de fallos** (umbral elegido mirando el resultado, solo descriptivo):

| Tasa de fallos | Regla sencilla | Estricto | Con todo a la vista | Histórico |
|---|---:|---:|---:|---:|
| 0,5 % | 958 | 751 | 512 | 494 |
| 1,4 % | 738 | 583 | 433 | — |

Parte de la ventaja de mirarlo todo viene de gastar más riesgo: al 0,5 % no mejora al histórico.

**Por procedencia, método estricto:** 2Wiki, 553 tokens y 4 fallos de 999; HotpotQA, 637 y 18 de 574 (**3,1 %**). El 2 % se cumple en la mezcla, no en cada parte.

## 5. Precio de mirar [DEMOSTRADO]
Meter un token en el contexto cuesta 1 y mirarlo cuesta ρ. Mirarlo todo cuesta H + ρC; ir por pasos, G(1+ρ), si se conserva todo lo leído. Con H < G < C, mirarlo todo gana si y solo si

> ρ < (G − H)/(C − G)

*Prueba.* H + ρC < G + ρG equivale a ρ(C − G) < G − H, y C − G > 0. ∎

Con G = 600, H = 494 y C = 1.122, el cambio está en **ρ ≈ 0,20** [DEDUCIDO; no iguala los fallos]. Con documentos en el mismo ordenador ρ es casi cero. En fuentes de pago, remotas o leídas por el propio modelo se acerca a 1.

## 6. Diseño para cerrarla
1. **Declarar qué se mira.** El adaptador debe separar tres cosas: lo leído, lo que da un índice y lo que exige leerlo todo. Cada una con su precio.
2. **Si mirar es caro: método estricto.** Un modelo estima qué documento falta con el solape de títulos, los títulos citados en lo ya leído, su posición y si cerca aparecen palabras de la pregunta. Se lee por probabilidad/tokens. Otro modelo estima si aún falta algo y para con un umbral probado al 2 %.
3. **Si mirar es barato: leerlos todos en local** y mandar al modelo solo lo necesario. El método D2 del revisor ya gasta en el examen un 6,8 % menos que el histórico, con 19 fallos frente a 4 ([registro](../../revision/verificador/docs.jsonl)).
4. **No añadir BM25 al método estricto.** Con orden aprendido no aportó nada (605 frente a 600).
5. **Prueba de riesgo por procedencia**, no solo en la mezcla.
6. Siguiente mejora, sin probar: quitar del contexto lo leído que resulte inútil, cuando mirar y enviar tengan precios distintos.

## 7. Qué hay publicado
Aprender cuándo dejar de buscar en preguntas de varios saltos es conocido: [Stop-RAG](https://arxiv.org/abs/2510.14337) y [HALT](https://arxiv.org/abs/2608.02009). De ambos leí solo el resumen, mediante la herramienta web; ninguno menciona una garantía formal de riesgo. No presento el método ni el Teorema 3 como nuevos.

## 8. Lo que queda abierto
- Confirmar el 46,5 % con preguntas nuevas, con el método ya congelado.
- Saber si los 160 tokens son un límite de la información o de este modelo. El Teorema 3 lo certificaría con cotas de p_t, que no tengo.
- No he comprobado con qué preguntas se entrenó el selector histórico. Si incluían estas, su cifra es optimista.
- No se cobra leer los diez títulos ni calcular el modelo. Fallo significa que falta evidencia anotada, no que la respuesta sea mala.

## Reproducir
`./corre.sh varios.py R0:0 R0:1 …` calcula las curvas; `./corre.sh final.py`, la tabla. Datos: [analisis.jsonl](analisis.jsonl). Cada curva usó unos 17–22 s de procesador. Dos esperas de turno del análisis y una de la comprobación vencieron y se repitieron. Un guardado falló por disco lleno y también se repitió.
