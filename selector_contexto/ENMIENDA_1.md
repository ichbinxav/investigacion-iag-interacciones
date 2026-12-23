# Enmienda 1 al criterio del selector de contexto

23 de diciembre de 2026, 11:30. Huella del criterio original: 8d775c6bb5fa949d64d791b867151d2c37ff3d81c512f8f2130e079327111839.
Escrita **antes** de calcular nada de lo que define. El criterio original sigue valiendo en lo que no se cambia aquí.

## Qué he visto ya (para que se sepa qué no es ciego)

- En la mitad de medir, los planes históricos conservan toda la evidencia en 1.573 (I), 1.594 (F), 1.606 (E), 1.608 (H) y 1.614 (prior) de 1.619 preguntas, con 570.000 a 823.000 tokens de 1.835.614.
- Con las 350 preguntas ya generadas: selector 39–42 % de aciertos, BM25 por documentos 34,3 %, contexto completo 26,3 % ([fase 1](RESULTADO_FASE1.md)).
- El clasificador del criterio original se entrenó una vez, con avisos numéricos; no se usó para medir nada.

## Por qué hace falta

1. **El selector histórico no existe como programa.** Solo quedan sus elecciones para estas 3.205 preguntas. No se puede probar con preguntas nuevas ni mover su presupuesto.
2. **Comparar «nuestro selector» con «un clasificador» era artificial:** si al clasificador se le dan los mismos rasgos, son lo mismo.

## La pregunta, afinada

**¿Cuánto contexto ahorra parar cuando ya es seguro, frente a mandar siempre los k mejores, con la misma garantía de no dejarse nada necesario?** Se contesta para varios buscadores, porque lo que se quiere saber es si la regla de parada sirve con cualquiera.

## Buscadores (todos puntúan cada frase de cada documento)

| Clave | Qué es | Se entrena |
|---|---|---|
| BM25 | BM25 por documento, k1 = 1,2 y b = 0,75 | no |
| DENSO | Parecido de significado con all-MiniLM-L6-v2 entre la pregunta y «título + frase»; por documento, el máximo de sus frases | no |
| CLAS | Regresión logística con rasgos sencillos de palabras (los del criterio original), arreglada la parte numérica | sí |
| FUERTE | Árboles potenciados (HistGradientBoosting de scikit-learn, valores por defecto) con todos los rasgos anteriores más BM25 y DENSO | sí |
| PUENTE | FUERTE más rasgos de segundo salto: si el título de un documento sale en el texto de los tres mejor puntuados en una primera pasada, y al revés | sí |

PUENTE es el «nuestro» reconstruido. FUERTE es el rival fuerte.

## Reglas de parada

- **FIJO:** mandar siempre los k documentos mejor puntuados. Es lo que hace un sistema habitual.
- **UMBRAL:** mandar todo lo que supere un umbral, con lo que el tamaño cambia en cada pregunta. En BM25 y DENSO el umbral va sobre la puntuación dividida por la mejor de esa pregunta; en los entrenados, sobre la probabilidad.
- Las dos se calibran igual, por predicción conforme: en preguntas de calibración se toma, para cada una, lo peor puntuado de lo que hacía falta (o su peor puesto), y se elige el valor que deja fuera como mucho la fracción α pedida, con la corrección de muestra finita. **Garantía:** la probabilidad de dejarse algo necesario en una pregunta nueva es como mucho α.
- Niveles: α = 1 %, 2 %, 5 % y 10 %. Unidades: documentos enteros y frases sueltas (con el título de cada documento tocado).

## Reparto de preguntas

La mitad de medir no cambia. La mitad de calibrar se parte en dos por otro bit del mismo SHA-256: dos tercios para entrenar y un tercio para calibrar umbrales. Nada de la mitad de medir se usa para entrenar ni para calibrar.

## Qué se mide y qué contaría como éxito

En la mitad de medir, para cada buscador, regla y nivel: fracción real de preguntas con algo necesario fuera, y tokens enviados.

| | Hace falta |
|---|---|
| **La garantía vale** | En los 40 casos (5 buscadores × 2 reglas × 4 niveles, por documentos), los fallos reales no superan α más de lo que explica el azar: como mucho 2 casos por encima del límite superior binomial del 95 % |
| **Parar ahorra** | Con el mejor buscador y α = 2 %, UMBRAL manda al menos un **15 % menos** de tokens que FIJO, con el intervalo del 95 % entero por debajo de cero. Se publica para todos los buscadores y niveles |
| **Sirve con cualquiera** | El ahorro de UMBRAL frente a FIJO es positivo, con intervalo, en al menos 4 de los 5 buscadores a α = 2 % |
| **El segundo salto aporta** | PUENTE manda menos tokens que FUERTE a α = 2 % con UMBRAL, con intervalo. Si no, se dice que no aporta |

Después, con generación y solo si lo anterior sale: aciertos de la respuesta final con UMBRAL y FIJO a α = 2 % y con el contexto completo, en el orden congelado y con tope de reloj.

## Antecedentes que ya conozco

Calibrar un buscador por predicción conforme para dar garantías ya está publicado (TRAQ, 2023; C-RAG y CONFLARE, 2024, citados de memoria y sin releer). **La idea no es nueva.** Lo que se mide aquí es cuánto ahorra en nuestros datos y si se sostiene con rivales fuertes.

## Límites

Los mismos del criterio original. Además: los modelos entrenados lo están con unas 1.050 preguntas, que es poco; y las preguntas de medir son de los mismos bancos que las de entrenar.
