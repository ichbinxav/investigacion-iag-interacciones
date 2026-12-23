# Compensación de error en textos nuevos (Qwen2.5-0.5B-Instruct)

22 de diciembre de 2026. Escrito antes de medir ningún brazo con estos textos.

**Por qué.** El primer examen usó WikiText en inglés, el mismo tipo de texto que calibró nuestros brazos. Aquí se comprueba si la mejora aguanta fuera de él.

**Textos.** Examen: 180 artículos recientes de Wikipedia, 60 por idioma (inglés, español y chino). Control: 90 noticias, 30 por idioma. 512 predicciones por texto. Ya se usaron en la prueba combinada de vocabulario y capas, pero no para diseñar este método.

**Método.** El mismo código firmado de `compensacion/`; solo cambian los textos y la calibración. Capas internas comprimidas; vocabulario, normas y sesgos sin comprimir en todos los brazos. Toda evaluación decodifica desde los bytes.

**Calibración.** `wiki`: las 128 ventanas de WikiText en inglés del primer examen. `tres`: 128 ventanas de 512 fichas de Wikipedia en los tres idiomas, una por artículo, distintas del examen.

| Brazo | Bytes internos | Calibración |
|---|---:|---|
| orig | 715.653.120 | |
| gptq_of, awq_of (4 bits oficiales) | 186.885.120 y 185.902.080 | la suya |
| codec4 (códec actual) | 184.995.840 | wiki |
| compn4 (compensación sin escala) | 184.504.320 | wiki y tres |
| gptq4 (GPTQ propio) | 184.504.320 | wiki y tres |
| compn3 | 139.776.000 | wiki y tres |

**Criterios**, sobre los 180 artículos, con el mismo peso por idioma. Cumple si el intervalo del 95 % del cambio de perplejidad queda entero por debajo de cero; no cumple si queda entero por encima; si lo cruza, no demostrado.
1. **Método:** compn4 frente a gptq4, los dos con `wiki`.
2. **Rival oficial, con nuestra calibración desfavorable:** compn4 con `wiki` frente a gptq_of y frente a awq_of. Deben cumplir las dos.
3. **3 bits contra 4 oficiales:** compn3 con `wiki` frente a gptq_of y awq_of, con un 25 % menos de bytes internos. Deben cumplir las dos.

Todo lo demás es descriptivo: cada idioma, noticias, efecto de la calibración y brazos con `tres`. Los idiomas que empeoren se nombran en la misma frase que el veredicto.

**Estadística.** Cambio = exp(media de diferencias) − 1. 20.000 remuestreos de textos dentro de cada idioma, semilla 7. Sin corrección por multiplicidad.

**No se afirmará** nada sobre otros modelos, el archivo completo, IQ3, llama.cpp, velocidad ni tareas. El método combina piezas publicadas (Hadamard, rejilla y compensación LDL, como QuIP# y QTIP).
