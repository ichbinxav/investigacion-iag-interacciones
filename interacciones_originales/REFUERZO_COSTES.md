# Interacciones XXXVIII: refuerzo mínimo con costes distintos

## Fase del proyecto

El proyecto original ya tiene adquisición OR sobre intervalos, un certificado retrospectivo para lecturas exactas (XXXV), aprendizaje de política (XXXVII), y una forma de reforzar una transcripción para tolerar hasta `f` respuestas falsas (XXXVIII). La prueba de XXXVIII minimiza el **número** de consultas adicionales si todas cuestan lo mismo. Los ahorros de esas versiones se midieron en consultas simuladas; no hay coste físico ni validación de sensores en producción.

Esta entrega extiende solo la parte de **refuerzo residual** a costes no negativos y variables por intervalo. No cambia la política inicial ni la gestión de discrepancias.

## Fórmula

Para cada bit `i`, sea `c_i` el número de testigos ya adquiridos: pruebas negativas que cubren un cero, o pruebas positivas que aíslan un uno. Demanda `d_i = max(0, f+1-c_i)`. Es necesario reforzar cada bit `d_i` veces para distinguir el candidato de otro vector que difiere solo en ese bit incluso con hasta `f` respuestas falsas. La suficiencia para todas las alternativas es la de XXXVIII.

Para cada consulta permitida `J`, definimos `A_{iJ}=1` si `J` es negativa y cubre el cero `i`, o si es positiva y `i` es su único uno. El nuevo problema es

`min sum_J coste(J) z_J`, sujeto a `sum_J A_{iJ} z_J >= d_i` para todo `i`, `z_J` entero no negativo.

**Proposición.** La relajación `z_J >= 0` tiene un óptimo entero. En una racha de ceros, cada columna cubre un intervalo consecutivo de filas; una consulta positiva aísla un único uno y su columna tiene un único 1. Ordenando por posición las filas de cada racha, la matriz tiene la propiedad de unos consecutivos en cada columna; es totalmente unimodular. Con demanda entera, el poliedro de cobertura tiene vértices enteros. La solución de programación lineal da por tanto el mínimo exacto de coste de las consultas adicionales concordantes. Con coste unitario coincide con el voraz de XXXVIII.

**Advertencia:** la prueba requiere que todas las consultas permitidas sean OR de intervalos contiguos y que el vector candidato y el registro estén ya disponibles y sean concordantes. Con una discrepancia real hay que usar la recuperación prevista en XXXVIII. Si las acciones disponibles tienen costes que dependen del estado o efectos sobre varios sensores, no se puede invocar esta matriz sin revisar su estructura.

## Prueba computacional

`python3 interacciones_originales/refuerzo_costes.py` (SciPy y NumPy) imprimió `OK: 482 instancias, LP integral = optimización entera`. Recorre todos los vectores de longitud 1 a 6 y anchos 1 a 4, genera transcripciones concordantes y presupuestos `f` de 0 a 2, compara la relajación LP con un optimizador entero independiente y con el algoritmo voraz para coste unitario. Es una comprobación finita, no la prueba de integralidad.

Un ejemplo del motivo para ampliar XXXVIII: en `0000`, ancho 3 y demanda unitaria, si `[0,3)` cuesta 10 y `[0,2)` y `[2,4)` cuestan 1 cada una, el voraz que elige el intervalo más largo empieza gastando 10; dos intervalos cortos cubren todo por 2. El LP elige estos últimos.

## Qué hacer a continuación

1. Medir costes por intervalo en una aplicación concreta y comprobar si hay economías por agrupar. Sin esa medición solo se ha optimizado un coste supuesto.
2. Integrar el nuevo refuerzo tras el decodificador de XXXVIII; comparar coste total (descubrimiento + refuerzo + recuperación) con duplicar, triplicar y con un plan fijo, sobre flujos reservados.
3. Ensayar avería persistente y causa común con un modelo de fallos explícito: el presupuesto de `f` respuestas falsas por bloque no cubre automáticamente un banco averiado indefinidamente.
4. Optimizar también el árbol inicial y el coste esperado, sin usar el vector futuro. El LP retrospectivo es una cota y una reparación óptima **una vez conocido el candidato**, no una política online.

La integralidad de matrices de intervalos es un hecho matemático conocido. No se reivindica novedad sin revisión de antecedentes.
