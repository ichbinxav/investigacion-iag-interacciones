# WeightLab 28 · Salida del 7B: mejorar solo las filas sensibles

22 de diciembre de 2026. Se congela con hashes antes de medir el examen. Qwen2.5-7B-Instruct con el cuerpo GPTQ oficial; solo cambia la capa de salida. Sustituye a la versión 1, retirada sin medir su examen (`wl28_salida/version_1/`), y al borrador `PREREGISTRO_WL28.md` en lo que toca a esta capa.

## Qué se examina

La base es Q4_K en todas las filas. Las que más alteran las predicciones pasan a Q6_K. Los dos formatos usan la misma matriz de importancia, y la elección usa p(1−p)·Δlogit², con el mismo peso para inglés, español, chino, coreano, árabe e hindi.

| Archivo real | Filas en Q6_K | MB |
|---|---:|---:|
| **mix_320 (principal)** | 14.500 de 152.064 | **320,0** |
| mix_337 | 33.292 | 337,3 |

**Rivales, con el mismo cuerpo:** Q4_K calibrado (306,6 MB), Q5_K calibrado (374,7), Q5_K sin calibrar (374,7) y Q6_K sin calibrar (447,1). «Calibrado» significa con la misma matriz de importancia y los mismos 90 textos que nuestros archivos. La salida original ocupa 1.090 MB.

Todos los formatos Q son **reimplementaciones nuestras** del algoritmo de llama.cpp, no archivos escritos por ese programa. La calibrada es aproximada: redondea las escalas de forma sencilla. Afecta por igual a nuestros archivos y a los rivales calibrados.

**No se presenta como idea nueva.** SoftWater (arXiv 2608.12026) ya reparte precisión por fila con esta sensibilidad, y VBQ (2607.02893) ya usa bits distintos por fila.

## Textos

- **Calibración:** 15 por idioma de los ya gastados en WL27. Otros 10 por idioma sirvieron para elegir este diseño.
- **Examen, seis idiomas calibrados:** 40 artículos nuevos de Wikipedia por idioma.
- **Examen, fuera de la calibración:** 20 textos de francés, alemán, japonés, ruso y código Python.

256 predicciones por texto, 87.040 en total. Los textos parecidos entre sí se agrupan y cuentan como uno al remuestrear.

## Medidas

- **Fidelidad (KL):** cuánto cambia la distribución de predicciones frente a la salida original, sobre el mismo cuerpo GPTQ. No mide el daño del cuerpo ni es sinónimo de calidad.
- **Perplejidad.** Solo se dirá «mejor calidad» si su intervalo excluye el cero.

Intervalos del 95 %, con el mismo peso por idioma.

## Criterios, en este orden

| | Resultado | Condición |
|---|---|---|
| **1** | **mix_320 iguala o mejora a Q5_K calibrado con 55 MB menos** | Seis idiomas: límite superior de perplejidad por debajo de +0,15 % en la media; razón de KL con el intervalo entero por debajo de 1 en la media **y en cada idioma** |
| 2 | Las filas elegidas aportan sobre Q4_K calibrado | mix_320 baja perplejidad media y KL, con los dos intervalos excluyendo la igualdad |
| 3 | mix_337 alcanza a Q6_K sin calibrar con 110 MB menos | Límite superior de perplejidad por debajo de +0,15 % y KL con el intervalo entero por debajo de 1 |
| 4 | Aguanta fuera de la calibración | mix_320 frente a Q5_K **sin calibrar**, media de los cinco grupos de fuera: las mismas dos condiciones que en 3 |

El margen de +0,15 % es algo menos de la mitad de lo que dañó Q5_K en el examen de WL27 (+0,35 % de media en los seis idiomas). No sale de los datos de desarrollo de esta prueba.

Si un límite se pasa del margen pero el intervalo contiene valores aceptables, el resultado es **«no demostrado»**, no «peor». Los idiomas con perplejidad peor demostrada se nombran siempre.

**Predicción escrita:** fuera de la calibración, mix_320 tendrá **más** KL que Q5_K calibrado. En desarrollo, al dejar un idioma fuera, fue 1,9 veces mayor.

Números, mayúscula inicial y palabras no vistas al calibrar se publican como descripción.

## Lo que no se dirá, pase lo que pase

«Mejor que llama.cpp», «multilingüe» sin nombrar los idiomas, «sin pérdida», «método nuevo» o «sirve para chat o tareas». Tampoco se afirmará nada de velocidad: no se mide.

55 MB son un 1,1 % del modelo servido.
