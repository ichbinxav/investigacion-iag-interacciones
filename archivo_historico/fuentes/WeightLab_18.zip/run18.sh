set -eu
g++ -std=c++17 -O3 -march=native -ffast-math -fopenmp -fPIC -shared kernel.cpp -o kernel.so
g++ -O3 -march=native -fopenmp -fPIC -shared gemm.cpp -o gemm.so
python download18.py >download18.log
python extra.py >extra.log
python experiment.py >body18.log
python score18.py >head18.log
python report18.py >results18.txt
python rescue18.py >fix.log
python reportfix.py >fixed.txt
