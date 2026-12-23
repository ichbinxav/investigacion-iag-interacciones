# WeightLab 27

Investigación local sobre Qwen2.5-7B-Instruct, 7.615.616.512 parámetros. Se usan pesos públicos y ventanas tokenizadas históricas. Las métricas se obtienen en CPU. Ninguna prueba mide un sistema de inferencia comprimida en GPU.

## Evaluador

Se ejecutó Qwen2DecoderLayer de Transformers 4.46.3 en los bloques 0, 26 y 27, con los pesos originales y las mismas entradas y máscara causal. El error relativo en norma L2 quedó entre 1,14×10⁻⁶ y 5,46×10⁻⁶. El script carga las proyecciones de una en una para ajustar el consumo de memoria. El cálculo restante utiliza el evaluador común en FP32.

## Sensibilidad

Las 28 capas de WeightLab 26 se midieron con dos entradas. En la primera se usó la activación del modelo original inmediatamente anterior a la capa. En la segunda se encadenaron los bloques comprimidos. El primer caso aísla el daño local y el segundo recoge su propagación. El criterio aplicado a las cuatro ventanas de calibración seleccionó 26, 27, 1, 3 y 0 para las versiones con precisión adicional.

## Selección guiada por la salida

Se conservó el cuerpo BF16 y se comprimió únicamente la matriz final de 544.997.376 parámetros. Cada conjunto de 64 filas reparte 48 a 4 bits y 16 a 8 bits para dar una media de 5 bits de símbolos. Se guarda un selector por fila y una escala FP16 por cada 128 pesos. La precisión se asigna usando, por fila, la mejora del error aproximado de logits ponderado por la curvatura diagonal de la distribución BF16 sobre las cuatro ventanas de calibración. La búsqueda de escala escalar compara seis inicializaciones y tres iteraciones de ajuste, con pesos por canal procedentes de las mismas activaciones de calibración.

La mezcla 4/8 obtuvo una perplejidad de 71,863 frente a 71,899 del modelo original y conservó los 37 aciertos del original en las 144 predicciones exploratorias. La parte de vocabulario de salida se reduce cerca del 68 %. El presupuesto del modelo completo, manteniendo el resto en BF16, ronda 15,222 bits por parámetro, un 4,86 % menos.

La variante fija de 5,125 bits con escalas optimizadas consiguió 72,707 de perplejidad y 35 aciertos. La mezcla de 4 y 6 bits guiada por el mismo proxy, a idéntico presupuesto que la mezcla 4/8, obtuvo 74,084 y 38 aciertos. El conjunto de datos es pequeño y fue usado en trabajos anteriores. Los resultados incluyen variantes que perdieron calidad.

El archivo de salida, si se adjunta, reemplaza solo la matriz de proyección final. Es un formato de investigación con cabecera propia. No es un modelo completo compatible con un servidor de inferencia. El código de lectura está en export_output.py. El protocolo y los JSON permiten verificar las comparaciones de perplejidad y los aciertos pareados.

## Reproducción

En una copia limpia, instalar NumPy y SciPy. Para la prueba oficial se necesita además PyTorch 2.6.0 CPU y Transformers 4.46.3. Usar Linux y g++ con OpenMP y _Float16. Los modelos se descargan por rangos. Se necesita espacio para las descargas temporales y los parciales del evaluador. Los resultados se pueden modificar al ejecutar los scripts en esa copia.

- Comprobar `sha256sum -c SHA256SUMS` desde la raíz y `cd WL27 && python verify.py`.
- Desde WL27, `bash reproduce.sh audit` ejecuta la comprobación oficial de los tres bloques.
- `bash reproduce.sh bf16` ejecuta el recorrido completo de referencia y las variantes E8 con puntos de reanudación. Los archivos de caché contienen las activaciones en evaluación.
- `bash reproduce.sh GPTQ-Int4` y `bash reproduce.sh AWQ` descargan y evalúan por bloques los checkpoints oficiales con decodificación FP32.
- `bash reproduce.sh head-opt` reproduce la evaluación de asignación de bits para la salida.
- `bash reproduce.sh export` guarda la proyección final de 5 bits de media. Modificar la ruta del archivo para cambiar su destino.
- `bash reproduce.sh exported-eval` evalúa el archivo con los cuerpos completos disponibles de las pruebas previas.
- `python prefixes.py` requiere los estados intermedios de referencia de WeightLab 26 en su carpeta original. `sensitivity.py` necesita también sus ficheros temporales de pesos o los mismos ficheros extraídos de sus siete partes en la biblioteca. Los análisis se entregan en JSON.

## Comparación con los checkpoints oficiales

| Checkpoint oficial | Bits por parámetro de todo el modelo | Perplejidad | Aciertos de 144 |
|---|---:|---:|---:|
| Qwen BF16 | 16,000 | 71,90 | 37 |
| Qwen GPTQ Int4 | 5,857 | 76,89 | 36 |
| Qwen AWQ | 5,852 | 93,88 | 35 |

Los checkpoints Int4 conservan las dos matrices de vocabulario a 16 bits. Las cifras de tamaño incluyen las escalas e índices del checkpoint. Se estudia el peso total de los tensores y el tamaño físico de la proyección exportada. Excluye contenedores, tokenizadores e infraestructura.

La proyección creada para BF16 se puede intercambiar con las salidas originales de GPTQ y AWQ porque las dimensiones y el vocabulario son iguales. Esta primera sustitución da +0,48 % de perplejidad y un acierto perdido en GPTQ, +0,57 % y dos aciertos perdidos en AWQ. En ambos casos reduce alrededor del 13,3 % de los bytes de pesos.

El barrido posterior usa salidas de calibración de ambos modelos. Proteger 20 filas de cada 64 a 8 bits y dejar 44 a 4 bits conservó los 36 aciertos de GPTQ en la evaluación y cambió su perplejidad un +0,72 %. El presupuesto total se reduce de 5,857 a 5,096 bits por parámetro, un 12,98 %. Esta configuración es la más comprimida entre las ensayadas que mantuvo todos esos aciertos y un aumento de perplejidad inferior al 2 %. La selección de esta configuración entre las ensayadas se hizo después de ver la evaluación. Debe validarse en otros textos.

En el barrido de AWQ, la opción escalar de 4 bits para la salida obtuvo un saldo de dos aciertos adicionales, con cinco ganados y tres perdidos. Ninguna de sus salidas reducidas preservó todos los aciertos. Los resultados detallados están en hybrid_opt.json. La versión de 20 filas aplicada a GPTQ usa el mismo formato de salida, con una proporción distinta.

El trellis interno de WeightLab se ejecutó en los tres primeros bloques del prefijo de Qwen. No hay un resultado QTIP oficial para este protocolo de Qwen. El ensayo interno de trellis no se puede atribuir a QTIP. La comparación con los checkpoints GPTQ y AWQ originales sí ejecuta cada uno de los 28 bloques y sus respectivas proyecciones de salida.

## E8 en el Qwen completo

La transferencia de E8 por grupos desde Pythia se ejecutó sobre los 28 bloques de Qwen a partir de los pesos BF16. Se midieron los bytes de E8 al codificar y se evaluó cada matriz reconstruida desde esos bytes. Para la parte escalar se contabilizan símbolos, escalas y vectores BF16 según el formato. Las cifras del modelo completo son presupuestos reconstruidos de los componentes. Los pesos E8 de todo el modelo no se exportaron como un archivo integrado.

| Variante | Bits por parámetro estimados | Perplejidad | Aciertos de 144 |
|---|---:|---:|---:|
| WeightLab 26, archivo real | 2,985 | 25.299,42 | 8 |
| E8 con salida escalar de 3 bits | 2,828 | 227,08 | 24 |
| E8 con salida exportada de 5,125 bits | 2,971 | 102,49 | 37 |
| E8 con 5 bloques protegidos y salida escalar de 4 bits | 3,330 | 129,24 | 31 |
| E8 con 5 bloques protegidos y salida exportada | 3,402 | 82,24 | 33 |

La variante de 2,971 bits empató el total de aciertos de BF16, con cinco aciertos distintos perdidos y otros cinco ganados. Frente a GPTQ perdió cuatro y ganó cinco. Su perplejidad superó en un 33,3 % la de GPTQ. En 3,402 bits la perplejidad superó en un 7,0 % la de GPTQ y se perdieron cinco aciertos de GPTQ, con otros dos ganados. La meta de menos del 2 % de degradación con el modelo completo alrededor de 3 bits quedó sin alcanzar. La mejora de perplejidad respecto a WeightLab 26 compara el mismo banco de predicciones y variantes que difieren tanto en el cuerpo como en la salida.

## Archivos de las dos proyecciones en la biblioteca privada

- [WeightLab_27_Qwen_Salida.zip](https://chatgpt.com/library?file_id=libfile_fde3_f-f9db4a2d39d8819196ee9b05c8a65512_351b526fe74c8191b828a889b2e9461b&account_id=personal)
- [WeightLab_27_Qwen_GPTQ_Salida.zip](https://chatgpt.com/library?file_id=libfile_fde3_f-087d422394ec819186c29c69a0f0d893_351b526fe74c8191b828a889b2e9461b&account_id=personal)

La salida GPTQ calibrada contiene 366.189.136 bytes. Al decodificar ese archivo se reprodujeron las predicciones y pérdidas registradas. El ahorro de pesos frente a la salida FP16 original es de 723.805.616 bytes. El cálculo del híbrido conserva el checkpoint GPTQ oficial para todos los demás tensores.
