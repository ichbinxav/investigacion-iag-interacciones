set -eu
g++ -O3 -shared -fPIC rans.cpp -o rans.so
g++ -O3 -march=native -ffast-math -fopenmp -fPIC -shared gptq.cpp -o _gptq.so
g++ -std=c++17 -O3 -march=native -fPIC -shared -fopenmp lattice.cc -o _lat.so
g++ -O3 -std=c++17 -shared -fPIC entropy.cc -o _ent.so
