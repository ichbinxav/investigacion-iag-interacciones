# Procedencia de los textos

El corpus es [WikiText‑2 raw](https://huggingface.co/datasets/Salesforce/wikitext). Se conservaron identificadores de fragmentos para repetir la evaluación. La muestra es de prosa inglesa. Una misma posición se puntúa de forma condicional con el prefijo izquierdo de su ventana y nunca con el contexto anterior a ella.

| Archivo | Selección original | Uso previsto |
|---|---|---|
| cal7.npy | Seis posiciones equiespaciadas a partir del token 300 de los primeros 150.000 caracteres de validación. Generador de WL7 en big/refit7.py | 768 entradas de ajuste |
| test7.npy | 24 posiciones equiespaciadas desde el token 8.000 de los primeros 350.000 caracteres de prueba. Generador de WL7 en big/score7.py | Primeras ocho ventanas, 1.024 predicciones. Las otras 16 quedan para exploración |
| extra.npy | Desde el carácter 500.000 de prueba, una ventana por segmento entre 16, evitando segmentos de 24 tokens compartidos con otros lotes. Generador de WL9 en extra9.py | Exploración, 2.048 predicciones |


En Órbitas 11 se toman las seis filas de calibración y las primeras ocho filas de cada conjunto de evaluación. Cada fila tiene 129 identificadores, 128 entradas y 128 objetivos desplazados. Se usan todas las filas así seleccionadas, también las que contienen tokens poco frecuentes. El cálculo de coincidencias de secuencias contiguas de validate11.py se hace sobre las matrices completas de origen. El hecho de que no haya ventanas idénticas no excluye fugas semánticas ni solapamiento con el preentrenamiento.

El lote principal y el adicional ya se usaron en Órbitas 10. En la rama paralela también se reutilizaron algunos fragmentos. En el lote principal coinciden 96 posiciones objetivo con una prueba de contexto más corto de WeightLab 12. Por ello la evaluación sigue siendo exploratoria. El rango de tamaños y la regla de compromiso se fijaron antes de medir las pérdidas de estos candidatos. La selección de la extensión depende de la prueba principal. La extensión no es un conjunto externo nuevo.
