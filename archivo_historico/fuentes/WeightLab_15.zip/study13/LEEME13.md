# WeightLab 13 · Conservación de direcciones

Prueba privada sobre activaciones almacenadas de WeightLab 12. Usamos el candidato sparse de Qwen2.5-7B-Instruct y el checkpoint GPTQ de referencia. Se recuperan las salidas de 28 bloques para las mismas 48 posiciones de calibración y 96 de evaluación. Es una exploración con una muestra ya conocida, cuatro ventanas cortas con vocabulario de entrada restringido y sin validación externa. Solo se vuelve a ejecutar la lectura de estados y la proyección de salida. No se entrenan ni vuelven a cuantizar los 28 bloques.

## Cómo replicar

El directorio raíz contiene el código de WeightLab 12. Ejecutar bash run.sh en un directorio dedicado con espacio suficiente, siguiendo LEEME.md, para regenerar layer0.npz hasta layer27.npz y H0 hasta H18. A continuación ejecutar desde la raíz bash study13/run13.sh. Para comprobar los resultados ya incluidos basta con python study13/check.py y consultar los JSON, los registros y los archivos NPZ. El paquete omite las matrices originales y los estados intermedios voluminosos.

## Métodos y controles

Normalizamos cada estado final por su RMS antes de aplicar la escala aprendida de RMSNorm. El residuo R es la diferencia entre referencia y candidato. Las filas de V son los vectores singulares derechos de R en calibración. La fracción de energía de las primeras k direcciones sobre prueba se calcula como ||R V_kᵀ||² / ||R||², con norma de Frobenius. El cálculo es sin centrar. Una dirección puede corresponder al sesgo medio compartido y no representar el contenido de cada texto.

- oracle suma la proyección del residuo real de prueba. Solo es un diagnóstico porque necesita conocer la respuesta de GPTQ. drop elimina las direcciones del candidato y renormaliza.
- last y multi aprenden a predecir R mediante regresión lineal regularizada con parámetro 0,1. multi concatena estados de los bloques 0, 1, 3, 7, 13, 20 y 27. La corrección se aplica una sola vez al final. Los factores A y Z se guardan en FP16. shuffle permuta los residuos de entrenamiento.
- mean usa el mismo vector medio de referencia de calibración para todos los tokens. center corrige el desplazamiento medio del candidato. blend añade al vector medio una fracción de la fluctuación de multi con renormalización. Estas mezclas son ensayos exploratorios posteriores al primer resultado.
- protect clasifica las columnas de la matriz de salida por el producto de la energía media de activación GPTQ en calibración y el error cuadrático medio de los pesos de salida, muestreados cada 64 filas. Se restauran 144 columnas FP16. random_multi usa 144 columnas al azar. learn limita la corrección a las primeras direcciones de V.
- teacher conserva los estados originales GPTQ y reemplaza solo la matriz de salida. sweep varía el número de columnas conservadas. Es una prueba de la salida aislada. No satisface el presupuesto global de 2,5 bits.
- context permuta las cuatro ventanas de contexto manteniendo las posiciones. Las 24 asignaciones usan las mismas salidas una vez cada una, por lo que las constantes de normalización se cancelan en la comparación de log-verosimilitudes. gain_nats expresa la diferencia media por token entre la asignación correcta y las otras 23. El rango 1 indica la mejor asignación. Este control no demuestra por sí solo generalización.

Los tamaños son estimaciones del formato de WeightLab 12 más los factores y columnas adicionales. La variante protegida contabiliza una copia FP16 completa de cada columna recuperada, además de los códigos originales y los índices. No se entrega un modelo empaquetado. El método reutiliza el vocabulario de salida completo. Un valor bajo de perplejidad es mejor.

## Comprobación adicional del tamaño

residual.py conserva los códigos base de dos bits y aproxima el error de las 768 columnas seleccionadas con un flujo adicional de tres bits por valor y escala FP16 por cada 128 pesos. Ocupa 45.619.200 bytes de datos más 1.536 bytes de índices, en lugar de 233.570.304 bytes de copia FP16. Los índices se regeneran por orden descendente del mismo criterio de calibración. El control de salida aislada mantiene el cuerpo GPTQ, por lo que su tamaño no debe atribuirse al modelo comprimido.

## Resultado

La perplejidad GPTQ es 69,83. Con cuerpo GPTQ, restaurar 768 columnas de la salida baja de 438,48 a 70,72. El cambio agregado es +1,27 % frente a GPTQ. En las cuatro ventanas por separado las variaciones son +2,28 %, +2,41 %, +6,86 % y −6,03 %. La aproximación residual de tres bits da 109,72. No se ha demostrado el objetivo en la red completa. En la red comprimida multi obtiene 11450,73 frente a 36871,95 de base y 7011,07 del control constante. La asignación correcta de contextos queda primera de 24 con multi y vigésima con base. Es una señal exploratoria de información contextual, insuficiente para uso práctico.
