set -eu
export OPENBLAS_NUM_THREADS=1
cd Teoria
g++ -std=c++17 -O3 -march=native -shared -fPIC check.cpp -o check.so
python3 verify_game.py > current.txt
diff checked.txt current.txt
python3 prefix_check.py
python3 xl44.py
python3 stress_fast.py
cd ../Motor
sha256sum -c bank.sha256
sha256sum -c freeze_ext.sha256
bash build44.sh
./bench 1 > smoke.csv
g++ -std=c++17 -O3 -march=native -ffp-contract=off -fopenmp rivals.cpp -o rivals
./rivals > current.csv
diff current.csv rivals.csv
python3 rivals.py
python3 noise.py
