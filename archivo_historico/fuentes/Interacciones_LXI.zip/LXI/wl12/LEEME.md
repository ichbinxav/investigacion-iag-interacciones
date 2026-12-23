# Descomprimir las siete partes en una misma carpeta antes de ejecutar

# WeightLab 12 F · Qwen2.5‑7B‑Instruct

Copia privada de investigación del 21 de diciembre de 2026. El directorio model12 contiene los 267 archivos de la variante F. Ocupa 3.331.827.443 bytes. El contenedor ZIP, esta nota, la licencia y el lector independiente se incluyen aparte. El modelo ha sido modificado a partir de BF16. Consulta NOTICE y LICENSE-QWEN.

En Linux x86‑64 con g++ y OpenMP, CPU compatible con AVX2 y FMA y Python 3.12, ejecutar los siguientes comandos en el directorio descomprimido.

~~~bash
sha256sum --quiet -c WEIGHTS.sha256
python -m pip install -r requirements.txt
bash build.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 STRIPS=4
python reader12.py model12 'The capital of Spain is'
~~~

El ejemplo calcula un token sin plantilla conversacional. Es un formato propio de lectura por matrices, con productos FP32 en CPU. Los cargadores estándar no entienden directamente el formato. No es un motor optimizado. Las pruebas de perplejidad emplean ventanas de 128 entradas y todos los logits. Los resultados no certifican calidad general ni velocidades de producción. Véase WeightLab_12_Orbitas.zip para el cálculo y las limitaciones estadísticas.
