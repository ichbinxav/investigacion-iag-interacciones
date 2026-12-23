Pythia-70M · WeightLab 2
Linux x86 con AVX512F y AVX512BW. Requiere pfour.bin de WeightLab 2 en este directorio o variable WEIGHTS con su ruta. Dependencias Python numpy scipy zstandard.
```
g++ -O3 -shared -fPIC rans.cpp -o rans.so
gcc -O3 -march=native -shared -fPIC mul.c -o mul.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python bench.py
```
results.txt contiene capa, método y error relativo de Frobenius frente a los pesos ya cuantizados reconstruidos y multiplicados en doble precisión. Cada fila us indica medianas por vector en microsegundos de 15 rondas de 64 entradas gaussianas procesadas individualmente. Orden 0 NumPy FP32, 1 tabla escalada, 2 escala tras acumular, 3 C denso FP32. Solo proyección de expansión MLP. Se excluye preparar pesos, desempaquetar el archivo y convertir al formato de ejecución. Cada byte combina códigos de posiciones k y k+64 del bloque. El método 2 calcula por bloque s por la suma de productos del valor de tabla por la entrada. La referencia densa lee 32 bits por peso. El formato en memoria del método 2 usa 4 más dos floats por 128 pesos y dos tablas de 16 floats por matriz. No se mide inferencia completa.
