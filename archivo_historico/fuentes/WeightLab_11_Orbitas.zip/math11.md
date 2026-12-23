# Qué optimiza el barrido y qué se puede demostrar

## 1. Contar la información que se necesita para ejecutar

Sea $P=7.615.616.512$ el número de parámetros de las matrices y vectores originales, contando una vez cada parámetro almacenado. Las dos matrices del vocabulario de esta versión son distintas. Para $j=0,\ldots,15$ fijamos el presupuesto entero de bytes

$$
C_j=\left\lfloor\frac{(25+j)P}{80}\right\rfloor.
$$

Sean $B_0$ los bytes de la opción económica de todas las franjas, las permutaciones de canales, los tamaños, las matrices del vocabulario, los pesos pequeños, las escalas, tablas de entropía, configuración y tokenizador. Sea $d_s\ge 0$ el coste incremental en bytes de intercambiar la opción económica por la más precisa en la franja $s$. Para un vector binario $m$ la distancia al tope depende solo de los bytes de las opciones elegidas.

$$
B(m)=B_0+\sum_s d_s m_s,\qquad b(m)=8B(m)/P.
$$

La igualdad es exacta porque cada franja tiene su propio flujo rANS y una cabecera de tamaño fijo. Los modelos exportados solo llevan el flujo elegido. No hay un índice adicional de versión por franja. El archivo temporal .pair contiene ambas opciones con longitudes y ocupa más que un despliegue. El código de ejecución común, las etiquetas de prueba y los datos de calibración no intervienen en el coste de los parámetros. El programa de análisis contrasta la suma del manifiesto con un recálculo independiente y verifica los 16 límites.

## 2. Qué se cuantiza

Por proyección, $X$ contiene las entradas del profesor BF16 reconstruido y $W$ sus pesos. Se calcula $s_i=\mathbb E X_i^2$ en las 768 entradas de calibración y $p_i=\mathbb E_o W_{oi}^2$. Se ordenan los canales por $a_i=\sqrt{(0{,}79s_i+0{,}21\bar s)p_i}$. Este indicador amortigua estimaciones de energía extrema. Las franjas consecutivas contienen 512 canales. La consigna para cada franja es el logaritmo base dos de la media cuadrática de las importancias más un desplazamiento que regula el promedio, limitado al intervalo de 1,63 a 6,6. La consigna solo guía el codificador.

Como motivación, si $A_s$ es esa media cuadrática y los grupos tienen igual tamaño, minimizar la aproximación $\sum_s A_s^2 2^{-2r_s}$ bajo tasa media fija y límites de caja tiene solución $r_s=\mathrm{clip}(\log_2 A_s+c)$. En el interior la condición de Lagrange iguala $2\ln(2)A_s^2 2^{-2r_s}$ entre grupos. La derivada es monótona, por lo que fijar las saturaciones exteriores y resolver el multiplicador común da el mínimo del modelo convexo. Si $A_s=0$ se da prioridad a las franjas de energía positiva. Es un resultado clásico de asignación de tasa. Ni la ley de error aproximada ni la optimalidad para la perplejidad se deducen del argumento.

La consigna económica es 3,10 en atención, 2,35 en la proyección de retorno del MLP y 2,08 en las otras dos proyecciones del MLP. Se suman 0,49 en los cuatro primeros bloques y en el último. La segunda consigna está 1,88 bits por encima de la primera antes de ajustar las tasas por grupo. En cada franja se factoriza la matriz de segundos momentos de las activaciones, regularizada con 0,18 veces la diagonal media o 0,54 en la proyección de retorno. El codificador E8 transmite entre octetos el error de redondeo mediante una transformación triangular. El ajuste final de la escala FP16 por fila se limita a ±5 % para acercar la norma de la fila reconstruida a la de la fila de partida. Es una heurística, no una garantía de conservación de salida. El ajuste y los símbolos se miden por sus tamaños reales.

Las matrices de vocabulario usan la misma codificación por octetos, sin la propagación entre octetos del cuerpo. Se centra la salida por columnas en cada segmento. Se da más precisión a las filas de índices bajos de ambas tablas. El índice es un sustituto imperfecto de la frecuencia. No se descartan filas ni se filtran etiquetas por frecuencia.

## 3. Factibilidad y anidamiento

Para los primeros 24 bloques se reserva en cada presupuesto un margen incremental $C_j-C_0$. Solo después de medir $B_0$ se abre el resto $C_j-B_0$ para completar los últimos cuatro bloques. Es esencial comprobar $B_0\le C_0$. De ser falso, el primer límite incremental dejaría de proteger a los modelos.

Al procesar cada opción $s$ se propone el salto para cada candidato donde quepa. Se aprueba únicamente si también cabe para todos los de mayor presupuesto. En efecto, si $p_j$ son los bytes incrementales ya comprometidos y $c_j$ el límite incremental de esta etapa, la regla es

$$
m_{js}=\mathbf 1\{d_s>0\}\prod_{k=j}^{15}\mathbf 1\{p_k+d_s\le c_k\}.
$$

Por inducción, al aceptar un salto el término con $k=j$ garantiza que no se supera el límite. Al rechazarlo, el coste permanece igual. Al abrir la segunda etapa los límites nunca disminuyen porque $B_0\le C_0$. Además el producto del siguiente presupuesto contiene un factor menos, luego $m_{js}\le m_{j+1,s}$. La tasa total es no decreciente. **La perplejidad puede subir o bajar.** El algoritmo no es una mochila óptima para distorsión ni una búsqueda exhaustiva de las asignaciones internas.

## 4. Compartir cómputo sin interpolar predicciones

Definir una partición de los candidatos por la igualdad de las decisiones hasta el final de cada bloque. Si dos candidatos comparten el mismo prefijo de decisiones, su tabla de entrada es común y ejecutan la misma función en las primeras capas, con la misma máscara y los mismos identificadores. Inductivamente producen el mismo estado al terminar el prefijo en aritmética exacta. Cada primer cambio de decisión obliga a bifurcar el estado. Las ramas que difieren en una capa anterior siguen separadas aun si todas sus matrices posteriores coinciden.

Por el anidamiento, las clases son intervalos contiguos. El número de estados requeridos al final del bloque $l$ según esta regla es

$$
K_l=1+\sum_{j=1}^{15}\mathbf 1\{\exists s\text{ hasta }l:\;m_{j-1,s}\ne m_{j,s}\}.
$$

Basta guardar los $K_l$ representantes. Una misma matriz posterior se puede aplicar en lote a estados distintos. Con $F_l$ el coste de un bloque por ventana, el coste de los bloques del barrido pasa de $16\sum_l F_l$ a $\sum_l K_l F_l$ en operaciones de inferencia del cuerpo. Esto excluye el coste de codificar, recuperar y transferir pesos y la proyección de vocabulario. El recuento no equivale a una aceleración medida. En coma flotante la reducción y el lote pueden cambiar los últimos decimales. El control de reproducción compara una trayectoria materializada por separado con los resultados del barrido. Ninguna de las perplejidades se obtiene por interpolación.

## 5. Qué se minimiza

El mínimo de tamaño al 2 % se obtiene por enumeración de los 16 costes que satisfacen $L_i-\min_c L_c<\ln(1{,}02)$. El mínimo de perplejidad es el mínimo de la pérdida logarítmica $L_i$, porque la exponencial es estrictamente creciente. Para el compromiso se normalizan coste y pérdida entre los extremos observados, dando $x_i,y_i\in[0,1]$. Se minimiza $x_i^2+y_i^2$. Si otro punto fuese al menos tan bueno en ambas dimensiones y estrictamente mejor en una, su distancia sería menor, una contradicción. El compromiso es por tanto no dominado. La elección de ponderación sigue siendo una preferencia. Estadistica.md desarrolla la sensibilidad, los intervalos y las condiciones bajo las que la rejilla permite hablar de un mínimo observado.
