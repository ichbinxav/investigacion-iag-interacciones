# WeightLab 15 · Información predictiva en Qwen2.5 7B Instruct

## Alcance

Se vuelve a ejecutar el cuerpo GPTQ oficial y una recompresión mixta sparse de WeightLab 12, ambos con los 28 bloques. Se comparan cinco lecturas alternativas de las mismas activaciones comprimidas en la salida. No hay cinco recuantizaciones del cuerpo. La referencia usa el checkpoint Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4 con tablas de vocabulario FP16. Los cuatro bits nominales de las proyecciones equivalen a 5,86 bits efectivos si se cuentan los demás tensores. El cálculo usa FP32 y el lector local. La referencia no es una comparación exhaustiva entre motores.

Los 48 objetivos de ajuste de WeightLab 14 forman el diccionario. Las otras 192 predicciones anteriores se usan para elegir temperatura por cercanía a GPTQ. En cada fila se toma la primera subsecuencia de 24 entradas consecutivas menores de 24576 y se conserva la siguiente etiqueta. Las últimas seis filas elegibles, 144 predicciones, se reservan para la prueba. Se incluye una séptima fila anterior para verificar que cada bloque reproduce los estados guardados y se excluye de las métricas. Se leen solo los embeddings necesarios y se puntúan las 152064 clases de salida. Es una muestra pequeña, sesgada por vocabulario, del mismo corpus utilizado en ensayos anteriores. No se presupone que los textos sean inéditos para el modelo o para todo el proyecto.

## Cómo funciona

1. En cada capa se toma el estado comprimido después de la corrección sparse. Se normaliza por su norma y se guarda una clave FP16 por posición de calibración. La matriz de similitudes es la suma ponderada de productos escalares de las 28 capas. Una regresión con intercepto y penalización 0,12 aprende la combinación de las 48 referencias que corresponde a una nueva entrada.
2. V.npy almacena 48 estados GPTQ tras la normalización final, en FP16. Los candidatos producen una combinación de esos estados y aplican la matriz de salida comprimida a dos bits. La dimensión de este espacio restringe mucho la capacidad predictiva. No se necesita GPTQ en inferencia para las ramas comprimidas.
3. multi usa coeficientes identidad. fisher ajusta cada fila con la covarianza de los logits del diccionario bajo la distribución del profesor, una aproximación cuadrática local de la divergencia KL con regularización 0,5. kl ajusta directamente los 48 × 48 coeficientes minimizando KL en las 152064 clases con regularización hacia identidad y L-BFGS-B limitado a 14 iteraciones. Llegó al límite sin convergencia certificada. margin intenta preservar las siete diferencias entre la clase líder de GPTQ y las siete siguientes. sensitivity reutiliza los coeficientes KL y pondera capas mediante la alineación de las matrices de similitud centradas con la similitud entre raíces de probabilidades GPTQ. Este último mecanismo ajusta el peso de lectura y mantiene fija la asignación de bits del cuerpo.
4. La escala de logits por método se selecciona entre 0,25 y 1,50 por pasos de 0,25 minimizando entropía cruzada con GPTQ en las ventanas anteriores. sensitivity obtuvo el mínimo de validación. La prueba se informa para todos. WL14 corresponde a la lectura previa de siete capas. controls.json informa de la media fija del diccionario por variante a la misma temperatura, sin información contextual.
5. Se registra perplejidad como exp de la pérdida media y KL en nats por posición en sentido GPTQ hacia candidato. correct cuenta los aciertos de primera opción y match las coincidencias con la primera opción del profesor. gain es la ganancia en nats por token al asociar correctamente las seis ventanas respecto del promedio de las otras 719 asignaciones. Los denominadores de softmax se cancelan al permutar los contextos. Es una prueba exploratoria.

## Archivos

Consultar results.json, controls.json, controls.log, fit.log y summary.txt. scores15.npz incluye pérdidas por posición, predicciones, KL y puntajes cruzados. El presupuesto incluye la estimación conservadora de la rama sparse, ambas tablas de vocabulario completas, claves FP16, los cinco conjuntos de coeficientes, escalas y V. Se cuenta el tamaño de las matrices nuevas serializadas. El modelo completo comprimido no se ha materializado en un único fichero. No es una medición de memoria de trabajo.

Para revisar las métricas con NumPy desde la raíz ejecutar python study15/summary.py. Para regenerar los ensayos desde cero, usar Linux, g++, OpenMP, NumPy, SciPy, curl y conexión a Hugging Face. Ejecutar bash run.sh, bash study14/replay14.sh y bash study15/run15.sh en un directorio dedicado con espacio para cachés y las descargas indicadas en los LEEME anteriores. Los 29 intervalos GPTQ de la nueva ejecución se contrastan con download.log. El archivo excluye el modelo original, los logits de desarrollo y los estados intermedios de gran tamaño. La ejecución de evaluación comparte los estados del cuerpo entre variantes y las viejas claves para el entrenamiento. Las pruebas se calcularon con los scripts del paquete, en parte simultáneamente.

## Antecedentes

- BiLD compara diferencias de logits entre candidatos destacados https://arxiv.org/abs/2406.13555
- SoftWater estudia cuantización bajo distorsión KL https://arxiv.org/abs/2608.12026
- Solicitud estadounidense sobre destilación y cuantización https://patents.google.com/patent/US20260087370A1/en
- Solicitud sobre compensación del error de cuantización https://patents.google.com/patent/US20260044735A1/en

Búsqueda preliminar. No se ha establecido que la combinación exacta esté publicada ni que sea patentable.

## Resultado y decisión

sensitivity gana en validación y en prueba. Su perplejidad es 1543,50 a 2,45053 bits estimados, frente a 4064,96 de WL14 y 42,65 de GPTQ. Mejora las seis ventanas sobre WL14. Acertó 7 de 144 objetivos, frente a 45 de GPTQ. El control fijo con la misma escala obtuvo 2846,58 y 6 aciertos. La KL desde GPTQ pasa de 5,423 a 4,244 nats con respecto a WL14. La ventaja de contexto cae de 1,145 a 0,759 nats, por lo que la mejora de perplejidad no demuestra una mejora general de la comprensión. Se incumple el umbral de 43,5054. No procede afirmar que se haya resuelto el problema ni recomendar una patente con este resultado.
