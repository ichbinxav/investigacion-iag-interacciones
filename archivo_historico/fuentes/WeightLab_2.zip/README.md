# WeightLab 2 · Pythia-70M
Prototipo de investigación en CPU. El archivo pblend.bin contiene una modificación de los pesos de EleutherAI/pythia-70m (Apache License 2.0, ver LICENSE-Pythia). Fuente https://huggingface.co/EleutherAI/pythia-70m . Se han cuantizado las matrices y cambiado el formato. No es un archivo compatible con Transformers. La referencia usa pesos FP16 y cálculo FP32 en NumPy. Los números de bits incluyen el índice comprimido y todos los datos del archivo de pesos, excluyendo código de inferencia, configuración y tokenizador comunes. No se incluyen máscaras causales ni frecuencias deterministas que se regeneran en ejecución.

## Prueba sin descargar el modelo fuente
Linux x86_64, Python 3.12 y g++. En una copia de trabajo descomprimida, ejecutar
```
python -m pip install numpy==2.3.5 scipy==1.17.0 zstandard==0.25.0 tokenizers==0.21.4
g++ -O3 -shared -fPIC rans.cpp -o rans.so
OPENBLAS_NUM_THREADS=2 python finaltest.py pblend
```
Para regenerar los modelos y la comparación final, ejecutar bash reproduce.sh. Eliminar cache/ si se cambia la base de calibración. Usar solo los archivos de confianza, el decodificador C++ experimental no valida entradas malformadas. Resultados por ventana en JSON, tamaños en sizes.json. Los archivos npy fijan las secuencias de evaluación. En stats.py los tamaños de las referencias no incluidas se recuperan de sizes.json. La reconstrucción usa bloques de hasta 1024 filas, hasta 8 MiB por matriz decodificada en FP32, más temporales, activaciones y salidas. Se releen los bloques en cada pasada. Sin kernel GPU ni pruebas de generación interactiva o memoria máxima.

## Método
Grupos de 128. NF4 con absmax en capas internas y primeras 8192 filas de las dos tablas de vocabulario. Después 3 bits hasta la fila 23551 y 2 para el resto. Los índices de vocabulario son una aproximación heurística a la frecuencia. El cociente máximo/RMS selecciona entre dos diccionarios de 2 o 3 bits, se reajusta la escala por mínimos cuadrados dos veces y se guarda en FP16. rANS por contexto con tablas de frecuencia transmitidas y Zstd para metadatos. Los códigos 5 y 15 significan NF4 y NF4 con corrección, no cinco bits. La precisión nominal difiere del coste físico. La codificación entrópica es exacta respecto a los índices cuantizados. No se recuperan los pesos originales.

Para la salida se toma la dirección unitaria u dominante de X^T X en 512 posiciones de calibración. Se guarda a=Wu en FP32 y se cuantiza W-au^T como Q. Al leer se devuelve B=Q+(a-Qu)u^T. Como u^Tu=1, Bu=Wu en aritmética exacta y el error sobre cualquier entrada x es (Q-W)(I-uu^T)x. Esto elimina la contribución en u. No da garantía de calidad global. El 99,08% de energía corresponde al segundo momento sin centrar de la calibración. Se guardó la dirección repetida por bloque. Trabajos afines https://arxiv.org/abs/2608.02703 y https://proceedings.mlr.press/v306/cho26e.html . No se reivindica novedad.

## Diseño experimental
Una sola red, 70 426 624 parámetros. Tokenizador de EleutherAI/pythia-70m. Calibración con el inicio de Tiny Shakespeare. Exploración de variantes en 16 ventanas de Tiny Shakespeare y Pride and Prejudice, después 28 ventanas diferentes para comparar y seleccionar. Prueba final de la variante seleccionada en 24 ventanas de Alice's Adventures in Wonderland, offsets de caracteres 12000 a 127000 cada 5000, 128 objetivos por ventana sin historial previo. Medias de pérdida logarítmica natural y acierto top-1. IC exploratorio por bootstrap pareado de ventanas, sin corrección de dependencia textual. Las referencias pnf y pfour reciben idéntica protección del canal dominante. NF4 es una implementación local con grupos de 128, no una comparación con los mejores cuantizadores de la industria. Resultados crudos previos sin corrección en pilot/. Sin validación cruzada contra Transformers. Los tiempos se tomaron con cargas concurrentes, no son benchmarks de velocidad.

Textos usados
https://raw.githubusercontent.com/karpathy/char-rnn/master/data/tinyshakespeare/input.txt
https://www.gutenberg.org/cache/epub/1342/pg1342.txt
https://www.gutenberg.org/cache/epub/11/pg11.txt
