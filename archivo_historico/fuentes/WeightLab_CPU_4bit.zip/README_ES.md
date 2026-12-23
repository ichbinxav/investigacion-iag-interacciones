# WeightLab · comparación CPU
Seis proyecciones de expansión de Pythia-70M, 2048 × 512. pfour.bin es un extracto recodificado de WeightLab 2 con esas seis matrices de EleutherAI/pythia-70m, bajo Apache 2.0. LICENSE-Pythia adjunta. Los demás pesos se obtienen del modelo original. No se incluyen las fuentes externas de llama.cpp.
## Reproducción
Linux x86 AVX512, GCC 14, Python 3.12 con numpy scipy zstandard. Colocar llama.cpp tag b6000 en llama/ y el model.safetensors original de https://huggingface.co/EleutherAI/pythia-70m en /tmp/weightlab/pythia.safetensors (SHA256 ebfa4e2f18696ebd83716a0d39fe2c025f2ff8483f72a83ca59c475692fc9d15). Usar entradas de confianza. Ejecutar en copia de trabajo, las salidas se sobrescriben.
```
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
bash make.sh
python acts.py
bash run.sh
for i in {0..5}; do python transfer.py $i; done > transfer.txt
bash validate.sh > ppl.txt
python summary.py
```
## Lectura
full.txt usa -O3, first.txt usa -O2 en ggml. Filas normales indican capa, método, bits en RAM, error porcentual relativo de Frobenius frente a la proyección original sin sesgo, mediana en microsegundos y 11 rondas de 64 vectores individuales en orden aleatorio de métodos. Evaluación del error en 512 entradas hold. Dense es FP32. WL utiliza dos tablas y escalas y selectores FP32. GGML usa cuantizadores de referencia y productos x86 con conversión de entrada a Q8 incluida. Sin conversión de pesos en el cronómetro. Un hilo en máquina compartida, sin controlar frecuencia ni afinidad. Solo kernels, sin rutas de empaquetado especial ni motor completo.
extra indica número de pares distintos por posición y diccionario sumados, error WL, Kronecker de rango 16 (1,25 bits equivalentes), base jerárquica de 3 bits, 4 y 3 bits ajustados, mezcla 50/50 por error de calibración, por pesos y aleatoria. Son ensayos de error, sin empaquetar la mezcla. Ajuste de cuatro multiplicadores por fila por regresión ridge centrada en uno, penalización 0,01 veces traza de Gram. Equivale a MAP gaussiano condicionado al diseño. No se estima una posterior completa.
MAP, pairs, K y orig usan Alice 0 a 3. Error, mediana y 13 rondas de 32 vectores. MAP usa las escalas ajustadas de WL, pairs materializa todas las combinaciones, K es Q4_K y orig es WL sin ajuste. La tabla completa de pares necesita 512 KiB por vector de trabajo.
transfer.txt indica capa, formato (0 Q4_0, 2 IQ4_NL), texto, error original, ajuste casi sin regularizar y regularizado. 16 escalas por fila, penalizaciones 1e-7 y 0,0025 veces la traza, redondeo FP16. 512 posiciones de calibración y 512 de evaluación por texto. El error medio de IQ4_NL baja de 5,52 a 4,31 en hold y de 5,52 a 4,58 en Alice. El grueso se obtiene ya con el ajuste casi sin regularizar.
ppl.txt usa Alice ventanas 4 a 11. El primer campo identifica fp, K, 0 (IQ4_NL), 1 (ajuste casi libre) y 2 (regularizado). mode interno indica la fuente de las demás capas. Solo se sustituyen las seis proyecciones, con sesgos originales. La perplejidad de 32,891 a 32,923 no demuestra mejora. Muestra pequeña, una arquitectura. No inferir rendimiento de un modelo entero a 4 bits.
## Antecedentes parciales
FLUTE https://arxiv.org/abs/2407.10960
JARQ https://arxiv.org/abs/2609.38599
Bayesian Bits https://arxiv.org/abs/2005.07093
KroneckerBERT https://arxiv.org/abs/2109.06243
https://patents.google.com/patent/US11270187B2/en
https://patents.google.com/patent/US20230186082A1/en
La búsqueda es preliminar. No se ha demostrado una reivindicación nueva ni se ha evaluado libertad de operación.
