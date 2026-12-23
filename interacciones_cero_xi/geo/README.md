# Control geométrico del primer estado

Desde esta carpeta, con entorno y datos de IX y variable IC03 apuntando al archivo reconstruido mediante ruta absoluta, ejecutar OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B filtro.py /ruta/absoluta/WL7.

Se usan los primeros 16 tokens de cada uno de los 63 prefijos históricos, sin realimentación. El control es una simulación independiente. No integra la ruta acelerada ni mide tiempos. Los códigos de 3 y 4 bits son niveles conceptuales. NumPy los almacena en int8 y los expande para el producto. Las cotas de cada consulta son independientes aunque se calculan juntas.

Sea c la media de filas de W y u el vector compartido de IC03 normalizado. Escribir Wᵢ = c + sᵢu + Eᵢ con Eᵢ ortogonal a u. Para h = x·u e Y = x − hu, cuantizar Eᵢ a Qᵢ con paso 0,59 o 0,34 veces la norma de Eᵢ dividida por √512, según se usen 3 o 4 bits respectivamente. Los niveles son semienteros simétricos recortados al intervalo del código. No se optimizaron las escalas contra los prefijos.

Cauchy da en aritmética real

    Wᵢ·x ≤ c·x + sᵢh + Qᵢ·Y + ‖Eᵢ−Qᵢ‖ ‖Y‖.

Con 64 semillas y corte fijo, initial_pruned cuenta los techos estrictamente inferiores a la tercera mejor semilla. Con corte actualizado cada 1.024 filas, adaptive_pruned cuenta las filas para las que se evita calcular directamente Wᵢ·x. Se incluyen las semillas entre las filas consultadas. Los extremos de filas consultadas por consulta se indican con adaptive_min y adaptive_max. Se comprobaron todos los techos con un margen numérico de 1e-7 y los tres primeros índices contra FP64. No se da garantía formal del redondeo.

El control sigue leyendo el filtro auxiliar en todas las filas. El ahorro de productos completos no mide ahorro de bytes físicos o de tiempo. No comparar estos porcentajes directamente con el número de barridos de IX o X.
