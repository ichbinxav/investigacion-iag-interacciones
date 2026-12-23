set -eu
g++ -std=c++17 -O3 -flto -march=native -ffp-contract=off -fopenmp bench.cpp -o bench
g++ -std=c++17 -O3 -flto -march=native -ffp-contract=off -fopenmp panel.cpp -o panel
g++ -std=c++17 -O3 -flto -march=native -ffp-contract=off -fopenmp auto.cpp -o auto
