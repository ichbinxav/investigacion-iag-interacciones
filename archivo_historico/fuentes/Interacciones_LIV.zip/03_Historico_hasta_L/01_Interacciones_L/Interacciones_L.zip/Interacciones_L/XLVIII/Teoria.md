# Interacciones Core · certificado de cambios múltiples

| Resultado | Alcance |
|---|---|
| 120 proyecciones para 256 posiciones, límite exacto de 15 cambios | Detección sin ruido para esta matriz y un bloque con referencia |
| 128 lecturas por fecha con repetición del total | Garantía suficiente con amplitud mínima, cuantización y hasta cuatro posiciones de lectura defectuosas |
| Recuperación y localización | No quedan demostradas por la detección |
| Se trata de una construcción óptima universal o inédita | Sin demostrar |

## 1. Construcción y prueba general

Sea q = 2^p, p ≥ 2. Numeramos las q² entradas de cada bloque por pares de vectores binarios de p componentes. H es la matriz de Walsh con signo (−1) elevado al producto escalar binario entre el índice de fila y el de columna. Tomamos las filas (a,b) con a·b impar y desplazamos los índices por XOR con (1,1) para que esté la fila constante. Escribimos A para la matriz de signos seleccionada. El número de filas es m = q(q−1)/2 porque cada a no nulo admite q/2 elecciones de b.

El producto de dos columnas distintas es la suma de un carácter no trivial sobre las filas seleccionadas. Antes del desplazamiento, escribimos el indicador de selección como [1−(−1)^(a·b)]/2. La suma de la parte constante se anula. En la otra parte, para una diferencia de columnas (u,v), sumar sobre b da cero salvo cuando a=v, en cuyo caso da q. Queda −q(−1)^(v·u)/2. El desplazamiento solo cambia el signo. Así, la diagonal del Gram vale m y cada término fuera de diagonal tiene módulo q/2.

Para todo cambio x con a lo sumo k posiciones no nulas, expandir el cuadrado y usar que el cuadrado de la norma uno es a lo sumo k veces el de la norma dos da

    ‖Ax‖₂² ≥ [m − (k−1)q/2] ‖x‖₂² = q(q−k) ‖x‖₂² / 2.

Si k < q, todo cambio no nulo se detecta en aritmética exacta. La cota es ajustada. Antes del desplazamiento, el indicador del conjunto de posiciones (0,v) para todos los v tiene transformada soportada en filas con b=0, todas excluidas. Tras el desplazamiento se multiplican las q entradas por el carácter del desplazamiento. Quedan q valores no nulos con respuesta cero. certify.py comprueba este contraejemplo y la matriz de Gram para q = 4, 8, 16, 32. Para q=16 se incluyeron además casos deliberadamente invisibles en noise.csv. El cambio puede escalarse sin límite y seguir oculto.

El argumento se aplica a cualquier bloque de 256 variables con estas operaciones. No cubre cualquier instrumento. Si se concatenan bloques, la hipótesis se comprueba por bloque. Para recuperar un vector de hasta siete cambios la unicidad sin ruido se deduce aplicando el resultado a la diferencia de dos candidatos. No se ofrece un algoritmo de recuperación con garantía de tiempo.

## 2. Ruido, cuantización y lecturas defectuosas

Para q=16 usamos 119 máscaras binarias (1+A)/2 distintas del total y nueve lecturas del total. Se estima el total por mediana. Se reconstruye cada fila de signos duplicando la suma de la máscara y restando la mediana. Se resta la referencia, obtenida con el mismo protocolo. Son 128 escalares por fecha frente a 256 individuales. La primera referencia también cuesta 128. No es una comparación a igual rango dinámico, precisión, energía o dosis. Los coeficientes representan sumas, no medias.

Si la desviación analógica de cada suma buena está acotada por η y el paso de cuantización es Δ, sin saturación, el error por lectura es a lo sumo h = η + Δ/2. Hasta cuatro repeticiones del total por fecha pueden ser arbitrarias. La mediana conserva error ≤ h. El error diferencial de una fila buena es ≤ ε = 6h. Permitimos además f filas no constantes dañadas contando la unión de ambas fechas, independientemente de su magnitud o correlación. Si las averías aparecen en filas distintas en ambas fechas hay que contar todas. El protocolo no cubre automáticamente fallos de un píxel antes de mezclar, deriva de referencia o saturación común.

Se declara cambio si más de f residuos absolutos superan ε. Sin cambio no hay falsas alarmas bajo las hipótesis. Si el detector calla, quitando como máximo 2f filas se pueden conservar m−2f residuos del cambio ideal de módulo ≤ 2ε. Cada fila retirada elimina a lo sumo k‖x‖₂² de energía por Cauchy-Schwarz. Por tanto, si L = q(q−k)/2 − 2fk es positivo, el silencio implica

    ‖x‖₂ ≤ 2ε √((m−2f)/L).

Un cambio que exceda estrictamente ese límite debe detectarse. Esta es una cota sobre lo que aún puede quedar oculto. Con η=0,25 y Δ=0,5 resulta ε=3. La garantía depende de la dispersión supuesta y no permite inferir k de las mismas mediciones.

| f | Mayor k con L positivo | L para ese k | Umbral suficiente de norma dos |
|---:|---:|---:|---:|
| 0 | 15 | 8 | 23,24 |
| 1 | 12 | 8 | 23,05 |
| 2 | 10 | 8 | 22,85 |
| 3 | 9 | 2 | 45,30 |
| 4 | 7 | 16 | 15,88 |

Valores redondeados hacia arriba. La fila de cuatro fallos exige menor amplitud porque cubre menos cambios. A k constante la garantía se debilita con f. En la simulación los fallos de total y máscaras se ensayaron por separado. El caso f=4 y k=7 admite, por ejemplo, siete cambios de módulo 8, cuya norma es 21,17 aproximadamente.

## 3. Qué conserva la calibración

Una permutación lineal invertible de los índices binarios de las filas induce una permutación de las columnas. Desplazar las filas por XOR cambia signos de columnas. Ambos conservan la cota. Se eligió entre 9.600 propuestas, con posibles repeticiones, maximizando energía relativa observada fuera de la componente constante en 25 condiciones. La selección usa el mismo objeto que la evaluación en otras 74 condiciones. Es calibración retrospectiva, no validación cruzada entre objetos. El código vuelve a comprobar la coherencia de las máscaras elegidas.

## 4. Secuencias

sequence.py resuelve por programación dinámica la decisión de parar o continuar. El riesgo de parar es la suma por variable del mínimo entre cuatro veces la probabilidad posterior de positivo y la probabilidad de negativo. Para continuar se suma el coste por 0,02 y el riesgo futuro ponderado por las dos respuestas. Se minimiza sobre acciones admisibles y parada. Por inducción sobre el presupuesto restante esto es óptimo en el modelo finito ensayado. Se integra exactamente sobre las respuestas en coma flotante. La política voraz supone parada inmediatamente después de la siguiente medida para seleccionar, aunque vuelve a decidir al ejecutarse. No hay garantía de que esta DP escale a cientos de variables.

## 5. Originalidad

La extracción de filas por conjuntos de diferencias y los marcos equiangulares de Hadamard tienen antecedentes [en la literatura](https://scholar.afit.edu/facpub/10/). La relación entre coherencia y dependencias dispersas también está estudiada [en trabajos anteriores](https://scholar.afit.edu/facpub/298/). Hay investigación previa sobre [ordenación de patrones ópticos](https://doi.org/10.1364/OE.451656). Se presenta una derivación verificable y una combinación experimental, sin atribuir novedad a la familia de matrices, la cota de Gram, la mediana o la programación dinámica. Falta revisión especializada de la integración y contraste externo.
