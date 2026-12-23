# Optimalidad comprobable de un menú discreto de salida

**Borrador técnico privado, 20 de diciembre de 2026.** El resultado computacional se refiere a los números almacenados en las tablas de esta entrega. El certificado termina antes de pasar a un texto nuevo.

## 1. Qué se certifica

Congelamos los estados de Pythia-70M tras el ajuste paralelo y las matrices codificadas en el formato Pkg25. Hay 50 bloques del vocabulario, los primeros 49 de 1.024 filas y el último de 128. Cada bloque admite ocho versiones del mismo tamaño. Las opciones de head7.py son conservar la fila, igualar norma, proyectar por mínimos cuadrados, compensar la dirección reservada, ajustar la amplitud con regularización, hacer los dos últimos cambios juntos o multiplicar las amplitudes por 0,96 o 1,04. Las decisiones son por bloque, con coeficientes internos calculados por fila. Se cuantizan las escalas a FP16 antes de puntuar. Son $8^{50}=2^{150}$ asignaciones posibles.

Para cada una de las 1.536 posiciones de calibración $t$, la salida completa original define $p_{ti}$ y logits centrados $x_{ti}$, con $p_t=\operatorname{softmax}(x_t)$. Si se elige la versión $v$ del bloque $g$, la salida reconstruida aporta logits $y_{ti}^{gv}$. Definimos

$$
 Z_{tgv}=\sum_{i\in g}p_{ti}\exp(y_{ti}^{gv}-x_{ti}),\qquad
 H_{tgv}=\sum_{i\in g}p_{ti}(y_{ti}^{gv}-x_{ti}).
$$

Al sustituir los normalizadores en la divergencia KL se obtiene la media

$$
 F(a)=\frac1T\sum_t\left[\log\sum_g Z_{tg,a_g}-\sum_g H_{tg,a_g}\right].
$$

En aritmética exacta esta identidad es inmediata porque el cociente de normalizadores es la suma de las masas $Z$. Sólo se necesita poder fijar los estados que originan los logits de salida. Si modificar un embedding de entrada ligado cambia los estados, el supuesto deja de cumplirse. La aplicación del certificado se restringe a Pythia-70M.

**Proposición computacional.** Interpretando las tablas binarias Z y H de py/mass_pkg25_joint.npz como reales exactos y usando el logaritmo natural real, la elección de py/head_pkg25_joint.json es el único mínimo global de F en ese producto finito. Su valor evaluado en doble precisión es 0,10019969549 nats por posición. La cifra original era 0,10294046943 antes de elegir las ocho alternativas por grupo. El certificado no acota el error de construcción de las tablas desde la red, no cubre ganancias distintas, otras matrices, etiquetas o entradas nuevas ni certifica una perplejidad poblacional.

## 2. Prueba del criterio de exclusión

Para cada t ordenamos las masas de cada grupo de menor a mayor. Denotamos por L la suma de los mínimos y por $d_{gj}\ge 0$ las diferencias consecutivas de cada grupo. Elegir una versión activa un prefijo de diferencias de su grupo. Fijemos cualquier orden global de los saltos que respete los órdenes internos. Damos al salto $e$ el valor

$$
 b_e=\log\left(1+\frac{d_e}{L+\sum_{f\prec e}d_f}\right).
$$

**Lema.** El logaritmo de la suma elegida es al menos $\log L+\sum_{e\text{ activo}} b_e$. En efecto, el logaritmo exacto se reconstruye sumando incrementos sólo con los saltos activos. En cada incremento, el denominador de la fórmula de arriba incluye también los saltos inactivos anteriores. Es mayor o igual y el incremento es menor o igual. La afirmación vale con empates.

Sea $a^*$ la elección a verificar. Restamos su logaritmo de masa, restamos $H_{tg,v}$ y sumamos $H_{tg,a^*_g}$ para cada elección. El lema proporciona un plano inferior separable para la diferencia con el candidato. Combinamos planos con pesos positivos $w_s$ sin normalizar, usando $W=\sum_s w_s$. Tras sumar sobre t obtenemos un número B y una tabla C tales que

$$
 TW [F(a)-F(a^*)]\ \ge\ B+\sum_g C_{g,a_g}.
$$

En particular, bajo la condición $a_j=v$, la diferencia multiplicada por TW queda acotada inferiormente por

$$
 D_{jv}=B+C_{jv}+\sum_{g\ne j}\min_u C_{gu}.
$$

Cuando $D_{jv}>0$, toda asignación que contenga esa opción pierde estrictamente frente al candidato. Podemos eliminar simultáneamente todas las opciones que pasen la prueba. Volvemos a construir los planos tras la reducción. Para conservar las dimensiones, el programa sustituye toda opción previamente descartada por un duplicado de la candidata del bloque. No se restringe ninguna opción superviviente. Por inducción, si sólo sobrevive una opción por bloque, es la única solución óptima. El método puede detenerse sin dar ese resultado en otras instancias.

Si el coste varía por opción y hay un presupuesto, se puede añadir a la cota un múltiplo no negativo del exceso de coste, que vale como máximo cero en los puntos permitidos. En el ensayo anterior C124, la rutina exploratoria prune7.py redujo la brecha de 0,007542 a 0,002152 nats. El verificador con redondeo dirigido se aplica sólo al menú de coste constante.

## 3. Qué debe confiar el lector

El programa que busca planos usa programación lineal. **El programa que comprueba la prueba no necesita resolver esa programación lineal.** Puede recibir órdenes y pesos arbitrarios. Comprueba los órdenes, la inclusión del candidato, la positividad de las ponderaciones, las exclusiones y la terminación. La matriz de centros de witness7.npz sólo sirve para proponer órdenes.

El núcleo certificate.cc presupone IEEE 754 binary64, redondeo dirigido efectivo y compilación estricta sin reasociar expresiones ni contraer multiplicaciones y sumas. Trabaja hacia menos infinito. Mantiene la cota superior del prefijo sumando sus términos con signo negativo y negando al final. Para cada salto toma una diferencia inferior para el numerador y un prefijo superior para el denominador. Calcula el logaritmo de la razón base con suma de mínimos inferior y masa candidata superior. Para un argumento positivo $x=2^e w$, $1\le w<2$, usa

$$
 \log x=e\log 2+2\sum_{i=0}^\infty\frac{p^{2i+1}}{2i+1},\quad p=(w-1)/(w+1).
$$

Se trunca tras el exponente 39. La cola es positiva y para $p\le1/3$ está acotada por $2p^{41}/[41(1-p^2)]$. Se encierra $\log 2$ con racionales y se elige el extremo inferior si e es no negativo o el superior en caso contrario. El denominador de p se redondea hacia arriba negando una suma negativa. Se evalúa la parte truncada con términos no negativos. Todos los componentes del plano se acumulan hacia abajo. El test exige una cota estrictamente positiva para cada descarte. Se trata de una prueba asistida por ordenador condicionada a la implementación y al entorno, sin formalización en un asistente de pruebas ni auditoría externa.

Las 10 rondas dejaron sucesivamente 389, 378, 361, 349, 331, 287, 206, 64, 51 y 50 opciones de las 400 iniciales. La menor cota positiva sin normalizar fue 0,0000377766. No es el margen de perplejidad. negative7.py modifica a propósito H de una opción excluida y el verificador rechaza la prueba. Los ficheros están ligados por sus huellas en SHA256SUMS.

Un plano requiere ordenar $G(K-1)$ saltos por posición en la búsqueda, con coste de orden $TGK\log(GK)$ por plano. El núcleo comprueba un orden ya propuesto en $O(TGK)$ más $O(G^2K^2)$ para contrastar todos los descartes por fuerza bruta. Se puede reducir ese último término precalculando los otros mínimos. La tabla cuesta $O(TGK)$ y el programa de reproducción materializa los órdenes de una ronda juntos. No se enumeran todas las asignaciones. No se afirma una cota polinómica para encontrar un certificado.

## 4. Controles y alcance de la contribución

En py/check7.py se enumeran 4.860 asignaciones pequeñas, 2.493 factibles con presupuesto, repartidas en 60 casos. Se contrastan las eliminaciones, las cotas flotantes, la búsqueda ramificada y la identidad de dos ganancias. En 1.000 pruebas de esta última, el máximo error absoluto fue de $6,25\times10^{-17}$. El control específico del certificado grande es replay7.py. El anexo Teoria7.md describe otra familia de cotas basada en KL residual y redondeo de ganancias, probada por separado en test7.py.

Los algoritmos voraces para cotas submodulares, las mezclas duales y los costes reducidos tienen antecedentes. Véanse [Bach](https://arxiv.org/abs/1111.6453) y la [revisión de métodos de mochila de elección múltiple](https://www.mdpi.com/2227-7390/13/7/1097). Cada contexto puede ordenar las opciones de forma distinta. La prueba sólo necesita un plano inferior válido por contexto. No presupone un orden submodular común. El resultado que se propone para revisión es la instancia reproducible de optimización exacta en una cabeza real con la pérdida de masa de todos los grupos. La prioridad científica de esa aplicación sigue pendiente.
