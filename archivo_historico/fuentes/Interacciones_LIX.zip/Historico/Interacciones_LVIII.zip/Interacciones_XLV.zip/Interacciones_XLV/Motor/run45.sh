set -eu
g++ -std=c++17 -O3 -flto -march=native -ffp-contract=off -fopenmp choose45.cpp -o /tmp/choose45
echo 'price,f,q,errors,audits,us,cost,count,moment,balanced,reduced,deep,turbo'
for p in 0.01 10 10000;do for f in 0 2;do for i in 1 2 3 4 5; do /tmp/choose45 "$p" 0 0 0 0 1 "$p" "$f";done;done;done
