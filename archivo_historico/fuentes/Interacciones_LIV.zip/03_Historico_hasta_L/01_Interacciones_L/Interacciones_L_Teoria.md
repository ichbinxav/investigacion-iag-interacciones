# Interacciones L · Nota técnica para revisión externa
## Detección de cambios continuos en presencia de cuatro lecturas arbitrarias

| Afirmación | Alcance |
|---|---|
| 56 medidas binarias detectan cambios continuos de norma superior a 11,619 veces el error acotado | Soporte sin colisiones módulo 16. Incluye una ventana de 16 posiciones en 256 |
| 27 coeficientes Walsh firmados bastan para tres cambios arbitrarios suficientemente grandes | Posiciones libres en 256. Mínimo entre 26 y 27 dentro de esta familia |
| 56 medidas bastan con la misma sensibilidad para 15 cambios arbitrariamente repartidos | No probado |
| Novedad mundial | No establecida. Nota de trabajo generada con asistencia de IA, sin revisión externa |

### Modelo

x es la diferencia entre dos estados de 256 coordenadas, medida con la misma matriz. El residual por fila es y = Ax + e + b. Fuera de hasta cuatro filas arbitrarias, |eᵢ| ≤ ε. Contar la unión de filas dañadas en las fechas. Si cada suma tiene error analógico ≤ η y cuantización por redondeo de paso Δ antes de restar, sin saturación, basta ε = 2η + Δ. Para una diferencia de dos exposiciones complementarias por fecha hay cuatro términos, por lo que se requiere recalcular ε. Las unidades corresponden a sumas y no a medias. Si los pesos reales difieren de los teóricos hay que incluir el error de calibración. No se suponen errores independientes.

Declarar cambio si más de cuatro lecturas exceden ε en módulo. Sin cambio, nunca hay una alarma bajo el modelo. Si no se declara cambio, fuera de ocho filas como máximo, |(Ax)ᵢ| ≤ 2ε. Esto se debe a que se pueden excluir las cuatro filas arbitrarias y cuatro posibles alarmas. La misma conclusión se aplica a la diferencia entre dos señales compatibles con el mismo registro, excluyendo las dos listas de averías. Si el fabricante no puede acreditar los límites de ruido y de averías, una salida silenciosa debe interpretarse como indeterminada.

## A. Tres bases de 16 y medidas binarias locales

Sea u el vector de 16 sumas de los cambios en cada clase de índice módulo 16. Con a lo sumo un cambio por clase, ‖u‖₂ = ‖x‖₂. Esto se cumple automáticamente si todos los cambios están en un intervalo de longitud 16 o menos, incluso si se desconoce el inicio. El orden de posiciones forma parte de la hipótesis. Una imagen bidimensional requiere una asignación adecuada, no cualquier parche cumple la condición.

Construimos F apilando tres matrices de Walsh de orden 16. La primera no se altera. En las otras se multiplican las columnas, indexadas por bits a,b,c,d, por los signos de exponentes ac+bd y ad+bc+bd, respectivamente. F tiene 48 filas de norma 4. En cada base las filas son ortogonales. Entre bases distintas el producto escalar tiene módulo 4. Estas identidades se verifican exhaustivamente en enteros en localized.py. También se siguen de que la diferencia entre cada par de formas bilineales tiene matriz invertible sobre el cuerpo binario. Al sumar primero sobre a,b en el producto entre filas, solo queda una elección de c,d y una contribución ±4.

Las primeras 48 adquisiciones son las filas (1+F)/2, repetidas espacialmente hasta cubrir 256 posiciones. Añadimos ocho copias del total. La primera base ya incluye una fila total, así que hay nueve observaciones de ese tipo. Las máscaras tienen pesos cero o uno y cada suma cuesta una sola adquisición únicamente si lo permite el instrumento.

**Lema de borrado.** Normalizar F por 4. Para cualquier conjunto de r ≤ 8 filas que se retiran, el Gram de las retiradas tiene autovalor máximo ≤ 1+r/6. En efecto, para un vector unitario de coeficientes sea tⱼ la norma dos de su parte en la base j y rⱼ el número de filas retiradas allí. Los términos dentro de base suman 1. Los términos cruzados se acotan por un cuarto de la suma sobre pares ordenados de bases distintas de bᵢ bⱼ, con bⱼ = √rⱼ tⱼ. Esa suma es (Σbⱼ)² − Σbⱼ² ≤ (2/3)(Σbⱼ)² ≤ 2r/3 por Cauchy-Schwarz. Para r=0 la cota también es válida. Como el operador completo tiene Gram de columnas 3I, quedan al menos 3−1−8/6 = 2/3 en la menor dirección, en unidades normalizadas.

**Certificado.** Ante silencio, queda al menos una medida total ideal de módulo ≤ 2ε. Entre las 48 máscaras quedan al menos 40 con esa misma cota. Para cada una de esas 40 su coeficiente firmado es dos veces el resultado binario menos el total, con módulo ≤ 6ε. Si hay más de 40 se toman 40. Por el lema, (32/3)‖u‖₂² ≤ 40(6ε)². En consecuencia

    ‖u‖₂ ≤ √135 ε ≈ 11,61895 ε.

No se exigió rejilla de amplitudes. El mismo argumento funciona para la diferencia entre dos u compatibles. Si se conoce el intervalo, cada componente de una reconstrucción compatible con módulo superior a √135 ε certifica un cambio en esa posición. Si no se conoce, se certifica solo la clase. El ajuste por mínimos cuadrados recortados de localized.py puede fallar. Por ello, se comprueba su factibilidad y se abstiene si no entra dentro de los límites. El pequeño margen de redondeo de 10⁻⁸ se incorpora al radio comunicado por el código.

**Contraejemplo.** Cambios +A y −A en índices 0 y 16 se anulan para cualquier A. Con un cambio en índice 0 o uno idéntico en 16 las lecturas coinciden. Ni más potencia ni menor ruido resuelven esas ambigüedades con esta matriz.

## B. Criterio exacto para hasta tres cambios en medidas firmadas

Sea W una selección de m filas Walsh de orden 256. Para cada pareja de columnas, contar acuerdos y desacuerdos. Sea d el menor de todos esos recuentos. Con f fallos, exigir d ≥ 2f+1.

**Suficiencia.** Tras borrar 2f filas, dos columnas cualesquiera conservan tanto acuerdos como desacuerdos. Para tres columnas, multiplicamos cada fila por el signo de la primera. Quedan filas (1,s,t) con s,t en {−1,1}. Deben sobrevivir al menos tres de las cuatro clases. Si solo quedasen dos, sería constante s, t o st, contradicción. En tres vértices del cuadrado siempre hay una arista horizontal y una vertical. Restar las ecuaciones correspondientes y dividir por dos acota las dos últimas componentes por 2ε si los residuos ideales son ≤2ε. La semisuma de los vértices opuestos acota la primera por 2ε. Los casos con menos cambios se completan con ceros. Por tanto cualquier cambio de soporte ≤3 con ‖x‖∞ > 2ε se detecta.

**Necesidad para amplitud arbitraria.** Si d ≤ 2f, una combinación de dos columnas con coeficientes +A y ±A se anula salvo en a lo sumo 2f filas. Se reparte ese conjunto en dos mitades de tamaño ≤f. Una observación idéntica puede provenir del cero con averías en una mitad o del cambio con averías en la otra. Esto descarta cualquier algoritmo que garantice simultáneamente detección y ausencia de falsas alarmas para esta matriz.

**Localización.** Con un cambio y amplitud superior a 2ε, los signos correctos identifican una columna o su opuesta aun con cuatro errores. Para dos o tres cambios no se deduce localización única. validate.py comprueba los 32.385 pares distintos de contrastes no nulos, suficientes por la estructura de caracteres. En la selección conjunta de 56 coeficientes, el vector sobre índices (0,1,31,30) con valores (1,−1,−1,1) responde en una sola fila. Un fallo la puede ocultar.

**Número mínimo.** Para las filas binarias de Walsh, los signos de las 256 columnas, junto con sus opuestas, forman al convertirlos a bits un código lineal de dimensión 9. Son evaluaciones de funciones afines de ocho bits y la distancia positiva garantiza inyectividad. Su distancia mínima es d. Una longitud ≤25 con d ≥9 implicaría, completando con posiciones cero si hiciera falta, un código binario lineal [25,9,≥9], imposible según [la tabla de códigos y su referencia a Ytrehus y Helleseth](https://www.codetables.de/BKLC/BKLC.php?k=9&n=25&q=2). Es un límite inferior externo, no una prueba independiente del resultado de codificación. minrows.txt da un testigo de 27 filas con d=9. La búsqueda en 26 no resolvió la existencia con esta estructura. El intervalo 26–27 implica como máximo 3,85 % de exceso para el testigo de 27, exclusivamente dentro de esta familia y tarea. No es una cota para 15 anomalías, ni para todas las matrices de dos, cuatro o siete niveles.

**Selección óptica.** El producto de columnas Walsh es otra columna. Los 255 contrastes permiten imponer |Σᵢ Wᵢⱼ| ≤ m−18 para cada j no constante sobre las filas elegidas. Se maximiza por programación entera la suma de las energías relativas de calibración, con una variable binaria por fila. Un óptimo para esa función auxiliar no optimiza necesariamente el RMSE, la latencia o el beneficio neto. Cada coeficiente requiere dos exposiciones en Glasgow. La garantía usa coeficientes diferenciales calibrados y una escena de referencia. El ensayo físico histórico no verifica por sí solo esa hipótesis.

## C. Qué falta en el caso general

Para cambios sin restricción geométrica se mantiene la vía aleatoria de XLIX, con máscaras independientes del cambio antes de medir. Con siete niveles, 32 lecturas, cuatro fallos y una coordenada de módulo >24ε, la cota de omisión es 1,69 × 10⁻¹⁴. Es una garantía por señal prefijada sobre el sorteo de máscaras, no simultánea sobre todas las señales. Las máscaras repetidas o predecibles para el proceso pueden invalidarla. No se ha demostrado una garantía determinista de sensibilidad comparable para 15 cambios continuos arbitrarios en 56 sumas.

## D. Separar la alarma de la confianza en el mapa

Supongamos que pueden obtenerse 56 sumas con pesos independientes uniformes en {0, 1/6, …, 1}. Se exige una señal fija durante toda la adquisición, una referencia para las mismas sumas y ruido y averías como en el modelo inicial. Usamos 32 para producir una única propuesta v mediante cualquier procedimiento. Las 24 máscaras restantes son independientes de x, de la propuesta y de todo lo empleado para calcularla, incluidos los fallos anteriores. No se permite adaptar v tras ver la validación. Otra opción es reservar 24 máscaras ocultas antes de medir la referencia, si se garantiza esa independencia. Una adquisición de referencia nueva eleva el total a 112 sumas.

Aceptar si como máximo cuatro de los últimos 24 residuos |yᵢ−Aᵢv| superan 2ε. Sea w=x−v. Si ‖w‖∞ > 36ε, al fijar todos los pesos de una fila salvo el de la mayor coordenada de w, los siete resultados posibles están separados más de 6ε. A lo sumo uno queda en [−3ε,3ε]. En una fila fuera del intervalo y sin avería, el residual observado supera 2ε. Por tanto, aceptar requiere a lo sumo ocho filas ideales fuera del intervalo. Por independencia condicional, la probabilidad conjunta de aceptar y tener ese error es como máximo

    Σ (j=0,…,8) C(24,j) 6^j / 7^24 = 6,9882643 × 10⁻⁹ (redondeo hacia arriba).

En un mapa aceptado, fuera de ese evento, cada |vᵢ|>36ε implica un cambio y todo |xᵢ|>72ε queda marcado. Esto no es una tasa condicionada a la aceptación. No hay promesa de conseguir un mapa. Si se hacen N validaciones frescas la probabilidad conjunta de al menos un error está acotada por N veces la cota. Reutilizar la validación para elegir el modelo rompe la justificación.

Para la alarma sin localización se usan las 56 lecturas y el umbral ε. La misma prueba con x fijo, intervalo [−2ε,2ε] y ‖x‖∞>24ε acota la omisión por Σ (j=0,…,8) C(56,j) 6^j / 7^56 < 1,16 × 10⁻³². Con señal cero no hay falsas alarmas bajo el modelo. El resultado no exige límite al número de cambios, pero sí que la señal sea independiente de las máscaras. Se trata de un cálculo matemático, imposible de verificar empíricamente a esa escala con las simulaciones aquí incluidas. Ni el ruido superior a ε ni los fallos fuera del modelo se incluyen en el riesgo. La validación independiente ya se estudia en [Ward, 2009](https://arxiv.org/abs/0803.1845).
