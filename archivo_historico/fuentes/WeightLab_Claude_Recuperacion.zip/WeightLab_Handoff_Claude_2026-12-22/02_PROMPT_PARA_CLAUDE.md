# Para copiar en Claude

Continúa WeightLab desde esta carpeta. Lee el handoff completo, el índice de archivos y el último paquete WL27. Trabaja sobre una copia y conserva los originales. Empieza verificando los archivos, comprobando la reproducción de las métricas y recuperando los estados finales de los modelos.

El primer candidato es la salida de WeightLab que reduce aproximadamente un 13 % los bytes de pesos de Qwen GPTQ con +0,72 % de PPL y todos los aciertos preservados en 144 predicciones históricas. Congela ese archivo y replícalo en textos nuevos antes de retocar el algoritmo. Calcula aciertos ganados y perdidos por ejemplo, pérdida, perplejidad, tamaño físico y memoria residente. Después compara con GPTQ, AWQ y el mejor IQ3 viable para el mismo Qwen a un presupuesto comparable. Ejecuta QTIP solo bajo un protocolo comparable. Registra cada resultado y cada bloqueo.

La segunda rama busca 3 bits físicos en el modelo completo con menos de un 2 % de aumento de PPL respecto a un control competitivo de 4 bits. La versión de 2,971 bits hoy tiene 102,49 de PPL frente a 76,89 de GPTQ en el banco histórico. Optimiza la calidad final mediante ablaciones de los mejores mecanismos. Conserva un control de igual tamaño y verifica la lectura de los pesos exportados. Mantén 2,5 bits como objetivo de investigación.

Usa los recursos locales disponibles. Leonardo es histórico en este traspaso. Antes de programar trabajos allí comprueba que el acceso vuelve a funcionar y que disponemos de autorización para ese lanzamiento. En el primer informe indica qué recuperaste, qué pudiste repetir, qué cifras obtuviste y qué experimento continúa. Mantén separado el cómputo de pesos de los ahorros de tokens, caché y contexto de Interacciones AI.
