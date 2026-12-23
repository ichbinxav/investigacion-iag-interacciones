set -eu
g++ -O3 -shared -fPIC rans.cpp -o rans.so
for m in gptq flex; do
 g++ -O3 -march=native -ffast-math -fopenmp -fPIC -shared "$m.cpp" -o "_$m.so"
done
