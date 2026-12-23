# Interacciones H110 · Rondas adaptativas ante un fallo vectorial

Nota de investigación del 23 de diciembre de 2026. Demostración matemática propuesta para revisión. La prioridad bibliográfica está abierta.

## Modelo

Un grafo finito G sin bucles tiene al menos una arista. Cada vértice representa una entrada. Cada arista e = {u,v} representa un canal que sigue exactamente una de sus dos entradas posibles durante todo el episodio. Todas las combinaciones de elecciones están permitidas. Se conoce el par de cada canal. En una ronda, el investigador elige un subconjunto S de entradas a activar. Recibe, para cada canal, un bit que indica si su entrada verdadera pertenece a S. Como máximo una ronda puede devolver un vector arbitrario. Se pueden repetir rondas. Se pide recuperar todas las elecciones exactamente en el peor caso.

Una ronda separa e si activa exactamente uno de sus extremos. Solo entonces aporta un voto sobre la elección. Sea C₂ el mínimo número de rondas prefijadas, con repeticiones permitidas, que separan cada arista al menos dos veces. Una colección admisible de subconjuntos puede estar restringida por hardware, siempre que sea fija, independiente de las respuestas y permita separar cada par.

## Proposición 1. Caracterización con restricciones

El mínimo determinista adaptativo en el peor caso con una ronda corruptible es C₂ + 1.

**Cota inferior.** Sigamos cualquier ejecución sin fallo. Antes de parar, cada arista debió separarse al menos dos veces. Si solo hubo un voto, la configuración con el extremo de esa arista cambiado podría reproducir todo el historial alterando ese voto. Con cero votos ni siquiera haría falta alterarlo. Así, la ruta limpia tiene longitud al menos C₂.

Supongamos que el peor caso fuera C₂. Esa ruta limpia tiene entonces exactamente C₂ rondas. Alguna arista recibe su segundo voto en la última ronda, pues en otro caso el prefijo sería una doble cobertura más corta. Cambiemos solo ese voto final. El historial resultante admite la configuración original con un fallo al final y la configuración que invierte únicamente esa arista con un fallo en su primer voto. Ambas producen todos los demás bits iguales. La estrategia observa el mismo historial en ambas, por lo que las preguntas adaptativas también coinciden. No puede decidir con certeza. Esto exige al menos una ronda adicional en el peor caso.

**Cota superior.** Ejecutemos una doble cobertura mínima. Normalicemos los votos según el orden de los extremos. Cuando hay unanimidad, el valor es verdadero porque hubo al menos dos votos y como máximo una ronda defectuosa. Si hay discrepancias, todas las aristas discrepantes están separadas por la ronda defectuosa. Por tanto existe al menos una ronda anterior que separa simultáneamente todas esas aristas. Podemos localizar cualquiera de ellas por inspección, sin identificar el momento de la avería. Repetirla resuelve todas las discrepancias, porque el fallo ya ocurrió. El coste máximo es C₂ + 1. Queda probada la igualdad.

## Corolario para subconjuntos libres

Sea χ(G) el número mínimo de colores de una coloración propia y r = ⌈log₂ χ(G)⌉. Entonces

**Q₁(G) = ⌈log₂ χ(G)⌉ + 2.**

En una doble cobertura de q rondas, asignemos a cada vértice el patrón de activaciones. Extremos adyacentes difieren al menos en dos posiciones. Borrar una posición cualquiera aún deja una coloración propia. Por tanto χ(G) ≤ 2^(q−1), luego q ≥ r+1. Recíprocamente, codifiquemos una coloración óptima con r bits por color y añadamos un bit para que cada etiqueta tenga paridad par. Dos colores diferentes se distinguen en dos o más posiciones. Activar por columnas da r+1 rondas. Aplicar la proposición 1 termina la prueba.

Para un plan fijo tolerante a un fallo se requieren y bastan tres separaciones por arista. Con dos votos o menos se construye una ambigüedad repartiendo los desacuerdos entre los dos escenarios. Con tres, la mayoría determina el extremo. En K₃ y K₄, cuatro posiciones no permiten tres etiquetas de distancia mutua al menos tres. Tras invertir columnas para que una etiqueta sea cero, las otras dos tendrían al menos tres unos y diferirían en dos posiciones como máximo. Cinco bastan con 00000, 11100, 10011 y 01111. Así se obtienen cuatro rondas adaptativas frente a cinco fijas.

## Pruebas y alcance

theorem.py comprueba seis grafos y 65.224 casos de configuración, posición del fallo y respuesta recibida, incluidas respuestas sin cambios. Si hay una ronda de reparación, el único fallo posible está consumido. minimax.py obtiene de forma independiente los mínimos 3, 4 y 4 para K₂, K₃ y K₄, mediante búsqueda sobre los estados compatibles con cero o un fallo. El subconjunto vacío y el conjunto completo no aportan información. Basta enumerar un representante por complemento porque complementar invierte todos los bits recibidos y preserva el modelo de fallo.

En la integración con memoria, 39 tareas revelan los pares y 11 tareas posteriores por mundo usan el plan. El generador garantiza que aparecen ambos candidatos al principio. Ver dos opciones históricas no descarta una tercera en el futuro. La fórmula tampoco cubre fallos persistentes, restricciones de asignación entre canales, mediciones con distinta precisión ni coste de encontrar una coloración óptima. El ejemplo de código usa búsqueda exhaustiva en grafos pequeños. Cualquier coloración válida da una cota superior aunque no sea mínima.

## Posición bibliográfica

Las cubiertas por cortes y la coloración cúbica tienen literatura previa, al igual que las preguntas adaptativas ante mentiras y la recuperación de operadores. Lo que merece revisión específica es la igualdad adaptativa con una sola ronda vectorial corruptible, doble cobertura restringida y decisiones independientes. La búsqueda preliminar no acredita novedad. No hay revisión por pares ni estudio de patentabilidad.

- Robert Šámal, [Cubical coloring — fractional covering by cuts and semidefinite programming](https://dmtcs.episciences.org/2134).
- [How to play the one-lie Rényi–Ulam game](https://www.sciencedirect.com/science/article/pii/S0012365X0700790X).
- [Structured matrix recovery from matrix-vector products](https://arxiv.org/abs/2212.09841).
- [Matrix probing and its conditioning](https://arxiv.org/abs/1102.5689).
