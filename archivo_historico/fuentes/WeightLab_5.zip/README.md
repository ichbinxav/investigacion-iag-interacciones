# WeightLab 5 · Reproducción privada

Trabajar en copia. Linux x86-64 AVX2/FMA, g++ con OpenMP, Python 3.12. Los binarios solo se deben abrir con este lector en un entorno de confianza. Las pruebas publicadas aquí son internas. El archivo comprimido incluye las seis versiones de los pesos Pythia, el tokenizador, matrices de resultados y datos de calibración. Los pesos originales se obtienen por separado.

```bash
sha256sum -c SHA256SUMS
python -m pip install -r requirements.txt
bash setup.sh
source ./env
python model.py 70 safe:dev v4c:dev b25:dev repair:dev a3:dev b3:dev
python stats5.py
python confirmstats.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python bench5.py
```

Para regenerar los ensayos que usan el original, desde el mismo directorio y entorno, verificar la revisión por huella y detenerse si no coincide. Las matrices cal, dev, test, extra, new, freq y 70_dir se entregan ya calculadas. safe y v4c son controles congelados de WeightLab 4. El proceso de construcción utiliza safe como entrada.

```bash
set -e
curl -fL https://huggingface.co/EleutherAI/pythia-70m/resolve/main/model.safetensors -o 70.safetensors
grep -E ' (70.safetensors|tokenizer.json)$' inputs.sha256 | sha256sum -c -
python make.py
python repair.py
bash eval.sh
python evaluate5.py repair
python extprep.py
for t in fp safe v4c b25 b3 a3 repair; do python external.py "$t"; done
python stats5.py
python kv.py
python repeat.py
python sink.py
python selection.py
python confirm.py
python confirmstats.py
python end.py
python allcache.py
```

La fuente externa LAMBADA se descarga con getext.py y la huella se valida en extprep.py. No se redistribuye su texto. Las pruebas originales usaron lotes de tamaño variable por límites de memoria. Cambios de BLAS, compilador y lote pueden provocar diferencias numéricas. El lector carga matrices por partes y no es un servidor de producción. En caso de memoria escasa ejecutar en serie y reducir el lote. El código de pruebas reutiliza fragmentos de sus propios módulos, por lo que cambiar los nombres o el formato sin revisar las sustituciones puede invalidar experimentos.

Para los cortes espectrales descargar los archivos públicos fijados de SmolLM2 y Qwen y ejecutar lo siguiente.

```bash
python fetch.py s q data
python structure.py
ln -sf corpus/wikitext-test.txt wikitext-test.txt
python split.py
```

Para reconstruir las frecuencias y primeras ventanas, data.py y prior.py esperan los parquet locales originales de WikiText-2 raw v1 de inputs.sha256 y reciben tokenizer.json como argumento. No son necesarios para usar los binarios.

## Datos derivados

- *_data.npy contiene pérdida, acierto, confianza máxima, KL del original al candidato y acuerdo top-1 con el original, por predicción. *_ext.npy contiene pérdida y acierto. Los JSON incluyen RSS máximo del proceso en KiB y tiempos parciales.
- stats5.json por fila da deterioro, extremos del IC, cambio raro, cambio común, PPL externa, aciertos externos, cambio externo y contribución rara en nats al incremento total. Los cambios se expresan en porcentaje.
- kv*.csv, sink*.csv y test*.csv incluyen cabeceras. Los sufijos numéricos indican el inicio de cada grupo de cuatro ventanas. λ=−1 identifica redondeo. La columna changed de first8 no contabiliza el token separado. En end.npy las filas son original, cuatro bits, dos bits y ajuste. allcache.npy añade la corrección solo final con las demás capas redondeadas. Columnas siguientes por ventana y posición.
- speed.json incluye todas las repeticiones en microsegundos. Los ficheros .plan son registros de construcción, innecesarios para inferencia. Las fuentes públicas y sus limitaciones aparecen en Matriz.csv y Busquedas.txt.
