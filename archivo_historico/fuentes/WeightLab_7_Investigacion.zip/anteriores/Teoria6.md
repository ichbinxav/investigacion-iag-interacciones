# WeightLab 6 · Asignación de bytes por bloques del vocabulario con cotas de KL

**Nota de trabajo.** La garantía concierne al mejor elemento de un menú discreto de proyecciones de salida, en contextos fijos. El ejemplo de control es sintético. No prueba que la calidad de un modelo de lenguaje se conserve en texto nuevo.

## 1. Objetivo exacto con estados ocultos fijos

Sean $t=1,\ldots,T$ posiciones de calibración y $G_1,\ldots,G_m$ una partición del vocabulario. En cada bloque elegimos una versión $v=a_g$ entre las disponibles, de coste entero $c_{gv}$ en bytes. El presupuesto es

$$ C_0+\sum_g c_{g,a_g}\le B. $$

$C_0$ incluye el resto del modelo y todos los datos comunes. Cada coste variable incluye escalas, tablas, alineación y metadatos atribuibles al bloque. Si hay costes de apertura de diccionarios compartidos hay que enumerarlos por separado o ampliar el estado de la mochila. La suma simple no los representa por sí sola. Para comprimir al 25 % se toma $B=\lfloor B_0/4\rfloor$ con $B_0$ definido para el mismo conjunto de parámetros originales.

Los logits originales son $x_{ti}$ y $p_t=\operatorname{softmax}(x_t)$. En $G_g$ la versión $v$ genera logits $y_{ti}^{gv}$. Estos pueden provenir de un cuerpo ya comprimido, siempre que los estados que alimentan la proyección sean independientes de las decisiones $a$. Se usan logaritmos naturales. Para cada posición, bloque y versión almacenamos

$$
z_{tgv}=\sum_{i\in G_g} p_{ti}\exp(y_{ti}^{gv}-x_{ti}),\qquad
h_{tgv}=\sum_{i\in G_g} p_{ti}(y_{ti}^{gv}-x_{ti}).
$$

Supongamos logits finitos y bloques no vacíos. Es preferible calcular $z$ con logsumexp, como exponencial de la diferencia entre el lognormalizador de los logits candidatos del bloque y el lognormalizador total original. Sea $Z_t(a)=\sum_g z_{tg,a_g}$. Para $q_t(a)$ obtenido al concatenar todos los logits elegidos y aplicar softmax, tenemos la identidad

$$
F(a)=\frac{1}{T}\sum_t D_{\rm KL}(p_t\Vert q_t(a))
=\frac{1}{T}\sum_t\left[\log Z_t(a)-\sum_g h_{tg,a_g}\right].
$$

Se obtiene sustituyendo $\log(q_{ti}/p_{ti})=y_{ti}^{g,a_g}-x_{ti}-\log Z_t(a)$. Así se evalúa la KL conjunta con dos estadísticas por versión y posición. Sumar KL de bloques normalizados de forma independiente omitiría el cambio de masa entre bloques.

## 2. Cota superior por tangencia y descenso monótono

Con $\rho_t>0$, aplicar $\log u\le u-1$ a $u=Z_t(a)/\rho_t$ da

$$
F(a)\le U_\rho(a)=\frac1T\sum_t(\log\rho_t-1)
+\sum_g\frac1T\sum_t (z_{tg,a_g}/\rho_t-h_{tg,a_g}).
$$

Con $\rho=1$ la parte separable, incluida la constante distribuida por masa del bloque, es la suma ponderada de $\exp(y-x)-1-(y-x)$. Más generalmente, con $\rho_t=Z_t(a^0)$ se tiene igualdad en $a^0$. Cualquier actualización factible con $U_\rho(a^1)\le U_\rho(a^0)$ satisface $F(a^1)\le F(a^0)$. Aceptar solo descensos estrictos impide ciclos en un menú finito. No garantiza el óptimo global.

Para minimizar un objetivo $K+\sum_g A_{g,a_g}$ usamos la mochila de elección múltiple. Definimos $D_0(0)=0$ y el resto infinito. La recurrencia es

$$
D_g(b)=\min_{v:c_{gv}\le b}\{D_{g-1}(b-c_{gv})+A_{gv}\}.
$$

El resultado es $K+\min_{b\le B-C_0}D_m(b)$. Cada transición elige la última versión de una solución factible. Una inducción da la optimalidad para el objetivo aditivo. El coste denso es seudopolinómico en el presupuesto. Se puede restar el coste mínimo de cada grupo y dividir los incrementos por su máximo común divisor, tomando el suelo del presupuesto restante en esas unidades. También se pueden descartar pares de coste y pérdida dominados. Si cada grupo admite una actualización de idéntico coste adicional, basta ordenar los descensos positivos y tomar los que quepan.

## 3. Proposición principal. Una sola mochila da un candidato y un certificado

Para cada posición calcúlense límites válidos $0<L_t\le Z_t(a)\le H_t$ para toda elección factible. Valen

$$
L_t=\sum_g\min_v z_{tgv},\qquad H_t=\sum_g\max_v z_{tgv}.
$$

Estas cotas exteriores ignoran el presupuesto. Puede estrecharse el intervalo eliminando versiones inviables o minimizando y maximizando $Z_t$ bajo el presupuesto por posición. Si $H_t>L_t$, sean

$$
s_t=\frac{\log H_t-\log L_t}{H_t-L_t},\qquad \rho_t=1/s_t.
$$

Para un intervalo degenerado se toma $s_t=1/L_t$. La concavidad da una secante inferior y una tangente superior **paralelas** para todo $z\in[L_t,H_t]$.

$$
\log L_t+s_t(z-L_t)\le\log z\le s_t z-\log s_t-1.
$$

Defínanse $A_{gv}=T^{-1}\sum_t(s_t z_{tgv}-h_{tgv})$, $K_- = T^{-1}\sum_t(\log L_t-s_tL_t)$ y $K_+=T^{-1}\sum_t(-\log s_t-1)$. Si $a^s$ minimiza $\sum_g A_{g,a_g}$ sobre las asignaciones factibles y $A^*$ es ese mínimo, entonces

$$
K_-+A^*\le F^*\le F(a^s)\le K_++A^*,\qquad F^*=\min_a F(a).
$$

La misma solución optimiza las dos cotas porque solo difieren en una constante. En particular,

$$
0\le F(a^s)-F^*\le F(a^s)-(K_-+A^*)\le
\frac1T\sum_t [s_tL_t-1-\log(s_tL_t)]
\le\frac{1}{8T}\sum_t\log^2(H_t/L_t).
$$

**Demostración de la última desigualdad.** Con $u=(z-L)/(H-L)$ y $r=\log(H/L)$, la separación entre el logaritmo y su secante es $f(r)=\log(1-u+u e^r)-ur$. Se cumple $f(0)=f'(0)=0$ y $f''(r)=w(1-w)\le1/4$, donde $w=ue^r/(1-u+ue^r)$. Integrar dos veces da $f(r)\le r^2/8$. El máximo de la separación ocurre en $z=1/s$ y es el ancho entre las dos rectas.

**Optimalidad entre bandas afines paralelas.** La pendiente elegida minimiza la separación vertical máxima de una banda afín de pendiente común que contenga al logaritmo en el intervalo. En efecto, cualquier recta inferior en los dos extremos está debajo de la secante en todo el intervalo. Cualquier recta superior debe cubrir el logaritmo en $z=1/s$. Su separación allí es al menos la de nuestra banda. Es una garantía por intervalo, no una prueba de que sea la mejor aproximación conjunta sobre las asignaciones discretas.

**Si la mochila es demasiado grande.** Para cualquier $\lambda\ge0$, la expresión

$$
K_- -\lambda (B-C_0)+\sum_g\min_v(A_{gv}+\lambda c_{gv})
$$

es una cota inferior, por factibilidad. El máximo de varias cotas válidas sigue siendo válido. Si el algoritmo de asignación es heurístico, no se puede sustituir $A^*$ por el coste de la solución heurística para formar una cota inferior. La separación aditiva anterior supone resolver exactamente la mochila o añadir una cota de suboptimalidad del solucionador.

## 4. Dos cotas inferiores complementarias

**Masa condicionada.** Sea $P_{tg}=\sum_{i\in G_g}p_{ti}$. La regla de la cadena para la KL da la cota inferior aditiva

$$
F(a)\ge\sum_g\frac1T\sum_t[P_{tg}\log(z_{tg,a_g}/P_{tg})-h_{tg,a_g}].
$$

La diferencia es exactamente la KL media entre las masas de los bloques del profesor y las del alumno, $Q_{tg}=z_{tg,a_g}/Z_t(a)$. En particular es no negativa.

**Cadena de incrementos.** Esta construcción aplica la cota modular clásica de una función submodular. Fijada una posición $t$, ordenamos los valores distintos de cada bloque $z_{gv}$ de menor a mayor. Cada variante determina un prefijo de saltos positivos que va desde el mínimo de su bloque hasta su valor. $L=\sum_g\min_v z_{gv}$ es aquí el límite exterior sin restricción de presupuesto. Para una asignación pivote $a^0$, ordenamos todos los saltos poniendo primero los activos en $a^0$ y respetando el orden interno de cada bloque. Si el salto $e$ tiene tamaño $d_e$, definimos

$$
w_e=\log\left(1+\frac{d_e}{L+\sum_{j<e}d_j}\right).
$$

Para cualquier elección $a$ con saltos activos $S(a)$,

$$
\log Z(a)\ge\log L+\sum_{e\in S(a)}w_e.
$$

En la suma telescópica verdadera solo aparecen los saltos anteriores activos. Su denominador es menor o igual que el usado en $w_e$. En $a^0$ los saltos activos forman el prefijo global, así que hay igualdad. La suma del prefijo de cada bloque depende únicamente de su versión. Al restar $h$ y promediar se obtiene otra mochila inferior. Si el pivote minimiza esa mochila, es óptimo para la KL exacta bajo el presupuesto.

**Certificado práctico.** Para cualquier candidato factible $\hat a$, sea $D$ el máximo de cero y las cotas inferiores válidas, incluyendo las de varios pivotes si se desea. Entonces $F(\hat a)-F^*\le F(\hat a)-D$. El refinamiento tangencial de la sección 2 puede reducir el lado derecho sin perder el certificado original. Si queda holgura, ramificar sobre las versiones de un bloque y recalcular las bandas en cada rama produce cotas inferiores por rama. Basta tomar el mínimo entre las ramas abiertas y descartar las que no puedan mejorar la mejor solución conocida. Al fijar todas las variantes la banda es exacta.

## 5. Qué se puede transferir

**Objetivo de texto.** En $h$ puede reemplazarse $p_{ti}$ por $\alpha p_{ti}+(1-\alpha)\mathbf1[i=y_t^{\rm real}]$ para $0\le\alpha\le1$, manteniendo $z$ intacto. La misma identidad resulta en $\alpha F+(1-\alpha)\log(\mathrm{PPL}_{\rm comp}/\mathrm{PPL}_{\rm orig})$. Las bandas paralelas, la cadena de incrementos y la tangencia siguen siendo válidas. Cuando $\alpha<1$, el objetivo puede ser negativo. No se debe imponer la cota cero ni reutilizar sin ajuste la cota condicionada de KL. Para $\alpha=0$, una brecha de $\epsilon$ nats significa una PPL a lo sumo $e^\epsilon$ veces la mejor del menú para esas posiciones, sin garantizar la misma relación frente al original.

**Pesos ligados de entrada y salida.** Si al cambiar una versión se modifican los embeddings de los tokens usados como entrada, los estados ocultos pueden variar. El certificado exacto se conserva si se congelan todas las filas utilizadas por las entradas de calibración o si se desacoplan las tablas contando su coste. Si se usa un cuerpo congelado como aproximación, denotemos por $\delta_{ti}(a)$ la diferencia de logits entre la ejecución real y la ejecución con estados fijos. Entonces

$$
|F_{\rm real}(a)-F_{\rm fijo}(a)|\le \frac1T\sum_t
\big[\max_i\delta_{ti}(a)-\min_i\delta_{ti}(a)\big].
$$

El cambio del lognormalizador y la media de la perturbación bajo $p_t$ están ambos en el intervalo entre el mínimo y el máximo. Con una cota uniforme $\epsilon$ para todas las elecciones, $F_{\rm real}(\hat a)-\min F_{\rm real}\le F_{\rm real}(\hat a)-D+\epsilon$. Una validación de una sola elección no establece esa cota uniforme. Los resultados con el corpus de calibración tampoco implican límites de generalización.

## 6. Verificación y alcance científico

Ejecutar «python -B -S check6.py». El verificador usa solo la biblioteca estándar y compara 101 instancias sintéticas, con 5 bloques de 3 tokens, 3 variantes por bloque y 7 contextos. Hay 12.365 asignaciones factibles en total. Se contrastan la KL calculada directamente por softmax, cada desigualdad sobre todas las asignaciones y la solución de cada mochila por enumeración independiente. Una instancia tiene intervalos degenerados. Es una prueba numérica de implementación, no aritmética de intervalos.

- Discrepancia máxima de la identidad de KL en esta ejecución, $1,67\times10^{-16}$.
- La propuesta de bandas paralelas alcanzó el óptimo global en 77 de 101 casos. Tras el refinamiento de tangencia, en 84 de 101.
- Las cotas acreditaron una brecha inferior a $3\times10^{-12}$, con tolerancia numérica, en 33 casos.
- En la semilla 45 el refinamiento deja una brecha real de 0,02280 nats. El certificado a posteriori la acota por 0,04061. La banda inicial garantizaba 0,10583.

SoftWater, de Cavalcanti y Wilson (2026, [arXiv 2608.12026](https://arxiv.org/abs/2608.12026)), ya estudia asignación de tasa sensible a clases para el cabezal softmax y usa una aproximación de segundo orden. La tangencia de log, las cotas de Jensen, la mochila de elección múltiple y las cotas modulares submodulares son herramientas conocidas. Véase también Bach (2013, [arXiv 1111.6453](https://arxiv.org/abs/1111.6453)). La aportación candidata es la combinación concreta de controles de la **KL exacta del menú** con contabilidad de bytes y un certificado computable, incluida su limitación con pesos ligados. No se ha establecido prioridad bibliográfica.

## 7. Refuerzo de la cota mediante planos inferiores

En hull.py se sustituye el único pivote por varios órdenes de los incrementos de la sección 4. Para cualquier orden por posición obtenemos una función inferior $L_j(a)=c+\sum_g C^j_{g,a_g}$, con $c=\mathrm{media}_t\log L_t$. Su máximo sigue siendo inferior a la KL. Para cualquier mezcla $\beta_j\ge0$, $\sum_j\beta_j=1$, y precio $\lambda\ge0$ por unidad de presupuesto de salida $B'>0$,

$$
 F^*\ge c-\lambda +\sum_g\min_v\left(\sum_j\beta_j C^j_{gv}+\lambda n_{gv}/B'\right).
$$

En efecto, la media ponderada es menor o igual que el máximo y sumar $\lambda(\mathrm{coste}/B'-1)$ no aumenta el objetivo de ninguna solución factible. Al retirar la restricción, el mínimo se separa por bloques. En cada iteración se minimiza el máximo de los planos disponibles en la relajación lineal de la selección. Los multiplicadores duales, truncados a la parte positiva y normalizados para los planos, dan una cota por la fórmula anterior, sin necesitar que el solucionador termine en un óptimo entero. El cero es una cota adicional para KL.

La solución fraccionaria asigna probabilidad $X_{gv}$ a cada versión de un bloque. Ordenamos los saltos de cada contexto por probabilidad decreciente de estar activos bajo esas marginales, manteniendo el orden interno en empates. Este orden maximiza el plano evaluado en ese punto. Para dos saltos adyacentes de tamaños $d,e$ tras masa acumulada $M>0$ con probabilidades $p,q$, la diferencia entre colocar primero el salto de probabilidad p y colocarlo segundo es

$$
 (p-q)\log\frac{(M+d)(M+e)}{M(M+d+e)}.
$$

El segundo factor es no negativo. Intercambios sucesivos prueban la afirmación. Es una aplicación de técnicas de extensión convexa de funciones submodulares y planos de corte. No se reivindica como nuevo ese principio. El procedimiento conserva el mejor límite de las 40 iteraciones. No se afirma convergencia al óptimo entero. check_hull.py contrasta la implementación con 3.257 asignaciones factibles en 80 instancias adicionales, incluidos intervalos degenerados. El máximo exceso observado sobre el óptimo fue de 1,11·10⁻¹⁶. Son controles numéricos en coma flotante, sin redondeo dirigido.

### Aplicación real con estados fijos

| Variante | KL elegida | Inferior con un pivote | Inferior reforzada | Margen máximo tras 40 rondas |
|---|---:|---:|---:|---:|
| C124 | 0,098095 | 0,080721 | 0,090553 | 0,007542 |
| C149 | 0,099569 | 0,076176 | 0,088338 | 0,011231 |
| C171 | 0,112873 | 0,083427 | 0,102704 | 0,010169 |

Unidades en nats por posición. Se usan 50 bloques y 10 candidatos por bloque. C124 tiene 6.525.655 bytes de presupuesto para las versiones de salida, de los que usa 6.523.694. Cada variante congela su propia tabla de entrada y sus propios estados. Los datos se guardan en py/menus. Los resultados detallados aparecen en los archivos _bound.json y _hull.json. La cota no se aplica a las variantes con corrección posterior de pesos, a los modelos de otras arquitecturas ni a la pérdida de un texto no visto.
