# Interacciones Cero XII

Se conserva XI como vía de CPU recomendada. XII mide un compromiso de lectura progresiva y un control geométrico independiente. Ejecutar bash reproducir.sh /ruta/absoluta/WL7 con los requisitos de XI. Los componentes se probaron por separado. generar.py produce xii.cpp desde la fuente de XI. Se usa el comparador de intervalos y enteros de XI. No hay entrenamiento.

## Cuarto bit bajo demanda

En lugar de leer de golpe los 256 bytes del código de 512 coordenadas, leer primero 192 bytes y dejar aparte los 64 bytes bajos. Si el nivel de cuatro bits es q4=2n−15 con n entre 0 y 15, el de tres es q3=2⌊n/2⌋−7. Exactamente

    q4 = 2 q3 + δ,    δ = 2(n mod 2) − 1.

Se calculan techos con la prueba de XI usando primero código q3 y escala 2s. Si aún puede ganar, se reutiliza el producto anterior y se suma la corrección δ·z, calculada a partir de una máscara por grupo de 64 coordenadas. Se vuelve a aplicar el techo con q4 y escala s. Los residuos se acotan de forma independiente con redondeo dirigido. La descomposición es entera y con valores absolutos de q4, q3 y δ de hasta 15, 7 y 1 los productos y correcciones caben en int32. Se descarta solo con desigualdad estricta, se mantiene el desempate y se usa la referencia exacta de XI para los finalistas.

En resultados.json los tiempos corresponden a XI y XII alternando el orden en cada paso. sums contiene comparaciones mediante enteros, filas con tres bits, productos completos y filas con cuarto bit. Los 63 prefijos históricos de 16 tokens generaron 32 tokens cada uno. Coincidieron con XI y las huellas de IX para los tres índices ordenados. adversarial.py comparó también 126 casos con enteros Python.

- 99.997.536 lecturas del primer código y 9.653.417 refinamientos de un bit.
- 2.166.767 productos completos de 101.412.864 posibles, incluidas las semillas.
- Reducción lógica de carga de códigos del 22,59 % respecto a leer cuatro bits por cada fila admitida. Se calcula como 1−(192·lecturas+64·refinamientos)/(256·lecturas). Excluye metadatos adicionales, cachés y pesos. No mide tráfico físico ni reduce necesariamente la memoria residente.
- Selección CPU de XI en 1,81 s y XII en 2,96 s. El desempaquetado y la segunda fase no se amortizan en esta máquina. Persisten las visitas al primer código en el 98,73 % del índice sin semillas.

## Orientación y radios

geometria.py obtiene una base ortogonal de la matriz de pesos centrada y proyectada fuera del eje común mediante diagonalización. Ninguna consulta interviene en la construcción. En esa base se retienen k componentes y se separa el resto en b bandas. Para una fila residual A y un estado residual B el techo es

    suma de A_j B_j en el prefijo + suma de ‖A_g‖ ‖B_g‖ en las bandas restantes.

Se suman el centro y la proyección común. Se deduce de Cauchy por banda. Subdividir una banda nunca aumenta el techo por Cauchy sobre las propias normas. Cada banda añade un radio por fila. Es una simulación en doble con margen experimental de 1e−6 y control exhaustivo. La garantía de redondeo dirigido del motor de bits no se traslada a esta simulación.

Se usan 63 estados históricos de las posiciones 64 a 79. En geometria.json cada clave es k-b. eliminated diagnostica el máximo descarte de ese filtro con el umbral final conocido. online cuenta productos completos con un tercer puesto actualizado cada 256 filas. La simulación precalcula la referencia para auditar, pero la política solo recibe los valores de las filas que solicita. Ambos métodos aún procesan un resumen de cada fila.

Con 384 coeficientes y 32 radios, se consultaron 48.390 productos completos de 3.169.152, frente a 66.163 con un radio y los mismos 384 coeficientes. Cero discrepancias observadas. Se descarta el 98,47 % antes del cálculo completo, pero se usan 416 números por fila en el filtro. No confundir este porcentaje con evitar el barrido inicial. El coste del resumen sigue siendo el obstáculo para adoptar esta variante.
