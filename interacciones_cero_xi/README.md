# Interacciones Cero XI · relevo para Claude

El avance principal es la integración de un filtro de cuatro bits con descarte por intervalos y un desempate exacto mediante enteros. Una consulta individual sigue accediendo a gran parte del índice en WeightLab. En búsqueda de vecinos de series eléctricas sí hemos medido un descarte masivo antes de leer los candidatos. No se usaron ajustes aprendidos ni se abrieron exámenes reservados.

## 1. Qué ejecutar

Desde este directorio, con la rama completa y el directorio WL7 preparado como en Cero V, ejecutar en Linux x86 con AVX512F, AVX512VNNI, g++, Python, NumPy y SciPy

    bash reproducir.sh /ruta/absoluta/WL7

Usar redondeo al más próximo sin FTZ/DAZ, sin fast-math y sin python -O. El guion reconstruye IC03 y sobrescribe JSON de resultados. Las pruebas se ejecutaron por componentes, con un hilo BLAS. spec.py, coarse.py y look.py son exploraciones opcionales sobre geometría que imprimen resultados y necesitan el mismo entorno IC03. Ninguna usa datos para entrenar un selector.

Para el ranking por separado ejecutar bash build.sh y luego, con una matriz W y un vector x finitos de tipo NumPy float32,

    from universal import ExactRank
    motor = ExactRank(W, direction=u)
    indices = motor.top3(x)

La dirección u opcional es el eje ya disponible en WL7. Su ausencia no impide decidir. Con accelerate=False se usa la referencia entera sin requerir el binario. Leer PRUEBA.md y exacto/README.md antes de cambiar formato, compilador o márgenes.

## 2. WeightLab 7 safe, 70M, consultas de una en una

Objetivo top 3 ordenado de logits con realimentación del primero. Cada estado es el que entrega el modelo ya cuantizado. No se demuestra igualdad frente al modelo previo a WeightLab. Se usaron 63 prefijos históricos de WikiText-2 y 32 pasos por prefijo. Los resultados reproducen los tres índices de IX y coinciden con otro barrido que usa el comparador exacto sobre todas las filas. Los cronómetros de esta sección son pasadas de CPU en esta máquina, sin distribución de tiempos ni prueba en GPU. No comparar como si fueran el lote de ocho de X.

| Medición de bench.json | Total |
|---|---:|
| Decisiones | 2.016 |
| Pares fila y estado | 101.412.864 |
| Códigos de cuatro bits evaluados | 99.997.536 |
| Productos completos, incluidas las 64 semillas | 2.168.995 |
| Diferencias del top 3 frente al barrido exacto | 0 |
| Selección directa FP64 de IX | 8,06 s |
| Selección directa con comparador exacto | 10,97 s |
| Selección de IX con índice de bytes | 2,08 s |
| Selección de XI con filtro y comparador exacto | 2,07 s |

Se evita el 97,86 % de los productos completos. Las 64 semillas no se incluyen en el índice. De los 101.283.840 registros compactos posibles se saltan 1.286.304 antes de evaluar el código, solo el 1,27 %. Hay descartes en todas las consultas. Los códigos usan 256 bytes por fila, más metadatos y directorios. Se conservan W y copias para auditoría. Los contadores son lógicos y no equivalen a tráfico físico o energía. Este filtro abre más filas completas que IX. El nuevo valor aquí es la garantía numérica más fuerte con tiempo de selección parecido. En bench.json, times sigue el orden XI, IX, directo exacto y directo FP64. counts son comparaciones enteras, códigos tocados y productos completos.

En generation.json se generaron las secuencias por separado, con verificación de huella y 16 tokens iniciales. Tiempos de generación con W disponible, sin preparación adicional, de 24,28 s para directo FP64, 17,49 s para IX y 17,64 s para XI. No hay mejora de generación en caliente frente a IX. Se midieron además 0,34 s para construir el índice XI con W y u disponibles y 0,87 s para preparar IX incluyendo decodificar IC03. Estos costes de preparación parten de objetos distintos y no representan carga desde disco.

En las decisiones ordinarias del modelo no hizo falta desempate entero. En los 126 casos adversariales del filtro completo se activó 950 veces, sin discrepancias con Python. El comparador aislado superó 708 casos, incluidas cancelaciones extremas y empates, con y sin UBSan. universal.py verificó otras 147 consultas con diferentes tamaños, incluidos los que requieren combinar filas restantes. La demostración se refiere al producto escalar de entradas finitas representadas en FP32, bajo las hipótesis técnicas. No es una certificación universal de toda la IA.

## 3. Barrera y resultado de búsqueda individual

frontera.json auditó otras 63 consultas. Un resumen de proyección y radio no puede excluir aproximadamente el 98,21 % de los perdedores en el modelo de orientaciones libres, incluso conociendo el tercer puesto verdadero. PRUEBA.md demuestra el límite para ese modelo. El resultado numérico es diagnóstico. Las siguientes investigaciones deberían añadir información conjunta de orientación y medir su coste, pues reordenar esas mismas cotas tiene un margen limitado.

Para comparar con una aplicación de geometría distinta, series/trial.py busca las tres ventanas más cercanas por distancia cuadrática, con desempate por menor posición, en potencia.npy de Interacciones IX. Hay dos millones de ventanas históricas de 16 lecturas válidas consecutivas, con desplazamiento uno, y 1.024 consultas posteriores disjuntas del histórico. Se omiten huecos. No se predicen alarmas ni se mide el coste de adquirir el histórico. El árbol divide por la dimensión de mayor rango en la mediana. En cada nodo la distancia a la caja de intervalos es inferior o igual a la distancia a cualquiera de sus puntos. Emparejarla con el índice mínimo del nodo conserva el desempate. Se verifica antes del cálculo que 16 veces el cuadrado de la lectura máxima quepa en int32 y no hay potencias negativas entre los datos válidos. La referencia usa la misma distancia SIMD recorriendo todas las ventanas.

En series/trial.json el árbol visitó 5.730.531 de 2.048.000.000 ventanas posibles y evaluó 1.124.202 cotas. Omitió el 99,72 % de las ventanas y acertó los tres vecinos de cada consulta. La mediana fue de 3.538 ventanas abiertas y el máximo de 52.217. El tiempo fue 0,088 s en consultas y 0,380 s en construcción frente a 1,912 s directos. El factor con construcción es 4,08 para este lote de consultas independientes. Un índice nuevo para una sola solicitud no amortizaría su construcción. No se afirma una cota sublineal de peor caso.

## 4. Dependencias que atraviesan grupos

En dependencias/README.md está el optimizador para soportes binarios expresados como autómatas por capas. Admite restricciones finitas arbitrarias si se proporciona la representación. Con anchura acotada permite certificar el exceso máximo de una política de prefijo sobre todas las entradas sin enumerarlas. El coste sigue siendo exponencial en anchura. En el ensayo sintético de 1.048.576 variables con paridad acumulada, 524.288 consultas son el mínimo para toda entrada. El otro ensayo sintético con prohibiciones locales y paridad muestra que el exceso no siempre se anula.

En dependencias/VENTANAS.md se demuestra el exceso minimax para OR solapados de grupos completos. Además de los 33 controles de caminos, hiper.py contrasta contra todos los órdenes adaptativos en 19 familias irredundantes sobre tres grupos y 48 sobre cuatro, 9.907 entradas. La relación entre hipergrupos puede ser arbitraria. Esta afirmación se limita a ese tipo de observación y objetivo.

Con 2.049.280 registros eléctricos reales e instrumentación simulada, la mejor de las variantes exploratorias necesitó 169.845 lecturas, frente a 171.482 cronológicas y 167.866 del certificado mínimo retrospectivo. Se redujo un 45,27 % el exceso. Hubo cero diferencias al reconstruir las alarmas. Con 512.319 bits de resúmenes y un bit por respuesta se obtienen 682.164 bits sin protocolo ni direcciones. El exceso inevitable en el peor caso compatible con esos resúmenes es 31.896, no el observado de 1.979. La elección entre variantes se hizo sobre el histórico y no constituye una evaluación ciega.

## 5. Qué queda abierto

- Reducir las visitas al índice auxiliar en el caso denso de WeightLab y medir la mejora en una serie nueva.
- Resolver dependencias de gran anchura sin materializar todos los estados. El certificado de prefijo no garantiza el óptimo entre órdenes adaptativos.
- Validar en hardware adicional, medir memoria y energía, y revisar de manera independiente la implementación de intervalos. No se ha comprobado novedad bibliográfica.
