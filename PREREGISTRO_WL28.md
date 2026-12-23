# WeightLab 28 · Bits según la frecuencia de uso

> **Sustituido para la capa de salida** por `PREREGISTRO_WL28_SALIDA.md`, congelado el 22 de diciembre de 2026.

Borrador del 22 de diciembre de 2026. Independiente de WeightLab 27: no cambia nada de esa prueba. Se congela con hash antes de medir.

## De dónde sale

En Qwen 0,5B, con la tabla en 53,2 MB, el daño bajó de +14,63 % a +1,08 % solo por dar más bits a las filas frecuentes. Pero calibración y prueba eran del mismo corpus en inglés.

## Pregunta

¿Se puede conservar algo cercano a la calidad de 5 bits con 3 bits de media, **sin penalizar otros idiomas**?

## Fase 1 · Qwen 0,5B, varios idiomas

| Brazo | Bits de media |
|---|---:|
| Uniforme | 3 |
| Protección por frecuencia, calibrada en inglés | 3 |
| Protección por frecuencia, calibrada en varios idiomas | 3 |
| Protección por sensibilidad, calibrada en varios idiomas | 3 |
| Frecuencia más un mínimo garantizado para las filas de bytes partidos (sección 30 de la auditoría) | 3 |
| Uniforme | 5 |

Todos los brazos de 3 bits ocupan **los mismos bytes, contando escalas y el índice que indica la precisión de cada fila**.

**Calibración:** documentos distintos de los de prueba, sin compartir artículo.
**Prueba:** textos nuevos en inglés, español y francés como medida principal; chino, coreano, árabe e hindi como seguridad. Se informa aparte de nombres propios, números y tokens que no aparecieron en la calibración.

La tabla del 0,5B es a la vez entrada y salida, así que esta fase no dice cuál de las dos sufre.

## Fase 2 · Qwen 7B, solo si pasa la fase 1

Mismos brazos sobre el cuerpo GPTQ, en este orden: solo salida, solo entrada, las dos juntas. La configuración de la fase 1 se lleva sin reajustar.

## Criterios

| Resultado | Condición |
|---|---|
| **Funciona** | En inglés, español y francés, el límite superior del 95 % de la diferencia frente a 5 bits uniformes queda por debajo de +1 % de perplejidad |
| **No daña** | En ningún idioma de seguridad es peor que 3 bits uniformes |
| **Aporta** | Gana a la protección por sensibilidad y a la calibrada solo en inglés; si empatan, se elige la más simple |

**Cae** si solo funciona en el idioma de calibración, o si el tamaño real iguala al de 5 bits al sumar índices y escalas.

## Condición previa

Las 400 páginas de la prueba de WL27 no se usan aquí ni para calibrar ni para elegir. Hacen falta textos nuevos, con francés incluido.
