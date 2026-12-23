# ¿Se da cuenta el sistema de que sus leyes no bastan, y propone una variable oculta?
23-12-2026. Todo es **simulado** y sin pesos: conteos, búsqueda y longitud de descripción.

## Resultado
**Sí, cuando lo que falta es de un tipo que el sistema ya sabe imaginar. No, cuando es de otro tipo.**
- En 810 mundos con variable oculta la propuso en 781 (96,4 %). En 810 mundos sin nada que descubrir no dio ninguna falsa alarma.
- En 540 mundos trampa, con leyes visibles que ninguna de sus piezas puede escribir, no detectó **ninguno**. Respondió «catálogo» en todos.

Lo pendiente en el chat, «aprender cualquier física desconocida», sigue pendiente. Esto amplía el catálogo con un nivel más; no lo abre.

## Qué se probó
Cada mundo tiene 5 variables visibles de 5 valores y un objetivo que depende de ellas. El catálogo tiene 355 leyes (corregido: antes ponía 405) (múltiplo, suma, resta, máximo, mínimo, producto y constante, con desplazamiento) y la opción «no hay ley».

El método propuesto (`certificado`) busca explicaciones ajenas al catálogo:
- una tabla nueva de hasta 3 variables visibles;
- varias leyes elegidas por una variable visible (puerta);
- varias leyes mezcladas al azar, sin memoria;
- varias leyes gobernadas por una **variable oculta** con memoria o cíclica.

Solo da la alarma si la explicación ajena ahorra al menos 4,61 nats frente a la mejor ley del catálogo.

Examen: 3.240 mundos, 270 por tipo, con 150, 400 o 1.000 observaciones y ruido del 5, 15 o 30 %. El acierto se mide en los 400 pasos siguientes, no usados para ajustar. Criterios, código y semillas (910000 a 910029) se congelaron antes; las semillas 0 a 2 fueron de desarrollo.

## Criterios fijados de antemano
| Criterio | Resultado | ¿Cumple? |
|---|---|---|
| C1. Falsas alarmas ≤ 1 % y límite superior ≤ 2 % | 0 de 810, límite superior 0,45 % | sí |
| C2. Propone variable oculta en ≥ 85 % | 781 de 810 (96,4 %) | sí |
| C3. ≥ 5 puntos sobre el mejor rival conocido | +17,4 puntos [16,8 a 18,0] sobre el árbol con pasado | sí, pero es un listón fácil: esos rivales no pueden representar una variable oculta |
| C4a. ≥ 50 puntos menos de falsas alarmas con ruido sesgado que el MDL completo | 0 frente a 225 de 270 (83 puntos) | sí |
| C4b. No perder más de 2 puntos de acierto frente al MDL completo | −0,78 puntos [−1,07 a −0,51] | sí, pero **predice algo peor** |

Mi pronóstico escrito era que C4b fallaría; me equivoqué.

## Comparación
| Método | Falsas alarmas (810) | Dice «oculta» (810) | Acierto en reserva, mundos con oculta |
|---|---|---|---|
| Certificado (propuesto) | 0 | 96,4 % | 78,2 % |
| Mismas clases, sin certificado | 0 | 99,5 % | 79,0 % |
| MDL/BIC completo (rival fuerte) | 225, todas con ruido sesgado | 99,6 % | 79,0 % |
| Residuos con permutación (mi primera versión) | 13 | 76,2 % | 72,4 % |
| Bondad de ajuste + MDL | 23 | no puede | 45,1 % |
| Árbol con pasado | 4 | no puede | 60,8 % |
| Árbol | 6 | no puede | 38,7 % |
| Tabla completa | 4 | no puede | 25,6 % |

En los dos tipos con oculta persistente, un filtro que conoce las leyes verdaderas acierta el 76,0 %; el certificado, el 74,0 %.

Cuando propone la variable oculta, recupera el juego exacto de leyes en el 97,7 % al 100 % de los mundos, según el tipo.

## Lo desfavorable
1. **Ciego fuera de su imaginación.** Suma de 4 variables: 0 de 270 detectados. Dependencia de un valor de hace dos pasos: 0 de 270. En la suma, la tabla completa dio la alarma en 154 y el árbol en 85. En el retardo, los residuos con permutación avisaron en 82.
2. **El certificado no mejoró lo medido.** Las mismas clases sin certificado tampoco dieron falsas alarmas, detectaron más y predijeron 0,78 puntos mejor. La mejora en falsas alarmas viene de añadir «ruido sesgado» y «mezcla sin memoria». El certificado aporta una garantía demostrada, y es muy conservador: la mayor evidencia en mundos nulos fue −11,5 frente a un umbral de 4,61.
3. **Pocos datos y mucho ruido.** Con 150 observaciones y 30 % de ruido propone la oculta en el 77,8 %, frente al 98,9 % del MDL completo.
4. **La falsa alarma del rival es discutible.** Un ruido sesgado también puede escribirse como una variable oculta sin memoria. El rival no predice peor en esos mundos (83,5 % ambos); solo afirma más de lo que se puede distinguir.
5. **Examen favorable.** Las ocultas persistentes y cíclicas se generaron con la misma familia de leyes que el sistema sabe proponer. Una oculta empujada por una variable visible, que no estaba prevista, se detectó en 254 de 270, pero con 67,8 % de acierto frente a un techo de 86,6 %.
6. Con oculta sin memoria (270), dijo «mezcla sin memoria» en 243, «catálogo» en 23 y afirmó memoria en falso en 4.
7. «Catálogo» incluye «no hay ley»; el registro no separa las dos respuestas, y para el usuario deberían ser distintas.

## Qué está demostrado
**Si la verdad es una ley del catálogo con cualquier ruido independiente e igual en todos los pasos, la probabilidad de falsa alarma es como mucho 1 %.**

1. Sea L(y) la longitud de la mejor explicación ajena. Clase, leyes y parámetros se pagan con códigos fijados de antemano (los parámetros, en una rejilla), así que la suma de exp(−L(y)) sobre todas las secuencias y no pasa de 1.
2. Sea N(y) el menor −log de verosimilitud entre todas las leyes del catálogo y todos los ruidos de ese tipo. Entonces N(y) ≤ −log p(y), con p la distribución verdadera.
3. Si hay alarma, N(y) − L(y) ≥ ln 100, luego p(y) ≤ exp(−L(y))/100. Sumando sobre las secuencias con alarma sale como mucho 1/100.

Es la desigualdad conocida como «no hipercompresión», no un resultado nuevo. La suma del paso 1 se comprobó por fuerza bruta solo para longitud 4 (3 casos, máximo 0,0001). La garantía **no** cubre elegir mal entre tabla, puerta, mezcla y oculta, ni el ruido a rachas.

## Antecedentes
Búsqueda breve, leyendo resúmenes y no los artículos enteros. No se declara novedad: las piezas son conocidas.
- Elidan, Lotner, Friedman y Koller (2000), [Discovering Hidden Variables: A Structure-Based Approach](https://proceedings.neurips.cc/paper/2000/hash/95e6834d0a3d99e9ea8811855ae9229d-Abstract.html): añade una variable oculta si mejora la puntuación.
- Ly y Lipson (2012), [Learning Symbolic Representations of Hybrid Dynamical Systems](https://jmlr.org/papers/v13/ly12a.html): leyes simbólicas con modos no etiquetados. Es lo más parecido.
- [A tutorial on MDL hypothesis testing for graph analysis](https://arxiv.org/pdf/1810.13163): usa la desigualdad de no hipercompresión como prueba.

## Siguiente paso
Separar «detectar» de «proponer»: añadir una alarma que no dependa de las piezas conocidas (residuos con retardos de las variables visibles y vecinos próximos en las 5 variables) y que pueda responder «algo falla y no sé qué». Se mediría con familias de leyes escritas por otra persona.

## Reproducir
`./tanda.sh 910000 910010` (y 910010 910020, 910020 910030); después `python -I veredicto.py`. Con el equipo muy cargado, las tres tandas en paralelo tardaron algo más de media hora.
- Código: `leyes.py` (mundos), `metodos.py` (método y rivales), `corre.py`, `veredicto.py`, `prueba_kraft.py`.
- Criterios: `PREREGISTRO.md`; huellas previas al examen en `CONGELADO_EXAMEN.sha256`. `veredicto.py` se escribió con el examen en marcha, antes de ver resultados.
- Resultados brutos: `examen/`. Desarrollo y primera versión: `dev/`. Huellas finales: `SHA256SUMS`.
