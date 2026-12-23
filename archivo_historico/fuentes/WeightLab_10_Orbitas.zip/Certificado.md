# Cota verificable para mezclas de logits

## Alcance

Con los pesos fijados podemos descartar familias enteras de combinaciones de salidas aunque ninguna búsqueda discreta las haya enumerado todas. La cota es empírica y determinista. Se refiere a los vectores de logits FP32 de las ventanas medidas y a su combinación en aritmética real. No limita una nueva cuantización, un enrutador que cambie de mezcla según la posición, la elección de coeficientes negativos, la modificación de capas intermedias ni otras distribuciones. Tampoco es un teorema de imposibilidad a 2,5 bits. La desigualdad variacional usada es clásica.

La familia incluye las cinco salidas que conservan las mismas matrices internas comprimidas. Son el recorrido sin corrección, el de compensación acumulada, el de corrección incremental, la corrección de salida por dos ramas y su control de regresión directa. Permitimos usar las cinco a la vez incluso si un sistema que guardase todos los correctores excediese el presupuesto. Eso fortalece cualquier descarte al abarcar un conjunto mayor. No se cuenta una mezcla como un modelo desplegado.

## Lema de separación

Sea $i$ la posición, $y_i$ su etiqueta y $z_{ijk}$ el logit de la clase $j$ en la variante $k$. Se quiere minimizar la pérdida de una sola mezcla $w$ común a las $n$ posiciones, con $w_k\geq 0$ y $\sum_k w_k\leq 2$. Esto incluye la media convexa de logits con cualquier temperatura global de al menos $1/2$. Es una media geométrica renormalizada de probabilidades cuando la suma de pesos vale uno. Mezclar probabilidades aritméticamente es un problema distinto.

Definimos $d_{ijk}=z_{ijk}-z_{iy_i k}$. Para cada posición elegimos clases distintas $S_i$ que incluyen $y_i$, cotas inferiores $g_{ijk}\leq d_{ijk}$ y cualquier distribución $p_i$ sobre ese conjunto. Entonces, en nats,

$$
\begin{aligned}
L(w)&=\frac1n\sum_i\log\sum_j\exp\langle w,d_{ij}\rangle\\
&\geq \bar H+\langle w,v\rangle\\
&\geq \bar H+2\min(0,\min_k v_k),\\
\bar H&=\frac1n\sum_i H(p_i),\qquad
v=\frac1n\sum_i\sum_{j\in S_i}p_{ij}g_{ij}.
\end{aligned}
$$

**Demostración.** Eliminar clases reduce la suma de exponenciales. Cada margen inferior reduce el logit combinado porque los pesos son no negativos. Aplicar Jensen a $\log \sum_{p_j>0} p_j\exp(\langle w,g_j\rangle)/p_j$ da la segunda línea. Para minimizar la forma lineal sobre el simplex ampliado se coloca toda la masa dos en el coeficiente más negativo, o se elige cero si ninguno lo es. El límite sigue siendo válido si la búsqueda de $p_i$ fue imperfecta, si se usaron las etiquetas de prueba para elegir el testigo o si las clases omitidas habrían resultado importantes. Nunca se traslada ese ajuste al modelo.

Este es además un diagnóstico útil del alcance. Para una restricción general $\sum w_k\le b$ se reemplaza el dos por $b$. Si el menor componente de $v$ fuese no negativo, se podría suprimir la cota superior de escala. No se infiere esa condición de un gradiente redondeado a cero.

## Testigo inferior y datos guardados

El vocabulario se divide en 75 tramos de hasta 2.048 clases. En cada tramo se conservan las 32 clases con mayor logit del modelo con corrección acumulada, excluyendo la verdadera, y se añade la etiqueta una sola vez. Quedan 2.401 clases por posición. El código comprueba que los identificadores no se repiten. Para cada clase se guarda el entero $\lfloor 4096\,\mathrm{fl}_{64}(d_{ijk})\rfloor-1$, y cero para la verdadera. El margen de una unidad cubre el error de la resta en FP64 de dos logits FP32 con magnitud inferior a 10.000. El error absoluto de esa resta es menor de $2^{-37}$ en ese intervalo.

La búsqueda numérica de una buena distribución auxiliar usa SLSQP en las variantes retenidas. Las probabilidades se convierten en múltiplos de $2^{-20}$ con suma exacta. La verificación posterior no depende de la convergencia del optimizador. Para cada frecuencia positiva $m$ se descompone $2^{20}/m=2^k r$ con $1\le r\le 2$. Para $t=(r-1)/(r+1)$ se emplea

$$
\log r \ge 2\sum_{j=0}^9 \frac{t^{2j+1}}{2j+1}.
$$

Todos los términos son positivos y el resto es menor o igual a $2t^{21}/(21(1-t^2))$. El cálculo redondea directamente hacia abajo las potencias y los términos a múltiplos de $2^{-24}$. Esto también sirve para $\log 2$. La serie con $t=1/3$ y la cota del resto dan $\log 2<0,693148$. Se emplean sumas enteras. Con los límites comprobados, cada coordenada del producto acumulado tiene magnitud inferior a $2048\times 2^{20}\times 82.000.000<2^{63}$. La entropía escalada tampoco desborda el entero de 64 bits.

## Cota superior del control

Para descartar la tolerancia se requiere también una cota por arriba de la NLL del control. En cada tramo, si $a$ es el máximo, para $u=a-z_j$ se usa $u'\leq u$, no negativo, redondeado hacia abajo en la misma malla y truncado a 48. La monotonía y $1+x\leq e^x$ dan

$$
e^{-u}\leq e^{-u'}\leq (1+u'/2^{17})^{-2^{17}}.
$$

La inversa inicial y los 17 cuadrados se redondean hacia arriba en enteros con denominador $2^{44}$. Se suman en cada tramo y se repite la operación para la diferencia entre el máximo global y el del tramo. Al combinar cotas escaladas se usan enteros de Python. Para acotar por arriba el logaritmo de la suma $s\ge1$ se calcula $k\log 2-\log(2^k/s)$ con $k=\lceil\log_2 s\rceil$, empleando la cota superior de log dos y la inferior de la serie. Finalmente se redondea por arriba la diferencia entre máximo y logit verdadero. Se conservan máximos y sumas superiores por tramo. Los límites son deliberadamente conservadores.

Si la cota inferior $L_*$ de la familia y la superior $U$ del control satisfacen $50(L_*-U)>1$, la degradación excede el 2 % para toda la familia, ya que $\log(1,02)<1/50$. La decisión usa la desigualdad entre enteros. El porcentaje impreso mediante la exponencial solo se usa como descripción. Si no se alcanza la separación, el test queda inconcluso.

## Auditoría

El fichero de márgenes y cotas permite verificar la aritmética sin el modelo. Para auditar también su origen se deben repetir las inferencias. Se presupone que los márgenes y las sumas por tramo corresponden a los logits registrados. La comprobación de la cota no es una verificación formal de las bibliotecas BLAS ni del procesador. Los identificadores y las sumas permiten detectar errores de alineación. Las pérdidas recalculadas independientemente mediante el normalizador completo deben quedar por debajo de las cotas superiores de sus controles y las cinco pérdidas individuales por encima de la inferior.

## Extensión a cualquier escala no negativa

Es posible corregir el testigo dual para obtener una cota sobre el cono completo de coeficientes no negativos. Se sigue requiriendo un único vector de mezcla para todas las posiciones. Sea $G_{ijk}$ el margen entero almacenado y $q_{ij}$ la frecuencia del testigo, con suma $Q=2^{20}$ por fila. Definimos los enteros

$$
d_k=\sum_{ij} q_{ij}G_{ijk},\quad m=\sum_i\max_j\min_k G_{ijk},\quad A=Qm,\quad B=\max(0,-\min_k d_k).
$$

La etiqueta verdadera tiene margen cero, luego $m\ge0$. Si $B=0$ basta conservar el testigo. Si $B>0$ y $A>0$, en cada fila combinamos la distribución $q_i/Q$ con peso $A/(A+B)$ y una masa puntual con peso $B/(A+B)$ en el índice que maximiza el mínimo de esa fila. En cada componente el nuevo numerador del gradiente agregado queda acotado por abajo por $Ad_k+BQm\ge0$. Así, el término lineal jamás reduce el límite para pesos no negativos, por grandes que sean. Por concavidad de la entropía se retiene como mínimo la fracción $A/(A+B)$ del valor entrópico inicial. Este límite puede ser más débil que el del simplex acotado. Si $A=0$ y $B>0$, no lo usamos. La prueba es una construcción dual para los datos registrados. No se reivindica como un nuevo principio general.
