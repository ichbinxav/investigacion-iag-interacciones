# WeightLab 28 · Salida del 7B: mejorar solo las filas sensibles

22 de diciembre de 2026. Se congela con hashes antes de medir el examen. Qwen2.5-7B-Instruct con el cuerpo GPTQ oficial; solo cambia la capa de salida. Sustituye a las versiones 1 y 2, retiradas sin medir su examen (`wl28_salida/version_1/` y `version_2/`), y al borrador `PREREGISTRO_WL28.md` en lo que toca a esta capa.

## Qué se examina

La base es Q4_K en todas las filas. Las que más alteran las predicciones pasan a Q6_K. Los dos formatos usan la misma matriz de importancia, y la elección usa p(1−p)·Δlogit², con el mismo peso para inglés, español, chino, coreano, árabe e hindi.

| Archivo real | Filas en Q6_K | MB |
|---|---:|---:|
| **mix_337 (principal)** | 33.292 de 152.064 | **337,3** |
| mix_330 (descriptivo) | 25.300 | 330,0 |

El tamaño se eligió en desarrollo. Con 320 MB no se demostraba menos KL que Q5_K calibrado en inglés ni en chino.

**Rivales, con el mismo cuerpo:** Q4_K calibrado (306,6 MB), Q5_K calibrado (374,7), Q5_K sin calibrar (374,7) y Q6_K sin calibrar (447,1). Q6_K calibrado (447,1) se publica como referencia superior. «Calibrado» significa con la misma matriz de importancia y los mismos 90 textos que nuestros archivos. La salida original ocupa 1.090 MB.

Todos los formatos Q son **reimplementaciones nuestras** del algoritmo de llama.cpp, no archivos escritos por ese programa. Incluyen su ajuste ponderado de escalas, que faltaba en la versión 2 y debilitaba al rival. Dos revisores escribieron su propia versión a partir del código C. Frente a la segunda, alrededor del 95 % de los bloques calibrados salen idénticos bit a bit y el error ponderado total difiere menos de un 0,5 %. La mayor diferencia de bloques está en Q5_K sin calibrar, que aquí sale un 0,5 % peor que en C por redondeo. Los rivales se calculan en memoria; sus MB salen de los bytes por fila del formato.

Según su código, llama.cpp usa por defecto **Q6_K sin calibrar** en esta capa. Q5_K calibrado es una opción más exigente que hay que pedir expresamente.

**No se presenta como idea nueva.** SoftWater (arXiv 2608.12026) ya reparte precisión por fila con esta sensibilidad, y VBQ (2607.02893) ya usa bits distintos por fila.

## Textos

- **Calibración:** 15 por idioma de los ya gastados en WL27. Otros 10 por idioma sirvieron para elegir este diseño.
- **Examen, seis idiomas calibrados:** 40 artículos de Wikipedia por idioma. Los de inglés, español y chino ya se midieron con otro modelo (Qwen 0,5B); no se usaron para elegir este diseño.
- **Examen, fuera de la calibración:** 20 textos de francés, alemán, japonés, ruso y código Python.

256 predicciones por texto, 87.040 en total. Los textos parecidos entre sí se remuestrean juntos, aunque cada uno conserva su peso en la media. Quedan 324 grupos. El ruso solo tiene 11 y uno reúne 9 de sus 20 textos, así que se publica también la media de fuera sin ruso.

## Medidas

- **Fidelidad (KL):** cuánto cambia la distribución de predicciones frente a la salida original, sobre el mismo cuerpo GPTQ. No mide el daño del cuerpo ni es sinónimo de calidad.
- **Perplejidad**, sobre la palabra que sigue de verdad en el texto.

Intervalos del 95 %, con el mismo peso por idioma.

## Criterios, en este orden

| | Pregunta | Condición para mix_337 |
|---|---|---|
| **1, principal** | ¿Cambia menos las predicciones que Q5_K **calibrado** en los seis idiomas, sin perder más de 0,15 % de perplejidad media y con 37 MB menos? | Seis idiomas: límite superior de perplejidad media por debajo de +0,15 %; razón de KL con el intervalo entero por debajo de 1 en la media **y en cada idioma** |
| 2 | ¿Las filas elegidas aportan sobre Q4_K calibrado? | Baja perplejidad media y KL media, con los dos intervalos excluyendo la igualdad |
| 3 | En la media de los seis, ¿alcanza a Q6_K sin calibrar, el formato por defecto, con 110 MB menos? | Límite superior de perplejidad media por debajo de +0,15 %; KL media con el intervalo entero por debajo de 1 |
| 4 | Fuera de la calibración, ¿no es peor en la media que Q5_K **sin calibrar**? | Media de los cinco grupos de fuera: las mismas dos condiciones que en 3 |

«Razón de KL» es la razón entre las medias. «Mejora la perplejidad media frente a X en estos seis idiomas» solo se dirá si el intervalo de esa comparación queda entero por debajo de 0, nombrando X y los idiomas que empeoran.

El margen de +0,15 % es algo menos de la mitad de lo que dañó Q5_K en el examen de WL27 (+0,35 % de media en los seis idiomas). Los textos de WL27 incluyen los 150 usados aquí para calibrar y elegir, así que el margen no es independiente de ellos. Se fijó antes de medir este examen.

Cada condición tiene tres salidas: **cumple** (todo el intervalo dentro), **no cumple** (todo fuera) y **no demostrado** (cruza el límite). Un criterio cumple solo si cumplen **todas** sus condiciones. No cumple si alguna no cumple. En los demás casos queda «no demostrado», y se nombra la condición o el idioma que lo causa. El criterio 1 es el único principal. Del 2 al 4 son secundarios, se leen por separado y sin corrección por comparaciones múltiples.

Cumplir el 1 no garantiza la perplejidad idioma por idioma. Los idiomas con perplejidad o KL peor demostradas van en la misma frase que el veredicto. También se nombran los que no tienen diferencia de KL demostrada. El criterio 4 se decide con la media de los cinco grupos y se publica siempre junto a la comparación con Q5_K **calibrado**. La media sin ruso es solo una comprobación de sensibilidad.

**Predicciones escritas**, a partir de desarrollo:
- Se cumplirán 1, 2 y 3. En el 3, inglés, chino e hindi pueden quedar sin ventaja demostrada por separado: en desarrollo sus intervalos cruzaban 1.
- El inglés puede salir con perplejidad peor demostrada que Q5_K calibrado: en desarrollo fue +0,17 % [−0,07; +0,46].
- Fuera de la calibración, mix_337 tendrá **más** KL que Q5_K calibrado. Con el idioma fuera de la calibración en los dos, fue 1,9 veces mayor (entre 1,1 y 3,3 según el idioma).
- El 4 se cumplirá probablemente, con duda en la perplejidad. Al menos uno de los cinco grupos tendrá más KL demostrado que Q5_K sin calibrar, como le pasó al hindi al dejarlo fuera (2,0 veces).

Números, mayúscula inicial y palabras no vistas al calibrar se publican como descripción.

## Lo que no se dirá, pase lo que pase

«Mejor que llama.cpp», «multilingüe» sin nombrar los idiomas, «sin pérdida», «método nuevo» o «sirve para chat o tareas». Tampoco se afirmará nada de velocidad: no se mide.

El ahorro frente a Q5_K es de 37 MB, un 0,8 % del modelo servido con esa salida.

## Ejecución

```
python -I wl28_salida/medir3.py wl28_salida/examen_estados.npy wl28_salida/examen.npy wl28_salida/examen.json wl28_salida/resultados3.npz mps wl28_salida/mix_337.bin wl28_salida/mix_330.bin
python -I wl28_salida/analisis3.py wl28_salida/resultados3.npz mix_337 tokenizer.json
```

Una sola ejecución. Los hashes de este texto, el código, los textos, los estados y los archivos están en `wl28_salida/CONGELADO.sha256`. Si algo falla por un error técnico, se anota y se repite sin cambiar criterios.
