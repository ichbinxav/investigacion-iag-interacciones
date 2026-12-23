# XLIX · Demostraciones y límites

| Afirmación | Estado |
|---|---|
| 23 es el mínimo con 15 cambios, cuatro fallos y aritmética exacta | Probado para matrices lineales fijas con suficientes niveles |
| 56 medidas con siete niveles y 86 binarias | Cotas superiores con una hipótesis de amplitudes discretas o ruido suficientemente bajo |
| 32 medidas para cambios continuos grandes independientes de las máscaras | Riesgo de omisión acotado, sin garantía simultánea para todas las entradas |
| Mínimo con siete niveles, cambios continuos y ruido industrial | Abierto |

## Modelo común

Se observa y = Ax + e + b, donde x es la diferencia entre el estado y una referencia registrada con la misma matriz. El vector e tiene norma infinito ≤ ε. El vector b altera arbitrariamente hasta f filas contando la unión en ambas fechas. Las filas son sumas de 256 valores con pesos entre cero y uno. Cada lectura física previa al redondeo tiene error ≤ η y paso de cuantización Δ. Si no hay saturación, ε = 2η + Δ. Usamos η = 0,25 y Δ = 0,5, de modo que ε = 1. La cota es sobre la suma, no sobre cada píxel. Hay que añadir errores de ganancia, máscara y deriva si existen. Frente a una referencia almacenada contamos m lecturas nuevas. Si hay que medir también la referencia son 2m. Suponemos que cada suma es una operación y que puede realizarse con ese rango y resolución.

Declarar cambio si más de f residuos superan ε en valor absoluto. Sin cambio no hay alarma bajo el modelo. Si más de 2f componentes ideales superan 2ε, como máximo f pueden desaparecer por avería y las restantes superan ε. Recíprocamente, si como máximo 2f superan 2ε, en las otras filas se puede elegir la mitad de la respuesta ideal como observación común. En las excepcionales repartir los índices entre las dos hipótesis, hasta f cada una, imitando a la otra hipótesis. Por tanto existe ambigüedad para errores adversarios acotados del modelo aditivo. La necesidad se refiere a errores arbitrarios de ese intervalo y no a un cuantizador concreto.

## 1. Mínimo exacto en ausencia de ruido de fondo

Con m < k + 2f, retirar hasta 2f filas deja menos de k ecuaciones. En cualquier conjunto de k columnas existe una combinación real no nula que se anula en las restantes. El argumento anterior impide distinguirla del cero. Para coeficientes racionales se elige un vector racional por eliminación y se escala a múltiplos enteros de un paso prefijado si no se limita la amplitud superior. Esta prueba es para adquisición lineal fija y garantía uniforme, sin observaciones auxiliares. No limita una política adaptativa arbitraria.

Para k=15, f=4, usamos m=23 y primo 281. En fila i desde cero y columna j desde cero, tomar el representante positivo de 1/(i+j+1) en el cuerpo de 281 elementos y dividirlo en la realización física por 280. La suma i+j+1 está entre 1 y 278. Cada submatriz cuadrada es invertible antes de normalizar en ese cuerpo. En efecto, una combinación de s columnas que se anula en s filas da una suma de fracciones con polos distintos. Multiplicando por los s denominadores se obtiene un polinomio de grado ≤ s−1 con s raíces. Es idénticamente nulo y, evaluando en cada polo, cada coeficiente resulta cero. El determinante entero antes de dividir por 280 no puede ser cero, pues no se anula módulo 281. Así se conservan todas las independencias sobre los reales. Cualquier soporte de tamaño ≤15 sobrevive a borrar ocho filas. Esto alcanza la cota inferior. También funciona con ε=1 en una rejilla de paso superior a 560, poco atractiva frente a los otros diseños.

## 2. Construcción de siete niveles y versión binaria

Para un primo p se construye H con columnas indexadas por n elementos distintos del cuerpo de p^d elementos. Se incluye una fila de unos y las coordenadas en base polinómica de las potencias de exponente 1 a k−1 que no sean múltiplos de p. Si un vector con coeficientes del cuerpo primo está en el núcleo, la suma ponderada correspondiente a cada exponente omitido también vale cero. Se obtiene elevando a p la identidad del exponente dividido por p, recursivamente, pues los coeficientes quedan fijos. Por tanto las sumas ponderadas para todos los exponentes 0 a k−1 se anulan. En cualquier soporte de s ≤ k columnas, las primeras s ecuaciones dan una matriz de Vandermonde invertible por la distinción de los puntos. El vector era cero.

Sea r el número de filas de H. Construir otra matriz B del mismo tipo sobre el mismo cuerpo primo, con extensión que puede ser distinta, para la condición de independencia de 2f columnas. Si B tiene t filas usar m=r+t columnas. Su núcleo tiene dimensión al menos r. Elegir r vectores independientes del núcleo como columnas de G por eliminación. Todo vector no nulo de la imagen de G ocupa al menos 2f+1 coordenadas, por la independencia de columnas de B. Luego GH conserva la independencia de cualquier k columnas incluso al eliminar 2f filas. El producto se reduce módulo p **antes** de fabricar la matriz. Tomar los representantes 0,…,p−1 y dividirlos por D=p−1. Como antes, un menor invertible módulo p sigue siendo no nulo sobre los reales. El instrumento solo debe calcular sumas ordinarias.

Para Q56, p=7 y extensión de grado tres definida por t³−2. Al no tener raíz en el cuerpo primo es irreducible. Las 256 columnas caben entre sus 343 elementos. Se obtienen r=1+3(14−2)=37 y t=1+3(7−1)=19, luego m=56. Para B86 se eligen extensiones binarias de grados ocho y siete, con r=57 y t=29. Para B58 el límite de cambios es nueve. Q26 protege cinco. verify.py verifica los cuerpos utilizados y comprueba muestras de menores, como control adicional a la prueba.

**Estabilidad discreta.** Sea x=h z+r, con z entero no nulo de soporte ≤ k y ‖r‖₁ ≤ ρ. Tras borrar cualquier 2f filas queda una respuesta no nula sobre z. Al menos una componente tiene módulo ≥1/D porque el numerador es entero. La perturbación contribuye a lo sumo ρ por fila. Si h > D(2ε+ρ) se garantiza la detección. Con Q56 y h=16 se tolera ρ < 2/3 en total. No basta con que las amplitudes superen 16 si no hay rejilla. El paso h es una propiedad de los cambios subyacentes, no el paso Δ del instrumento.

**Estabilidad continua conservadora.** Tras cualquier borrado se extrae para un soporte de tamaño s una submatriz entera invertible de orden s con entradas en [0,D]. El determinante tiene módulo ≥1. Por la cota de Hadamard cada cofactor tiene módulo ≤ (D√(s−1))^(s−1) para s≥2 y vale uno para s=1. La inversa de la matriz normalizada tiene norma infinito ≤ sD veces esa cota. Basta que ‖x‖∞ supere 2ε veces este factor. Es una garantía muy débil para s=15. No acredita la sensibilidad continua de XLVIII con menos lecturas.

## 3. Número de anomalías desconocido

Cada coeficiente se sortea independientemente entre L niveles uniformemente espaciados en [0,1]. El cambio debe fijarse independientemente de las máscaras de validación y permanecer estable. Si una coordenada tiene módulo al menos A > 4ε(L−1), entonces, fijando las demás, las L respuestas posibles distan más de 4ε entre vecinas. Como máximo una puede quedar en [−2ε,2ε].

Cada fila ideal queda fuera de ese intervalo con probabilidad ≥1−1/L. Para un cambio fijo las filas son independientes. Si al menos 2f+1 filas salen del intervalo, la detección es segura. De ahí que la probabilidad de omisión sea a lo sumo

    P = L^(−m) Σ desde j=0 hasta min(m,2f) de binom(m,j)(L−1)^j.

La probabilidad se toma sobre las máscaras, incluso si las averías se eligen después. No es una probabilidad posterior sobre la escena. La unión sobre N bloques o rondas está acotada por NP. Si el mismo cambio cumple A > 2ε(L−1) pero no la condición fuerte, pueden quedar hasta dos niveles en el intervalo. En general usar p = min(1,(1+floor(4ε(L−1)/A))/L) y la cola binomial con probabilidad de fila favorable 1−p. No usar la fórmula de un nivel en ese caso. Para la prueba especial del par +16/−16 con siete niveles, las respuestas no nulas son múltiplos de 16/6 > 2 y por eso este par concreto sí tiene probabilidad de fila oculta 1/7.

**Límite.** Para cualquier realización fija con m < 256 hay cambios no nulos en su núcleo. counterexample.npz ofrece una matriz de 32 filas y un cambio construido después de verla. Sin hipótesis de independencia, estructura u observación adicional el controlador se abstiene. Incluso con independencia no se afirma localización.

## 4. Secuencia a gran escala

Con variables gaussianas independientes, lecturas individuales de coste unitario y ruido gaussiano independiente de varianza uno, una varianza v pasa a v/(1+v) tras una lectura, por suma de precisiones. El descenso de error cuadrático esperado v²/(1+v) es positivo y decrece con cada repetición de la variable. Elegir el mayor descenso disponible produce las B mayores ganancias compatibles con los prefijos de cada variable, por intercambio de ganancias. Las varianzas no dependen de los valores observados. Así se alcanza el óptimo esperado también frente a políticas adaptativas en este modelo. Una cola de prioridad permite O((n+B) log n) tiempo y O(n) memoria. No se generaliza esta prueba a costes desiguales o variables correlacionadas.
