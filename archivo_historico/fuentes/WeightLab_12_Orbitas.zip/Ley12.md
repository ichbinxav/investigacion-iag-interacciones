# WeightLab 12 · Cuándo conviene dedicar un bit más a una franja

Anexo teórico y protocolo de refutación. 21 de diciembre de 2026.

**La hipótesis comprobable** es que la ventaja de proteger una franja depende de cuánto error aporta en la dirección del error total. Una franja puede ayudar a cancelar errores de otras. Si al aumentar la precisión cambia la dirección del error, hay que medir ese cambio. Las proposiciones siguientes son condicionales. No se afirma prioridad científica ni validación en el 7B. Las pruebas numéricas de proof12.py usan casos sintéticos.

## 1. Qué información necesita el modelo de daño

Se fijan posiciones con sus prefijos reales, sin generar texto entre modelos. Para la posición $t$, sean $z_t^0$ los logits de referencia, $p_t=\mathrm{softmax}(z_t^0)$ y $F_t=\mathrm{diag}(p_t)-p_tp_t^\top$. Para una perturbación de logits $u$, definimos

$$
(Pu)_{tk}=\sqrt{w_t p_{tk}}\left(u_{tk}-\sum_j p_{tj}u_{tj}\right),
\qquad \sum_t w_t=1,\quad w_t\ge 0.
$$

La suma de cuadrados da $\|Pu\|^2=\sum_t w_t u_t^\top F_t u_t$ por expansión de la varianza. Así, los desplazamientos constantes en cada vocabulario desaparecen. Todos los productos escalares se calculan con la misma referencia y los mismos prefijos. Esta es la métrica de Fisher de la salida categórica. Es distinta de elevar al cuadrado el gradiente de una etiqueta observada o medir el error cuadrático de una activación intermedia.

Una franja contiene $n_i>0$ parámetros. Con los demás pesos originales, sea $g_i$ el desplazamiento de logits proyectado al comprimir solo esa franja. Definimos $G=\sum_i g_i$. Entonces

$$
D=\|G\|^2=\sum_i\|g_i\|^2+2\sum_{i<j}\langle g_i,g_j\rangle .
$$

Es una identidad para la suma de perturbaciones. En una red no lineal, el desplazamiento real de la configuración conjunta puede ser $G+e$. El vector $e$ recoge la falta de aditividad de los desplazamientos antes de calcular sus productos escalares. Para cualquier cota $\|e\|\le\eta$ se cumple

$$
\left|\|G+e\|^2-\|G\|^2\right|\le 2\eta\|G\|+\eta^2
$$

por Cauchy–Schwarz. Un residuo medido en una configuración no proporciona una cota uniforme sobre las demás.

## 2. Ley separable y ley con cancelación

Sea $r_i$ la tasa variable en bits por peso, entre $\ell_i$ y $h_i$. El gasto fijo $B_0$ ya incluye lo que no cambia con la elección. La restricción es $\sum_i n_i r_i\le R$ con $R=8(B_{\max}-B_0)$. El modelo continuo supone que el gasto variable crece linealmente con $r_i$. Los tamaños físicos de un codificador se tratan en la sección 4.

**Proposición 1.** Si el daño es $D_0=\sum_i a_i2^{-2r_i}$ con $a_i>0$ y el presupuesto está entre los costes de los dos extremos, existe una solución de la forma

$$
r_i^*=\mathrm{clip}_{[\ell_i,h_i]}\left(\frac12\log_2\frac{a_i}{n_i}+c\right).
$$

**Demostración.** La derivada es $-2\ln(2)a_i2^{-2r_i}$ y la segunda derivada es positiva. En el interior, el daño evitado por bit debe igualar el multiplicador común $\lambda$ del presupuesto. Al resolver se obtiene $c=\tfrac12\log_2(2\ln(2)/\lambda)$. En los bordes se recorta la tasa. La suma de costes es continua y no decreciente en $c$, por lo que alcanza cualquier coste intermedio. La convexidad garantiza optimalidad. Si $a_i=0$ se puede dejar la franja en su mínimo. Este argumento de asignación de tasa es clásico. La hipótesis de que el daño empírico sigue esa exponencial requiere ensayos.

**Proposición 2.** Supóngase ahora que, para todas las tasas admisibles, $g_i(r_i)=2^{-r_i}u_i$, con dirección $u_i$ fija. Se admite un error fijo $b$ de otras partes del modelo. Escribamos $G=b+\sum_i g_i(r_i)$. Para minimizar $\|G\|^2$ bajo el mismo presupuesto, la cantidad que se debe igualar en las franjas interiores es

$$
m_i=\frac{2\ln(2)}{n_i}\langle G,g_i\rangle .
$$

Más precisamente, una solución factible es óptima si existe $\lambda\ge 0$ con $\lambda(R-\sum_i n_ir_i)=0$, tal que $m_i=\lambda$ en el interior, $m_i\le\lambda$ en el extremo inferior y $m_i\ge\lambda$ en el superior. Se omiten las franjas de tasa fija. Con un punto estrictamente factible, las condiciones también son necesarias.

**Demostración.** Sustituir $t_i=2^{-r_i}$ transforma el problema en

$$
\min_t\left\|b+\sum_i t_i u_i\right\|^2,
\quad -\sum_i n_i\log_2 t_i\le R,
\quad 2^{-h_i}\le t_i\le 2^{-\ell_i}.
$$

El objetivo es una cuadrática convexa, pues su hessiana es dos veces una matriz de Gram. El coste es convexo en el ortante positivo. La derivada del lagrangiano respecto de $t_i$ es $2\langle G,u_i\rangle-\lambda n_i/[t_i\ln(2)]$. Al multiplicarla por $t_i\ln(2)/n_i>0$ queda $m_i-\lambda$. Los extremos de $t_i$ invierten los de $r_i$, lo que da los signos indicados. Las condiciones de primer orden con holgura complementaria son suficientes por convexidad y necesarias bajo la condición de interior. Para $b=0$ y direcciones mutuamente ortogonales se recupera la proposición 1 con $a_i=\|u_i\|^2$.

### Regla concreta para un bit adicional

Para aumentar la tasa de una franja en $\delta>0$ bits por parámetro, sea $\kappa=1-2^{-\delta}$. Bajo la hipótesis de dirección fija, la reducción de daño es

$$
\widehat A_i=\|G\|^2-\|G-\kappa g_i\|^2
=2\kappa\langle G,g_i\rangle-\kappa^2\|g_i\|^2 .
$$

Para $\delta=1$ y $g_i\ne0$, el cambio ayuda **si y solo si**

$$
\frac{\langle G,g_i\rangle}{\|g_i\|^2}>\frac14.
$$

Un bit adicional por peso cuesta aquí $n_i$ bits. El cociente anterior indica el signo y no basta para priorizar franjas de distinto tamaño.

**Contraejemplo.** Para $g_1=1$, $g_2=-7/8$ y $b=0$, el daño inicial es $1/64$. El cociente de la primera franja vale $1/8$. Al añadirle un bit su error aislado se reduce a la mitad, pero el daño conjunto sube a $9/64$. En presencia de cancelación puede convenir dejar parte del presupuesto sin gastar.

## 3. Qué se puede comprobar sin presuponer dirección fija

Sea $G$ ahora el desplazamiento proyectado **medido** del modelo actual y $h$ el cambio proyectado **medido** al sustituir solo una opción. Entonces la reducción de daño es exactamente

$$
A=-2\langle G,h\rangle-\|h\|^2 .
$$

Si la predicción era $h=-\kappa g_i$ y la desviación observada cumple $\|h+\kappa g_i\|\le\epsilon_i$, el error de predicción satisface

$$
|A-\widehat A_i|\le 2\epsilon_i\|G-\kappa g_i\|+\epsilon_i^2 .
$$

Se obtiene al expandir el cuadrado de $G-\kappa g_i+(h+\kappa g_i)$. Una predicción de mejora cuyo margen supera la cota tiene el signo correcto. Una desviación medida después del cambio permite auditarlo. Para anticipar el signo hace falta acotar la desviación antes de realizarlo.

Para dos sustituciones aditivas, el ahorro conjunto es $A_i+A_j-2\langle h_i,h_j\rangle$. Si el segundo cambio altera la respuesta del primero, se añade un residuo como en la sección 1. La razón $A/\Delta B$ para $\Delta B>0$ compara intercambios locales con el modelo actual. Tras cada sustitución cambia $G$, por lo que la clasificación puede cambiar.

## 4. Presupuesto entero y certificado de calidad de la asignación

Para cada franja $i$ se elige exactamente una opción $j$. El coste $c_{ij}$ en bytes incluye todos los flujos que dependen de la opción, con sus cabeceras, índices, escalas y relleno. El presupuesto restante es $B=B_{\max}-B_0$. La cuenta $C(s)=\sum_i c_{i,s_i}$ es válida si los flujos se almacenan independientemente. Si varias franjas comparten un diccionario de coste variable, hay que agruparlas, introducir una decisión común o justificar otra cota de coste.

El modelo discreto general es

$$
J(s)=\sum_i d_{i,s_i}+\|G(s)\|^2,\qquad
G(s)=b+\sum_i g_{i,s_i},\qquad C(s)\le B.
$$

Para el daño separable se usa $g=0,b=0$ y $d_{ij}=a_i2^{-2r_{ij}}$ o un coste medido. Para las interacciones se usa $d=0$ y los vectores proyectados. Sumar ambas penalizaciones sin una justificación duplicaría parte del daño. Se puede tomar como origen una asignación fija, con $b$ su desplazamiento real y $g_{ij}$ el cambio al sustituir una opción respecto de ese origen.

**Proposición 3.** Para todo vector $v$ del mismo espacio que $G$ y todo $\lambda\ge0$, definamos

$$
q_{ij}=d_{ij}+2\langle v,g_{ij}\rangle+\lambda c_{ij},
\qquad
L(v,\lambda)=2\langle v,b\rangle-\|v\|^2-\lambda B+\sum_i\min_j q_{ij}.
$$

Para cualquier candidato factible $s$ y el óptimo discreto $J^*$,

$$
0\le J(s)-J^*\le J(s)-L(v,\lambda)
=\|G(s)-v\|^2+\lambda[B-C(s)]
+\sum_i\left(q_{i,s_i}-\min_j q_{ij}\right).
$$

**Demostración.** La igualdad resulta de expandir $\|G(s)-v\|^2$ y sustituir las definiciones. Todos los sumandos son no negativos para cualquier asignación factible. En particular, aplicando la misma igualdad a un óptimo se obtiene $L(v,\lambda)\le J^*$.

**Uso.** Elegir $v=G(s)$ anula el primer término. Un resultado cero certifica el óptimo del modelo discreto. Una brecha positiva es solo una cota del posible margen de mejora. Para $v$ fijo, $L$ es una función cóncava lineal por tramos de $\lambda$. Basta evaluar cero y los cruces no negativos entre opciones de un mismo grupo con costes diferentes para hallar su máximo si hay alguna asignación factible. Tras el último cruce, la pendiente es $\sum_i\min_j c_{ij}-B\le0$. Para fronteras grandes se puede buscar el cambio de signo de la pendiente por bisección. Cada evaluación con productos escalares precalculados cuesta tiempo lineal en el número de opciones. Cualquier multiplicador no negativo da una cota válida, aunque no sea el mejor.

Con $d=0$ y una cota **uniforme** $\eta$ sobre el residuo de la sección 1, el mínimo de daño proyectado real queda acotado por debajo por $(\max\{0,\sqrt{\max(0,L)}-\eta\})^2$, por la desigualdad triangular inversa. Sin esa cota, el certificado se limita al modelo de suma de vectores. En aritmética de coma flotante se necesitan márgenes de redondeo o aritmética de intervalos para certificar igualdades exactas.

### Por qué ordenar por beneficio por byte no siempre es óptimo

Con daño separable, incrementos del mismo coste y beneficios sucesivos no crecientes en cada franja, elegir los mayores beneficios disponibles es óptimo. Ordenar todos los incrementos de mayor a menor, resolviendo empates a favor de los predecesores, conserva los prefijos necesarios. Ninguna selección con el mismo número de incrementos puede conseguir una suma mayor.

Con costes distintos ya falla incluso en la ley exponencial. Dos franjas de 16 parámetros ocupan 5 bytes cada una a 2,5 bits. Quedan 3 bytes libres. La primera puede pasar a 7 bytes y reducir su daño de 4 a 1. La segunda puede pasar a 8 y reducir el suyo de $32/7$ a $4/7$. La primera gana $3/2$ por byte y la segunda $4/3$. Elegir la primera ahorra 3 unidades, elegir la segunda ahorra 4. El óptimo entero es $32/7$. La mejor cota dual separable es $89/21$ con $\lambda=4/3$. Queda una brecha de $1/3$ incluso en el óptimo entero.

## 5. Qué evidencia permitiría defender la ley

1. Fijar grupos, prioridades, predicciones de daño y presupuesto con datos de calibración. Medir bytes físicos y distinguir las tasas variables de la sobrecarga. Con dos tasas se puede estimar una pendiente. Una tercera permite comprobar la curva sin usar ese punto para ajustarla.
2. En ejemplos reservados, medir por separado la razón de normas $\|g'_i\|/\|g_i\|$, la desviación $\|g'_i-2^{-\delta}g_i\|$ y el coseno entre ambas direcciones cuando estén definidas. Una razón de normas correcta no prueba el alineamiento.
3. Medir el signo previsto de la mejora antes del intercambio y contrastarlo con el signo real tras el intercambio. Registrar también los casos que empeoran. Comparar a iguales bytes frente a una regla que ignore las interacciones. Si solo se dispone de valores escalares por franja o de resultados de modelos completos, la regla direccional queda sin comprobar.
4. Informar por separado del certificado de asignación, del residuo de la suma de perturbaciones y del cambio de pérdida en textos reservados. No inferir la magnitud de uno a partir de los otros.

**Límite de interpretación.** Para logits de referencia y candidatos que inducen $p_t$ y $q_t$, con desplazamiento $\delta z_t$ y etiqueta real $y_t$, la identidad exacta es

$$
L_q-L_p=\sum_t w_t\left[\mathrm{KL}(p_t\|q_t)
 + \langle p_t,\delta z_t\rangle-\delta z_{t,y_t}\right].
$$

Se obtiene al restar las pérdidas de entropía cruzada y cancelar el normalizador de la softmax. La métrica de Fisher representa el término cuadrático local del KL, que se obtiene al derivar dos veces el logaritmo de la suma de exponenciales. El término lineal dependiente de la etiqueta puede tener cualquier signo. Por tanto, ni la ley condicional ni una brecha de asignación nula demuestran una degradación de perplejidad inferior al 2 %. Esa condición se comprueba por separado mediante $L_q-L_p<\ln(1{,}02)$, tomando como referencia la menor pérdida media de los controles válidos sobre las mismas posiciones.

## 6. Comprobación reproducible

Ejecutar **python proof12.py** con Python 3 y las aserciones habilitadas. El programa utiliza fracciones exactas, contrasta la cota con enumeración exhaustiva y verifica los dos contraejemplos. No lee pesos ni conjuntos de evaluación. Estos ensayos verifican identidades y casos finitos, sin aportar evidencia empírica sobre una arquitectura concreta.
