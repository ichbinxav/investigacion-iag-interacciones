# Dos pasadas y exceso minimax de las ventanas

Se mantienen los mismos datos, resúmenes y protocolo de electricidad.py. Se puede cambiar el orden de las consultas y volver a una posición. Se conocen antes de empezar los OR públicos de todas las ventanas. Esto requiere acceso aleatorio al registro tras obtener dichos resúmenes.

## Resultado de adquisición

La política de prefijo hacía 171.482 consultas. Al resolver primero interiores y dejar los extremos para el final conseguimos 169.845 en la mejor variante exploratoria. Se evitaron 1.637 consultas, un 0,95 % del total anterior y un 45,27 % del exceso. El mínimo de la entrada sigue en 167.866. Se reprodujeron los 2.049.280 bits sin diferencias. Sumando 512.319 bits de resúmenes se transmitirían 682.164 bits sin protocolo.

| Política | Consultas | Exceso |
|---|---:|---:|
| Cronológica | 171.482 | 3.616 |
| Interiores y luego extremos en orden de grupo | 170.023 | 2.157 |
| Grupos libres y menor contraste local antes | 169.982 | 2.116 |
| Priorizar además grupos con positivos interiores | 169.982 | 2.116 |
| Igual, desempatando hacia la izquierda | 169.845 | 1.979 |

Los dos bits centrales de cada grupo activo se leen antes de ordenar los grupos. La prioridad usa positivos interiores, anclas conocidas y señales de los vecinos. En cada grupo se deja para el final el extremo más cercano a indicios positivos. El último bit se deduce únicamente si los demás son ceros y un OR positivo con el vecino ya conocido a cero obliga a un uno. Los indicios solo ordenan lecturas. El código no entrena parámetros ni consulta bits ocultos para elegir. Se muestran todas las variantes porque el desempate ganador se escogió al comparar los resultados históricos. No es una medición ciega ni una mejora de velocidad o energía demostrada.

## Teorema de exceso inevitable para OR de grupos solapados

Consideremos grupos disjuntos de al menos dos bits cada uno. Cada resumen público es el OR de todos los bits de una colección arbitraria de grupos. Se exige reconstruir todos los bits con consultas individuales. Solo restringen el soporte los OR conocidos. Eliminamos grupos fijados a cero por OR negativos y retiramos esos vértices de todas las cláusulas positivas. Queda un hipergrafo H con un vértice por grupo y una arista por OR positivo residual. Se supone consistencia.

Un transversal T es un conjunto de vértices que corta todas las aristas. Es minimal por inclusión si quitar cualquiera de sus vértices destruye esa condición. Sea U el mayor tamaño de un transversal minimal por inclusión. Para C(x) mínimo certificado de la entrada y A política determinista correcta,

    min_A max_x (consultas_A(x) − C(x)) = U.

**Cota superior.** Basta evitar leer bits fijados a cero y no leer nunca una coordenada dos veces. El conjunto de grupos positivos P corta todas las aristas. Un cero no fijado es obligatorio en todo certificado porque puede cambiarse a uno. Un uno es obligatorio salvo si es el único positivo de alguna arista. Todos los unos excepcionales quedan determinados al revelar los bits obligatorios. Cada uno excepcional corresponde a un grupo distinto de P y cada uno de esos grupos tiene una arista que solo él corta. Al reducir P a un transversal minimal no se puede borrar ninguno de ellos. El exceso es por tanto como máximo U.

**Cota inferior.** Fijar un transversal minimal de tamaño U. En los grupos de fuera responder siempre cero. En los del transversal responder uno al primer bit consultado en cada grupo y cero a todos los demás bits del grupo. Cada grupo elegido tiene al menos dos configuraciones de positivo único y debe visitarse para identificar la palabra. Las respuestas son consistentes con una entrada fija al terminar, para cada política determinista. Cada primer uno leído es el único positivo de una arista y sobra en el certificado retrospectivo. Como todos los bits obligatorios tuvieron que leerse, el exceso es al menos U. La conclusión es sobre el peor caso, no sobre el promedio ni sobre cada entrada particular.

## Fórmula lineal para las ventanas del ensayo

Una arista residual de un solo grupo obliga a incluirlo en todo transversal. Llamamos anclas a estos grupos. Tras quitar las aristas ya cubiertas por anclas quedan caminos disjuntos de grupos libres. Para un camino de m vértices, el complemento de un transversal minimal es un conjunto independiente maximal. Debe dominar todos los vértices y cada uno cubre como máximo tres, por lo que su tamaño mínimo es al menos el techo de m/3. Se alcanza eligiendo los vértices 2, 5, 8 y sucesivos hasta el final, añadiendo el último si quedó sin dominar. Por tanto

    U = número de anclas + suma de floor(2m/3) sobre caminos libres.

Con los resúmenes UCI se obtiene 31.896, igual al peor exceso de prefijo calculado independientemente por capas. Ninguna política determinista adaptativa puede garantizar un peor exceso inferior con estos mismos resúmenes y consultas. Esto es compatible con los 1.979 observados en la palabra real. La caracterización por transversales vale para solapamientos arbitrarios de grupos completos. El cálculo lineal queda limitado a los caminos de esta prueba.

## Controles

Ejecutar python ventanas.py y python minimax.py en esta carpeta. El segundo programa recorre 2.192 entradas repartidas en 33 clases de resúmenes de siete geometrías pequeñas. Construye certificados mínimos por búsqueda en anchura y optimiza el peor exceso sobre todos los órdenes de consulta adaptativos por programación dinámica. En cada clase comprueba la fórmula del camino de manera independiente.
