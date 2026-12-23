# Interacciones Cero · 23 de diciembre de 2026

Versión experimental para Claude. El histórico permanece intacto. Ejecutar desde la raíz con Linux, unzip, g++ con OpenMP, Python 3.12, NumPy 2.3.5, SciPy 1.17.0 y scikit-learn 1.8.0.

```sh
bash interacciones_cero/reproducir.sh
```

El script usa los archivos ya presentes en esta rama, compila dos componentes y regenera resultados.json e hibrido.bin. No requiere red. Qwen y el conjunto de datos conservan los avisos originales de los paquetes. Los pesos son para la prueba privada. La aritmética de coma flotante puede variar entre máquinas. Se comprobó una segunda ejecución en directorio limpio con las mismas huellas.

- resultados.json SHA-256 0ef8af15b9096301fa5bf38e9ce525ff77479ee12bbf2e427112ad967bfdef62
- hibrido.bin SHA-256 f913975ba4c2c7bc64ac337cf9006f864655b4c27af400c43a478f7fd059ac21

## Una regla y tres formas de calcularla

Elegir un conjunto S de acciones de coste unitario. Una regla (A,B) exige que si se han tomado todas las acciones de A, se tome al menos una de B. El problema exacto es

    minimizar Σ xᵢ
    sujeto a Σ(i en B) xᵢ − Σ(i en A) xᵢ ≥ 1 − |A|,  xᵢ en {0,1}.

Cada regla excluye una causa concreta de error. Con A vacío se recupera la separación de pares de V. Con A no vacío se incluyen decisiones cuyo efecto depende de las demás, necesarias en WeightLab. Las acciones deben costar lo mismo dentro de cada problema. En WL23 cada sustitución añade exactamente 6.051 bytes.

motor.minimo recibe reglas o una reducción especializada y comprueba la solución. El algoritmo genérico parte del vacío. Ante una regla incumplida, toda extensión factible debe incluir algún elemento de B, porque A ya está incluido. Se prueban las alternativas, se memorizan estados y se suman los mínimos de componentes independientes. El primer conjunto factible de cada rama no se puede abaratar añadiendo elementos. Por inducción el mínimo entre ramas es exacto. En el peor caso el coste de búsqueda es exponencial. No hay entrenamiento del selector.

La igualdad entre el coste y el campo inferior es un control de consistencia. La justificación de la cota inferior procede de la búsqueda, de la reducción demostrada o del segundo optimizador, según el caso. Un adaptador nuevo requiere su propia prueba. No todas las estrategias históricas están implementadas. Las aproximaciones estadísticas, los modelos aprendidos, los experimentos de lenguaje y los objetivos de error positivo no implican exactitud y se dejan en el archivo histórico.

## 1. Imágenes, selección previa y reconstrucción

En los 1.797 dígitos de sklearn, cada par de imágenes distintas exige leer al menos una posición donde difieran. Estas restricciones son necesarias y suficientes para que la clave identifique una única imagen. pix.cpp usa máscaras de 64 bits. Divide las ramas según el primer píxel seleccionado de un conflicto pendiente y descarta pares imposibles. Para cada k de 0 a 5 agotó todas las ramas sin solución. A k=6 se obtuvo una solución. En resultados.json cada fila de busqueda contiene k, nodos, éxito y máscara.

Píxeles con índices desde cero en orden de filas: 3, 4, 11, 44, 45, 60. Se reconstruyeron exactamente los 115.008 valores. La preparación inspecciona el catálogo completo, que debe permanecer disponible como diccionario. Solo la consulta usa seis píxeles. La tarea difiere de conservar el 95 % de covarianza de III. Al construir otro diccionario con las primeras 1.200 imágenes, 592 de las otras 597 carecieron de clave y cinco coincidieron con una clave ya ocupada. Sin garantía de pertenencia, devolver la imagen del diccionario sería inseguro.

## 2. Sensores, decisión secuencial

Se usan potencia.npy y certificado.npz de IX. Por bloque se conocen huecos, número de valores válidos m, suma S y suma de cuadrados Q. Se clasifican minutos con potencia ≥8.000 W. El coste cuenta revelaciones individuales posteriores a esos resúmenes. Producirlos puede exigir leer la serie entera en origen.

Los valores extremos reales compatibles son (S ± √((m−1)(mQ−S²)))/m. Se usan comparaciones enteras de IX. Si el intervalo decide todas las etiquetas, no se consulta nada. En caso contrario, para m≥2 hay alguna realización con valores en ambos lados del umbral. Si la media está por debajo, maximizar una coordenada basta. En el otro caso minimizar una basta. Por simetría cualquier par de posiciones omitidas puede intercambiar esos dos valores. Cada par exige una lectura en el plan fijo. La cobertura mínima del grafo completo es m−1, y la suma da el valor restante. Esto presupone valores reales libres con esos momentos, sin restricciones extra.

Aplicado a los 1.927 bloques ambiguos, el plan fijo mínimo suma 26.974 lecturas. Tras cada consulta se actualizan los momentos y se para en cuanto la salida es forzosa. Resultaron 9.666 lecturas, 367 positivos y cero discrepancias sobre 2.049.280 minutos válidos. El comparador shortest de IX usa el bloque entero a posteriori y obtiene 4.971 testigos. La diferencia de 4.695 lecturas no es una prueba de que exista un orden previo que la elimine.

## 3. WeightLab 23, compresión condicionada a la salida

Para cada una de 1.024 filas de 3.584 pesos se elige entre la fila cuantizada conjunta de WL23 y la fila original BF16. Se exige conservar el índice de máximo logit dentro de estas filas en cada uno de los 504 estados históricos, con empate a favor del índice menor. Para cada ganador BF16 y cada rival se prueban los estados 00, 01 y 10. El estado 11 es correcto por definición. Si una combinación falla, las filas BF16 de esa combinación forman A y las cuantizadas forman B. Así se excluye exactamente esa combinación. El sistema equivale a conservar todos los ganadores.

El buscador y HiGHS con brecha cero coincidieron en 140 filas BF16. Las otras 884 conservan el código WL23. Se volvió a leer el binario y a calcular los ganadores. Las discrepancias bajaron de 175 a 0. IC01 almacena 4 bytes de firma, 2.688 de escalas, 128 de máscara y filas de 1.117 o 7.168 bytes. Ocupa 1.993.768 bytes frente a 7.340.032 BF16 y 1.146.512 del WL23 anterior. El formato presupone dimensiones fijas y el decodificador de WL23. No se midió velocidad. El mínimo se refiere exclusivamente a estas dos representaciones por fila.

El selector necesita las salidas de referencia para construir las restricciones. Al resolver solo para los primeros 252 estados, bastaron 77 filas, pero aparecieron 72 discrepancias en los otros 252. Es una partición interna de datos históricos. No se conserva necesariamente cada logit, la perplejidad, el token ganador del vocabulario completo ni la respuesta del modelo en texto nuevo.

## Controles y alcance matemático

Se contrastaron 100 problemas pequeños de cuantización con búsqueda exhaustiva hasta el primer tamaño factible, 510 cadenas binarias de VII con inversión de signos y siete tamaños de catálogo y cobertura de pares con el solucionador genérico. Se incluyen controles básicos de la cobertura múltiple de V, la banda de XI y el refuerzo de XXXVIII/XLIV. En XI el original exige r>0. Para r=0 se añadió un representante del máximo negativo y del mínimo positivo si ambas clases existen. El refuerzo supone una transcripción concordante. La recuperación de discrepancias no forma parte de este módulo.

El mínimo retrospectivo no siempre se alcanza en línea. En OR de dos bits, consultar primero el cero y luego el uno requiere dos consultas. Conocer de antemano la posición del uno permite certificar el mismo resultado con una. Cualquier primera elección fija encuentra este caso en alguna entrada. La garantía depende de la información disponible cuando se elige.
