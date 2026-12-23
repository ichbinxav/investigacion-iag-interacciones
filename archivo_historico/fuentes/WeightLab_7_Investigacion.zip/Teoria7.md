# WeightLab 7 · Certificados para ajustar ganancias discretas del vocabulario

**Alcance.** Se optimiza la divergencia entre distribuciones de token en un conjunto fijo de contextos. La garantía depende de la matriz de estados ocultos, el menú de ganancias, los costes y la definición de pérdida. No abarca todos los posibles modelos comprimidos. El archivo «test7.py» verifica la teoría en problemas sintéticos pequeños. Las métricas de los modelos reales deben calcularse por separado.

## 1. Problema y presupuesto

Sean $t=1,\ldots,T$ posiciones con pesos $w_t>0$, $\sum_t w_t=1$, y $p_t$ la distribución del modelo original. Congelamos los estados ocultos de un cuerpo ya comprimido. Para un vector de ajustes $g$, los logits del alumno y su distribución son

$$
\ell_t(g)=b_t+A_tg,\qquad q_t(g)=\operatorname{softmax}(\ell_t(g)).
$$

Por ejemplo, si la fila comprimida $u_i$ predice $u_i^\top h_t$, la corrección $g_i u_i^\top h_t+\beta_i$ es afín en la ganancia y el sesgo. También cabe compartir ajustes entre filas. Los logits han de ser afines **después** de interpretar los parámetros serializados. Si existe un redondeo posterior no afín, puede tabularse cada opción como un vector de logits y usar variables indicadoras de elección.

Sea $S$ el conjunto finito no vacío de asignaciones que caben en el archivo. Con bloques de vocabulario disjuntos $G_j$ y opciones locales $a_j\in V_j$, un caso importante es

$$
S=\big\{g(a)\colon C_0+\textstyle\sum_j C_{j,a_j}\le B\big\}.
$$

El coste incluye tablas, índices, cabeceras, alineación y parámetros no modificados. Los datos compartidos se cuentan una vez. Si el coste de una opción depende de otras, el oráculo de minimización debe respetar ese acoplamiento. Para una cuarta parte de los bytes originales se requiere $B=\lfloor B_0/4\rfloor$. La teoría no contabiliza como gratis unos parámetros de calibración añadidos al archivo.

Con logaritmos naturales y entropía $H(p)=-\sum_i p_i\log p_i$, el objetivo en nats es

$$
F(g)=\sum_t w_t D_{\rm KL}(p_t\Vert q_t(g))
=\sum_t w_t[\operatorname{LSE}(\ell_t(g))-p_t^\top\ell_t(g)-H(p_t)],
\quad F_S^*=\min_{g\in S}F(g).
$$

Aquí $\operatorname{LSE}(x)=\log\sum_i e^{x_i}$. El gradiente es $d(g)=\sum_t w_t A_t^\top(q_t(g)-p_t)$. La Hessiana es la suma ponderada de $A_t^\top[\operatorname{Diag}(q_t)-q_tq_t^\top]A_t$. Cada término es semidefinido positivo por ser una varianza. En particular existe convexidad, sin necesidad de unicidad de la solución.

## 2. Dual entrópico y límite de la relajación continua

Para cualquier familia de probabilidades $r_t$ definimos

$$
L(r)=\sum_t w_t[H(r_t)-H(p_t)+(r_t-p_t)^\top b_t]
+\min_{g\in S}\left\langle \sum_t w_t A_t^\top(r_t-p_t),g\right\rangle .
$$

**Proposición 1.** Se cumple

$$
L(r)\le\max_r L(r)=\min_{c\in\operatorname{conv}S}F(c)\le F_S^*.
$$

**Demostración.** La diferencia entre $\operatorname{LSE}(\ell)$ y $r^\top\ell+H(r)$ es $D_{\rm KL}(r\Vert\operatorname{softmax}\ell)\ge0$. Sustituir en cada posición y minimizar un funcional lineal sobre $S$ o sobre su envolvente convexa da la misma cota. Para un minimizador continuo $c^*$ sobre esa envolvente compacta, la condición de primer orden asegura $\min_{g\in S}d(c^*)^\top(g-c^*)=0$. Usando $r_t=q_t(c^*)$ hay igualdad en cada término. Esto prueba el resultado.

Con un centro arbitrario $c$ basta calcular

$$
L_c=F(c)+\min_{g\in S}d(c)^\top(g-c).
$$

Si $c$ pertenece a la envolvente convexa, $F(c)-L_c$ es la brecha de Frank–Wolfe. Una combinación convexa de asignaciones factibles permite guardar simultáneamente el punto continuo y una distribución de redondeo. Si el mínimo lineal solo se aproxima, hace falta una **cota inferior** del mínimo para certificar. El coste de una elección heurística puede sobreestimarlo.

## 3. Refuerzo discreto del dual

Escribimos $r_t=q_t(c)$ y $\delta_{ti}(g)=\ell_{ti}(g)-\ell_{ti}(c)$. La identidad exacta

$$
F(g)=F(c)+d(c)^\top(g-c)+\sum_t w_t R_t(g),\qquad
R_t(g)=D_{\rm KL}(r_t\Vert q_t(g))
=\log\sum_i r_{ti}e^{\delta_{ti}(g)}-\sum_i r_{ti}\delta_{ti}(g)
$$

se sigue al restar las expresiones de $F$ en $g$ y $c$. La cota lineal descarta todos los residuos. En esta sección cada fila depende solo de la opción de su propio bloque. Las matrices ocultas siguen siendo fijas.

### 3.1 Mínimo exacto del residuo por contexto

Para un contexto $t$ omitimos el subíndice y agrupamos

$$
A_{jv}^+=\sum_{i\in G_j}r_i e^{\delta_i(v)},\qquad
D_{jv}=\sum_{i\in G_j}r_i\delta_i(v).
$$

Son números, distintos de la matriz $A_t$. Relajamos el presupuesto localmente y dejamos que cada contexto escoja su propia asignación entre todas las combinaciones $V=\prod_j V_j$.

**Proposición 2.** El siguiente cálculo es válido en el producto de menús.

$$
\Omega_t=\min_{a\in V}R_t(g(a))
=\min_{u>0}\left\{-\log u-1+\sum_j\min_{v\in V_j}(u A_{jv}^+-D_{jv})\right\},
\qquad L_{\rm barrido}=L_c+\sum_t w_t\Omega_t\le F_S^*.
$$

**Demostración y algoritmo.** Para $z>0$, la función $uz-\log u-1$ tiene mínimo $\log z$ en $u=1/z$. Se intercambian dos mínimos y después se separan las elecciones por bloque a $u$ fijo. Cada término es la envolvente inferior de rectas. En cada intervalo entre cruces positivos, las versiones activas se mantienen y la función es $uA-D-\log u-1$, con $A>0$. Basta evaluar $1/A$ proyectado al intervalo cerrado correspondiente. En los cruces las rectas activas coinciden y en los límites cero e infinito la función tiende a infinito. El mínimo entre intervalos es por tanto global. Los términos $\Omega_t$ son no negativos y cada asignación factible tiene residuo al menos $\Omega_t$ en el contexto $t$. Sumarlos a la cota lineal da la desigualdad.

Para $N=\sum_j |V_j|$, construir las envolventes por pendientes, ordenar todos los cambios y actualizar $A,D$ en cada cambio requiere $O(N\log N)$ operaciones y $O(N)$ memoria por contexto, una vez disponibles las estadísticas. La referencia de verificación enumera cruces por pares y recalcula los mínimos en cada intervalo para simplificar la auditoría. Su tiempo de ejecución no es el del algoritmo por envolventes.

**Separación estricta.** Con $p=(1/2,1/2)$, logits $(a,0)$ y ganancias $a\in\{-1,1\}$, el mejor dual continuo es cero en $c=0$. El error discreto es $\log\cosh(1/2)=0,120114506958\ldots$ en ambas opciones. El barrido da exactamente ese valor. La formulación equivalente $(a-1,0)$ con $a\in\{0,2\}$ no necesita ganancias negativas.

### 3.2 Cota separable anclada a una fila

En cada contexto elíjase una fila $k$, por ejemplo la de mayor $r_i$, y $\alpha=r_k$ con $0<\alpha<1$. Defínase

$$
\phi_\alpha(x)=\log[\alpha+(1-\alpha)e^x]-(1-\alpha)x\ge0.
$$

Para cada $i\ne k$ y opción $v$ de su bloque calculamos

$$
E_i(v)=\frac{r_i}{1-\alpha}\min_{u\in V_{j(k)}}\phi_\alpha(\delta_i(v)-\delta_k(u)).
$$

Si las filas comparten bloque, se usa directamente $u=v$. Para cada contexto vale $R_t(g(a))\ge\sum_{i\ne k}E_i(a_{j(i)})$.

**Prueba.** La suma dentro del logaritmo del residuo se puede escribir como

$$
\sum_{i\ne k}\frac{r_i}{1-\alpha}\,[\alpha e^{\delta_k}+(1-\alpha)e^{\delta_i}].
$$

Los coeficientes exteriores suman uno. Aplicar Jensen por concavidad del logaritmo, restar la media de perturbaciones y minimizar después cada término sobre la opción de la fila ancla da la desigualdad. La no negatividad de $\phi_\alpha$ también se sigue de Jensen. Para acelerar la minimización se usan los dos vecinos en la lista ordenada de valores de $\delta_k$, porque $\phi_\alpha$ decrece hasta cero y después crece.

La suma ponderada de esos términos se añade al objetivo lineal **antes de minimizar** en $S$. Así se obtiene $L_{\rm ancla}\ge L_c$. Ambas cotas reforzadas reutilizan los mismos residuos, por lo que se toma su máximo y nunca su suma.

### 3.3 Extensión mediante precios de consenso

Sea $e(a)$ el vector de indicadores de opciones por bloque. Para cualquier colección de precios $\lambda_t$,

$$
F_S^*\ge F(c)+
\min_{g(a)\in S}\left[d(c)^\top(g(a)-c)-\sum_t w_t\lambda_t^\top e(a)\right]
+\sum_t w_t\min_{a_t\in V}[R_t(g(a_t))+\lambda_t^\top e(a_t)].
$$

Tomar $a_t=a$ cancela todos los precios, y permitir elecciones independientes solo puede disminuir el mínimo. El primer término requiere el mismo oráculo de presupuesto. Los demás son barridos con $D_{jv}$ reemplazado por $D_{jv}-\lambda_{tjv}$. Precios cero recuperan la sección 3.1. Si una asignación factible minimiza simultáneamente todos los términos, se certifica el óptimo global. No se presupone que tales precios existan. La prueba sintética valida el barrido con perturbaciones arbitrarias de $D$, sin optimizar precios.

## 4. Redondeo constructivo y cota superior

Sea $c=\mathbb E_\pi[g]$ para una distribución apoyada **solo en asignaciones factibles**. Con costes fijos independientes por fila puede usarse redondeo entre los dos vecinos del continuo con probabilidades baricéntricas. Si el presupuesto acopla decisiones, una mezcla de asignaciones factibles, por ejemplo la de Frank–Wolfe, evita generar resultados fuera de presupuesto. No hace falta independencia.

Defínanse $\rho_t=\sum_i r_{ti}\mathbb E_\pi e^{\delta_{ti}(g)}$ y

$$
U_\rho(g)=F(c)+\sum_t w_t\left[\log\rho_t-1+
\frac{\sum_i r_{ti}e^{\delta_{ti}(g)}}{\rho_t}-\sum_i p_{ti}\delta_{ti}(g)\right].
$$

Por tangencia del logaritmo, $F(g)\le U_\rho(g)$. La parte variable es separable sobre bloques. Sea $\widehat g$ un minimizador de $U_\rho$ en $S$. Entonces

$$
F(\widehat g)\le U_\rho(\widehat g)\le \mathbb E_\pi U_\rho(g)
=F(c)+\sum_t w_t\log\rho_t
\le F(c)+\frac18\sum_t w_t\max_i R_{ti}^2,
$$

donde $R_{ti}$ es la longitud del intervalo de valores de $\delta_{ti}$ en el soporte de la mezcla. La igualdad usa $\mathbb E_\pi\delta=0$ por afinidad. Para la última desigualdad, la segunda derivada de $\log\mathbb E e^{s\delta}$ es una varianza bajo inclinación exponencial, a lo sumo $R_{ti}^2/4$. La función y su primera derivada valen cero en $s=0$. Integrar dos veces hasta $s=1$ prueba la cota. La última expresión puede ser muy holgada.

El mejor candidato medido entre el redondeo y cualquier otra propuesta factible conserva una cota a posteriori. Para $L=\max(0,L_c,L_{\rm barrido},L_{\rm ancla},L_{\rm precios})$, utilizando solo términos efectivamente calculados y válidos,

$$
0\le F(g_{\rm elegido})-F_S^*\le F(g_{\rm elegido})-L.
$$

Se puede refinar mediante tangencia en la elección actual. Tomar $c=g_{\rm actual}$ y $\rho_t=1$ da igualdad en esa elección. Una disminución del mayorante garantiza que la KL verdadera no sube. La iteración local no prueba optimalidad global.

## 5. Qué significa en datos nuevos

Los certificados anteriores son deterministas en las posiciones de calibración. Una KL pequeña respecto al profesor no implica por sí sola una pérdida pequeña de perplejidad, precisión o capacidad de razonamiento. Una cota sobre la suboptimalidad tampoco acota por sí sola la pérdida absoluta.

Para medir transferencia, congelar las variantes antes de abrir un conjunto independiente. Comparar por documentos o segmentos realmente independientes, de longitud fija o con la misma ponderación que el objetivo. Para dos predictores fijos sea $D$ la diferencia de pérdida promedio por documento, candidato menos referencia. Si en todo el soporte existe una cota previa $\max_i(\ell'_i-\ell_i)-\min_i(\ell'_i-\ell_i)\le R$, tanto para NLL real como para la diferencia de KL frente a un mismo profesor se tiene $D\in[-R,R]$. El cambio de lognormalizador y la media de la perturbación están en el intervalo entre el mínimo y el máximo. Por Hoeffding y unión, con probabilidad al menos $1-\eta$ y $n$ documentos independientes con la misma distribución, para $M$ candidatos previamente fijados se cumple simultáneamente

$$
\mathbb E D\le\bar D+R\sqrt{2\log(M/\eta)/n}.
$$

El máximo de perturbaciones observado en test no justifica un límite universal. Para un ajuste de ganancias que usa los mismos estados y filas, si $\|h_t\|_2\le H$ previamente y $\Delta \ell_i=\Delta g_i u_i^\top h_t+\Delta\beta_i$, sirve $R=2\max_i(H|\Delta g_i|\|u_i\|_2+|\Delta\beta_i|)$. Esta cota compara el ajuste con su propia referencia bajo los mismos estados. No certifica el modelo original frente a un cuerpo distinto sin una cota adicional. Si el límite superior para la diferencia de NLL real frente al original no excede $\log(1+\varepsilon)$, el cociente de perplejidades poblacionales definidas por esas pérdidas medias no excede $1+\varepsilon$ bajo las hipótesis. Si faltan independencia o una cota previa útil, se informan métricas emparejadas descriptivas y se evita esa conclusión.

Si las ganancias modifican simultáneamente entradas ligadas al cabezal, los estados ocultos pueden depender de la elección. La garantía se refiere al subproblema congelado. Se debe repetir la inferencia completa. Una cota uniforme $\epsilon$ del error entre objetivos real y congelado permite restar $\epsilon$ a la cota inferior congelada. Verificar una sola configuración no proporciona ese control uniforme.

## 6. Verificación y antecedentes

Ejecutar «python -B -S test7.py». Se probaron 40 problemas sintéticos, cada uno con cinco filas, tres ganancias por fila, cuatro contextos y un presupuesto de bytes entero. Hubo 4.612 asignaciones factibles. La discrepancia máxima de la identidad de KL fue $1,53\times10^{-16}$ en coma flotante. En 40 de 40 instancias las dos cotas reforzadas mejoraron por separado el dual evaluado, que no necesariamente era el mejor dual continuo. El redondeo constructivo alcanzó el óptimo exhaustivo en 35 instancias. La mayor brecha restante fue 0,003219 nats. El ejemplo binario exacto establece la posibilidad de superar incluso el mejor dual continuo. Los cálculos de coma flotante usan tolerancia $10^{-10}$ y no son certificados por aritmética de intervalos.

La entropía conjugada de logsumexp, la brecha de Frank–Wolfe, el ajuste de escala, las envolventes inferiores y la relajación de consenso tienen precedentes. La contribución candidata es el uso conjunto del residuo de KL exacto, su mínimo discreto por contexto mediante un barrido escalar, la descomposición por fila ancla y el redondeo factible para auditar ajustes del vocabulario. La prioridad bibliográfica no está establecida.

- Boyd y Vandenberghe, [Convex Optimization](https://www.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf), conjugación y logsumexp.
- Jaggi, [Revisiting Frank-Wolfe](https://proceedings.mlr.press/v28/jaggi13.html), 2013.
- Guo et al., [On Calibration of Modern Neural Networks](https://proceedings.mlr.press/v70/guo17a.html), 2017.
- Cavalcanti y Wilson, [SoftWater](https://arxiv.org/abs/2608.12026), 2026. Asignación por clase según la geometría del cabezal softmax.
- Kadav et al., [Softmax Reparameterization for Output-Head Quantization](https://arxiv.org/abs/2609.31291), 2026. Reparametrización que preserva la distribución previa a la cuantización.
