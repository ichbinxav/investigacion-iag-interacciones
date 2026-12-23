# Qué permiten saber los borrados individuales y por parejas

Estudio matemático del 21 de diciembre de 2026. Estos argumentos son autocontenidos. La prioridad científica de su combinación queda abierta. La teoría de inclusión y exclusión, los problemas de momentos y los diseños combinatorios tienen una larga historia. Las referencias están en el informe y en LEEME.md.

## 1. Definiciones y alcance

Sea $N$ un conjunto de $n$ variables. Para cada subconjunto no vacío $T$ hay un peso $w_T\geq 0$ y la suma de todos los pesos es uno. Dado el conjunto $S$ de variables conservadas, la fracción recuperable es

$$ R(S)=\sum_{T\subseteq S}w_T. $$

Es equivalente a extraer un conjunto aleatorio $T$ con ley $w$ y preguntar por la probabilidad de que esté contenido en $S$.

Para un objetivo real, no constante, de varianza finita que depende de entradas independientes, cada componente ANOVA se anula al promediar sobre una de sus variables. La esperanza condicional conserva exactamente los componentes contenidos en $S$. La ortogonalidad da la fórmula de arriba con pesos iguales a las varianzas de dichos componentes divididas por la varianza total. La métrica es uno menos el error cuadrático del mejor predictor dividido por la varianza. Inversamente, cualquier familia de pesos puede realizarse con signos independientes y equiprobables. Basta tomar

$$f(x)=\sum_{T\ne\emptyset}\sqrt{w_T}\prod_{i\in T}x_i.$$

Para dos soportes distintos, el producto contiene al menos un signo a potencia impar. Su esperanza es cero. Cada monomio tiene varianza uno.

Si las variables se revelan con probabilidad independiente $p$, la puntuación media es $\sum_k W_k p^k$, donde $W_k=\sum_{|T|=k}w_T$. Conocer la curva exacta en todo el intervalo equivale a conocer los $W_k$ porque los coeficientes del polinomio son únicos. Estimar esos coeficientes con ruido puede ser difícil.

El mismo cálculo vale para la proyección ortogonal de un observable en la base de Pauli, al agrupar por las posiciones donde el factor es distinto de la identidad y normalizar por la norma de Hilbert y Schmidt al cuadrado. En el experimento el observable tiene traza cero. La identidad no contribuye. En datos de lenguaje u olores no se supone que se cumplan estas hipótesis.

## 2. Un resultado exacto para una selección concreta

Observamos $R(N\setminus I)$ para todos los conjuntos de una y dos posiciones. Podemos conocer además la curva exacta anterior. Se pregunta cuánto pueden diferir las puntuaciones de dos sistemas indistinguibles bajo esas observaciones para un mismo conjunto de $n-t$ variables. Aquí $1\le t<n$.

Sea $D=N\setminus S$ con $|D|=t$. Escribimos $r=|T\cap D|$, $L_i=1-R(N\setminus\{i\})$, $L_{ij}=1-R(N\setminus\{i,j\})$ y $b_{ij}=L_i+L_j-L_{ij}$. Por inclusión y exclusión $b_{ij}=\Pr(i,j\in T)$. Por tanto conocemos

$$\mu=E[r]=\sum_{i\in D}L_i,\qquad v=E\binom{r}{2}=\sum_{i<j\in D}b_{ij}.$$

**Proposición.** Sean $a=\lfloor(t-1)^2/4\rfloor$ y $c=a/(t+a)$. La diferencia absoluta nunca supera $c$. Para todo $n\geq 2t$ el máximo es exactamente $c$, incluso al exigir que los dos sistemas tengan la misma curva para toda $p$. Es una cota sobre la discrepancia entre dos valores compatibles para una selección fija. Por ejemplo, con cuatro borrados la discrepancia máxima es un tercio y el punto medio del intervalo tiene error absoluto de a lo sumo un sexto.

**Cota superior.** El polinomio $h(r)=(r-1)(r-t)$ vale $t$ en cero. En los enteros del 1 al $t$ está entre $-a$ y cero. Al tomar esperanzas,

$$\max(0,H/t)\le R(S)=\Pr(r=0)\le (H+a)/(t+a),\qquad H=t-t\mu+2v.$$

Si $H\le0$, el extremo superior es como máximo $c$. Si $H>0$, el ancho es $c(1-H/t)\le c$. Esto también demuestra que escoger un conjunto que maximice $H$ pierde como máximo $c$ de puntuación absoluta respecto al óptimo. Ambos extremos son monótonos en $H$ y podemos usar el extremo superior en el conjunto escogido para acotar todas las alternativas. Si el máximo de $H$ es negativo, se elige con $H$ sin recortar. No se afirma que la cota de pérdida de la política sea ajustada.

**Ejemplo extremo.** Para $t=1,2$ el valor es conocido directamente. Para $t\ge3$ tomamos dos bloques de $t$ variables, el borrado y el conservado, y dejamos las variables adicionales sin peso. Fijamos $j=\lfloor(t+1)/2\rfloor$ de modo que $(j-1)(t-j)=a$. En ambos mundos escogemos un soporte de tamaño $t$. Condicionado al valor de $r$, elegimos de forma uniforme e independiente $r$ elementos del primer bloque y $t-r$ del segundo.

| Mundo | Valores de $r$ | Probabilidades respectivas |
|---|---|---|
| A | $0,\ j$ | $c,\ 1-c$ |
| B | $1,\ t$ | $1-u,\ u$ con $u=(j-1)/[(t-1)(t+1-j)]$ |

La media en ambos es $t/(t+1-j)$ y el segundo momento ordinario es $j$ veces la media. La probabilidad de pertenencia de una variable de cada bloque se obtiene promediando $r/t$ o $(t-r)/t$. Para dos del primer bloque se promedia $r(r-1)/[t(t-1)]$. En el segundo se cambia $r$ por $t-r$. En bloques distintos se promedia $r(t-r)/t^2$. Son polinomios de grado a lo sumo dos. Todas las observaciones individuales y por parejas coinciden por tanto una a una. Las dos curvas son $p^t$. Solo A tiene probabilidad positiva de $r=0$, exactamente $c$.

**Ejemplo de cuatro borrados.** En A, un tercio de la masa evita el bloque borrado y dos tercios tocan dos posiciones. En B, ocho novenos tocan una y un noveno toca las cuatro. Ambos tienen media $4/3$ y segundo momento $8/3$. Sus puntuaciones son $1/3$ y $0$.

**Refinamiento por momentos.** Para todo entero $k\ge1$ y todo $r\ge1$ entero se tiene $(r-k)(r-k-1)\ge0$. Asimismo el cociente por $k(k+1)$ vale uno en cero. Esto da la cota superior adicional

$$R(S)\le \min_{1\le k\le t}\left(1-\frac{2\mu}{k+1}+\frac{2v}{k(k+1)}\right).$$

En el programa cotas.py se emplea esta versión y la cota inferior anterior, que corresponden a desigualdades clásicas para la probabilidad de una unión.

## 3. Cálculo exacto por simetría cuando el espacio es pequeño

Para hallar la mayor discrepancia entre dos sistemas que comparten sus observaciones, podemos promediar **cada uno** sobre todas las permutaciones internas a $S$ y a $D$. La puntuación buscada no cambia y la igualdad de las observaciones se conserva. El perfil por orden queda fijo. Esto vale cuando buscamos el peor caso sobre parejas compatibles. Si el vector de observaciones individuales ya está especificado y es asimétrico, el promedio puede alterarlo.

Basta una masa por cada par $(k,r)$ válido en cada mundo, con $1\le k\le n$ y $\max(0,k-n+t)\le r\le\min(k,t)$. Se imponen masas no negativas de suma uno, los mismos totales por $k$ y los mismos promedios de $r$, $r(r-1)$ y $r(k-r)$. La primera condición de momentos iguala las marginales del bloque borrado. La segunda iguala sus parejas y la tercera las parejas cruzadas. Las del otro bloque quedan fijadas porque $k(k-1)=r(r-1)+2r(k-r)+(k-r)(k-r-1)$. Esta descripción es suficiente por la construcción uniforme en cada bloque. Se maximiza la diferencia de masa en $r=0$. Así se pasa de dos tablas de $2^n-1$ entradas a dos tablas de a lo sumo $n(t+1)$ entradas.

Con perfil conocido se imponen los totales $W_k$ concretos en ambos mundos. Para datos individuales fijos se usa el programa completo con una variable por soporte y una restricción por observación. Se minimiza y se maximiza $R(S)$ por separado. Ambos extremos son realizables por la construcción con signos independientes. En la aplicación cuántica son cotas externas, ya que las restricciones adicionales sobre los operadores unitarios podrían estrechar el intervalo. El programa limites.py contrasta los residuos primal y dual y usa tolerancias numéricas. La demostración del apartado 2 es analítica.

## 4. Elegir con presupuesto fijo a partir de borrados de orden arbitrario

Supongamos que pueden observarse los borrados de hasta $d$ posiciones y la curva completa. Hay $d+1$ grupos conocidos de $m\ge2$ entradas cada uno. Los únicos soportes permitidos toman una entrada de cada grupo. Se pueden conservar exactamente $d+1$ entradas. La mejor elección retiene el peso máximo de un soporte.

**Proposición.** Con solo esos datos, la mejor garantía aleatoria en esperanza, medida como fracción del óptimo de cada caso, es $1/m$. Una regla determinista no garantiza ninguna fracción positiva.

**Prueba de imposibilidad.** Numeramos las entradas de cada grupo de cero a $m-1$. Para cada $s$ módulo $m$ damos peso $1/m^d$ a cada tupla cuyos índices suman $s$ módulo $m$. Hay $m^d$ tuplas porque el último índice queda fijado al dar los otros. Si prescribimos $h\le d$ índices en grupos distintos quedan $m^{d-h}$ tuplas para cualquier $s$. Prescribir dos índices distintos de un mismo grupo es imposible en todos los mundos. Por inclusión y exclusión, cada borrado de hasta $d$ posiciones da la misma puntuación para todos los mundos. La curva es siempre $p^{d+1}$.

Cualquier elección fija sirve para a lo sumo un valor de $s$. Una regla aleatoria enfrenta la misma información en todos los mundos. La suma de sus garantías relativas sobre los $m$ mundos es por tanto como máximo uno. En al menos uno su rendimiento relativo esperado será como máximo $1/m$. La puntuación óptima absoluta de esta familia es $m^{-d}$. No hay que confundir la razón relativa con una gran pérdida absoluta.

**Regla que alcanza la garantía en toda la clase.** A partir de los borrados de orden hasta $d$ se calcula, por inclusión y exclusión, la masa de cada prefijo que fija una posición en cada uno de los primeros $d$ grupos. Se toma un prefijo de masa máxima y se sortea el último índice uniformemente. La masa esperada es la masa de ese prefijo dividida por $m$. El prefijo que contiene la tupla más pesada tiene masa por lo menos igual al óptimo. El argumento requiere conocer los grupos y la hipótesis estructural. En el informe se muestra el caso $d=m=2$, relacionado con la configuración de Pasch.

## 5. Qué ocurre si se conocen directamente los términos pequeños

Si se conocen los pesos $w_T$ de orden uno y dos, llamemos $F(S)$ a su suma dentro de $S$ y $\tau=\sum_{|T|\ge3} w_T$. Entonces $F(S)\le R(S)\le F(S)+\tau$. Maximizar $F$ con el mismo presupuesto pierde a lo sumo $\tau$ frente al óptimo. Si la maximización es aproximada con brecha $\epsilon$, la pérdida es a lo sumo $\tau+\epsilon$. Los pesos pequeños y las pérdidas por borrar una o dos entradas son observaciones diferentes.

## 6. Interpretación para el experimento de cuantización

Para la salida de una fila lineal con activaciones fijas, sean $e_i$ los vectores de error de cada grupo en el conjunto de calibración. El error cuadrático de la fila es la suma de las normas al cuadrado más dos veces la suma de todos los productos internos cruzados. Si cada opción se codifica con una elección binaria, es un polinomio cuadrático en las elecciones. Los productos cruzados pueden ser negativos.

La identidad de la fila es exacta antes del redondeo numérico. La perplejidad incluye una transformación no lineal sobre todo el vocabulario. La descomposición en masas positivas del apartado 1 no se aplica directamente a las decisiones de bits ni a una mezcla de olores. Las comparaciones empíricas del informe examinan la transferencia de la idea.
