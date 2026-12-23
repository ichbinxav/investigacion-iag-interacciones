# Interacciones LXIV · Aprender con las lecturas necesarias para responder

23 de diciembre de 2026. Numeración de esta línea de trabajo a partir de LXIII. Ensayo de desarrollo.

## Qué cambia

LXIV-A lee un bloque completo de cada 32 para aprender frecuencias conjuntas. LXIV-B usa exclusivamente lo observado durante la decisión. Si una observación deja varios estados posibles, reparte una unidad entre ellos en proporción a sus frecuencias estimadas. Empieza con peso uno por estado y actualiza cada 32 bloques sin olvidar el historial. Esta imputación puede perpetuar errores de estimación. El certificado nunca elimina un estado por ser improbable.

Cada aplicación especifica las respuestas exigidas y las consultas disponibles. El motor separa los estados compatibles con cada respuesta a una consulta. Para al coincidir todas las salidas posibles. De lo contrario elige la consulta de menor coste esperado incluyendo todas las consultas posteriores mediante programación dinámica. Es un mínimo para los pesos enteros usados en ese bloque, con redondeo a millonésimas en B. No garantiza el óptimo para la distribución real desconocida. Las ventanas comparten las lecturas. El aprendizaje afecta al orden, nunca a la validez de la parada.

## Reproducción

Desde la raíz ejecutar python interacciones_originales/LXIV/aprende_minimo.py con Python 3.12, NumPy, scikit-learn 1.8 y Matplotlib 3.10.8. Comparar la salida con medidas.csv. El programa comprueba cada política en los 64 mundos y ejecuta B mediante una función que devuelve solo la variable pedida. Si la respuesta difiere de la completa aborta. El evaluador y los rivales sí tienen acceso al registro. La ejecución por función reprodujo el CSV completo.

Se reinicia el aprendizaje por fuente y tarea. Siete series ya usadas en XXXV, umbral del primer tercio según XXXV, resto en bloques consecutivos de seis descartando colas incompletas. Digits usa seis píxeles de la fila 3 con umbral 8. Relieve usa diferencias horizontales mayores que 5 por fila. Datos reales, decisiones artificiales y consultas simuladas de coste uno sin ruido. El preprocesado, las etiquetas y la CPU quedan fuera. Las fuentes ya eran accesibles al proyecto. Arrancar sin historial no equivale a un examen externo ciego.

| Tarea | LXIV-A | LXIV-B | Sin aprender | Mejor orden fijo a posteriori por fuente |
|---|---:|---:|---:|---:|
| Algún positivo | 71315 | 66671 | 71120 | 65771 |
| Tres ventanas de cuatro con umbral dos | 107272 | 104177 | 104483 | 104482 |
| Dos selecciones condicionales y un bit adicional | 128394 | 126408 | 126408 | 126408 |
| Total | 306981 | 297256 | 302011 | 296661 |

Cada fila emplea los mismos 31602 bloques. Las 94806 evaluaciones no son independientes. En CSV parcial es B y motor es A. Auditorías cuenta solo las de los métodos que leen bloques completos. Sin aprender usa la política óptima uniforme. Independiente estima marginales con las mismas auditorías que A. Fijo aprendido elige entre 720 órdenes en esas auditorías. Los órdenes saltan variables irrelevantes y el mejor posterior conoce todo el flujo. No constituye una cota para políticas adaptativas.

B ahorra 3,17 % frente a A y 1,57 % frente al plan uniforme. Pierde por 595 lecturas frente a la selección retrospectiva en el total. La mejora se concentra en alarma y en las fuentes grandes. No se ha aislado cuánto se debe a las dependencias frente a evitar auditorías. Sin garantía ante lecturas falsas ni ahorro físico demostrado. El grafo explícito crece exponencialmente.

## LXV propuesta

Separar el efecto de aprender dependencias con un control de marginales sin auditorías. Comparar en fuentes reservadas con el mismo presupuesto. Para escalar, separar componentes de decisiones que no comparten variables y verificar bajo qué hipótesis la descomposición conserva el óptimo. Medir también el coste de planificar.
