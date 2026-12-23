# Optimalidad según la tarea

Sean n posiciones, k cambios reales sin restricción geométrica y f respuestas arbitrarias. En una matriz lineal fija A sin ruido de fondo, detectar exige que ninguna combinación no nula de ≤k columnas se anule fuera de 2f filas. Si existe, se dividen las filas restantes donde difiere en dos conjuntos de tamaño ≤f y se fabrican las mismas observaciones para cero y el cambio. Si no existe, las bolas de errores alrededor de ambos no se tocan. Para recuperar un vector, las diferencias de dos señales admisibles recorren exactamente los vectores de soporte ≤min(n,2k) por partición del soporte. Esto vale para señales reales sin bandas de amplitud impuestas.

Tras retirar 2f filas se necesita rango k o min(n,2k) respectivamente. Por dimensión, m ≥ k+2f o m ≥ min(n,2k)+2f. Son también suficientes con pesos reales de precisión ilimitada. Por ejemplo Aᵢⱼ=1/(i+j+1) para índices desde cero. Toda selección cuadrada es invertible porque una combinación de s columnas anulada en s filas da, al eliminar denominadores, un polinomio de grado ≤s−1 con s raíces. Evaluar en los polos fuerza que cada coeficiente sea cero. Esto es teoría clásica de rango y distancia, no una aportación de prioridad. Para 15 y 4 son 23 y 38. Las 56 sumas suponen 47,37 % más que 38 en recuento, sin implicar brecha frente al óptimo del modelo ruidoso adaptativo.

Con error adicional ≤ε fuera de los fallos, la condición exacta de separación entre dos señales dadas es que más de 2f filas de la diferencia ideal superen 2ε en módulo. De lo contrario tomar el punto medio en las filas pequeñas y partir las otras como antes. La condición basta por desigualdad triangular. Ninguna amplitud arbitrariamente pequeña admite detección uniforme si ε>0 con un banco fijo finito. No hay recuperación exacta de amplitudes continuas arbitrarias con error adversario positivo sin estructura adicional.

Para q niveles de peso y cambios de igual amplitud, distinguir las n ubicaciones unitarias exige n≤q^(m−2f) por borrado. Para k posiciones iguales y pesos equiespaciados hay a lo sumo 1+k(q−1) resultados por fila. Luego para recuperar el soporte C(n,k)≤[1+k(q−1)]^(m−2f). Si además el sensor solo devuelve D símbolos, usar el mínimo con D. Con pesos en [0,1] y amplitud A se puede asimismo cubrir [0,kA] con floor(kA/(2ε))+1 celdas de diámetro ≤2ε cuando ε>0. Repetir el conteo con ese límite. Estas son cotas necesarias para matrices fijas, a menudo flojas. No prueban imposibilidad a 56.

## Costes de pesos

Con planos binarios que representan el numerador entero de un peso, hacen falta como máximo ceil(log2 q) planos por suma, suponiendo reponderación posterior, estabilidad y ausencia de saturación. C23 de denominador 280 puede ocupar hasta 207 planos, Q26 hasta 78, Q56 hasta 168, B58 y B86 hasta 58 y 86. Las 27 filas firmadas por pares complementarios cuestan 54 exposiciones. 43+13 de LIII hasta 155. Referencia nueva puede duplicarlo. Si errores de planos son ≤η y el denominador es D, su contribución a la suma es ≤η(2^b−1)/D con b planos, por triangular. No son tiempos reales. No se igualan sensibilidad ni k entre esas construcciones.

## Walsh con tres cambios
# Reducción exacta de 26 contra 27

Trabajamos en F₂. Una selección de m puntos distintos en dimensión ocho produce un código por evaluación de funciones afines. Los pesos de las funciones no constantes deben estar entre 9 y m−9 para que cada pareja de columnas Walsh tenga al menos nueve acuerdos y nueve desacuerdos. Esto fuerza inyectividad, dimensión nueve y presencia del vector de unos. Recíprocamente, con un generador que empieza por la fila de unos, las otras ocho filas identifican los puntos. La condición de puntos distintos debe verificarse por separado si no se conoce la proyectividad.

[La tabla de longitud 26](https://www.codetables.de/BKLC/BKLC.php?k=9&n=26&q=2) remite a Piret (1980) para existencia sin la condición de unos. La cota máxima 9 se deduce de la imposibilidad [25,8,10] de Ytrehus y Helleseth (1990) al acortar una coordenada. [La tabla de longitud 25](https://www.codetables.de/BKLC/BKLC.php?k=9&n=25&q=2) da máximo 8 para dimensión 9. Por tanto 26 es una cota inferior, y en 26 debe existir una palabra de peso 9. El testigo de 27 de L se verifica en enteros mediante python verify.py. El trabajo general de [clasificación de códigos óptimos de longitud ≤30](https://www.sciencedirect.com/science/article/pii/S0012365X99001351) no se toma como respuesta a la condición adicional.

## Búsqueda reducida

Elegir la coordenada afín de peso 9. Los 9 puntos A y los 17 puntos B se proyectan en dos copias paralelas de dimensión 7. Para cada carácter lineal no nulo v de esas siete coordenadas, las sumas de signos a(v), b(v) deben satisfacer |a|+|b|≤8, pues en el problema original se prueban tanto a+b como a−b. Recíprocamente esos tests bastan, pues el carácter de partición tiene suma ±8.

A genera afínmente las siete dimensiones, de lo contrario |a|=9 para algún v. Sus nueve columnas aumentadas con unos tienen una relación única, de peso par s en {4,6,8} por distinción de los puntos. Tras permutar los puntos, su espacio de filas afines consiste en las palabras de nueve bits de paridad par en las primeras s posiciones. Una base módulo la fila de unos se obtiene con los 9−s vectores unitarios externos y s−2 pares internos que unen el primer índice con los índices 2 hasta s−1. Son independientes incluso junto a la palabra de unos, pues la posición s se dejó sin tocar. Se puede trasladar B de manera independiente mediante una transformación afín. Al tener 17 puntos, hay una traslación que hace par el peso de sus siete filas.

fast.cpp construye las siete filas de B. Dentro de cada grupo de puntos indistinguibles en las filas ya fijadas se impone orden monótono al siguiente bit, pues el orden de las columnas es irrelevante. Cada extensión debe satisfacer simultáneamente los límites de los caracteres nuevos. La poda lexicográfica usa permutaciones de unitarios externos y de los vértices internos ya activos. Permutar el centro de los pares equivale a transformar cada par en la suma de dos pares. Estas transformaciones preservan todas las restricciones y permiten elegir el vector de pesos lexicográficamente máximo a cada profundidad por tratarse de prefijos anidados. Para declarar existencia hay que verificar los puntos resultantes independientemente, incluida la distinción de B. enum.cpp da una versión sin la poda por simetrías, agrupando prefijos iguales por multiplicidades.

Para reproducir desde esta carpeta en Linux con g++:

    g++ -O3 -march=native fast.cpp -o buscar
    for s in 4 6 8; do ./buscar "$s" > "new$s.log"; done
    python verify.py

Una salida NO necesita completar la rama. Archivo vacío o tiempo agotado dejan esa rama abierta. No se reivindica originalidad de la enumeración.

## Resultado de la sesión

Se verificó en enteros el testigo de 27 puntos, con pesos no constantes entre 9 y 18. Las tres ramas se reprodujeron hasta profundidad cinco en la versión sin poda de simetrías. prefijos.log da los números de prefijos admisibles, sin exigir que se puedan completar. Para repetir esta parte, insertar al principio de go en enum.cpp, inmediatamente después de counts[i]++, la instrucción if(i==5)return; e interpretar exclusivamente los recuentos hasta cinco. La etiqueta NO del programa truncado no tiene significado. No se ejecutaron motores externos SAT o CP-SAT. Los paquetes z3, pysat y ortools no estaban instalados. Las búsquedas sin truncar se iniciaron también y solo se puede considerar terminada una rama con su salida final.
La rama s=4 finalizó sin soluciones tras 18.202 prefijos de profundidad seis antes de aplicar la última poda (new4.log). Las ramas 6 y 8 se interrumpieron al llegar al presupuesto. Queda abierto el intervalo 26–27. La exclusión de s=4 es computacional y requiere auditoría independiente.

Estado de ejecución. La rama 4 produjo NO tras 18.202 prefijos de profundidad seis antes de la última poda. Las ramas 6 y 8 quedaron abiertas al interrumpir el cálculo. La exclusión de la rama 4 depende de la corrección del enumerador y requiere auditoría. Ver codes/README.md.
