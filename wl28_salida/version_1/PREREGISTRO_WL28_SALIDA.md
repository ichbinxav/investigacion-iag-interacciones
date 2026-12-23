# WeightLab 28 · Salida del 7B con 4 u 8 bits por fila

22 de diciembre de 2026. Se congela con hashes antes de medir el examen. Qwen2.5-7B-Instruct, cuerpo GPTQ oficial; solo cambia la capa de salida.

## Qué se examina

Tres archivos reales, ya construidos y leídos byte a byte. Cada fila va a 4 u 8 bits; las de 8 bits son las que más alteran las predicciones, p(1−p)·Δlogit², con el mismo peso para inglés, español, chino, coreano, árabe e hindi. La elección no mira la palabra correcta.

| Archivo | Filas a 8 bits | MB | Papel |
|---|---:|---:|---|
| **wl28_30000** | 30.000 | **337,3** | **principal** |
| wl28_45972 | 45.972 | 366,2 | tamaño de WL27 |
| wl28_15000 | 15.000 | 310,3 | solo cuenta si pasa el principal |

**Referencias:** salida original (1.090 MB), Q5_K (374,7), archivo WL27 real (366,2), el mismo códec todo a 4 bits (283,2) y, a 337,3 MB, elegir por frecuencia o calibrando solo en inglés.

Q5_K es una reimplementación nuestra del formato; no es un archivo escrito por llama.cpp.

## Cómo se llegó aquí

Las filas se eligieron con 15 textos por idioma de los ya gastados en WL27 y se ensayaron con otros 10. Con esos datos de desarrollo se fijaron los tres tamaños y los márgenes. El ensayo usó escalas de 32 bits; los archivos usan escalas de 16 bits y cuentan el punto cero, que en el ensayo no se había contado (+2 a 3 MB).

**La idea no es nueva:** SoftWater (arXiv 2608.12026) ya reparte precisión por fila con esta sensibilidad, y VBQ (2607.02893) usa bits por fila según frecuencia. Aquí se comprueba en varios idiomas, frente a Q5_K y con archivo real.

Se retira la selección conjunta: en el piloto aportó entre 0 y 3 %.

## Examen

40 artículos nuevos de Wikipedia por idioma, 240 en total, distintos de los 400 de WL27. 256 predicciones por artículo, una de cada dos posiciones: 61.440. Los de inglés, español y chino se usaron antes en la prueba del 0,5B, que no ajusta nada de aquí.

**Medidas:** perplejidad y KL frente a la salida original, que mide cuánto cambia la distribución completa y tiene mucho menos ruido. Intervalos del 95 % remuestreando artículos dentro de cada idioma, con el mismo peso por idioma.

## Criterios

| Resultado | Condición |
|---|---|
| **Iguala a Q5_K con 37 MB menos** | wl28_30000 frente a Q5_K: límite superior de perplejidad por debajo de +0,2 % en la media y de +1 % en cada idioma, y KL menor con el intervalo entero por debajo de 1 |
| Iguala a Q5_K con 64 MB menos | Lo mismo con wl28_15000, solo si pasa el anterior |
| **Gana a Q5_K** | wl28_45972: perplejidad media menor con el intervalo excluyendo el cero, ningún idioma por encima de +1 % y KL menor |
| Mejora a WL27 | wl28_45972 frente a WL27: perplejidad y KL menores, los dos intervalos excluyendo la igualdad |
| Calibrar en varios idiomas aporta | wl28_30000 mejora la perplejidad de la calibrada solo en inglés en la media de los otros cinco idiomas |
| La sensibilidad aporta | wl28_30000 tiene menos KL que elegir por frecuencia |

El margen por idioma era +0,5 % en el borrador. Se sube a +1 % porque, con 40 textos, el ruido del desarrollo ya es de ±0,4 % en inglés y chino.

Números, mayúscula inicial y palabras no vistas al elegir filas se publican aparte, como descripción.

**37 MB son un 0,7 % del modelo completo servido.** Si pasa, es una mejora técnica demostrada, no un producto por sí sola.
