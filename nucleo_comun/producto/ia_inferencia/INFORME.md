# Mínima información en la inferencia de modelos de lenguaje (centros de datos)

## Respuesta
**Hay un sitio donde caben los dos certificados, «con esto basta» y «con menos no se puede»: cuando se piden varias respuestas a la misma pregunta y se entrega la más votada.** En una respuesta única, el certificado de minimalidad no aparece en ninguna parte que pese mucho.

- **Sin ningún riesgo:** se puede parar justo cuando la ventaja supera a las respuestas que faltan. Con menos es imposible estar seguro. Ese certificado **nunca puede ahorrar la mitad de las respuestas** (demostrado). En mi simulación ahorró un 32 % de los tokens de una en una y un 18 % lanzándolas todas a la vez, con un 59 % menos de espera.
- **Con un riesgo del 1 % por pregunta:** 54 % menos tokens que terminar las 40, de una en una; 46 % en tandas de 10. Es una regla conocida, de auditoría electoral, no nuestra.
- **Frente al mejor método habitual no gastamos menos.** Adaptive-Consistency gasta menos tokens que nosotros. Lo que añade el certificado es que la promesa se cumple también en las preguntas difíciles, donde ese método falló hasta un 12,6 %.
- **Mi regla propia (margen fijo) pierde:** gasta un 8 % más que la de auditoría electoral. No se debe vender.
- Todo son tokens simulados. No hay medida de energía, dinero ni aciertos de un modelo real.

## 1. Qué decisión hace falta y qué certificado cabe

| Parte | Decisión de verdad | Mínimo que basta | «Basta» | «Con menos no» | Qué se hace ya |
|---|---|---|---|---|---|
| Texto de entrada repetido | Ninguna: ya se calculó | Leer lo guardado | Sí, exacto salvo redondeos | No hace falta | Caché de prefijos. Aciertos ideales del 62 % y 54 % en dos cargas reales (CONOCIDO, [leído](https://arxiv.org/html/2506.02634)) |
| Capas internas | No hay: sus números los usa todo lo demás | Desconocido | No útil | No | Menos bits, sin certificado |
| Memoria de la conversación | Qué palabra sigue | Depende de la pregunta | Solo empírico | No | Descartar o comprimir memoria |
| Elegir la palabra | La más probable, no las decenas de miles de notas | Unos pocos candidatos | Sí ([medido en el proyecto](../../../precision_certificada/RESULTADO.md)) | No | Es el 7,7 % de los pesos leídos: ahorra un 2,2 % del total |
| Borrador y verificación | Aceptar o no | Verificar todo | Sí | No | Muy extendido; [estudiado aparte](../../energia/ia_inferencia/INFORME.md) |
| **Varias respuestas y votación** | **Quién gana** | **Ventaja mayor que lo que falta** | **Sí** | **Sí** | Paradas por estadística, sin garantía por pregunta |

**Por qué no en el contexto (DEDUCIDO).** Si cambiar un trozo no leído puede cambiar la respuesta, ningún certificado puede saltárselo. Una pregunta como «¿aparece la palabra X?», con respuesta no, obliga a leerlo todo. Y la atención da peso positivo a cada posición. Para prometer menos hay que suponer algo sobre el texto.

## 2. Matemáticas
Se piden N respuestas. Han terminado n y faltan r = N − n. La respuesta a tiene c_a votos. La referencia es la más votada de las N. Hipótesis: solo se miran las respuestas finales, y las que faltan pueden ser cualquiera.

**Teorema 1, basta y es mínimo (DEMOSTRADO).** Se sabe que a será la única ganadora si y solo si c_a − c_b > r para toda b ≠ a, incluidas respuestas aún no vistas (c_b = 0).
*Prueba.* Si se cumple, b acaba con c_b + r < c_a como mucho. Si no se cumple para alguna b, los r votos pueden ir todos a b, que alcanza o supera a a. ∎
Por tanto, ninguna regla segura para la ganadora única puede parar antes en ninguna secuencia.

**Teorema 2, techo del 50 % (DEMOSTRADO).** Toda parada anticipada segura exige terminar más de N/2 respuestas.
*Prueba.* Con b no vista, c_a > r = N − n. Como n ≥ c_a, sale 2n > N. ∎
El techo es de respuestas. En tokens puede ser mayor o menor, porque las longitudes varían. En unanimidad hacen falta 21 de 40.

**Teorema 3, riesgo por pregunta sin datos de ajuste (DEMOSTRADO; el valor, por cálculo).** Hipótesis: las N respuestas son intercambiables (misma pregunta, mismo modelo, sorteos independientes) y se cuentan **en un orden fijado de antemano**. Regla: parar si a − b ≥ β√(a+b), siendo a y b los votos de la primera y la segunda; o si se cumple el teorema 1. Con N = 40 y β = 2,46598, la probabilidad de entregar una respuesta distinta de la ganadora es ≤ 0,93 %, **con cualquier número de respuestas distintas**.
*Prueba.*
1. Fijados los totales, el orden es una permutación uniforme. Sea g la ganadora, con B votos, y a otra con A ≤ B.
2. Mirando solo los votos de a y g, su orden también es uniforme. a − b − β√(a+b) baja al subir b, así que parar en a contra la segunda implica que a cumple la frontera también contra g.
3. La probabilidad de tocar esa frontera, g(A,B), se obtiene contando caminos con enteros.
4. Parar mal exige que alguna a la toque: el riesgo es ≤ Σ g(A_a, B), con ΣA_a ≤ N − B y A_a ≤ B.
5. [varias.py](varias.py) maximiza esa suma sobre todas las composiciones: 0,00924, con 20 votos contra 20. El teorema 1 no añade fallos. ∎

La regla es [ClipAudit](https://arxiv.org/abs/1701.08312) (CONOCIDO; leído solo el resumen). Con unanimidad para a las 7 respuestas. No he demostrado que con ese riesgo no se pueda hacer con menos: **aquí hay suficiencia, no minimalidad**.

**Margen fijo m (DEMOSTRADO).** La probabilidad de que la perdedora llegue a m de ventaja es C(A+B, A−m)/C(A+B, A), por reflexión de caminos. Para N = 40 y 1 %, m = 10. Comprobado junto con el teorema 1 en 15.721 casos pequeños, 0 discrepancias. Es una cuenta clásica y peor que la regla anterior.

## 3. Prueba (MEDIDO en simulación)
Criterio previo: [CRITERIO.md](CRITERIO.md). N = 40, como en los trabajos publicados. La mezcla (60 % fácil, 30 % media, 10 % difícil) y las longitudes **son supuestos míos**. También usé votos humanos reales (CIFAR-10H), que no son de un modelo de lenguaje y ya se habían usado en el proyecto.

Tokens respecto a terminar las 40, de una en una, y cambios de respuesta:

| Regla | Mezcla | Cambios en la mezcla | En difíciles | En empate 20-20 | Votos humanos: gasto |
|---|---|---|---|---|---|
| Exacta (teorema 1) | 68,1 % | 0 | 0 | 0 | 55,1 % |
| Margen fijo 10 (propia) | 49,6 % | 0 | 0 | 0,78 % | 28,4 % |
| **ClipAudit calibrada** * | **45,9 %** | 0 | 0,05 % | 0,88 % | no medido |
| Adaptive-Consistency 0,99 | 44,1 % | 0,03 % | 0,07 % | **1,55 %** | 19,1 % |
| Margen ajustado con datos | 34,6 % | 0,20 % | **1,50 %** | **18,3 %** | 8,5 % |
| Adaptive-Consistency 0,95 | 32,1 % | 0,30 % | **2,27 %** | **12,6 %** | 12,5 % |
| PPR 0,01 | 58,1 % | 0 | 0 | 0 | 33,1 % |

\* Añadida **después** de ver el examen, con sorteos nuevos. Ahí el margen fijo gastó 49,8 %: un 8,4 % más que ClipAudit [7,8; 9,1].

**Lanzarlas a la vez cambia el resultado** (misma mezcla):

| Forma | Regla | Tokens | Espera (pasos) |
|---|---|---|---|
| 40 a la vez, terminar todas | — | 100 % | 3.569 |
| 40 a la vez, contar según llegan y anular | Exacta | 82,1 % | **1.473** |
| Tandas de 10 | ClipAudit | 53,5 % | no medida |
| Tandas de 10 | Margen fijo 10 | 57,5 % | 5.765 |
| 40 a la vez, orden fijo | Margen fijo 10 | 98,0 % | 2.990 |

Los tokens incluyen 20 de más por cada respuesta anulada. No incluyen la cuenta de votos ni el texto de entrada.

| Criterio previo | Veredicto |
|---|---|
| 1. Exacta sin cambios | Cumple |
| 2. Margen propio ≤ 1 % en cada grupo | Cumple |
| 3. Exacta a la vez, ahorro ≥ 25 % | **No cumple: 18 %** |
| 4. Margen propio ≥ 5 % mejor que el rival que cumpla | Cumple frente a PPR (15 %), pero **pierde frente a ClipAudit**, que debí incluir desde el principio |
| 5. Contar por orden de llegada rompe la garantía | Confirmado |

**Trampa importante.** Las respuestas cortas llegan antes. Si las equivocadas son más cortas, la regla con riesgo contada por orden de llegada falló el **100 %** de las veces en un caso construido, frente al 0,8 % en orden fijo. Por orden de llegada solo vale la exacta.

## 4. Adaptador, aparato y cliente
- **Adaptador:** [ad_cadenas.py](ad_cadenas.py), 14 líneas sobre el núcleo congelado. Da el mismo gasto que mi programa en 200 de 200 casos. Para dar el riesgo del teorema 3 el núcleo no necesita aprender; ClipAudit hay que añadirla como rasgo.
- **¿Cabe?** Sí. Es un contador y una tabla de 40 números en el procesador del servidor. Necesita una forma de comparar respuestas (números, opciones, código que pasa las mismas pruebas) y poder anular peticiones. El texto libre no sirve sin un comparador, que gasta y puede equivocarse.
- **Qué compraría el cliente:** un módulo delante de su servidor que pide, cuenta, anula y guarda un justificante por pregunta («paré en 23 de 40; con lo que faltaba no podía cambiar»). Encaja en evaluaciones, etiquetado automático, jueces múltiples y razonamiento con votación.
- **Qué no compraría:** un ahorro para el chat normal, que da una sola respuesta. Ahí este módulo ahorra 0.
- **Competencia:** [Adaptive-Consistency](https://ar5iv.labs.arxiv.org/html/2305.11860) (3,3 veces menos muestras) y [MARS](https://arxiv.org/html/2606.12935) (25-47 % menos tokens con 512 respuestas a la vez; su versión medida no conserva la garantía). Leídos con extractor automático. La idea es fácil de copiar: el valor estaría en la garantía y la integración.

## 5. Hasta dónde se llega
- Si las votaciones son una parte v de los tokens de un cliente, el ahorro total es v por el de la tabla: con v = 10 % y 46 %, un 4,6 %. **No conozco v en ningún centro de datos.**
- Tokens no son julios. En la única flota con desglose que he leído, el acelerador activo es el 58 % de la energía ([Google](https://arxiv.org/html/2508.15734v1)). Un hueco libre solo ahorra si lo ocupa otra petición o se apaga algo.
- El certificado dice «misma respuesta que con las 40», no «respuesta correcta». Tampoco dice que 40 hicieran falta.

## Abierto
- Probar con respuestas y longitudes reales de un modelo, y medir julios con otras peticiones en marcha.
- La regla con menos tokens posible para un riesgo del 1 %, y su cota inferior.
- Una garantía con riesgo válida al contar por orden de llegada.
- Cuánto tráfico real usa votación.

## Reproducir
`./lanza.sh`, `./lanza_rival.sh`, `./lanza_varias.sh`. Resultados: [resultado.json](resultado.json), [rival.json](rival.json), [varias.json](varias.json). La prueba principal tardó 102 s, más de los 30 pedidos; las otras, 10 s y menos de 1 s. Un primer intento se paró por un error de programación antes de medir ninguna regla; lo corregí sin tocar el criterio.
