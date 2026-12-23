# Interacciones: mínimo necesario para la respuesta, no para el vector

## Corrección de objetivo

XXXV–XXXVIII reconstruyen el vector binario completo. El producto general de Interacciones debe recibir la **salida exigida** `Y(x)` (una decisión o varias) y detenerse cuando todas las entradas aún compatibles con las observaciones dan la misma salida. Esto puede requerir muchas menos consultas que reconstruir `x`.

Formalmente, para historia `h`, `S(h)` es el conjunto de mundos compatibles y `Y(S)` el conjunto de respuestas posibles. Con lecturas exactas, parar está certificado si y solo si `|Y(S(h))|=1`. Para decisiones compartidas, `Y` es la tupla completa de respuestas. Si se permite riesgo, hace falta además un modelo calibrado y una cota sobre `P(Y distinto de la respuesta | h)`; una cota media no es un certificado exacto por caso.

**Límite inevitable:** el mínimo retrospectivo `C_Y(x)` conoce `x` y elige las preguntas que separan `Y(x)` de todos los mundos con otra respuesta. El algoritmo real elige la siguiente acción sin conocer `x`; en general no puede pagar `C_Y(x)` en todas las entradas. Para dos bits y reconstrucción exacta, con bits equiprobables, el mejor árbol gasta 2 consultas de media y el certificado retrospectivo 1,75. La distancia 0,25 no es un defecto corregible del selector. El problema de minimizar el coste esperado tiene la recurrencia de Bellman sobre historias: `V(S)=min_a {c(a)+sum_z P(z|S,a)V(S_{a,z})}`, con `V(S)=0` si `|Y(S)|=1`. Esta programación dinámica es conocida; lo útil aquí es usarla como oráculo de referencia para problemas pequeños y separar lo inevitable de lo mejorable.

## Experimento exacto

`python3 interacciones_originales/decision_minima.py`: cinco bits independientes con `P(1)=0,1`, consultas OR a intervalos contiguos de longitud hasta tres, coste uno. Enumera los 32 mundos, las preguntas y todos los estados compatibles alcanzables. Para cada mundo obtiene también el certificado retrospectivo mínimo de **esa salida**, por cobertura exacta de las alternativas.

| Salida exigida | Mejor política media | Certificado medio con respuesta conocida | Precio inevitable de descubrir |
|---|---:|---:|---:|
| Reconstruir los cinco bits | 2,85130 | 2,48171 | 0,36959 |
| Saber si hay algún positivo | 1,72900 | 1,59049 | 0,13851 |
| Saber si al menos tres son positivos | 1,66946 | 1,14105 | 0,52841 |
| Dos decisiones OR que comparten el bit central | 2,00000 | 1,90000 | 0,10000 |

Es un modelo exacto pequeño **bajo una distribución supuesta**, sin fallos ni coste de cálculo. La reducción entre filas proviene de pedir una respuesta menos detallada; no se puede atribuir a una nueva política. No es un ahorro medido en una aplicación real.

## Diseño para el motor general

1. El adaptador declara `Y`, acciones, coste, respuestas posibles, contrato de error y referencia completa.
2. El motor conserva mundos compatibles o una representación compacta con cotas verificables. Comparte cada lectura entre todas las decisiones que dependen de ella.
3. Antes de medir, comprueba si alguna decisión ya está fijada; calcula la reducción esperada de incertidumbre **sobre Y** por unidad de coste, incluyendo verificación y recuperación.
4. Si el cálculo exacto es viable, usa Bellman; si no, una política aproximada con cota inferior y superior registrada. Nunca presenta una heurística como óptima absoluta sin certificado de esa afirmación.
5. Si los supuestos de fallo o distribución cambian, exige nuevas medidas o vuelve a la referencia. La garantía de XXXVIII requiere hasta `f` respuestas falsas **por bloque**, no una avería ilimitada.

**Fase:** se ha formulado y verificado el objetivo correcto en casos pequeños; falta una representación escalable del conjunto de mundos, una política competitiva con coste completo y ensayos nuevos por aplicación. El programa de XXXVIII con coste variable sigue siendo un componente para tareas que sí necesitan reconstruir el vector.
