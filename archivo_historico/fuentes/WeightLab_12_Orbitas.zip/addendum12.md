# Qué se ha demostrado y qué mide el código

## Tasa local

Si la energía del error de una misma franja es $D(r)=a2^{-2r}$ y aumenta su tasa en $h$ bits por parámetro, con $a>0$, entonces $D(r+h)/D(r)=2^{-2h}$. Para $h=1$ quedaría un cuarto de la energía. La tasa se calcula con los dos tamaños medidos, no con el paso nominal del codificador. En esta prueba el evento es una única transición por franja. Un cociente de dos puntos identifica una pendiente secante local. No permite identificar la forma de una curva en todo un intervalo.

El exponente estimado sin término independiente para las franjas elegibles es $\hat p=\sum_i h_i y_i/\sum_i h_i^2$, donde $y_i=-\log_2(D_{i,1}/D_{i,0})$. Derivar la suma de cuadrados $\sum_i(y_i-ph_i)^2$ da el resultado y la segunda derivada es positiva. En contrast12.py se compara con el exponente dos fijado, con la constante 0,25 y con una constante aprendida como mediana de los otros 27 bloques. Se informa también del rango de la pendiente al omitir un bloque. Es un análisis de sensibilidad, no un intervalo de confianza para otras arquitecturas.

## Dos medidas distintas de interacción

El vector de la teoría en Ley12.md se expresa en logits centrados. El de C en el programa es más barato. Para una coordenada $t$ de calibración se aproxima la respuesta por $u_{it}=\sum_j (\partial L_s/\partial h_{tj})e_{itj}$ en la proyección a la que corresponde la franja. Aquí $L_s$ es una suma de pérdidas con signos aleatorios de media cero, $e$ el error de salida de la franja, y $h$ la salida de su proyección. Las coordenadas se reescalan conjuntamente por columna. Se suman vectores entre franjas y se eleva al cuadrado la norma sobre las posiciones seleccionadas. En F se suman los cuadrados de los productos por canal antes de sumar canales. Una sola secuencia de signos produce un estimador ruidoso. Ninguna de las dos operaciones da la matriz de Fisher completa. S y P miran el error de proyección y sus componentes sobre los ocho primeros vectores singulares izquierdos de la activación de la franja.

En law12.py, desde la configuración baja, sean $a,b$ los vectores antes y después de un ascenso, $G$ el total inicial, $u=a-b$, $\gamma=2^{-h}$. La mejora exacta del sustituto es $2\langle G,u\rangle-\|u\|^2$. Si $b=\gamma a$ y $a\ne0$, su signo es positivo exactamente cuando $\langle G,a\rangle/\|a\|^2>(1-\gamma)/2$. Para $h=1$ el umbral es 1/4. Un contraejemplo escalar muestra por qué disminuir el error local puede perjudicar al total. Con errores 1 y −7/8, la suma al cuadrado es 1/64. Al reducir el primero a la mitad, la suma al cuadrado sube a 9/64. Para medir el desvío de dirección se escribe $b=\gamma a+e$ y se expande el nuevo cuadrado. El error de predicción no supera $2\|G-(1-\gamma)a\|\|e\|+\|e\|^2$. Este certificado usa el residuo ya medido. No es una profecía sobre franjas aún sin codificar.

## Cota de asignación

Para las alternativas discretas $j$ de cada franja, $s_{ij}$ es el coste de distorsión estimada, $c_{ij}$ los bytes extra y $B$ el saldo sobre el suelo. En G la función es $\sum_i s_{ij_i}$. En C se añade $\alpha\|\sum_i z_{ij_i}\|^2$ con $\alpha=0,075$. Para $v$ arbitrario y $\lambda\ge0$, cualquier elección factible tiene valor por lo menos

$$
\sum_i\min_j\{s_{ij}+2\alpha\langle z_{ij},v\rangle+\lambda c_{ij}\}-\lambda B-\alpha\|v\|^2.
$$

Basta desarrollar $\|\sum z-v\|^2\ge0$, añadir $\lambda(\sum c-B)\le0$ y minimizar cada sumando. Se toma el máximo de once cotas calculadas con múltiplos fijos del vector de la elección C. Si la mejor cota $L$ es positiva y la elección cuesta $J$, el exceso relativo sobre el óptimo no supera $J/L-1$. El certificado se refiere exclusivamente al sustituto del menú de flujos. No acota la perplejidad. El cálculo de una cota para un precio fijado es lineal en el número de alternativas y en la dimensión del vector. Ordenar las razones para escoger el precio cuesta $O(n\log n)$. El intercambio de C tiene coste cuadrático por paso, con un máximo de 120 pasos. El optimizador entero de G puede tener complejidad exponencial en el peor caso.

## Desplazamiento corrector

Sea $r_k$ el promedio vectorial del residuo maestro menos estudiante dividido por la RMS del estudiante en cada posición de una de seis ventanas. Se separan primera posición y resto. Sea $a_k$ la media de los cinco vectores restantes. Para predecir $r_k$ mediante $t a_k$ se busca el mínimo en $[0,1]$ de $\sum_k\|r_k-ta_k\|^2$. Si el denominador es positivo, por derivación el óptimo es $t=\mathrm{clip}_{[0,1]}(\sum_k r_k^\top a_k /\sum_k\|a_k\|^2)$. Con denominador cero sirve $t=0$. El error en esta regresión local no aumenta respecto a cero antes de redondear. Durante la ejecución se almacena el vector FP16 de $t$ veces la media de las seis ventanas. Se multiplica por la RMS de la posición y se añade al estado del bloque. El ajuste utiliza estados de bloques anteriores ya calibrados en las seis filas. La exclusión es local y no es una validación cruzada de toda la red. El formato cuesta exactamente 401.440 bytes adicionales. La ablación retiene el mismo reparto reducido de pesos.
