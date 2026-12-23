# Selector de contexto: criterio escrito antes de medir

23 de diciembre de 2026. Nada de lo que hay abajo se ha calculado todavía.

**Esto no es ciego.** Ya conozco los agregados publicados en la matriz: que el selector por parejas conserva 1.200 de 1.205 evidencias en HotpotQA con un 54,7 % menos de entrada; que BM25 se queda en 801; y, sobre todo, **que un clasificador sencillo por documento empata con nuestro selector en HotpotQA** (1.201 frente a 1.200) y lo supera con calibración en 2Wiki. No conozco ninguna medida de respuesta final por nivel de coste, ni ninguna comprobación del certificado fuera de muestra.

## La pregunta

Dos, y la segunda es la que puede ser nuestra:

1. **¿Cuesta menos a igual calidad?** Enviando solo lo que elige el selector, ¿se gasta menos que con el mejor rival **a la misma calidad de respuesta final**? No a igual gasto de entrada, que es como se midió hasta ahora.
2. **¿Vale el certificado?** El selector promete una cota de la probabilidad de dejarse un documento necesario. ¿Se cumple esa cota en preguntas que no se usaron para calibrarla? **Ningún rival ofrece esa promesa**, así que si se cumple, es una capacidad, no un ahorro.

## Datos

Las 3.205 preguntas de `nucleo_comun/datos/` (HotpotQA y 2Wiki), diez documentos cada una, con los tokens ya contados. Son datos públicos. **Reparto congelado ahora:** mitad para calibrar y entrenar, mitad para medir, por el resto de dividir entre dos un SHA-256 del identificador de la pregunta. Las de medir no se tocan hasta el final.

## Los métodos que se comparan

| Clave | Qué es |
|---|---|
| **E** | Nuestro selector, con su presupuesto variable |
| **CLAS** | **El rival fuerte:** un clasificador sencillo por documento (regresión logística con rasgos simples: palabras compartidas con la pregunta, posición, longitud y si el título aparece en la pregunta), entrenado en la mitad de calibrar |
| **BM25** | BM25 por documento (k1 = 1,2, b = 0,75). Se publica, pero es rival flojo en preguntas de dos saltos |
| **PRIOR** | El filtro de documentos solo |
| **CORTE** | Quedarse con el principio del contexto hasta los mismos tokens |
| **TODO** | Mandar los diez documentos. Es la referencia de calidad |

Todos reciben lo mismo: pregunta, títulos y textos. Ninguno ve qué documentos son los necesarios.

## Cómo se mide

**Fase 1, sin gastar cálculo** (se hace ya):
- Para cada método y cada presupuesto de 1 a 10 documentos: tokens de entrada y si se conserva toda la evidencia. Exacto, en las 3.205 preguntas.
- **La prueba del certificado:** se calibra la cota en la mitad de calibrar y se comprueba en la otra mitad. Se publica la cota prometida y los fallos reales.

**Fase 2, con generación** (cuando el Mac esté libre; ahora su carga es 100):
- Respuestas con Qwen2.5 0,5B en CPU, semilla fija, en los puntos de operación que iguale la fase 1.
- **Acierto:** la respuesta contiene la solución, con la normalización de la campaña. Coincidencia exacta como control.
- **Coste:** entrada × 2 USD/M + salida × 8 USD/M + CPU × 1 USD/h, y también con la caché de prefijo bien usada a 0,1 y 0,25 del precio de entrada.
- Las preguntas se toman en el orden congelado, con tope de reloj. Se analizan las que haya.

## Qué contaría como éxito

| | Hace falta |
|---|---|
| **Ahorro** | A la calidad que alcance el mejor rival, E cuesta al menos un 20 % menos, con el intervalo del 95 % entero por debajo de cero |
| **Certificado** | En las preguntas de medir, los fallos reales no superan la cota prometida, con el intervalo entero por debajo |
| **Honestidad** | Si CLAS iguala a E en las dos cosas, se dice que **el selector no aporta** sobre un clasificador sencillo |

## Límites, escritos ya

- Son dos bancos históricos ya explorados muchas veces. Esto **no es validación externa**.
- HotpotQA se construyó con enlaces, lo que favorece a los métodos que los usan, el nuestro incluido.
- Un modelo de 0,5B es pequeño: la calidad final puede no reflejar lo que haría un modelo grande.
- El clasificador rival lo escribo yo, que soy parte interesada. Se publica su código entero.
- No se mide velocidad de respuesta, solo coste.

## Reglas

- Estadística: remuestreo pareado de preguntas, 10.000 veces, semilla 20261223, intervalos del 95 % por percentiles.
- Se pasa una vez. Lo que salga se publica, también si sale en contra.
- Si hace falta cambiar algo, se escribe como enmienda con la hora y la huella del criterio anterior.
