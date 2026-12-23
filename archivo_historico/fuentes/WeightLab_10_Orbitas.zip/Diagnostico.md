# Cuestiones resueltas y pendientes

## Qué cambia respecto a los ensayos previos

| Prueba | Modelo y alcance | Qué puede compararse |
|---|---|---|
| Órbitas 9 | Base 0.5B y 1.5B completos, una matriz del segundo bloque del 7B base | Evidencia previa de que el coste local no ordena la perplejidad. No es un control de 7B Instruct. |
| WeightLab 12, otra rama | Instruct 7B completo, 96 predicciones, selección por vocabulario | Control histórico del lector GPTQ. Sus perplejidades no se pueden dividir por las de nuestras ventanas largas. |
| WeightLab 13, otra rama | Mismas posiciones y estados de WeightLab 12 | El +1,27 % se obtuvo al cambiar únicamente la salida y conservar el cuerpo GPTQ. No acredita 2,5 bits en la red completa. |
| WeightLab 14, otra rama | Instruct 7B, cuatro fragmentos adicionales de 24 predicciones | Ajusta direcciones durante el recorrido desde una cuantización escalar. Las cuatro ventanas nuevas están en las filas 9, 11, 12 y 13 de test7, fuera de las ocho principales. |
| Órbitas 10 | Instruct 7B, 28 bloques, 196 proyecciones y dos tablas de vocabulario completas | Contraste emparejado entre compensación acumulada, incremental y desactivada. Segundo control GPTQ con idéntico vocabulario E8. |

Las ventanas adicionales de esta rama se evalúan sin usar los logits del profesor en inferencia del candidato. Las activaciones del profesor son necesarias durante la compresión y el cálculo de las métricas de referencia. Se distinguen dos mecanismos que suelen confundirse. La corrección de un error puede acertar en promedio cuando el modelo original produce la activación de entrada, pero fallar si la entrada ya contiene errores. Aquí el ajuste recibe la trayectoria anterior de su propio modelo. También se distingue la cancelación que ocurriría de forma natural sin corregir de la inducida por el corrector.

## Registros y controles

- El nombre GPTQ se usa para la implementación original de la familia Qwen descomprimida por un lector local. El lector desempaqueta los códigos con signo implícito. Se comprueba cada grupo, se aplica la escala y se multiplica en FP32. Pueden existir diferencias con un motor de producción en precisión reducida. La matriz de salida del 7B tiene pesos propios.
- Las ventanas compartidas proceden de WikiText-2 raw. No se formatean como chat. La PPL no acredita capacidad conversacional, programación o razonamiento. Las ventanas se separaron de la calibración y no se filtraron según vocabulario ni calidad de la respuesta. Hubo reutilización histórica entre proyectos. El segundo conjunto es una réplica interna del mismo corpus.
- Los 96 identificadores objetivo de la rama paralela aparecen como subfragmentos del primer ensayo. En la repetición histórica el historial empieza desde cero al inicio de cada subfragmento, mientras que en la evaluación larga se conserva su prefijo de contexto. Se han calculado además los agregados sin esas posiciones y excluyendo las cuatro ventanas que las contienen.
- Las muestras usan el tokenizador de la familia Qwen. El archivo JSON descargado de Instruct y el de Órbitas 9 tienen huellas binarias distintas pero cargan el mismo objeto JSON, incluido el vocabulario, las fusiones y los tokens adicionales.
- El control de presupuesto de cuatro bits usa exactamente los códigos y las escalas del cuerpo GPTQ. Se comprobaron los ceros y los índices de grupo constantes. Se serializa cada matriz por separado con dos dimensiones de cuatro bytes, los códigos de 4 bits y las escalas FP16 por 128 valores. Se calculan las puntuaciones leyendo esos bytes. Se guardan longitud y huella de cada fragmento. El flujo completo del control se puede regenerar, sin conservar una copia monolítica.
- Las cifras de disco suman las longitudes de los archivos del modelo individual. Incluyen el formato, la configuración, el tokenizador, los sesgos, las normas, rANS, permutaciones, escalas y factores aplicables. No incluyen el programa lector compartido, registros, alternativas de investigación ni empaquetado para transporte. El manifiesto informa por separado del total de las variantes con pesos compartidos. El modelo no debería desplegarse cargando todo ese directorio.

## Cómo se distribuye el presupuesto

Cada matriz se ordena por importancia de los canales de entrada. Si $s_j$ es el segundo momento de las entradas del profesor en calibración, y $p_j$ la media cuadrática de los pesos de un canal, el indicador utilizado es $\sqrt{(0,75s_j+0,25\bar s)p_j}$. Se agrupan 512 canales contiguos después de permutar y se reparte el presupuesto por el logaritmo base dos de la importancia cuadrática media del grupo. Se limita la tasa entre 1,65 y 5,7. No se pretende demostrar que este indicador sea óptimo.

El objetivo medio es 3 bits en atención, 2,23 en las matrices de expansión y puerta y 2,43 en la proyección de retorno del MLP, con 0,29 bits adicionales para el MLP de ambos extremos. La entrada y la salida se codifican con objetivos de 2,45 y 3,45 bits. Las tasas son consignas y los tamaños publicados proceden de la codificación real.

Para cada grupo se regulariza la matriz de segundos momentos con 0,24 veces la diagonal media, o 0,65 en la proyección de retorno. Una factorización triangular propaga las discrepancias anteriores dentro del grupo. Se aproxima cada vector de ocho pesos con un punto de E8 y se codifican sus índices mediante rANS. La tasa final se verifica después de codificar. La anterioridad de E8, la codificación entrópica, la regularización y la asignación de tasa se reconoce explícitamente. Ninguna de esas técnicas se reivindica como invención del proyecto.

## Límites operativos

El prototipo ejecuta la red capa a capa. Materializa matrices FP32 transitorias. No hay un kernel CUDA fusionado, aceleración demostrada, medición de julios ni estimación comercial de coste por token. Un archivo pequeño no implica que la inferencia quepa en esa misma memoria. No se ha afinado el transformer completo ni se han utilizado etiquetas de prueba para elegir pesos del modelo. Los certificados emplean las etiquetas de prueba solo como diagnóstico posterior.

La primera ejecución sufrió presión de memoria y se retomó con los estados guardados. Se separó la preparación de las matrices del producto de las ramas y se procesó la activación del MLP por filas. Se conserva el registro de las rutas empleadas. Los productos de coma flotante pueden diferir en sus últimos bits al modificar el tamaño del lote o la biblioteca.

### Cálculo en coma flotante

La identidad del producto escalar es algebraica. En la ejecución, se calcula primero el vector corrector en FP32, se suma en FP32 y se restan los estados. Si la actualización es pequeña frente al estado, la suma redondeada difiere de una suma exacta. Tres de las 1.176 comparaciones bloque × ventana × variante superaron la tolerancia de diagnóstico inicial de tres partes por millón. El residuo relativo máximo fue de 4,234 partes por millón redondeado hacia arriba. Se conserva la desviación agregada fp32_delta en blocks.csv y se verifica el límite de diez partes por millón en la comprobación de regresión. Ninguna métrica, factor o umbral de perplejidad se corrigió por ello.
