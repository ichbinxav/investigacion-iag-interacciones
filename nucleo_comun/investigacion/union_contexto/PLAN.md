# Plan fijado antes de medir (23-12-2026)
Solo la mitad de desarrollo (1.573 preguntas). La de examen ni se abre para esto. Nada se confirma: es una medida con validación cruzada.

Diseño 3 x 2 para separar causas. Información permitida para decidir:
- R0 estricta: pregunta, los diez títulos, sus longitudes y el texto de lo YA leído. idf solo de las preguntas de entrenamiento.
- R1 índice: R0 + puntuación BM25 de cada documento sin leer (sale de su texto).
- R2 todo: R1 + propuesta del selector histórico y citas entre documentos sin leer.
Orden: `enlace` (el del adaptador; usa BM25) o `aprendido` (mayor probabilidad de hacer falta / tokens).
Parada: para si la probabilidad estimada de que falte evidencia es <= umbral. Y parada de oráculo, para separar orden y parada.
4 grupos externos; dentro, 2 internos para que la parada aprenda con probabilidades de fuera. Un solo modelo y ajuste (árboles potenciados, 100 vueltas, 8 hojas), sin buscar otros.
Riesgo 2 %, confianza 95 %: el umbral se elige en media mitad y se mide en la otra, 200 repartos. Los rivales (enlace con umbral) igual. Principal: R0 aprendido frente a enlace con umbral.
