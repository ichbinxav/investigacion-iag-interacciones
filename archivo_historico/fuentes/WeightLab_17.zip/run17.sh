set -eu
export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
g++ -std=c++17 -O3 -march=native -ffast-math -fopenmp -fPIC -shared kernel.cpp -o kernel.so
g++ -O3 -march=native -fopenmp -fPIC -shared gemm.cpp -o gemm.so
python fast.py
python stage17.py
python get17.py >get.log &
p=$!
python save17.py >save.log &
s=$!
python stream17.py >stream.log
wait "$s"
wait "$p"
python fetch_head17.py >restore.log
python prepare17.py >prepare.log
python dictionary.py >dict.log
python memory17.py >memory.log
python head17.py >head.log
python eval17.py >eval.log
python summary17.py >summary17.txt
python audit17.py >audit17.txt
