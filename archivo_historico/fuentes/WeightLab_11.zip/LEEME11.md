# WeightLab 11 | Experimento privado

## Qwen2.5 1,5B

En Linux AVX2 con g++, NumPy y SciPy, usar OPENBLAS_NUM_THREADS=2 y OMP_NUM_THREADS=2. Para revisar resultados basta con python stats11.py. Las métricas se calculan sobre la pérdida media en nats, exponenciada tras agregar ventanas iguales. Comparación emparejada por ventana con remuestreo descriptivo, sin corregir la exploración previa.

Para regenerar el experimento colocar fit.e8 de WeightLab 7 en esta carpeta (SHA256 aecf7cfbceb0e425818727e5b117e06a8fb78f9dd7203d6c4c3914327ff728c6). Ejecutar por orden cache11.py, lab11.py y extra11.py. La base incluye q_trust.npz de WeightLab 9. Se reutilizan las activaciones exactas tras 24 bloques congelados y se optimizan correcciones después de los cuatro últimos. Calibración con 4 ventanas de 64 predicciones y validación con otras dos de 64. La prueba inicial reutiliza las ventanas 0,3,...,21 de test7.npy y la ampliación las restantes, de 128 predicciones cada una. La referencia de 3,979 bits procede de ref_score.json del experimento anterior. No se regeneró ese modelo. Los datos se han usado en el programa WeightLab, sin garantía de independencia externa.

Las direcciones se extraen de una descomposición singular aleatoria del gradiente normalizado. J tiene cuatro filas, una por ventana de calibración. Para w se resuelve (F + lambda I)w = -media(J), con F = JᵀJ/4 y lambda igual a la media de la diagonal. Se normaliza w a norma 0,055. Es una aproximación de curvatura de rango máximo cuatro antes de regularizar. No se calcula la Hessiana exacta.

- diag usa la diagonal como control adicional.
- fisher usa los términos cruzados entre todas las direcciones.
- budget asigna las 104 componentes de mayor magnitud sin fijar el número por bloque. Reparte bytes de corrección, manteniendo fijos los códigos de base.
- pair limita los términos cruzados a pares de bloques consecutivos. Se ajustan juntos los residuos en FP16, sin recuantizar los pesos.
- shared utiliza una base de salida común de dimensión 40.
- iter recalcula el gradiente después de pair y combina las primeras 13 direcciones de cada paso por bloque. Es una sola actualización adicional.

La selección de la mejor variante nueva se hace por validación. El tamaño suma fit.e8, q_trust.npz y el NPZ adicional completo de la variante seleccionada. No hace falta almacenar los demás archivos de entrenamiento para inferencia. Las cachés y el consumo de RAM de ejecución quedan fuera.

## Qwen2.5 7B

Ejecutar python fetch11.py, python local7.py y, tras compilar con la orden de la primera línea de gptq.cpp, python compare7.py. Requiere acceso a Hugging Face. fetch11.log contiene hashes e intervalos. Los pesos originales se omiten.

Se miden las cuatro proyecciones de atención por bloque en los bloques 0 y 1 por separado. Ambos reciben embeddings normalizados de los primeros 8192 identificadores disponibles, filtrando cada secuencia a 48 tokens. El bloque 1 recibe entradas sustitutivas, sin atravesar el bloque 0. No se calcula perplejidad de 7B. Error relativo = norma de Frobenius de la diferencia respecto a BF16 dividida por la norma de la salida BF16 antes del residual. Las operaciones se hacen en FP32. Local7 usa las primeras ocho ventanas. Compare7 calibra GPTQ con las ocho siguientes y evalúa las ocho últimas. Las tasas se refieren solo a las matrices Q,K,V,O. Para E8 se incluyen escalas, flujo rANS y una reserva de 16 bytes por fragmento de 256 filas. GPTQ local usa grupos de 128, escala FP16 y cero de cuatro bits con empaquetado teórico. La variante mixta fija objetivos de 3,88 bits para K,V y 2,28 para Q,O. La comparación no cubre toda la arquitectura ni el rendimiento de motores de inferencia.

En esta ejecución el cálculo GPTQ del bloque 1 se completó de forma aislada con finish7.py tras agotar la memoria al ejecutar dos experimentos simultáneos. mixed7.py ensaya adicionalmente GPTQ con K,V a 4 bits y Q,O a 2. La tabla compare7.json usa como clave el número de bloque concatenado con el método.

## Antecedentes para revisión

- https://arxiv.org/abs/1905.03696 (HAWQ)
- https://arxiv.org/abs/2311.12023 (LQ-LoRA)
- https://arxiv.org/abs/2603.25385 (GlowQ)
- https://arxiv.org/abs/2210.17323 (GPTQ)
- https://patents.google.com/patent/CN122414276A/en (solicitud publicada con compensación de bajo rango)
- https://www.epo.org/en/news-events/in-focus/digital-innovations/patentability-digital-inventions

La búsqueda es preliminar. Queda sin establecer la novedad de la selección de direcciones por pares con dos pasos bajo presupuesto de bytes. No hay un dictamen de patentabilidad ni un análisis de libertad de operación.
