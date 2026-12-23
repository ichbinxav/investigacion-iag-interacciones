# Criterio escrito antes de medir (23-12-2026)

**No se repite** `../recalculo` (cambian filas sueltas). Aquí cambia poco a poco la entrada entera y se decide si la respuesta vieja sigue valiendo.

**Caso.** Clase del prototipo más cercano: 1.000 dígitos reales de scikit-learn (64 píxeles). La entrada va en línea recta de un dígito real a otro en S pasos (S = 5, 20, 80), con ruido 0 o 0,3 por píxel. Dígitos reales, movimiento simulado. Ajuste: 200 imágenes; examen: otras 597; 2 semillas de examen.

**Coste.** Una distancia = 64; una comparación = 1; ordenar = n·log2(n). Se cobra la comprobación. No es tiempo ni energía.

**Métodos** (parámetros ajustados por condición, solo con ajuste): rehacer; margen con la última ancla y rehacer; varias anclas con regla cruzada y rehacer; búsqueda podada por desigualdad triangular (RIVAL); poda + margen de 1 ancla (RIVAL); PROPUESTA: poda + margen de K anclas.

**Éxito.**
1. Cero respuestas distintas de rehacer.
2. Con S = 80 y ruido 0, la propuesta cuesta como mucho el 50 % que la poda sola, en las 2 semillas.
3. Allí mismo, como mucho el 90 % que poda + 1 ancla. Si no, guardar varias anclas no aporta.
4. Comprobación del teorema 2 (una dimensión) y de la regla cruzada: cero violaciones.
